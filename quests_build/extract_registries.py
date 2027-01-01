#!/usr/bin/env python3
"""
Extract verified Minecraft 1.21.1 NeoForge registry IDs from all cached mod JARs
in /home/antigravity/mc-modpack/.cache/ plus official Mojang vanilla 1.21.1 assets/data.

Outputs:
  /home/antigravity/mc-modpack/quests_build/registry_index.json
"""

import io
import json
import os
import re
import sys
import tempfile
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

CACHE_DIR = Path("/home/antigravity/mc-modpack/.cache")
OUT_DIR = Path("/home/antigravity/mc-modpack/quests_build")
OUT_INDEX = OUT_DIR / "registry_index.json"
MANIFEST_URL = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
USER_AGENT = "AetherialRealms-RegistryExtractor/1.0"

ID_RE = re.compile(r"^[a-z0-9_]+$")
PATH_RE = re.compile(r"^[a-z0-9_./-]+$")
LANG_FILE_RE = re.compile(r"^assets/([^/]+)/lang/(en_us|zh_tw)\.json$")
MODEL_ITEM_RE = re.compile(r"^assets/([^/]+)/models/item/([a-z0-9_]+)\.json$")
MODEL_BLOCK_RE = re.compile(r"^assets/([^/]+)/models/block/([a-z0-9_]+)\.json$")
RECIPE_RE = re.compile(r"^data/([^/]+)/recipe/(.+)\.json$")
LOOT_BLOCK_RE = re.compile(r"^data/([^/]+)/loot_table/blocks/([a-z0-9_]+)\.json$")
LOOT_ENTITY_RE = re.compile(r"^data/([^/]+)/loot_table/entities/([a-z0-9_]+)\.json$")
LOOT_CHEST_RE = re.compile(r"^data/([^/]+)/loot_table/chests/(.+)\.json$")
STRUCTURE_RE = re.compile(r"^data/([^/]+)/worldgen/structure/(.+)\.json$")
STRUCTURE_TAG_RE = re.compile(r"^data/([^/]+)/tags/worldgen/structure/(.+)\.json$")
BIOME_RE = re.compile(r"^data/([^/]+)/worldgen/biome/(.+)\.json$")
ADV_RE = re.compile(r"^data/([^/]+)/advancement/(.+)\.json$")
DIM_RE = re.compile(r"^data/([^/]+)/dimension/(.+)\.json$")
DIM_TYPE_RE = re.compile(r"^data/([^/]+)/dimension_type/(.+)\.json$")
ITEM_TAG_RE = re.compile(r"^data/([^/]+)/tags/item/(.+)\.json$")
NESTED_JAR_RE = re.compile(r"^META-INF/(jarjar|jars)/.+\.jar$")

# Known model-only suffixes that are usually item predicate overrides, not real items
MODEL_VARIANT_SUFFIXES = (
    "_pulling_0", "_pulling_1", "_pulling_2", "_blocking", "_cast", "_throwing",
    "_in_hand", "_handheld", "_gui", "_inventory", "_open", "_broken", "_charged",
    "_arrow", "_firework", "_standby", "_using", "_lit", "_on", "_off",
    "_active", "_inactive", "_empty", "_full", "_2d", "_3d", "_flat",
    "_overlay", "_emissive", "_icon", "_model", "_base", "_left", "_right",
)

# Translation key prefixes/sub-patterns that are clearly NOT real items/blocks/entities
FAKE_LANG_KEY_SUBSTRS = (
    "creative_tab", "itemgroup", "tooltip", "subtitle", "description", "advancement",
)


def fetch_json(url: str, timeout: int = 30) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest: Path, timeout: int = 120) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp, open(dest, "wb") as f:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)


def parse_json_lenient(raw: bytes) -> dict | None:
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            text = raw.decode("utf-8", errors="replace")
        except Exception:
            return None
    try:
        val = json.loads(text)
        return val if isinstance(val, dict) else None
    except json.JSONDecodeError:
        # Try stripping simple trailing commas or // comments used in some modded lang JSONs
        cleaned = re.sub(r"(?m)^\s*//.*$", "", text)
        cleaned = re.sub(r",(\s*[}\]])", r"\1", cleaned)
        try:
            val = json.loads(cleaned)
            return val if isinstance(val, dict) else None
        except json.JSONDecodeError:
            return None


def extract_mod_ids(zf: zipfile.ZipFile) -> list[str]:
    mod_ids = set()
    for name in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
        if name in zf.namelist():
            try:
                text = zf.read(name).decode("utf-8", errors="replace")
                for m in re.finditer(r'(?m)^\s*modId\s*=\s*["\']([^"\']+)["\']', text):
                    mod_ids.add(m.group(1))
            except Exception:
                pass
    if "fabric.mod.json" in zf.namelist():
        data = parse_json_lenient(zf.read("fabric.mod.json"))
        if data and isinstance(data.get("id"), str):
            mod_ids.add(data["id"])
    return sorted(mod_ids)


class RegistryCollector:
    def __init__(self) -> None:
        self.lang_en: dict[str, str] = {}
        self.lang_zh: dict[str, str] = {}
        self.item_models: set[str] = set()
        self.block_models: set[str] = set()
        self.lang_items: set[str] = set()
        self.lang_blocks: set[str] = set()
        self.recipe_outputs: set[str] = set()
        self.loot_blocks: set[str] = set()
        self.loot_chests: set[str] = set()
        self.lang_entities: set[str] = set()
        self.loot_entities: set[str] = set()
        self.structures: set[str] = set()
        self.structure_tags: set[str] = set()
        self.biomes: set[str] = set()
        self.advancements: dict[str, dict] = {}
        self.recipe_advancement_count = 0
        self.dimensions: set[str] = {"minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"}
        self.dimension_types: set[str] = set()
        self.item_tags: set[str] = set()
        self.jar_info: dict[str, dict] = {}
        self.parse_warnings: list[str] = []
        self.all_namespaces: set[str] = set()
        self.installed_mod_ids: set[str] = {"minecraft", "nova_structures", "dnt", "terralith", "nullscape", "explorify"}
        self.model_frame_re = re.compile(r"_\d{2}$")

    def scan_zip(self, zf: zipfile.ZipFile, label: str, depth: int = 0) -> None:
        asset_ns = set()
        data_ns = set()
        mod_ids = extract_mod_ids(zf) if depth == 0 else []
        if depth == 0:
            self.installed_mod_ids.update(mod_ids)

        names = zf.namelist()
        for name in names:
            if name.endswith("/"):
                continue

            parts = name.split("/")
            if len(parts) >= 3 and parts[0] == "assets":
                asset_ns.add(parts[1])
                self.all_namespaces.add(parts[1])
            elif len(parts) >= 3 and parts[0] == "data":
                data_ns.add(parts[1])
                self.all_namespaces.add(parts[1])

            # Nested jars (only scan 1 level deep)
            if depth == 0 and NESTED_JAR_RE.match(name):
                try:
                    raw = zf.read(name)
                    with zipfile.ZipFile(io.BytesIO(raw)) as nzf:
                        self.scan_zip(nzf, f"{label}!/{name}", depth=1)
                except Exception as e:
                    self.parse_warnings.append(f"Failed nested jar {label}!/{name}: {e}")
                continue

            m = LANG_FILE_RE.match(name)
            if m:
                ns, lang = m.group(1), m.group(2)
                data = parse_json_lenient(zf.read(name))
                if data is None:
                    self.parse_warnings.append(f"Bad lang JSON: {label}:{name}")
                    continue
                target = self.lang_en if lang == "en_us" else self.lang_zh
                for k, v in data.items():
                    if not isinstance(v, str):
                        continue
                    # Don't overwrite existing non-empty value from higher-priority jar blindly;
                    # vanilla is scanned first so mods can add/override safely if needed.
                    if k not in target or not target[k]:
                        target[k] = v
                    if lang == "en_us":
                        kparts = k.split(".")
                        if len(kparts) == 3:
                            kind, kns, kid = kparts
                            if ID_RE.match(kid) and not any(s in kid for s in FAKE_LANG_KEY_SUBSTRS):
                                rid = f"{kns}:{kid}"
                                if kind == "item":
                                    self.lang_items.add(rid)
                                elif kind == "block":
                                    self.lang_blocks.add(rid)
                                elif kind == "entity":
                                    self.lang_entities.add(rid)
                continue

            m = MODEL_ITEM_RE.match(name)
            if m:
                self.item_models.add(f"{m.group(1)}:{m.group(2)}")
                continue

            m = MODEL_BLOCK_RE.match(name)
            if m:
                self.block_models.add(f"{m.group(1)}:{m.group(2)}")
                continue

            m = RECIPE_RE.match(name)
            if m:
                data = parse_json_lenient(zf.read(name))
                if data:
                    res = data.get("result")
                    if isinstance(res, dict):
                        rid = res.get("id") or res.get("item")
                        if isinstance(rid, str) and ":" in rid:
                            self.recipe_outputs.add(rid)
                    elif isinstance(res, str) and ":" in res:
                        self.recipe_outputs.add(res)
                continue

            m = LOOT_BLOCK_RE.match(name)
            if m:
                self.loot_blocks.add(f"{m.group(1)}:{m.group(2)}")
                continue

            m = LOOT_ENTITY_RE.match(name)
            if m:
                self.loot_entities.add(f"{m.group(1)}:{m.group(2)}")
                continue

            m = LOOT_CHEST_RE.match(name)
            if m:
                self.loot_chests.add(f"{m.group(1)}:{m.group(2)}")
                continue

            m = STRUCTURE_RE.match(name)
            if m:
                self.structures.add(f"{m.group(1)}:{m.group(2)}")
                continue

            m = STRUCTURE_TAG_RE.match(name)
            if m:
                self.structure_tags.add(f"#{m.group(1)}:{m.group(2)}")
                continue

            m = BIOME_RE.match(name)
            if m:
                self.biomes.add(f"{m.group(1)}:{m.group(2)}")
                continue

            m = ADV_RE.match(name)
            if m:
                ns, apath = m.group(1), m.group(2)
                if apath.startswith("recipes/"):
                    self.recipe_advancement_count += 1
                    continue
                aid = f"{ns}:{apath}"
                data = parse_json_lenient(zf.read(name))
                info: dict = {}
                if data and isinstance(data.get("display"), dict):
                    disp = data["display"]
                    title = disp.get("title")
                    if isinstance(title, dict) and isinstance(title.get("translate"), str):
                        info["title_key"] = title["translate"]
                    elif isinstance(title, str):
                        info["title_text"] = title
                    icon = disp.get("icon")
                    if isinstance(icon, dict) and isinstance(icon.get("id"), str):
                        info["icon"] = icon["id"]
                self.advancements[aid] = info
                continue

            m = DIM_RE.match(name)
            if m:
                self.dimensions.add(f"{m.group(1)}:{m.group(2)}")
                continue

            m = DIM_TYPE_RE.match(name)
            if m:
                self.dimension_types.add(f"{m.group(1)}:{m.group(2)}")
                continue

            m = ITEM_TAG_RE.match(name)
            if m:
                self.item_tags.add(f"#{m.group(1)}:{m.group(2)}")
                continue

        if depth == 0:
            self.jar_info[label] = {
                "mod_ids": mod_ids,
                "asset_namespaces": sorted(asset_ns),
                "data_namespaces": sorted(data_ns),
            }

    def scan_vanilla(self) -> None:
        print("Fetching Mojang 1.21.1 version manifest...")
        manifest = fetch_json(MANIFEST_URL)
        ver_entry = next((v for v in manifest["versions"] if v["id"] == "1.21.1"), None)
        if not ver_entry:
            raise RuntimeError("Could not find MC 1.21.1 in Mojang manifest")
        ver_json = fetch_json(ver_entry["url"])
        client_url = ver_json["downloads"]["client"]["url"]
        asset_index_url = ver_json["assetIndex"]["url"]

        with tempfile.TemporaryDirectory(prefix="mc1211_") as td:
            td_path = Path(td)
            client_jar = td_path / "client-1.21.1.jar"
            print(f"Downloading vanilla 1.21.1 client JAR to temp dir...")
            download_file(client_url, client_jar)
            with zipfile.ZipFile(client_jar) as zf:
                self.scan_zip(zf, "minecraft-1.21.1-client.jar")
            # Download official zh_tw.json from Mojang asset index
            try:
                print("Fetching vanilla 1.21.1 zh_tw.json...")
                asset_index = fetch_json(asset_index_url)
                zh_obj = asset_index["objects"].get("minecraft/lang/zh_tw.json")
                if zh_obj:
                    h = zh_obj["hash"]
                    zh_url = f"https://resources.download.minecraft.net/{h[:2]}/{h}"
                    req = urllib.request.Request(zh_url, headers={"User-Agent": USER_AGENT})
                    with urllib.request.urlopen(req, timeout=30) as resp:
                        zh_data = parse_json_lenient(resp.read())
                    if zh_data:
                        for k, v in zh_data.items():
                            if isinstance(v, str):
                                self.lang_zh[k] = v
                        print(f"  Loaded {len(zh_data)} vanilla zh_tw lang entries.")
                else:
                    self.parse_warnings.append("minecraft/lang/zh_tw.json not found in assetIndex")
            except Exception as e:
                self.parse_warnings.append(f"Failed to fetch vanilla zh_tw.json: {e}")
        print("Temp vanilla JAR cleaned up.")

    def build_output(self) -> dict:
        # Build verified items with evidence tags
        # Priority/confidence:
        #   - item_model AND (lang_item OR lang_block OR recipe_output) -> rock solid
        #   - recipe_output -> rock solid
        #   - lang_item (exact 3-part key) -> very high (covers special builtin/dynamic items)
        #   - item_model without obvious variant suffix -> high (some mods use code/alternate lang keys)
        #   - lang_block WITH block_model (not potted_/wall_/attached_) -> skip blocks without item_model unless recipe_output
        #     Wait: some mod blocks (e.g. Create/Aether/FarmersDelight) DO have item models or blockstate-parented item models.
        #     Checking exact item_models + recipe_outputs + lang_items catches nearly 100% cleanly!
        #     For lang_blocks missing item_model (e.g. special block items), let's record them separately in `block_only_lang`
        #     so writers don't accidentally pick non-item blocks like `minecraft:water` or `aether:aether_portal`!
        confirmed_items: set[str] = set()
        item_sources: dict[str, list[str]] = {}

        all_candidate_items = self.item_models | self.recipe_outputs | self.lang_items | self.lang_blocks
        block_only_candidates: set[str] = set()

        lang_only_keys: set[str] = set()
        for rid in sorted(all_candidate_items):
            ns, iid = rid.split(":", 1)
            if ns not in self.installed_mod_ids:
                continue
            srcs = []
            if rid in self.item_models:
                srcs.append("model")
            if rid in self.lang_items:
                srcs.append("lang_item")
            if rid in self.lang_blocks:
                srcs.append("lang_block")
            if rid in self.recipe_outputs:
                srcs.append("recipe")
            if rid in self.loot_blocks:
                srcs.append("loot_block")

            is_variant = any(iid.endswith(suf) for suf in MODEL_VARIANT_SUFFIXES) or bool(self.model_frame_re.search(iid))

            if rid in self.recipe_outputs:
                confirmed_items.add(rid)
                item_sources[rid] = srcs
            elif rid in self.item_models and (rid in self.lang_items or rid in self.lang_blocks):
                confirmed_items.add(rid)
                item_sources[rid] = srcs
            elif rid in self.item_models and not is_variant:
                if ns != "minecraft" or rid in self.loot_blocks:
                    confirmed_items.add(rid)
                    item_sources[rid] = srcs
            elif rid in self.lang_items:
                lang_only_keys.add(rid)
            elif rid in self.lang_blocks and rid in self.loot_blocks:
                if not iid.startswith(("potted_", "attached_")) and "wall_" not in iid:
                    block_only_candidates.add(rid)

        # Entities: union of exact 3-part lang entity keys and top-level entity loot tables
        # Filter obviously non-entity lang subkeys and uninstalled compat namespaces
        bad_entity_ids = {
            "desc", "description", "tooltip", "title", "name", "type", "variant",
            "warning", "message", "death", "killed", "spawn", "egg", "bossbar",
        }
        entities = set()
        for eid in self.lang_entities | self.loot_entities:
            ns, name = eid.split(":", 1)
            if ns not in self.installed_mod_ids:
                continue
            if name in bad_entity_ids:
                continue
            entities.add(eid)

        # Build localized name dictionaries
        names_zh_tw: dict[str, str] = {}
        names_en_us: dict[str, str] = {}

        def lookup_name(keys: list[str], table: dict[str, str]) -> str | None:
            for k in keys:
                v = table.get(k)
                if v:
                    return v
            return None

        for rid in sorted(confirmed_items):
            ns, iid = rid.split(":", 1)
            keys = [f"item.{ns}.{iid}", f"block.{ns}.{iid}"]
            en = lookup_name(keys, self.lang_en)
            zh = lookup_name(keys, self.lang_zh)
            if en:
                names_en_us[rid] = en
            if zh:
                names_zh_tw[rid] = zh

        for eid in sorted(entities):
            ns, ename = eid.split(":", 1)
            keys = [f"entity.{ns}.{ename}"]
            en = lookup_name(keys, self.lang_en)
            zh = lookup_name(keys, self.lang_zh)
            if en:
                names_en_us[f"entity:{eid}"] = en
            if zh:
                names_zh_tw[f"entity:{eid}"] = zh

        for bid in sorted(self.biomes):
            ns, bname = bid.split(":", 1)
            keys = [f"biome.{ns}.{bname}"]
            en = lookup_name(keys, self.lang_en)
            zh = lookup_name(keys, self.lang_zh)
            if en:
                names_en_us[f"biome:{bid}"] = en
            if zh:
                names_zh_tw[f"biome:{bid}"] = zh

        advancements_out: dict[str, dict] = {}
        for aid, info in sorted(self.advancements.items()):
            entry: dict = {}
            if "title_key" in info:
                tk = info["title_key"]
                if tk in self.lang_en:
                    entry["en_us"] = self.lang_en[tk]
                if tk in self.lang_zh:
                    entry["zh_tw"] = self.lang_zh[tk]
                entry["title_key"] = tk
            elif "title_text" in info:
                entry["en_us"] = info["title_text"]
            if "icon" in info:
                entry["icon"] = info["icon"]
            advancements_out[aid] = entry

        # Per-namespace counts
        ns_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for rid in confirmed_items:
            ns_counts[rid.split(":", 1)[0]]["items"] += 1
        for eid in entities:
            ns_counts[eid.split(":", 1)[0]]["entities"] += 1
        for sid in self.structures:
            ns_counts[sid.split(":", 1)[0]]["structures"] += 1
        for bid in self.biomes:
            ns_counts[bid.split(":", 1)[0]]["biomes"] += 1
        for aid in self.advancements:
            ns_counts[aid.split(":", 1)[0]]["advancements"] += 1
        for did in self.dimensions:
            ns_counts[did.split(":", 1)[0]]["dimensions"] += 1

        return {
            "meta": {
                "mc_version": "1.21.1",
                "jars_scanned": len(self.jar_info),
                "total_items": len(confirmed_items),
                "total_lang_only_keys": len(lang_only_keys),
                "total_block_only_candidates": len(block_only_candidates),
                "total_entities": len(entities),
                "total_structures": len(self.structures),
                "total_structure_tags": len(self.structure_tags),
                "total_biomes": len(self.biomes),
                "total_advancements": len(advancements_out),
                "recipe_advancements_skipped": self.recipe_advancement_count,
                "total_dimensions": len(self.dimensions),
                "total_dimension_types": len(self.dimension_types),
                "total_item_tags": len(self.item_tags),
                "total_loot_chests": len(self.loot_chests),
                "total_names_en_us": len(names_en_us),
                "total_names_zh_tw": len(names_zh_tw),
                "warnings_count": len(self.parse_warnings),
            },
            "jar_namespaces": dict(sorted(self.jar_info.items())),
            "namespace_counts": {k: dict(v) for k, v in sorted(ns_counts.items())},
            "items": sorted(confirmed_items),
            "item_sources": item_sources,
            "lang_only_keys": sorted(lang_only_keys),
            "block_only_candidates": sorted(block_only_candidates),
            "item_tags": sorted(self.item_tags),
            "entities": sorted(entities),
            "entity_loot_tables": sorted(self.loot_entities),
            "structures": sorted(self.structures),
            "structure_tags": sorted(self.structure_tags),
            "biomes": sorted(self.biomes),
            "advancements": advancements_out,
            "dimensions": sorted(self.dimensions),
            "dimension_types": sorted(self.dimension_types),
            "loot_chests": sorted(self.loot_chests),
            "names_en_us": names_en_us,
            "names_zh_tw": names_zh_tw,
            "warnings": self.parse_warnings,
        }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    collector = RegistryCollector()

    # 1. Vanilla 1.21.1 first (so mods can override translations if desired, though we fill missing)
    try:
        collector.scan_vanilla()
    except Exception as e:
        print(f"ERROR scanning vanilla 1.21.1: {e}", file=sys.stderr)
        collector.parse_warnings.append(f"Vanilla scan failed: {e}")

    # 2. All JARs in .cache/
    jar_files = sorted(p for p in CACHE_DIR.iterdir() if p.is_file() and p.suffix.lower() == ".jar")
    print(f"Scanning {len(jar_files)} mod JARs in {CACHE_DIR}...")
    for jar_path in jar_files:
        try:
            with zipfile.ZipFile(jar_path) as zf:
                collector.scan_zip(zf, jar_path.name)
        except Exception as e:
            msg = f"Failed to open {jar_path.name}: {e}"
            print(f"  WARN: {msg}", file=sys.stderr)
            collector.parse_warnings.append(msg)

    output = collector.build_output()
    with open(OUT_INDEX, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\nWrote {OUT_INDEX} ({OUT_INDEX.stat().st_size:,} bytes)")
    print("Summary meta:")
    for k, v in output["meta"].items():
        print(f"  {k}: {v}")
    if output["warnings"]:
        print("\nWarnings:")
        for w in output["warnings"][:30]:
            print(f"  - {w}")
        if len(output["warnings"]) > 30:
            print(f"  ... ({len(output['warnings']) - 30} more)")


if __name__ == "__main__":
    main()
