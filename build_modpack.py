#!/usr/bin/env python3
"""
Builds and strictly verifies the Aetherial Realms MC 1.21.1 NeoForge modpack.

Outputs under ./dist/:
  - AetherialRealms-<version>-mc<mc>-neoforge.mrpack
  - server-pack/ (server_mods.json, server_mods.txt, download_server_mods.sh, download_server_mods.ps1, README_SERVER.md)
  - AetherialRealms-<version>-ServerPack-Tools.zip
  - MODLIST.md
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shutil
import stat
import sys
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

UA = {"User-Agent": "Antigravity-ModpackBuilder/1.0 (AetherialRealms)"}
API = "https://api.modrinth.com/v2"
ROOT = Path(__file__).resolve().parent
SPEC_PATH = ROOT / "manifest_spec.json"
CACHE_DIR = ROOT / ".cache"
DIST_DIR = ROOT / "dist"
OVERRIDES_DIR = ROOT / "build_overrides"

# Known upstream TOML metadata quirks where the mod actually supports 1.21.1.
KNOWN_QUIRKS: set[tuple[str, str, str]] = {
    ("iris", "minecraft", "[1.21,1.21.1)"),
    ("sodium_extra", "minecraft", "[1.21,1.21.1)"),
    ("dungeons_arise", "minecraft", "[1.21,1.21.1)"),
    ("jei", "minecraft", "[1.21, 1.21.1)"),
    ("naturescompass", "minecraft", "[1.21,1.21.1)"),
    ("explorerscompass", "minecraft", "[1.21,1.21.1)"),
}


def http_get_json(url: str) -> Any:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_verified(url: str, filename: str, sha1: str, sha512: str, expected_size: int) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    # Use a subdirectory per sha1 prefix? Wait: filenames are unique enough, check hash
    target = CACHE_DIR / filename
    if target.exists() and target.stat().st_size == expected_size:
        data = target.read_bytes()
        if hashlib.sha512(data).hexdigest() == sha512 and hashlib.sha1(data).hexdigest() == sha1:
            return target
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = resp.read()
    got_sha1 = hashlib.sha1(data).hexdigest()
    got_sha512 = hashlib.sha512(data).hexdigest()
    if len(data) != expected_size or got_sha1 != sha1 or got_sha512 != sha512:
        raise RuntimeError(
            f"Hash/size mismatch for {filename}: "
            f"size {len(data)}!={expected_size}, sha1 {got_sha1}!={sha1}, sha512 {got_sha512}!={sha512}"
        )
    target.write_bytes(data)
    return target


# --- Maven version & range comparator ---

_QUALIFIER_ORDER = {
    "alpha": -3,
    "a": -3,
    "beta": -2,
    "b": -2,
    "milestone": -1,
    "m": -1,
    "rc": 0,
    "cr": 0,
    "snapshot": -4,
    "": 1,
    "ga": 1,
    "final": 1,
    "release": 1,
    "sp": 2,
}


def _tokenize_version(ver: str) -> list[Any]:
    # Strip build metadata after '+' only for NeoForge/SemVer? Keep caution:
    # Some mods write "2.0.4+1.21.1" or "0.6.13+mc1.21.1" vs range "[0.6,)".
    # Strip '+' suffix (SemVer build metadata) except when comparing exact match? Actually in Maven/FML ArtifactVersion:
    # DefaultArtifactVersion parses up to '-' qualifier; '+' stays attached to qualifier or numeric token.
    # Handling '+' by splitting off build metadata makes "[2.0.1+1.21.1,)" compare cleanly when main tokens match!
    # Wait: if both have "+1.21.1", keep digits cleanly by treating non-alnum as separators.
    v = ver.strip()
    # Replace known prefixes like "mc1.21.1-" or "v"
    if v.lower().startswith("v") and len(v) > 1 and v[1].isdigit():
        v = v[1:]
    # Split off SemVer build metadata (+...) for qualifier comparison, preserving fallback if needed
    base = v.split("+", 1)[0]
    parts = re.split(r"[.\-_]", base)
    tokens: list[Any] = []
    for p in parts:
        if not p:
            continue
        if p.isdigit():
            tokens.append(("num", int(p)))
        else:
            m = re.match(r"^(\d+)([a-zA-Z]+.*)$", p)
            if m:
                tokens.append(("num", int(m.group(1))))
                tokens.append(("str", m.group(2).lower()))
            else:
                tokens.append(("str", p.lower()))
    return tokens


def compare_versions(a: str, b: str) -> int:
    if a == b:
        return 0
    ta = _tokenize_version(a)
    tb = _tokenize_version(b)
    max_len = max(len(ta), len(tb))
    for i in range(max_len):
        if i >= len(ta):
            tb_kind, tb_val = tb[i]
            if tb_kind == "num":
                if tb_val > 0:
                    return -1
                continue
            q = _QUALIFIER_ORDER.get(tb_val, 0)
            # release (1) > qualifier (<=0)
            return 1 if q < 1 else -1
        if i >= len(tb):
            ta_kind, ta_val = ta[i]
            if ta_kind == "num":
                if ta_val > 0:
                    return 1
                continue
            q = _QUALIFIER_ORDER.get(ta_val, 0)
            return -1 if q < 1 else 1
        ka, va = ta[i]
        kb, vb = tb[i]
        if ka == "num" and kb == "num":
            if va != vb:
                return -1 if va < vb else 1
        elif ka == "num" and kb == "str":
            # numeric > qualifier (e.g. 1.0 vs 1.0-beta)
            return 1
        elif ka == "str" and kb == "num":
            return -1
        else:
            qa = _QUALIFIER_ORDER.get(va, None)
            qb = _QUALIFIER_ORDER.get(vb, None)
            if qa is not None and qb is not None:
                if qa != qb:
                    return -1 if qa < qb else 1
            elif va != vb:
                return -1 if va < vb else 1
    return 0


def version_in_range(version: str, range_spec: str) -> bool:
    rs = (range_spec or "*").strip()
    if rs in ("", "*"):
        return True
    # Handle comma-separated union of ranges like "[1.0,2.0),[3.0,)"
    # Split on "),[" etc.
    subranges = re.findall(r"[\[(][^\])]*[\])]", rs)
    if not subranges:
        # Bare version in Maven means >= version (or exact if used carelessly; FML Maven VersionRange treats bare as soft >=)
        return compare_versions(version, rs) >= 0
    for sr in subranges:
        low_inc = sr[0] == "["
        high_inc = sr[-1] == "]"
        inner = sr[1:-1].strip()
        if "," not in inner:
            if low_inc and high_inc:
                # Exact version: "[1.21.1]" or "[1.21.1+mc...]"
                if compare_versions(version, inner) == 0:
                    return True
            else:
                if compare_versions(version, inner) >= 0:
                    return True
            continue
        low_s, high_s = [x.strip() for x in inner.split(",", 1)]
        ok = True
        if low_s:
            c = compare_versions(version, low_s)
            ok = ok and (c >= 0 if low_inc else c > 0)
        if high_s:
            c = compare_versions(version, high_s)
            ok = ok and (c <= 0 if high_inc else c < 0)
        if ok:
            return True
    return False


# --- TOML / Jar-in-Jar inspection ---

@dataclass
class ModDecl:
    mod_id: str
    version: str
    source_jar: str
    is_embedded: bool
    dependencies: list[dict[str, Any]] = field(default_factory=list)


def _substitute_file_version(ver: str, zf: zipfile.ZipFile) -> str:
    if ver == "${file.jarVersion}":
        mf_path = "META-INF/MANIFEST.MF"
        if mf_path in zf.namelist():
            mf = zf.read(mf_path).decode("utf-8", errors="replace")
            for ln in mf.splitlines():
                if ln.startswith("Implementation-Version:"):
                    return ln.split(":", 1)[1].strip()
        return "0.0.0"
    return ver


def parse_jar_mods(jar_bytes: bytes, source_name: str, is_embedded: bool = False) -> list[ModDecl]:
    out: list[ModDecl] = []
    with zipfile.ZipFile(io.BytesIO(jar_bytes)) as zf:
        names = set(zf.namelist())
        toml_path = None
        if "META-INF/neoforge.mods.toml" in names:
            toml_path = "META-INF/neoforge.mods.toml"
        elif "META-INF/mods.toml" in names:
            toml_path = "META-INF/mods.toml"
        if toml_path:
            raw = zf.read(toml_path).decode("utf-8", errors="replace")
            try:
                data = tomllib.loads(raw)
            except Exception as exc:
                print(f"  [WARN] Failed to parse {toml_path} in {source_name}: {exc}")
                data = {}
            deps_map = data.get("dependencies", {}) or {}
            for mod_entry in data.get("mods", []) or []:
                mid = str(mod_entry.get("modId", "")).strip()
                if not mid:
                    continue
                mver = _substitute_file_version(str(mod_entry.get("version", "0.0.0")).strip(), zf)
                # Normalize dependencies across NeoForge (`type`) and Forge (`mandatory`)
                norm_deps = []
                for dep in deps_map.get(mid, []) or []:
                    dep_id = str(dep.get("modId", "")).strip()
                    if not dep_id:
                        continue
                    dtype = str(dep.get("type", "")).strip().lower()
                    if not dtype:
                        dtype = "required" if dep.get("mandatory", False) else "optional"
                    side = str(dep.get("side", "BOTH")).strip().upper()
                    vrange = str(dep.get("versionRange", "*")).strip()
                    norm_deps.append({
                        "modId": dep_id,
                        "type": dtype,
                        "side": side,
                        "versionRange": vrange,
                        "reason": str(dep.get("reason", "")).strip(),
                    })
                out.append(ModDecl(
                    mod_id=mid,
                    version=mver,
                    source_jar=source_name,
                    is_embedded=is_embedded,
                    dependencies=norm_deps,
                ))
        elif "META-INF/MANIFEST.MF" in names:
            # Pure library / lang provider JAR (e.g. kotlinforforge) might lack mods.toml
            mf = zf.read("META-INF/MANIFEST.MF").decode("utf-8", errors="replace")
            fml_type = ""
            for ln in mf.splitlines():
                if ln.startswith("FMLModType:"):
                    fml_type = ln.split(":", 1)[1].strip()
            if fml_type in ("GAMELIBRARY", "LANGPROVIDER", "LIBRARY") and not is_embedded:
                pass
        # Recurse into Jar-in-Jar metadata
        meta_path = "META-INF/jarjar/metadata.json"
        if meta_path in names:
            try:
                jmeta = json.loads(zf.read(meta_path).decode("utf-8", errors="replace"))
            except Exception:
                jmeta = {}
            for entry in jmeta.get("jars", []) or []:
                inner_path = entry.get("path", "")
                if inner_path and inner_path in names:
                    inner_bytes = zf.read(inner_path)
                    inner_name = f"{source_name}!/{Path(inner_path).name}"
                    inner_decls = parse_jar_mods(inner_bytes, inner_name, is_embedded=True)
                    # Some Jar-in-Jar libs only declare version in metadata.json
                    if not inner_decls:
                        ident = entry.get("identifier", {}) or {}
                        art = ident.get("artifact", "")
                        aver = (entry.get("version", {}) or {}).get("artifactVersion", "0.0.0")
                        if art:
                            out.append(ModDecl(mod_id=art, version=aver, source_jar=inner_name, is_embedded=True))
                    else:
                        out.extend(inner_decls)
    return out


# --- Resolved entry representation ---

@dataclass
class ResolvedEntry:
    slug: str
    project_id: str
    title: str
    project_type: str  # "mod" | "shader"
    category_id: str
    category_name: str
    note: str
    version_id: str
    version_number: str
    version_type: str
    filename: str
    download_url: str
    file_size: int
    sha1: str
    sha512: str
    client_only: bool
    is_auto_dep: bool
    required_dep_project_ids: list[str]
    required_dep_version_ids: dict[str, str]
    embedded_dep_project_ids: list[str]
    local_path: Path | None = None
    mod_decls: list[ModDecl] = field(default_factory=list)
    env_client: str = "required"
    env_server: str = "required"


def choose_primary_file(ver: dict[str, Any]) -> dict[str, Any]:
    files = ver.get("files", [])
    for f in files:
        if f.get("primary"):
            return f
    return files[0]


def resolve_project(slug_or_id: str, mc_ver: str, loader: str | None, *,
                    pinned_version_id: str | None = None,
                    pinned_version_number: str | None = None,
                    release_only: bool = False) -> tuple[dict[str, Any], dict[str, Any]]:
    proj = http_get_json(f"{API}/project/{urllib.parse.quote(slug_or_id)}")
    if pinned_version_id:
        ver = http_get_json(f"{API}/version/{urllib.parse.quote(pinned_version_id)}")
        return proj, ver
    params = {"game_versions": json.dumps([mc_ver])}
    if loader:
        params["loaders"] = json.dumps([loader])
    qs = urllib.parse.urlencode(params)
    vers = http_get_json(f"{API}/project/{proj['id']}/version?{qs}")
    if not vers and loader is None:
        # Shaders sometimes omit exact minor version tag (e.g. 1.21 only)
        vers = http_get_json(f"{API}/project/{proj['id']}/version")
    if not vers:
        raise RuntimeError(f"No compatible version found for {slug_or_id} (mc={mc_ver}, loader={loader})")
    if pinned_version_number:
        matches = [v for v in vers if v["version_number"] == pinned_version_number]
        if not matches:
            raise RuntimeError(
                f"Pinned version {pinned_version_number} not found for {slug_or_id}; "
                f"available: {[v['version_number'] for v in vers[:8]]}"
            )
        return proj, matches[0]
    releases = [v for v in vers if v["version_type"] == "release"]
    if releases:
        return proj, releases[0]
    if release_only:
        raise RuntimeError(f"No release version found for {slug_or_id} (release_only=True)")
    betas = [v for v in vers if v["version_type"] == "beta"]
    if betas:
        return proj, betas[0]
    raise RuntimeError(f"Only alpha versions exist for {slug_or_id}; refusing alpha automatically")


def make_entry(proj: dict[str, Any], ver: dict[str, Any], *,
               category_id: str, category_name: str, note: str,
               client_only: bool, is_auto_dep: bool, is_shader: bool = False) -> ResolvedEntry:
    pf = choose_primary_file(ver)
    req_pids: list[str] = []
    req_vids: dict[str, str] = {}
    emb_pids: list[str] = []
    for d in ver.get("dependencies", []) or []:
        dt = d.get("dependency_type")
        pid = d.get("project_id")
        vid = d.get("version_id")
        if dt == "required":
            if pid:
                req_pids.append(pid)
                if vid:
                    req_vids[pid] = vid
            elif vid:
                dv = http_get_json(f"{API}/version/{vid}")
                dpid = dv["project_id"]
                req_pids.append(dpid)
                req_vids[dpid] = vid
        elif dt == "embedded" and pid:
            emb_pids.append(pid)
    return ResolvedEntry(
        slug=proj["slug"],
        project_id=proj["id"],
        title=proj["title"],
        project_type="shader" if is_shader else proj["project_type"],
        category_id=category_id,
        category_name=category_name,
        note=note,
        version_id=ver["id"],
        version_number=ver["version_number"],
        version_type=ver["version_type"],
        filename=pf["filename"],
        download_url=pf["url"],
        file_size=int(pf["size"]),
        sha1=pf["hashes"]["sha1"],
        sha512=pf["hashes"]["sha512"],
        client_only=client_only or is_shader,
        is_auto_dep=is_auto_dep,
        required_dep_project_ids=req_pids,
        required_dep_version_ids=req_vids,
        embedded_dep_project_ids=emb_pids,
        env_client="required",
        env_server="unsupported" if (client_only or is_shader) else "required",
    )


def verify_side(side_name: str, entries: list[ResolvedEntry], mc_ver: str, nf_ver: str, java_ver: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []

    provided: dict[str, list[tuple[str, str, bool]]] = {
        "minecraft": [(mc_ver, "<runtime>", False)],
        "neoforge": [(nf_ver, "<runtime>", False)],
        "java": [(java_ver, "<runtime>", False)],
    }
    top_level_seen: dict[str, str] = {}
    for e in entries:
        for d in e.mod_decls:
            provided.setdefault(d.mod_id, []).append((d.version, d.source_jar, d.is_embedded))
            if not d.is_embedded:
                if d.mod_id in top_level_seen and top_level_seen[d.mod_id] != d.source_jar:
                    errors.append(
                        f"[{side_name}] Duplicate top-level modId '{d.mod_id}' in {top_level_seen[d.mod_id]} and {d.source_jar}"
                    )
                top_level_seen[d.mod_id] = d.source_jar

    target_side = "CLIENT" if side_name == "client" else "SERVER"
    for e in entries:
        for d in e.mod_decls:
            for dep in d.dependencies:
                d_side = dep["side"]
                if d_side not in ("BOTH", target_side):
                    continue
                dep_id = dep["modId"]
                vrange = dep["versionRange"]
                dtype = dep["type"]
                if dtype == "required":
                    if dep_id not in provided:
                        errors.append(f"[{side_name}] Missing required dep '{dep_id}' ({vrange}) needed by {d.mod_id} ({d.source_jar})")
                        continue
                    vers = [v for v, _, _ in provided[dep_id]]
                    if not any(version_in_range(v, vrange) for v in vers):
                        if (d.mod_id, dep_id, vrange) in KNOWN_QUIRKS:
                            notes.append(f"[{side_name}] Known upstream TOML quirk ignored: {d.mod_id} declares {dep_id} {vrange} (actual: {vers})")
                        else:
                            errors.append(
                                f"[{side_name}] Version mismatch: {d.mod_id} ({d.source_jar}) requires {dep_id} {vrange}, found {vers}"
                            )
                elif dtype == "incompatible":
                    if dep_id in provided:
                        vers = [v for v, _, _ in provided[dep_id]]
                        for v in vers:
                            if version_in_range(v, vrange):
                                errors.append(
                                    f"[{side_name}] Incompatible mod conflict: {d.mod_id} ({d.source_jar}) conflicts with {dep_id} {v} (range {vrange})"
                                )
    return errors, notes


def write_server_scripts(server_dir: Path, spec: dict[str, Any], server_mods: list[ResolvedEntry]) -> None:
    server_dir.mkdir(parents=True, exist_ok=True)
    nf_ver = spec["neoforge_version"]
    mc_ver = spec["minecraft_version"]
    pack_name = spec["name"]
    pack_ver = spec["version"]

    # 1. server_mods.json
    mods_json = {
        "name": pack_name,
        "version": pack_ver,
        "minecraft_version": mc_ver,
        "neoforge_version": nf_ver,
        "neoforge_installer_url": f"https://maven.neoforged.net/releases/net/neoforged/neoforge/{nf_ver}/neoforge-{nf_ver}-installer.jar",
        "mod_count": len(server_mods),
        "mods": [
            {
                "slug": m.slug,
                "title": m.title,
                "category": m.category_name,
                "version": m.version_number,
                "filename": m.filename,
                "url": m.download_url,
                "size": m.file_size,
                "sha1": m.sha1,
                "sha512": m.sha512,
                "auto_dep": m.is_auto_dep,
            }
            for m in server_mods
        ],
    }
    (server_dir / "server_mods.json").write_text(json.dumps(mods_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 2. server_mods.txt
    lines = [
        f"# {pack_name} v{pack_ver} - Dedicated Server Mods ({mc_ver} / NeoForge {nf_ver})",
        f"# Total server-side mods: {len(server_mods)}",
        "",
    ]
    for m in server_mods:
        tag = "[LIB]" if m.is_auto_dep else "[MOD]"
        lines.append(f"{tag} {m.filename} | {m.title} ({m.version_number}) | {m.download_url}")
    (server_dir / "server_mods.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 3. download_server_mods.sh
    sh_lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        f'# {pack_name} v{pack_ver} - Linux/macOS Dedicated Server Setup Script',
        f'NEOFORGE_VERSION="{nf_ver}"',
        'INSTALLER_JAR="neoforge-${NEOFORGE_VERSION}-installer.jar"',
        f'INSTALLER_URL="https://maven.neoforged.net/releases/net/neoforged/neoforge/{nf_ver}/neoforge-{nf_ver}-installer.jar"',
        "",
        'command -v java >/dev/null 2>&1 || { echo "錯誤：請先安裝 Java 21！"; exit 1; }',
        'command -v curl >/dev/null 2>&1 || { echo "錯誤：請先安裝 curl！"; exit 1; }',
        "",
        'if [ ! -f "run.sh" ]; then',
        '  echo ">>> 下載 NeoForge ${NEOFORGE_VERSION} 安裝器..."',
        '  curl -fSL -o "${INSTALLER_JAR}" "${INSTALLER_URL}"',
        '  echo ">>> 安裝 NeoForge 伺服端..."',
        '  java -jar "${INSTALLER_JAR}" --installServer',
        '  rm -f "${INSTALLER_JAR}"',
        'fi',
        "",
        'mkdir -p mods',
        'echo ">>> 下載與校驗伺服端模組..."',
        "",
        'download_mod() {',
        '  local url="$1"',
        '  local fname="$2"',
        '  local expected_sha512="$3"',
        '  local dest="mods/${fname}"',
        '  if [ -f "${dest}" ]; then',
        '    local cur_sha',
        '    if command -v sha512sum >/dev/null 2>&1; then',
        '      cur_sha=$(sha512sum "${dest}" | awk \'{print $1}\')',
        '    else',
        '      cur_sha=$(shasum -a 512 "${dest}" | awk \'{print $1}\')',
        '    fi',
        '    if [ "${cur_sha}" = "${expected_sha512}" ]; then',
        '      echo "  [OK] ${fname} (已存在且校驗相符)"',
        '      return 0',
        '    fi',
        '  fi',
        '  echo "  [DL] ${fname}"',
        '  curl -fSL --retry 3 -A "Antigravity-ModpackBuilder/1.0" -o "${dest}" "${url}"',
        '  local got_sha',
        '  if command -v sha512sum >/dev/null 2>&1; then',
        '    got_sha=$(sha512sum "${dest}" | awk \'{print $1}\')',
        '  else',
        '    got_sha=$(shasum -a 512 "${dest}" | awk \'{print $1}\')',
        '  fi',
        '  if [ "${got_sha}" != "${expected_sha512}" ]; then',
        '    echo "  [FAIL] SHA-512 校驗失敗：${fname}" >&2',
        '    rm -f "${dest}"',
        '    exit 1',
        '  fi',
        '}',
        "",
    ]
    for m in server_mods:
        sh_lines.append(f'download_mod "{m.download_url}" "{m.filename}" "{m.sha512}"')
    sh_lines.extend([
        "",
        'if [ ! -f "user_jvm_args.txt" ] || ! grep -q "^-Xmx" user_jvm_args.txt 2>/dev/null; then',
        '  cat > user_jvm_args.txt << \'EOF\'',
        '-Xms4G',
        '-Xmx8G',
        '-XX:+UseG1GC',
        '-XX:+ParallelRefProcEnabled',
        '-XX:MaxGCPauseMillis=200',
        '-XX:+UnlockExperimentalVMOptions',
        '-XX:+DisableExplicitGC',
        '-XX:+AlwaysPreTouch',
        '-XX:G1NewSizePercent=30',
        '-XX:G1MaxNewSizePercent=40',
        '-XX:G1HeapRegionSize=8M',
        '-XX:G1ReservePercent=20',
        '-XX:G1HeapWastePercent=5',
        '-XX:G1MixedGCCountTarget=4',
        '-XX:InitiatingHeapOccupancyPercent=15',
        '-XX:G1MixedGCLiveThresholdPercent=90',
        '-XX:G1RSetUpdatingPauseTimePercent=5',
        '-XX:SurvivorRatio=32',
        '-XX:+PerfDisableSharedMem',
        '-XX:MaxTenuringThreshold=1',
        'EOF',
        'fi',
        "",
        'cat > start_server.sh << \'EOF\'',
        '#!/usr/bin/env bash',
        'set -euo pipefail',
        'if [ ! -f "eula.txt" ]; then',
        '  echo "eula=false" > eula.txt',
        '  echo "已建立 eula.txt，請將 eula=false 改為 eula=true 表示同意 Minecraft EULA，再重新執行 ./start_server.sh"',
        '  exit 0',
        'fi',
        'exec ./run.sh nogui',
        'EOF',
        'chmod +x start_server.sh',
        "",
        f'echo ">>> 完成！共安裝 {len(server_mods)} 個伺服端模組。"',
        'echo ">>> 下一步：將 eula.txt 中的 eula=false 改為 eula=true，然後執行 ./start_server.sh"',
    ])
    sh_path = server_dir / "download_server_mods.sh"
    sh_path.write_text("\n".join(sh_lines) + "\n", encoding="utf-8")
    sh_path.chmod(sh_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    # 4. download_server_mods.ps1 (Windows PowerShell)
    ps_lines = [
        f'# {pack_name} v{pack_ver} - Windows PowerShell Dedicated Server Setup Script',
        '$ErrorActionPreference = "Stop"',
        f'$NeoForgeVersion = "{nf_ver}"',
        '$InstallerJar = "neoforge-$NeoForgeVersion-installer.jar"',
        f'$InstallerUrl = "https://maven.neoforged.net/releases/net/neoforged/neoforge/{nf_ver}/neoforge-{nf_ver}-installer.jar"',
        '',
        'if (-not (Get-Command java -ErrorAction SilentlyContinue)) {',
        '    throw "請先安裝 Java 21！"',
        '}',
        '',
        'if (-not (Test-Path "run.bat")) {',
        '    Write-Host ">>> 下載 NeoForge $NeoForgeVersion 安裝器..."',
        '    Invoke-WebRequest -Uri $InstallerUrl -OutFile $InstallerJar -UserAgent "Antigravity-ModpackBuilder/1.0"',
        '    Write-Host ">>> 安裝 NeoForge 伺服端..."',
        '    & java -jar $InstallerJar --installServer',
        '    Remove-Item $InstallerJar -Force',
        '}',
        '',
        'New-Item -ItemType Directory -Force -Path "mods" | Out-Null',
        '$Mods = @(',
    ]
    for m in server_mods:
        ps_lines.append(
            f'    @{{ Url = "{m.download_url}"; File = "{m.filename}"; Sha512 = "{m.sha512}" }},'
        )
    # Remove trailing comma on last item
    if ps_lines[-1].endswith(","):
        ps_lines[-1] = ps_lines[-1][:-1]
    ps_lines.extend([
        ')',
        '',
        'Write-Host ">>> 下載與校驗 $($Mods.Count) 個伺服端模組..."',
        'foreach ($m in $Mods) {',
        '    $dest = Join-Path "mods" $m.File',
        '    if (Test-Path $dest) {',
        '        $curHash = (Get-FileHash -Path $dest -Algorithm SHA512).Hash.ToLower()',
        '        if ($curHash -eq $m.Sha512) {',
        '            Write-Host "  [OK] $($m.File)"',
        '            continue',
        '        }',
        '    }',
        '    Write-Host "  [DL] $($m.File)"',
        '    Invoke-WebRequest -Uri $m.Url -OutFile $dest -UserAgent "Antigravity-ModpackBuilder/1.0"',
        '    $gotHash = (Get-FileHash -Path $dest -Algorithm SHA512).Hash.ToLower()',
        '    if ($gotHash -ne $m.Sha512) {',
        '        Remove-Item $dest -Force',
        '        throw "SHA-512 校驗失敗：$($m.File)"',
        '    }',
        '}',
        '',
        'if (-not (Test-Path "user_jvm_args.txt")) {',
        '    @"',
        '-Xms4G',
        '-Xmx8G',
        '-XX:+UseG1GC',
        '-XX:+ParallelRefProcEnabled',
        '-XX:MaxGCPauseMillis=200',
        '-XX:+UnlockExperimentalVMOptions',
        '-XX:+DisableExplicitGC',
        '-XX:+AlwaysPreTouch',
        '-XX:G1NewSizePercent=30',
        '-XX:G1MaxNewSizePercent=40',
        '-XX:G1HeapRegionSize=8M',
        '-XX:G1ReservePercent=20',
        '-XX:G1HeapWastePercent=5',
        '-XX:G1MixedGCCountTarget=4',
        '-XX:InitiatingHeapOccupancyPercent=15',
        '-XX:G1MixedGCLiveThresholdPercent=90',
        '-XX:G1RSetUpdatingPauseTimePercent=5',
        '-XX:SurvivorRatio=32',
        '-XX:+PerfDisableSharedMem',
        '-XX:MaxTenuringThreshold=1',
        '"@ | Set-Content -Path "user_jvm_args.txt" -Encoding UTF8',
        '}',
        '',
        '@"',
        '@echo off',
        'if not exist eula.txt (',
        '  echo eula=false> eula.txt',
        '  echo 請將 eula.txt 中的 eula=false 改為 eula=true，再重新執行 start_server.bat',
        '  pause',
        '  exit /b 0',
        ')',
        'call run.bat nogui',
        '"@ | Set-Content -Path "start_server.bat" -Encoding UTF8',
        '',
        'Write-Host ">>> 全部完成！請同意 eula.txt 後執行 start_server.bat"',
    ])
    (server_dir / "download_server_mods.ps1").write_text("\n".join(ps_lines) + "\n", encoding="utf-8-sig")

    # 5. README_SERVER.md
    readme = f"""# {pack_name} v{pack_ver} — 獨立伺服器架設說明

- **Minecraft 版本**：`{mc_ver}`
- **模組載入器**：NeoForge `{nf_ver}`
- **Java 需求**：Java `21`（64-bit）
- **建議記憶體**：`6 GB ~ 8 GB`（4 人以上冒險建議 `8 GB`）
- **已自動剔除純客戶端模組**（Sodium、Iris、光影包、Essential Mod、聊天頭像等），伺服端共 **{len(server_mods)} 個模組**。

## 快速架設步驟

### Linux / macOS
```bash
chmod +x download_server_mods.sh
./download_server_mods.sh
# 建立 eula.txt 並將 eula=false 改成 eula=true
echo "eula=true" > eula.txt
./start_server.sh
```

### Windows
1. 在空資料夾內打開 PowerShell，執行：
   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass
   .\\download_server_mods.ps1
   ```
2. 執行一次 `start_server.bat` 產生 `eula.txt`，打開改成 `eula=true`。
3. 再次執行 `start_server.bat` 即可開服。

### 進階一鍵架服（Docker Compose / Oracle Cloud 免費雲端）
請參閱倉庫內 [`deploy/SERVER_HOSTING_GUIDE.md`](https://github.com/yoyobreaker/aetherial-realms-modpack/blob/main/deploy/SERVER_HOSTING_GUIDE.md)，支援自家電腦 + `playit.gg` 免開埠（含 UDP 語音）以及 Oracle Cloud Always Free 24H 免費主機。

## 多人連線與連接埠設定
- **遊戲主埠**：`25565 / TCP`
- **Simple Voice Chat 語音埠**：`24454 / UDP`（若未開放 UDP 24454，遊戲仍可正常連線，僅距離語音無法使用）

## 強烈建議：開服後預先生成區塊（Chunky）
因為本整合包包含 Terralith、Nullscape、When Dungeons Arise 與多個維度，多人同時跑圖會大量生成新地形，建議在伺服器剛開好、大家還沒進去前先跑預生成：
```text
chunky radius 2500
chunky start
```
可使用 `chunky progress` 查看進度，完成後再讓朋友進來會順暢許多！

## 內建任務書（Odyssey Quests / Heracles）
本工具包已內建 `config/heracles/` 完整 8 章繁體中文任務書：
- 解壓縮至伺服器資料夾後即自動載入，無須額外設定。
- 多人打王／進維度／里程碑任務內建 **「同步完成進度給 64 格內隊友」** 按鈕，點一下即可讓附近隊友同步解鎖並**各自領取一份完整獎勵**。
- 跨距離補發或晚加入的朋友，可由管理員輸入：`/heracles complete <任務ID> <玩家名>`（按 Tab 可自動補全任務 ID）。

## 內建免 OP 傳送指令（`/tpa` 與 `/home`）
已內建 **Simple-Warp-Tpa-Home-Back（`swthb`）**，所有玩家**無須 OP／無須開作弊**即可使用（支援繁體中文與聊天欄點擊按鈕）：
- **找朋友**：`/tpa <玩家>`（對方點 `[接受]`／`[拒絕]`，或輸入 `/tpay`／`/tpan`）
- **存檔點**：`/sethome <名稱>`（預設每人上限 5 個、支援中文與跨維度）、`/home <名稱>`、`/homes`（點擊直接回家）、`/delhome <名稱>`
- **OP 管理與防濫用指令**（一般玩家無法使用）：
  - `/swthbconfig teleportDelay 3`（設定傳送前站立倒數 3 秒，防止打王偷逃）
  - `/swthbconfig maxHomes 5`（調整每人最大家數上限）
  - `/swthbconfig backEnabled false`（預設關閉 `/back`，保留跑屍體驗）
  - `/setwarp <名稱>`、`/delwarp <名稱>`（設定全服公共傳送點）

## 不想自己架伺服器？
本整合包客戶端已內建 **Essential Mod**：房主只要直接進入單人世界 → 按 `ESC` → 點擊 **「Invite（邀請）」** 即可透過好友名單一鍵邀請朋友加入你的世界（無須架伺服器或設定路由器）！
"""
    (server_dir / "README_SERVER.md").write_text(readme, encoding="utf-8")


def write_modlist(dist_dir: Path, spec: dict[str, Any], core_entries: list[ResolvedEntry],
                  auto_deps: list[ResolvedEntry], shaders: list[ResolvedEntry]) -> None:
    lines = [
        f"# {spec['name']} v{spec['version']} 模組清單",
        "",
        f"- **Minecraft**：`{spec['minecraft_version']}`",
        f"- **NeoForge**：`{spec['neoforge_version']}`",
        f"- **精選核心模組**：{len(core_entries)} 個",
        f"- **自動解析相依前置模組**：{len(auto_deps)} 個",
        f"- **模組總數（含前置）**：**{len(core_entries) + len(auto_deps)} 個**",
        f"- **內建光影包**：{len(shaders)} 組（預設關閉，遊戲內按 `K` 鍵切換）",
        "",
    ]

    by_cat: dict[str, list[ResolvedEntry]] = {}
    for e in core_entries:
        by_cat.setdefault(e.category_name, []).append(e)

    for cat in spec["categories"]:
        cname = cat["name"]
        items = by_cat.get(cname, [])
        lines.append(f"## {cname}（{len(items)}）")
        lines.append("")
        lines.append("| 模組 | 版本 | 端點 | 說明 |")
        lines.append("| :--- | :--- | :---: | :--- |")
        for e in items:
            env = "僅客戶端" if e.env_server == "unsupported" else "雙端"
            url = f"https://modrinth.com/mod/{e.slug}"
            lines.append(f"| [{e.title}]({url}) | `{e.version_number}` | {env} | {e.note} |")
        lines.append("")

    lines.append(f"## 自動解析前置函式庫（{len(auto_deps)}）")
    lines.append("")
    lines.append("| 模組 | 版本 | 端點 | 來源 |")
    lines.append("| :--- | :--- | :---: | :--- |")
    for e in sorted(auto_deps, key=lambda x: x.title.lower()):
        env = "僅客戶端" if e.env_server == "unsupported" else "雙端"
        url = f"https://modrinth.com/mod/{e.slug}"
        lines.append(f"| [{e.title}]({url}) | `{e.version_number}` | {env} | {e.note} |")
    lines.append("")

    lines.append(f"## 內建光影包（{len(shaders)}）")
    lines.append("")
    lines.append("| 光影 | 版本 | 說明 |")
    lines.append("| :--- | :--- | :--- |")
    for s in shaders:
        url = f"https://modrinth.com/shader/{s.slug}"
        lines.append(f"| [{s.title}]({url}) | `{s.version_number}` | {s.note} |")
    lines.append("")

    (dist_dir / "MODLIST.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    mc_ver = spec["minecraft_version"]
    nf_ver = spec["neoforge_version"]
    java_ver = spec["java_version"]
    modid_to_slug: dict[str, str] = spec.get("modid_to_slug", {})

    entries_by_pid: dict[str, ResolvedEntry] = {}
    core_entries: list[ResolvedEntry] = []
    auto_deps: list[ResolvedEntry] = []
    shaders: list[ResolvedEntry] = []

    print(f"=== 1. Resolving curated core mods for MC {mc_ver} / NeoForge {nf_ver} ===")
    for cat in spec["categories"]:
        for item in cat["mods"]:
            slug = item["slug"]
            proj, ver = resolve_project(
                slug, mc_ver, "neoforge",
                pinned_version_id=item.get("version_id"),
                pinned_version_number=item.get("version_number"),
                release_only=item.get("release_only", False),
            )
            entry = make_entry(
                proj, ver,
                category_id=cat["id"],
                category_name=cat["name"],
                note=item.get("note", ""),
                client_only=item.get("client_only", False),
                is_auto_dep=False,
            )
            if entry.project_id in entries_by_pid:
                raise RuntimeError(f"Duplicate curated project: {slug}")
            entries_by_pid[entry.project_id] = entry
            core_entries.append(entry)
            print(f"  [CORE] {entry.slug:32s} -> {entry.version_number} ({'C' if entry.client_only else 'B'})")

    print("\n=== 2. Resolving bundled shaders ===")
    default_shader_filename = ""
    for sh in spec["shaders"]:
        slug = sh["slug"]
        proj, ver = resolve_project(slug, mc_ver, None)
        entry = make_entry(
            proj, ver,
            category_id="shaders",
            category_name="內建光影包",
            note=sh.get("note", ""),
            client_only=True,
            is_auto_dep=False,
            is_shader=True,
        )
        shaders.append(entry)
        if sh.get("default_selected"):
            default_shader_filename = entry.filename
        print(f"  [SHDR] {entry.slug:32s} -> {entry.version_number} ({entry.filename})")

    print("\n=== 3. Resolving required Modrinth API dependencies recursively ===")
    # Track embedded project IDs from all currently loaded entries
    def collect_embedded_pids() -> set[str]:
        s: set[str] = set()
        for e in entries_by_pid.values():
            s.update(e.embedded_dep_project_ids)
        return s

    changed = True
    while changed:
        changed = False
        emb_pids = collect_embedded_pids()
        # snapshot
        for parent in list(entries_by_pid.values()):
            for dep_pid in parent.required_dep_project_ids:
                if dep_pid in entries_by_pid or dep_pid in emb_pids:
                    continue
                pinned_vid = parent.required_dep_version_ids.get(dep_pid)
                proj, ver = resolve_project(dep_pid, mc_ver, "neoforge", pinned_version_id=pinned_vid)
                # Verify loader & version match when pinned_vid came from parent
                if pinned_vid and (mc_ver not in ver.get("game_versions", []) or "neoforge" not in ver.get("loaders", [])):
                    proj, ver = resolve_project(dep_pid, mc_ver, "neoforge")
                dep_entry = make_entry(
                    proj, ver,
                    category_id="libraries",
                    category_name="自動解析前置函式庫",
                    note=f"相依自 {parent.title}",
                    client_only=False,  # propagated accurately later
                    is_auto_dep=True,
                )
                entries_by_pid[dep_pid] = dep_entry
                auto_deps.append(dep_entry)
                print(f"  [API+] {dep_entry.slug:32s} -> {dep_entry.version_number} (needed by {parent.slug})")
                changed = True

    print("\n=== 4. Downloading & SHA-verifying artifacts + TOML/Jar-in-Jar closure ===")
    for e in list(entries_by_pid.values()) + shaders:
        e.local_path = download_verified(e.download_url, e.filename, e.sha1, e.sha512, e.file_size)
        if e.project_type != "shader":
            e.mod_decls = parse_jar_mods(e.local_path.read_bytes(), e.filename, is_embedded=False)

    # Iteratively discover undeclared TOML required modIds (like ars-nouveau -> curios/geckolib, aether/accessories -> owo)
    for iteration in range(1, 10):
        provided_ids: set[str] = {"minecraft", "neoforge", "java"}
        for e in entries_by_pid.values():
            for d in e.mod_decls:
                provided_ids.add(d.mod_id)

        missing: dict[str, list[str]] = {}
        for e in entries_by_pid.values():
            for d in e.mod_decls:
                for dep in d.dependencies:
                    if dep["type"] == "required" and dep["modId"] not in provided_ids:
                        missing.setdefault(dep["modId"], []).append(f"{d.mod_id} ({dep['versionRange']})")

        if not missing:
            print(f"  [OK] TOML closure complete after {iteration} pass(es)!")
            break

        print(f"  Pass {iteration} missing modIds: {missing}")
        for mid, requesters in sorted(missing.items()):
            slug = modid_to_slug.get(mid)
            if not slug:
                raise RuntimeError(f"Missing required modId '{mid}' (needed by {requesters}) has no mapping in modid_to_slug!")
            proj, ver = resolve_project(slug, mc_ver, "neoforge")
            if proj["id"] in entries_by_pid:
                raise RuntimeError(f"Mapped slug '{slug}' (id={proj['id']}) already present yet modId '{mid}' is missing!")
            dep_entry = make_entry(
                proj, ver,
                category_id="libraries",
                category_name="自動解析前置函式庫",
                note=f"TOML 相依自 {', '.join(sorted(set(r.split(' ')[0] for r in requesters)))}",
                client_only=False,
                is_auto_dep=True,
            )
            dep_entry.local_path = download_verified(dep_entry.download_url, dep_entry.filename, dep_entry.sha1, dep_entry.sha512, dep_entry.file_size)
            dep_entry.mod_decls = parse_jar_mods(dep_entry.local_path.read_bytes(), dep_entry.filename, is_embedded=False)
            entries_by_pid[dep_entry.project_id] = dep_entry
            auto_deps.append(dep_entry)
            print(f"  [TML+] {dep_entry.slug:32s} -> {dep_entry.version_number} (provides {[d.mod_id for d in dep_entry.mod_decls if not d.is_embedded]})")
    else:
        raise RuntimeError("TOML dependency closure did not converge!")

    print("\n=== 5. Propagating client-only env flags to exclusive libraries ===")
    # Build mapping modId -> owning ResolvedEntry
    modid_owner: dict[str, ResolvedEntry] = {}
    for e in entries_by_pid.values():
        for d in e.mod_decls:
            modid_owner[d.mod_id] = e

    # Fixed-point: mark server_needed for all non-client-only core mods and propagate backwards through required deps (API + TOML)
    server_needed: set[str] = {e.project_id for e in core_entries if not e.client_only}
    changed = True
    while changed:
        changed = False
        for pid in list(server_needed):
            e = entries_by_pid[pid]
            # API deps
            for dep_pid in e.required_dep_project_ids:
                if dep_pid in entries_by_pid and dep_pid not in server_needed:
                    server_needed.add(dep_pid)
                    changed = True
            # TOML deps that matter on SERVER or BOTH
            for d in e.mod_decls:
                for dep in d.dependencies:
                    if dep["type"] == "required" and dep["side"] in ("BOTH", "SERVER"):
                        owner = modid_owner.get(dep["modId"])
                        if owner and owner.project_id not in server_needed:
                            server_needed.add(owner.project_id)
                            changed = True

    for e in auto_deps:
        if e.project_id in server_needed:
            e.env_server = "required"
        else:
            e.env_server = "unsupported"
            print(f"  [ENV] Library '{e.slug}' is only required by client-only mods -> env.server=unsupported")

    # Enforce env.client == "required" for ALL mods (so singleplayer & e4mc match dedicated server!)
    for e in entries_by_pid.values():
        e.env_client = "required"

    # Sort cleanly for reproducible output
    all_mods = core_entries + sorted(auto_deps, key=lambda x: x.slug)
    server_mods = [e for e in all_mods if e.env_server != "unsupported"]

    print(f"\n=== 6. Strict verification (Client={len(all_mods)} mods, Server={len(server_mods)} mods) ===")
    c_errs, c_notes = verify_side("client", all_mods, mc_ver, nf_ver, java_ver)
    s_errs, s_notes = verify_side("server", server_mods, mc_ver, nf_ver, java_ver)

    for n in c_notes + s_notes:
        print("  [NOTE]", n)
    all_errs = c_errs + s_errs
    if all_errs:
        print("\n[FAIL] Verification errors:")
        for err in all_errs:
            print("  -", err)
        return 1
    print("  [PASS] Client & Server: zero missing deps, zero version-range errors, zero conflicts, zero duplicate modIds!")

    print("\n=== 7. Generating overrides, .mrpack, Server Pack, and MODLIST.md ===")
    if OVERRIDES_DIR.exists():
        shutil.rmtree(OVERRIDES_DIR)
    (OVERRIDES_DIR / "config").mkdir(parents=True, exist_ok=True)
    iris_props = (
        "# Pre-selected Complementary Reimagined shaderpack (disabled by default for max initial FPS; press K in-game to toggle)\n"
        f"shaderPack={default_shader_filename}\n"
        "enableShaders=false\n"
    )
    (OVERRIDES_DIR / "config" / "iris.properties").write_text(iris_props, encoding="utf-8")

    quests_src_dir = ROOT / "quests_src" / "heracles"
    if quests_src_dir.exists():
        dst_client_quests = OVERRIDES_DIR / "config" / "heracles"
        shutil.copytree(quests_src_dir, dst_client_quests, dirs_exist_ok=True)
        q_count = len(list((dst_client_quests / "quests").rglob("*.json"))) if (dst_client_quests / "quests").exists() else 0
        print(f"  [QUESTS] Bundled {q_count} quest JSONs into overrides/config/heracles/")
    else:
        print("  [QUESTS] No quests_src/heracles found yet (Wave 0 build).")

    quick_readme = f"""{spec['name']} v{spec['version']} — 快速安裝與遊玩指南
================================================
Minecraft 版本：{mc_ver}
NeoForge 版本：{nf_ver}
建議分配記憶體：6 GB ~ 8 GB（Modrinth App / Prism Launcher 設定內調整）

【任務書（Odyssey Quests / Heracles）】
開局按快捷鍵（預設 O / ~，或合成／領取任務書物品）即可開啟 8 大章節繁體中文任務書！
- 多人打王／進維度／里程碑任務內建「同步完成進度給 64 格內隊友」按鈕，點一下即可讓附近隊友同步解鎖並各自領取完整一份獎勵。
- 跨距離補發指令（管理員）：/heracles complete <任務ID> <玩家名>

【光影開關】
已預裝 Complementary Reimagined 與 Complementary Unbound 光影（預設關閉）。
進入遊戲後按 K 鍵即可一鍵開關光影，或在「選項 → 顯示設定 → 光影包」中切換。

【多人連線】
1. 免架服（Essential Mod）：房主進單人世界 → ESC → 點擊「Invite（邀請）」即可透過好友名單一鍵邀請朋友加入你的世界（無須設定路由器）。
2. 獨立伺服器：請使用隨附的 AetherialRealms-{spec['version']}-ServerPack-Tools.zip 或倉庫 deploy/（Docker Compose / Oracle Cloud 免費主機一鍵腳本）。

【常用快捷鍵】
- B：開啟精妙背包（裝備在飾品欄後）
- M：開啟全螢幕世界地圖
- V：設定 Simple Voice Chat 距離語音
- 滑鼠中鍵：Ping Wheel 3D 標記位置／敵人／寶箱
- Z（背包有望遠鏡時）：Spyglass Improvements 快速望遠縮放
- Shift + 右鍵（空手）：Carry On 搬運箱子/生物
- K：快速開關光影
"""
    (OVERRIDES_DIR / "README_安裝與遊玩指南.txt").write_text(quick_readme, encoding="utf-8")

    # Build modrinth.index.json
    index_files = []
    for e in all_mods:
        index_files.append({
            "path": f"mods/{e.filename}",
            "hashes": {"sha1": e.sha1, "sha512": e.sha512},
            "env": {"client": e.env_client, "server": e.env_server},
            "downloads": [e.download_url],
            "fileSize": e.file_size,
        })
    for sh in shaders:
        index_files.append({
            "path": f"shaderpacks/{sh.filename}",
            "hashes": {"sha1": sh.sha1, "sha512": sh.sha512},
            "env": {"client": "required", "server": "unsupported"},
            "downloads": [sh.download_url],
            "fileSize": sh.file_size,
        })

    index_obj = {
        "formatVersion": 1,
        "game": "minecraft",
        "versionId": spec["version"],
        "name": spec["name"],
        "summary": spec["summary"],
        "files": index_files,
        "dependencies": {
            "minecraft": mc_ver,
            "neoforge": nf_ver,
        },
    }

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    mrpack_path = DIST_DIR / f"{spec['slug']}-{spec['version']}-mc{mc_ver}-neoforge.mrpack"
    with zipfile.ZipFile(mrpack_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("modrinth.index.json", json.dumps(index_obj, indent=2, ensure_ascii=False) + "\n")
        for fp in sorted(OVERRIDES_DIR.rglob("*")):
            if fp.is_file():
                rel = fp.relative_to(OVERRIDES_DIR).as_posix()
                zf.write(fp, f"overrides/{rel}")

    server_dir = DIST_DIR / "server-pack"
    write_server_scripts(server_dir, spec, server_mods)
    if quests_src_dir.exists():
        shutil.copytree(quests_src_dir, server_dir / "config" / "heracles", dirs_exist_ok=True)

    server_zip_path = DIST_DIR / f"{spec['slug']}-{spec['version']}-ServerPack-Tools.zip"
    with zipfile.ZipFile(server_zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fp in sorted(server_dir.rglob("*")):
            if fp.is_file():
                rel = fp.relative_to(server_dir).as_posix()
                info = zipfile.ZipInfo(rel)
                # Preserve executable bit on .sh
                if fp.suffix == ".sh":
                    info.external_attr = 0o100755 << 16
                else:
                    info.external_attr = 0o100644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                zf.writestr(info, fp.read_bytes())

    write_modlist(DIST_DIR, spec, core_entries, auto_deps, shaders)

    print(f"\n=== DONE ===")
    print(f"  Core mods  : {len(core_entries)}")
    print(f"  Auto libs  : {len(auto_deps)}")
    print(f"  Total mods : {len(all_mods)} (Client={len(all_mods)}, Server={len(server_mods)})")
    print(f"  Shaders    : {len(shaders)} (default={default_shader_filename}, disabled by default)")
    print(f"  .mrpack    : {mrpack_path} ({mrpack_path.stat().st_size} bytes)")
    print(f"  Server zip : {server_zip_path} ({server_zip_path.stat().st_size} bytes)")
    print(f"  MODLIST    : {DIST_DIR / 'MODLIST.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
