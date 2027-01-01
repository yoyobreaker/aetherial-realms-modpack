#!/usr/bin/env python3
"""
Strict QA validator for Aetherial Realms v1.1.0 Heracles 2.0.3 quest files.

Validates:
- groups.txt (exact 8 lines matching spec)
- group_settings.json (exact keys, item icons, types, opacity range)
- All 134 quest JSONs across 8 ASCII folders
- Heracles 2.0.3 exact codec conformance (icons, tasks, rewards, settings, display)
- 100% whitelist existence check for items, entities, structures, biomes,
  dimensions, advancements, loot tables, and #tags (registry_index.json + real JARs)
- Global DAG check (zero dangling deps, zero self-deps, zero cycles, 10 reserved milestones)
- Layout check (zero overlapping [x, y] per chapter, bounding box, centroid, min spacing)
- sync_nearby command exact quest ID match
- Non-empty Traditional Chinese titles/descriptions, non-empty rewards
- Zero CONSUME / MANUAL on heracles:item tasks; autoClaimRewards == false
"""

from __future__ import annotations

import json
import math
import re
import sys
import zipfile
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

ROOT = Path("/home/antigravity/mc-modpack")
QUESTS_ROOT = ROOT / "quests_src" / "heracles"
QUESTS_DIR = QUESTS_ROOT / "quests"
GROUPS_TXT = QUESTS_ROOT / "groups.txt"
GROUP_SETTINGS_JSON = QUESTS_ROOT / "group_settings.json"
REGISTRY_INDEX_JSON = ROOT / "quests_build" / "registry_index.json"
CACHE_DIR = ROOT / ".cache"
HERACLES_JAR = CACHE_DIR / "heracles-neoforge-1.21.1-2.0.3.jar"

EXPECTED_CHAPTERS = [
    ("ch1onboarding", "1. 啟程與多人同樂", 15),
    ("ch2explorationfood", "2. 探索準備與農夫料理", 13),
    ("ch3combatloot", "3. 神兵武裝與奇珍飾品", 14),
    ("ch4magic", "4. 雙軌魔法：奧術 × 魔藝", 24),
    ("ch5techstorage", "5. 輕量機械與智慧倉儲", 24),
    ("ch6dungeonsbosses", "6. 地牢征途與史詩 Boss", 20),
    ("ch7dimensions", "7. 異界維度遠征", 16),
    ("ch8endgame", "8. 終局榮耀：世界征服者", 8),
]
EXPECTED_TOTAL_QUESTS = sum(c[2] for c in EXPECTED_CHAPTERS)  # 134
FOLDER_TO_GROUP = {f: g for f, g, _ in EXPECTED_CHAPTERS}
GROUP_TO_FOLDER = {g: f for f, g, _ in EXPECTED_CHAPTERS}

RESERVED_MILESTONES = [
    "ch1netherprep",
    "ch2coopfeast",
    "ch3fullygeared",
    "ch4ironsmaster",
    "ch4arsmaster",
    "ch5storagehub",
    "ch5createmaster",
    "ch6cataclysmconquest",
    "ch7aethersunspirit",
    "ch7othersidewarden",
]

VALID_ICON_BACKGROUNDS = {
    "heracles:textures/gui/quest_backgrounds/default.png",
    "heracles:textures/gui/quest_backgrounds/rounded_squares.png",
    "heracles:textures/gui/quest_backgrounds/circles.png",
    "heracles:textures/gui/quest_backgrounds/diamonds.png",
    "heracles:textures/gui/quest_backgrounds/hexagons.png",
    "heracles:textures/gui/quest_backgrounds/gears.png",
    "heracles:textures/gui/quest_backgrounds/pentagons.png",
    "heracles:textures/gui/quest_backgrounds/octagons.png",
    "heracles:textures/gui/quest_backgrounds/hearts.png",
}

VALID_TASK_TYPES = {
    "heracles:item",
    "heracles:kill_entity",
    "heracles:changed_dimension",
    "heracles:structure",
    "heracles:biome",
    "heracles:advancement",
    "heracles:check",
    "heracles:xp",
}

VALID_REWARD_TYPES = {
    "heracles:item",
    "heracles:xp",
    "heracles:selectable",
    "heracles:command",
    "heracles:loottable",
}

VALID_HIDDEN_VALUES = {"LOCKED", "IN_PROGRESS", "COMPLETED", "DEPENDENCIES_VISIBLE"}
ID_RE = re.compile(r"^[a-z0-9]+$")
RL_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")

# High-confidence Simplified-only characters that should not appear in zh-TW text.
SIMPLIFIED_ONLY_CHARS = set(
    "们这为说时动实学对关开经现进着问还应总样无间机种当过电书业产从众优会伤"
    "党兴养兽册写军农决况凉凌减凤凭凯击划创删剂剥剧劝办务劳势勋"
    "区医华协单卖卤卧卫厂厅历压厌厕厢发变叙叠号叹吓听启呐"
    "园围图圆圣场坏块坚坛坝坞坟坠垄备复够头夸夹夺奋奖妆妇妈"
    "实宠审宪宫宽宾寝对导寻尽层属屿岁岂岗岛岩岭岳"
    "币师帜帮庄庆庐库废"
    "异弃张弥弯强归录战戏"
    "扑执扩扫扬扰旷术杀杂权条欢欧气氢汉污汤沟沧沥"
    "灾炉爱爷独狭环疮疯监盖盘码砖确礼离积称"
    "竞笔类红纤约级纪纬纯纲纳纵纷纸纹纺纽线练组细织终绊"
    "绕绘给络绝绞统继续绳维绵综绿缓网罗罚义习声肃胜脑舰舱"
    "节芦苏虽观规视览觉计订认讨让训议讯记讲许论设访证评识诉词译试诗话诞详语误请诸诺读课谁调谅谈谋谓谜谢谨"
    "贝负贡财责贤败货质贩贪贫购贮贯贰贱贴贵贷贸费贺贼资赋赌赏赔赖赚赛赞赢"
    "赶趋跃践转轮软轻载轿较辅辆辈辉辑输辞迁迈运远违连迟选适造逻遗邻邮郑"
    "针钉钓钥钟钢钮钱铁铃铜银链锁销错锡锦镜"
    "长门闪闭闯闲闷闸闹闻阀阁阅阐队阵阶际陆陈险随隐难雾"
    "页顶项顺须顽顾顿颁颂预领颈频颗题颜额颠风飞饥饭饮饰饱饼"
    "马驱驳驴驶驼驻驾骄验骑骚鱼鲁鲜鸟鸡鸣鸦鸭麦齐齿龄龙龟"
)
# Exclude any characters that are also valid standard Traditional Chinese forms.
SIMPLIFIED_ONLY_CHARS -= set("着里广帐帧账并采价份仿估佣侠决凉减台面干准范系布只松板谷后合内发造岩")


def is_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def scan_jar_tags_and_assets() -> tuple[set[str], set[str], set[str], set[str], set[str]]:
    """Scan cached JARs for extra tags (item/structure/biome) and Heracles backgrounds."""
    item_tags: set[str] = set()
    struct_tags: set[str] = set()
    biome_tags: set[str] = set()
    loot_tables: set[str] = set()
    heracles_bgs: set[str] = set()

    def scan_zip(zf: zipfile.ZipFile) -> None:
        for name in zf.namelist():
            if name.startswith("data/") and name.endswith(".json"):
                parts = name.split("/")
                # MC 1.21.1 uses singular tags/item/, tags/worldgen/structure/, tags/worldgen/biome/, loot_table/
                # Also accept legacy plural tags/items/ just in case? Better strict 1.21.1 singular + check plural warning.
                if len(parts) >= 5 and parts[2] == "tags" and parts[3] == "item":
                    ns = parts[1]
                    tag_path = "/".join(parts[4:])[:-5]
                    item_tags.add(f"#{ns}:{tag_path}")
                elif len(parts) >= 6 and parts[2] == "tags" and parts[3] == "worldgen" and parts[4] == "structure":
                    ns = parts[1]
                    tag_path = "/".join(parts[5:])[:-5]
                    struct_tags.add(f"#{ns}:{tag_path}")
                elif len(parts) >= 6 and parts[2] == "tags" and parts[3] == "worldgen" and parts[4] == "biome":
                    ns = parts[1]
                    tag_path = "/".join(parts[5:])[:-5]
                    biome_tags.add(f"#{ns}:{tag_path}")
                elif len(parts) >= 4 and parts[2] == "loot_table":
                    ns = parts[1]
                    lt_path = "/".join(parts[3:])[:-5]
                    loot_tables.add(f"{ns}:{lt_path}")
            if name.startswith("assets/heracles/textures/gui/quest_backgrounds/") and name.endswith(".png"):
                rel = name[len("assets/heracles/"):]
                heracles_bgs.add(f"heracles:{rel}")

    if CACHE_DIR.exists():
        for jar in sorted(CACHE_DIR.glob("*.jar")):
            try:
                with zipfile.ZipFile(jar) as zf:
                    scan_zip(zf)
            except Exception:
                pass
    return item_tags, struct_tags, biome_tags, loot_tables, heracles_bgs


def extract_text(val: Any) -> str | None:
    if isinstance(val, str):
        return val
    if isinstance(val, dict) and isinstance(val.get("text"), str) and set(val.keys()).issubset({"text", "color", "bold", "italic", "underlined", "strikethrough", "obfuscated", "extra"}):
        return val["text"]
    return None


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    def err(msg: str) -> None:
        errors.append(msg)

    def warn(msg: str) -> None:
        warnings.append(msg)

    # Load registry index
    if not REGISTRY_INDEX_JSON.exists():
        print(f"FATAL: Missing {REGISTRY_INDEX_JSON}", file=sys.stderr)
        return 2
    reg = json.loads(REGISTRY_INDEX_JSON.read_text(encoding="utf-8"))
    reg_items = set(reg.get("items", []))
    reg_entities = set(reg.get("entities", []))
    reg_structures = set(reg.get("structures", []))
    reg_struct_tags = set(reg.get("structure_tags", []))
    reg_item_tags = set(reg.get("item_tags", []))
    reg_biomes = set(reg.get("biomes", []))
    reg_advancements = set(reg.get("advancements", {}).keys())
    reg_dimensions = set(reg.get("dimensions", []))
    reg_loot_chests = set(reg.get("loot_chests", []))
    reg_entity_loots = set(reg.get("entity_loot_tables", []))

    jar_item_tags, jar_struct_tags, jar_biome_tags, jar_loot_tables, jar_heracles_bgs = scan_jar_tags_and_assets()
    if jar_heracles_bgs and jar_heracles_bgs != VALID_ICON_BACKGROUNDS:
        warn(f"Heracles JAR backgrounds differ from spec set: jar={sorted(jar_heracles_bgs)}")
    all_item_tags = reg_item_tags | jar_item_tags
    all_struct_tags = reg_struct_tags | jar_struct_tags
    all_biome_tags = jar_biome_tags
    all_loot_tables = reg_loot_chests | {f"entities/{x.split(':',1)[1]}" if ':' in x else x for x in reg_entity_loots} | jar_loot_tables

    # 1. Validate groups.txt
    if not GROUPS_TXT.exists():
        err("Missing groups.txt")
        groups: list[str] = []
    else:
        raw_lines = GROUPS_TXT.read_text(encoding="utf-8").splitlines()
        groups = [line.strip() for line in raw_lines if line.strip() != ""]
        if len(raw_lines) != len(groups):
            warn("groups.txt contains blank lines")
        expected_groups = [g for _, g, _ in EXPECTED_CHAPTERS]
        if groups != expected_groups:
            err(f"groups.txt mismatch: got {groups!r}, expected {expected_groups!r}")
        if len(set(groups)) != len(groups):
            err("groups.txt has duplicate entries")
    valid_groups = set(groups)

    # 2. Validate group_settings.json
    if not GROUP_SETTINGS_JSON.exists():
        err("Missing group_settings.json")
    else:
        try:
            gs = json.loads(GROUP_SETTINGS_JSON.read_text(encoding="utf-8"))
            if not isinstance(gs, dict):
                err("group_settings.json root must be an object")
            else:
                if set(gs.keys()) != valid_groups:
                    err(f"group_settings.json keys mismatch groups.txt: missing={valid_groups - set(gs.keys())}, extra={set(gs.keys()) - valid_groups}")
                expected_gs_keys = {"icon", "iconEnabled", "background", "backgroundOpacity"}
                for gname, gcfg in gs.items():
                    if not isinstance(gcfg, dict):
                        err(f"group_settings[{gname!r}] must be an object")
                        continue
                    extra = set(gcfg.keys()) - expected_gs_keys
                    missing = expected_gs_keys - set(gcfg.keys())
                    if extra:
                        err(f"group_settings[{gname!r}] unexpected keys: {sorted(extra)}")
                    if missing:
                        err(f"group_settings[{gname!r}] missing keys: {sorted(missing)}")
                    icon = gcfg.get("icon")
                    if not isinstance(icon, str) or icon not in reg_items:
                        err(f"group_settings[{gname!r}].icon invalid or not in registry_index items: {icon!r}")
                    if not isinstance(gcfg.get("iconEnabled"), bool):
                        err(f"group_settings[{gname!r}].iconEnabled must be bool")
                    if not isinstance(gcfg.get("background"), str):
                        err(f"group_settings[{gname!r}].background must be string")
                    op = gcfg.get("backgroundOpacity")
                    if not is_int(op) or not (0 <= op <= 100):
                        err(f"group_settings[{gname!r}].backgroundOpacity must be int 0..100, got {op!r}")
        except json.JSONDecodeError as e:
            err(f"group_settings.json invalid JSON: {e}")

    # Helper validators
    def check_item_ref(val: Any, ctx: str, allow_tag: bool = True) -> None:
        if not isinstance(val, str):
            err(f"{ctx}: expected item/tag string, got {type(val).__name__}: {val!r}")
            return
        if val.startswith("#"):
            if not allow_tag:
                err(f"{ctx}: tag not allowed here: {val!r}")
                return
            if val not in all_item_tags:
                if val in reg_item_tags:
                    return
                err(f"{ctx}: item tag {val!r} not found in registry_index.json or cached JARs")
        else:
            if not RL_RE.match(val):
                err(f"{ctx}: malformed item ResourceLocation: {val!r}")
                return
            if val not in reg_items:
                err(f"{ctx}: item {val!r} not found in registry_index.json items")

    def check_icon(val: Any, ctx: str) -> None:
        if isinstance(val, str):
            err(f"{ctx}: icon must be ItemQuestIcon object, NEVER bare string ({val!r})")
            return
        if not isinstance(val, dict):
            err(f"{ctx}: icon must be object, got {type(val).__name__}")
            return
        extra = set(val.keys()) - {"type", "item"}
        if extra:
            err(f"{ctx}: icon has unexpected keys: {sorted(extra)}")
        if val.get("type") != "heracles:item":
            err(f"{ctx}: icon.type must be 'heracles:item', got {val.get('type')!r}")
            return
        item_val = val.get("item")
        if isinstance(item_val, str):
            if not item_val.startswith("#"):
                err(f"{ctx}: icon.item string must be a #tag (use {{'id': ..., 'count': 1}} for items), got {item_val!r}")
            else:
                check_item_ref(item_val, f"{ctx}.item", allow_tag=True)
        elif isinstance(item_val, dict):
            if "id" not in item_val:
                err(f"{ctx}: icon.item dict missing 'id'")
                return
            allowed_item_keys = {"id", "count", "components"}
            if set(item_val.keys()) - allowed_item_keys:
                err(f"{ctx}: icon.item has unexpected keys: {sorted(set(item_val.keys()) - allowed_item_keys)}")
            check_item_ref(item_val["id"], f"{ctx}.item.id", allow_tag=False)
            cnt = item_val.get("count", 1)
            if not is_int(cnt) or cnt < 1:
                err(f"{ctx}: icon.item.count must be int >= 1, got {cnt!r}")
            if "components" in item_val and not isinstance(item_val["components"], dict):
                err(f"{ctx}: icon.item.components must be dict")
        else:
            err(f"{ctx}: icon.item must be object or '#tag' string, got {type(item_val).__name__}")

    def check_text_lang(text: str, ctx: str, require_cjk: bool = True) -> None:
        if not text.strip():
            err(f"{ctx}: text is empty")
            return
        if require_cjk and not CJK_RE.search(text):
            warn(f"{ctx}: no Chinese characters found in {text!r}")
        check_t = text.replace("划算", "").replace("划水", "").replace("划船", "").replace("划破", "").replace("划過", "")
        bad = sorted(set(check_t) & SIMPLIFIED_ONLY_CHARS)
        if bad:
            warn(f"{ctx}: possible Simplified Chinese char(s) {''.join(bad)!r} in {text[:60]!r}")

    def check_reward(rkey: str, r: Any, ctx: str, qid: str) -> None:
        if not isinstance(r, dict):
            err(f"{ctx}: reward must be object")
            return
        rtype = r.get("type")
        if rtype == "heracles:loot_table":
            err(f"{ctx}: invalid reward type 'heracles:loot_table' (must be 'heracles:loottable' without underscore)")
            return
        if rtype not in VALID_REWARD_TYPES:
            err(f"{ctx}: invalid reward type {rtype!r}")
            return
        if "icon" in r:
            check_icon(r["icon"], f"{ctx}.icon")
        if "title" in r:
            if not isinstance(r["title"], str):
                err(f"{ctx}.title: must be string")
            elif r["title"].strip():
                check_text_lang(r["title"], f"{ctx}.title", require_cjk=True)

        if rtype == "heracles:item":
            extra = set(r.keys()) - {"type", "title", "icon", "item"}
            if extra:
                err(f"{ctx}: unexpected keys {sorted(extra)}")
            item_val = r.get("item")
            if not isinstance(item_val, dict):
                err(f"{ctx}.item: must be object {{'id': ..., 'count': N}}, got {item_val!r}")
            else:
                if "id" not in item_val:
                    err(f"{ctx}.item: missing 'id'")
                else:
                    check_item_ref(item_val["id"], f"{ctx}.item.id", allow_tag=False)
                cnt = item_val.get("count")
                if not is_int(cnt) or cnt < 1:
                    err(f"{ctx}.item.count: must be int >= 1, got {cnt!r}")
                if set(item_val.keys()) - {"id", "count", "components"}:
                    err(f"{ctx}.item: unexpected keys {sorted(set(item_val.keys()) - {'id', 'count', 'components'})}")
        elif rtype == "heracles:xp":
            extra = set(r.keys()) - {"type", "title", "icon", "xptype", "amount"}
            if extra:
                err(f"{ctx}: unexpected keys {sorted(extra)} (note: xp reward requires lowercase 'xptype')")
            if "xpType" in r:
                err(f"{ctx}: must use lowercase 'xptype', not 'xpType'")
            xpt = r.get("xptype")
            if xpt not in ("LEVEL", "POINTS"):
                err(f"{ctx}.xptype: must be 'LEVEL' or 'POINTS', got {xpt!r}")
            amt = r.get("amount")
            if not is_int(amt) or amt < 1:
                err(f"{ctx}.amount: must be int >= 1, got {amt!r}")
        elif rtype == "heracles:selectable":
            extra = set(r.keys()) - {"type", "title", "icon", "amount", "rewards"}
            if extra:
                err(f"{ctx}: unexpected keys {sorted(extra)}")
            amt = r.get("amount")
            sub = r.get("rewards")
            if not is_int(amt) or amt < 1:
                err(f"{ctx}.amount: must be int >= 1, got {amt!r}")
            if not isinstance(sub, dict) or not sub:
                err(f"{ctx}.rewards: must be non-empty object")
            else:
                if is_int(amt) and amt > len(sub):
                    err(f"{ctx}.amount ({amt}) exceeds number of choices ({len(sub)})")
                for sk, sv in sub.items():
                    check_reward(sk, sv, f"{ctx}.rewards.{sk}", qid)
        elif rtype == "heracles:command":
            extra = set(r.keys()) - {"type", "title", "icon", "command"}
            if extra:
                err(f"{ctx}: unexpected keys {sorted(extra)}")
            cmd = r.get("command")
            if not isinstance(cmd, str) or not cmd.strip():
                err(f"{ctx}.command: must be non-empty string")
            else:
                if rkey == "sync_nearby":
                    expected_cmd = f"heracles complete {qid} @a[distance=..64]"
                    if cmd != expected_cmd:
                        err(f"{ctx}.command: sync_nearby mismatch! got {cmd!r}, expected {expected_cmd!r}")
                else:
                    m = re.match(r"^/?heracles\s+complete\s+([^\s]+)", cmd.strip())
                    if m and m.group(1) != qid:
                        err(f"{ctx}.command: 'heracles complete' references {m.group(1)!r} instead of {qid!r}")
        elif rtype == "heracles:loottable":
            extra = set(r.keys()) - {"type", "title", "icon", "loot_table"}
            if extra:
                err(f"{ctx}: unexpected keys {sorted(extra)}")
            lt = r.get("loot_table")
            if not isinstance(lt, str) or not RL_RE.match(lt):
                err(f"{ctx}.loot_table: invalid ResourceLocation {lt!r}")
            elif lt not in all_loot_tables:
                err(f"{ctx}.loot_table: {lt!r} not found in registry_index.json or cached JARs")

    # 3. Walk all quest files
    if not QUESTS_DIR.exists():
        err(f"Missing quests dir: {QUESTS_DIR}")
        return 1

    folders = sorted(p for p in QUESTS_DIR.iterdir() if p.is_dir())
    other_top = sorted(p for p in QUESTS_DIR.iterdir() if not p.is_dir())
    for p in other_top:
        err(f"Unexpected file directly in quests/: {p.name}")

    expected_folder_names = [f for f, _, _ in EXPECTED_CHAPTERS]
    actual_folder_names = [p.name for p in folders]
    if set(actual_folder_names) != set(expected_folder_names):
        err(f"Quest folders mismatch: missing={set(expected_folder_names)-set(actual_folder_names)}, extra={set(actual_folder_names)-set(expected_folder_names)}")

    quest_files = sorted(QUESTS_DIR.rglob("*.json"))
    if len(quest_files) != EXPECTED_TOTAL_QUESTS:
        err(f"Expected {EXPECTED_TOTAL_QUESTS} quest JSON files, found {len(quest_files)}")

    for folder_name, _, exp_cnt in EXPECTED_CHAPTERS:
        fp = QUESTS_DIR / folder_name
        if fp.exists():
            actual_cnt = len(list(fp.glob("*.json")))
            non_json = [p.name for p in fp.iterdir() if not p.is_file() or p.suffix != ".json"]
            if non_json:
                err(f"Folder {folder_name} contains non-JSON entries: {non_json}")
            if actual_cnt != exp_cnt:
                err(f"Folder {folder_name}: expected {exp_cnt} quests, found {actual_cnt}")

    quests: dict[str, dict[str, Any]] = {}
    quest_folder: dict[str, str] = {}
    chapter_positions: dict[str, dict[tuple[int, int], list[str]]] = defaultdict(lambda: defaultdict(list))
    sync_nearby_quests: set[str] = set()
    task_type_counts: dict[str, int] = defaultdict(int)
    reward_type_counts: dict[str, int] = defaultdict(int)
    tag_refs_checked: set[str] = set()

    def count_reward_types(r: dict[str, Any]) -> None:
        rt = r.get("type")
        if isinstance(rt, str):
            reward_type_counts[rt] += 1
        if rt == "heracles:selectable" and isinstance(r.get("rewards"), dict):
            for nr in r["rewards"].values():
                if isinstance(nr, dict):
                    count_reward_types(nr)

    for qpath in quest_files:
        rel = qpath.relative_to(QUESTS_DIR)
        fname = qpath.name
        folder = rel.parent.name if len(rel.parts) == 2 else "/".join(rel.parts[:-1])
        if len(rel.parts) != 2:
            err(f"{rel}: quest JSON must be directly inside one chapter subfolder")
        if not ID_RE.match(folder):
            err(f"{rel}: folder name {folder!r} does not match ^[a-z0-9]+$")
        if fname.count(".") != 1 or not fname.endswith(".json"):
            err(f"{rel}: filename must have exactly one dot ending in .json (got {fname!r})")
        qid = fname.split(".", 1)[0]
        if not ID_RE.match(qid):
            err(f"{rel}: quest ID {qid!r} does not match ^[a-z0-9]+$")
        if qid in quests:
            err(f"{rel}: duplicate quest ID {qid!r} (also in {quest_folder[qid]})")
            continue

        try:
            data = json.loads(qpath.read_text(encoding="utf-8"))
        except Exception as e:
            err(f"{rel}: invalid UTF-8 JSON: {e}")
            continue

        if not isinstance(data, dict):
            err(f"{rel}: root JSON must be an object")
            continue

        quests[qid] = data
        quest_folder[qid] = folder

        # Top-level keys
        required_top = {"dependencies", "tasks", "rewards", "display", "settings"}
        extra_top = set(data.keys()) - required_top
        missing_top = required_top - set(data.keys())
        if extra_top:
            err(f"{qid}: unexpected top-level keys: {sorted(extra_top)}")
        if missing_top:
            err(f"{qid}: missing top-level keys: {sorted(missing_top)}")

        # Display
        disp = data.get("display")
        if not isinstance(disp, dict):
            err(f"{qid}: display must be object")
        else:
            extra_disp = set(disp.keys()) - {"title", "subtitle", "description", "icon", "icon_background", "groups"}
            if extra_disp:
                err(f"{qid}.display: unexpected keys {sorted(extra_disp)}")
            title = extract_text(disp.get("title"))
            if title is None or not title.strip():
                err(f"{qid}.display.title: must be non-empty string or {{'text': ...}}, got {disp.get('title')!r}")
            else:
                check_text_lang(title, f"{qid}.display.title", require_cjk=True)
            if "subtitle" in disp:
                subt = extract_text(disp.get("subtitle"))
                if subt is None:
                    err(f"{qid}.display.subtitle: invalid FLAT_CODEC value {disp.get('subtitle')!r}")
                elif subt.strip():
                    check_text_lang(subt, f"{qid}.display.subtitle", require_cjk=True)
            desc = disp.get("description")
            if not isinstance(desc, list) or not desc or not all(isinstance(x, str) for x in desc):
                err(f"{qid}.display.description: must be non-empty list of strings")
            else:
                joined = "\n".join(desc)
                check_text_lang(joined, f"{qid}.display.description", require_cjk=True)
            if "icon" not in disp:
                err(f"{qid}.display: missing 'icon'")
            else:
                check_icon(disp["icon"], f"{qid}.display.icon")
            ibg = disp.get("icon_background")
            if ibg not in VALID_ICON_BACKGROUNDS:
                err(f"{qid}.display.icon_background: invalid texture {ibg!r}")
            dgroups = disp.get("groups")
            if not isinstance(dgroups, dict) or not dgroups:
                err(f"{qid}.display.groups: must be non-empty object")
            else:
                expected_group = FOLDER_TO_GROUP.get(folder)
                if expected_group and expected_group not in dgroups:
                    err(f"{qid}.display.groups: expected folder group {expected_group!r}, got {list(dgroups.keys())!r}")
                if len(dgroups) > 1:
                    warn(f"{qid}.display.groups: quest appears in multiple chapters: {list(dgroups.keys())!r}")
                for gname, gdata in dgroups.items():
                    if gname not in valid_groups:
                        err(f"{qid}.display.groups: unknown group {gname!r} (not in groups.txt)")
                    if not isinstance(gdata, dict):
                        err(f"{qid}.display.groups[{gname!r}]: must be object")
                        continue
                    pos = gdata.get("position")
                    if not isinstance(pos, list) or len(pos) != 2 or not is_int(pos[0]) or not is_int(pos[1]):
                        err(f"{qid}.display.groups[{gname!r}].position: must be [int, int], got {pos!r}")
                    else:
                        chapter_positions[gname][(pos[0], pos[1])].append(qid)

        # Tasks
        tasks = data.get("tasks")
        if not isinstance(tasks, dict) or not tasks:
            err(f"{qid}: tasks must be non-empty object")
        else:
            for tkey, task in tasks.items():
                ctx = f"{qid}.tasks.{tkey}"
                if not isinstance(task, dict):
                    err(f"{ctx}: must be object")
                    continue
                ttype = task.get("type")
                if ttype not in VALID_TASK_TYPES:
                    err(f"{ctx}: invalid task type {ttype!r}")
                    continue
                task_type_counts[ttype] += 1
                if "icon" in task:
                    check_icon(task["icon"], f"{ctx}.icon")
                if "title" in task:
                    if not isinstance(task["title"], str):
                        err(f"{ctx}.title: must be string")
                    elif task["title"].strip():
                        check_text_lang(task["title"], f"{ctx}.title", require_cjk=True)

                if ttype == "heracles:item":
                    extra = set(task.keys()) - {"type", "title", "icon", "item", "amount", "collection", "components"}
                    if extra:
                        err(f"{ctx}: unexpected keys {sorted(extra)}")
                    item_val = task.get("item")
                    if not isinstance(item_val, str):
                        err(f"{ctx}.item: must be bare string ('ns:id' or '#ns:tag'), got {item_val!r}")
                    else:
                        if item_val.startswith("#"):
                            tag_refs_checked.add(item_val)
                        check_item_ref(item_val, f"{ctx}.item", allow_tag=True)
                    if "collection" not in task:
                        err(f"{ctx}: missing required field 'collection'")
                    elif task["collection"] != "AUTOMATIC":
                        err(f"{ctx}.collection: must be 'AUTOMATIC' (got {task['collection']!r}) — zero CONSUME/MANUAL allowed")
                    if "amount" in task and (not is_int(task["amount"]) or task["amount"] < 1):
                        err(f"{ctx}.amount: must be int >= 1, got {task['amount']!r}")
                    if "components" in task and not isinstance(task["components"], dict):
                        err(f"{ctx}.components: must be dict")
                elif ttype == "heracles:kill_entity":
                    extra = set(task.keys()) - {"type", "title", "icon", "entity", "amount"}
                    if extra:
                        err(f"{ctx}: unexpected keys {sorted(extra)}")
                    ent = task.get("entity")
                    if not isinstance(ent, dict) or not isinstance(ent.get("type"), str):
                        err(f"{ctx}.entity: must be object {{'type': 'ns:entity_id'}}, got {ent!r}")
                    else:
                        etype = ent["type"]
                        if etype not in reg_entities:
                            err(f"{ctx}.entity.type: {etype!r} not found in registry_index.json entities")
                    if "amount" in task and (not is_int(task["amount"]) or task["amount"] < 1):
                        err(f"{ctx}.amount: must be int >= 1, got {task['amount']!r}")
                elif ttype == "heracles:changed_dimension":
                    extra = set(task.keys()) - {"type", "title", "icon", "to", "from"}
                    if extra:
                        err(f"{ctx}: unexpected keys {sorted(extra)}")
                    if "to" not in task and "from" not in task:
                        err(f"{ctx}: requires at least 'to' or 'from'")
                    for df in ("to", "from"):
                        if df in task:
                            dval = task[df]
                            if not isinstance(dval, str) or dval not in reg_dimensions:
                                err(f"{ctx}.{df}: dimension {dval!r} not found in registry_index.json dimensions")
                elif ttype == "heracles:structure":
                    extra = set(task.keys()) - {"type", "title", "icon", "structures"}
                    if extra:
                        err(f"{ctx}: unexpected keys {sorted(extra)}")
                    sval = task.get("structures")
                    if not isinstance(sval, str):
                        err(f"{ctx}.structures: must be SINGLE string (not array!), got {type(sval).__name__}: {sval!r}")
                    elif sval.startswith("#"):
                        tag_refs_checked.add(sval)
                        if sval not in all_struct_tags:
                            err(f"{ctx}.structures: structure tag {sval!r} not found in registry_index.json or cached JARs")
                    else:
                        if sval not in reg_structures:
                            err(f"{ctx}.structures: structure {sval!r} not found in registry_index.json structures")
                elif ttype == "heracles:biome":
                    extra = set(task.keys()) - {"type", "title", "icon", "biomes"}
                    if extra:
                        err(f"{ctx}: unexpected keys {sorted(extra)}")
                    bval = task.get("biomes")
                    if not isinstance(bval, str):
                        err(f"{ctx}.biomes: must be SINGLE string (not array!), got {type(bval).__name__}: {bval!r}")
                    elif bval.startswith("#"):
                        tag_refs_checked.add(bval)
                        if bval not in all_biome_tags:
                            err(f"{ctx}.biomes: biome tag {bval!r} not found in cached JARs")
                    else:
                        if bval not in reg_biomes:
                            err(f"{ctx}.biomes: biome {bval!r} not found in registry_index.json biomes")
                elif ttype == "heracles:advancement":
                    extra = set(task.keys()) - {"type", "title", "icon", "advancements"}
                    if extra:
                        err(f"{ctx}: unexpected keys {sorted(extra)}")
                    avals = task.get("advancements")
                    if not isinstance(avals, list) or not avals or not all(isinstance(x, str) for x in avals):
                        err(f"{ctx}.advancements: must be non-empty array of strings, got {avals!r}")
                    else:
                        for adv in avals:
                            if adv not in reg_advancements:
                                err(f"{ctx}.advancements: {adv!r} not found in registry_index.json advancements")
                elif ttype == "heracles:check":
                    extra = set(task.keys()) - {"type", "title", "icon"}
                    if extra:
                        err(f"{ctx}: unexpected keys {sorted(extra)}")
                elif ttype == "heracles:xp":
                    extra = set(task.keys()) - {"type", "title", "icon", "amount", "xpType", "collectionType"}
                    if extra:
                        err(f"{ctx}: unexpected keys {sorted(extra)}")
                    if "xptype" in task:
                        err(f"{ctx}: must use camelCase 'xpType' on tasks (not 'xptype')")
                    if task.get("xpType") not in ("LEVEL", "POINTS"):
                        err(f"{ctx}.xpType: must be 'LEVEL' or 'POINTS', got {task.get('xpType')!r}")
                    if task.get("collectionType") != "AUTOMATIC":
                        err(f"{ctx}.collectionType: must be 'AUTOMATIC', got {task.get('collectionType')!r}")
                    if not is_int(task.get("amount")) or task["amount"] < 1:
                        err(f"{ctx}.amount: must be int >= 1, got {task.get('amount')!r}")

        # Rewards
        rewards = data.get("rewards")
        if not isinstance(rewards, dict) or not rewards:
            err(f"{qid}: rewards must be non-empty object")
        else:
            for rkey, reward in rewards.items():
                check_reward(rkey, reward, f"{qid}.rewards.{rkey}", qid)
                if isinstance(reward, dict):
                    count_reward_types(reward)
                if rkey == "sync_nearby":
                    sync_nearby_quests.add(qid)

        # Settings
        settings = data.get("settings")
        if not isinstance(settings, dict):
            err(f"{qid}: settings must be object")
        else:
            allowed_skeys = {"individual_progress", "hidden", "unlockNotification", "showDependencyArrow", "repeatable", "autoClaimRewards"}
            extra_s = set(settings.keys()) - allowed_skeys
            if extra_s:
                err(f"{qid}.settings: unexpected keys {sorted(extra_s)}")
            if "individualProgress" in settings:
                err(f"{qid}.settings: must use snake_case 'individual_progress'")
            if not isinstance(settings.get("individual_progress"), bool):
                err(f"{qid}.settings.individual_progress: must be bool")
            if settings.get("autoClaimRewards") is not False:
                err(f"{qid}.settings.autoClaimRewards: must be false, got {settings.get('autoClaimRewards')!r}")
            if settings.get("hidden") not in VALID_HIDDEN_VALUES:
                err(f"{qid}.settings.hidden: invalid value {settings.get('hidden')!r}")
            if not isinstance(settings.get("unlockNotification"), bool):
                err(f"{qid}.settings.unlockNotification: must be bool")
            if not isinstance(settings.get("showDependencyArrow"), bool):
                err(f"{qid}.settings.showDependencyArrow: must be bool")
            if "repeatable" in settings and not isinstance(settings.get("repeatable"), bool):
                err(f"{qid}.settings.repeatable: must be bool")

        # Dependencies type check
        deps = data.get("dependencies")
        if not isinstance(deps, list) or not all(isinstance(x, str) for x in deps):
            err(f"{qid}.dependencies: must be list of strings")
        elif len(set(deps)) != len(deps):
            err(f"{qid}.dependencies: duplicate entries {deps!r}")

    # 4. Reserved milestones check
    missing_milestones = [m for m in RESERVED_MILESTONES if m not in quests]
    if missing_milestones:
        err(f"Missing reserved milestone quest IDs: {missing_milestones}")
    for m in RESERVED_MILESTONES:
        if m in quests and m not in sync_nearby_quests:
            err(f"Reserved milestone {m!r} is missing 'sync_nearby' command reward")

    # 5. Global DAG check (dangling, self-dep, cycles)
    adj: dict[str, list[str]] = defaultdict(list)  # dep -> dependent
    indeg: dict[str, int] = {qid: 0 for qid in quests}
    for qid, data in quests.items():
        deps = data.get("dependencies", [])
        if not isinstance(deps, list):
            continue
        for dep in deps:
            if not isinstance(dep, str):
                continue
            if dep == qid:
                err(f"DAG self-dependency: {qid} depends on itself")
            elif dep not in quests:
                err(f"DAG dangling dependency: {qid} depends on missing quest {dep!r}")
            else:
                adj[dep].append(qid)
                indeg[qid] += 1

    q = deque([qid for qid, d in indeg.items() if d == 0])
    visited = 0
    while q:
        u = q.popleft()
        visited += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    if visited != len(quests):
        cycled = sorted(qid for qid, d in indeg.items() if d > 0)
        err(f"DAG cycle detected involving quests: {cycled}")

    # 6. Layout check per chapter
    print("=== CHAPTER LAYOUT REPORT ===")
    for folder, gname, exp_cnt in EXPECTED_CHAPTERS:
        pos_map = chapter_positions.get(gname, {})
        for (x, y), qids in sorted(pos_map.items()):
            if len(qids) > 1:
                err(f"Layout overlap in {gname!r} at [{x}, {y}]: {qids}")
        pts = list(pos_map.keys())
        if not pts:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        cx = sum(xs) / len(xs)
        cy = sum(ys) / len(ys)
        min_dist = float("inf")
        closest = None
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                if d < min_dist:
                    min_dist = d
                    closest = (pts[i], pts[j])
        n_quests = sum(len(v) for v in pos_map.values())
        print(
            f"  {folder:18s} ({n_quests:2d}/{exp_cnt:2d}) "
            f"x=[{min(xs):4d},{max(xs):4d}] y=[{min(ys):4d},{max(ys):4d}] "
            f"center=({cx:5.1f},{cy:5.1f}) min_spacing={min_dist:5.1f}"
        )
        if min_dist < 52:
            warn(f"Layout tight spacing in {gname!r}: min_dist={min_dist:.1f} between {closest}")
        if abs(cx) > 128 or abs(cy) > 104:
            warn(f"Layout centroid off-center in {gname!r}: ({cx:.1f}, {cy:.1f})")

    # 7. Cross-chapter dependency report (Ch.8)
    print("\n=== CH.8 CROSS-CHAPTER DEPENDENCIES ===")
    for qid in sorted(k for k, f in quest_folder.items() if f == "ch8endgame"):
        deps = quests[qid].get("dependencies", [])
        cross = [d for d in deps if quest_folder.get(d) != "ch8endgame"]
        print(f"  {qid}: deps={deps} (cross={cross})")

    # 8. Summary
    print("\n=== VALIDATION SUMMARY ===")
    print(f"  Quests validated : {len(quests)} (expected {EXPECTED_TOTAL_QUESTS})")
    print(f"  sync_nearby count: {len(sync_nearby_quests)}")
    print(f"  Tags referenced  : {sorted(tag_refs_checked)}")
    print(f"  Task types       : {dict(sorted(task_type_counts.items()))}")
    print(f"  Reward types     : {dict(sorted(reward_type_counts.items()))}")
    print(f"  Errors           : {len(errors)}")
    print(f"  Warnings         : {len(warnings)}")

    if warnings:
        print("\n=== WARNINGS ===")
        for w in warnings:
            print(f"  [WARN] {w}")

    if errors:
        print("\n=== ERRORS ===")
        for e in errors:
            print(f"  [ERR]  {e}")
        return 1

    print("\nPASS: Zero errors!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
