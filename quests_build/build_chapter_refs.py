#!/usr/bin/env python3
"""
Build 5 compact chapter-scoped reference JSON files from registry_index.json:
  - registry_ch12.json
  - registry_ch36.json
  - registry_ch4.json
  - registry_ch5.json
  - registry_ch78.json

Every single ID emitted is programmatically verified against registry_index.json.
"""

import json
import re
from pathlib import Path

BUILD_DIR = Path("/home/antigravity/mc-modpack/quests_build")
INDEX = json.loads((BUILD_DIR / "registry_index.json").read_text(encoding="utf-8"))

ALL_ITEMS = set(INDEX["items"])
ALL_ENTITIES = set(INDEX["entities"])
ALL_ENTITY_LOOT = set(INDEX["entity_loot_tables"])
ALL_STRUCTS = set(INDEX["structures"])
ALL_STRUCT_TAGS = set(INDEX["structure_tags"])
ALL_BIOMES = set(INDEX["biomes"])
ALL_ADVS = INDEX["advancements"]
ALL_DIMS = set(INDEX["dimensions"])
ALL_TAGS = set(INDEX["item_tags"])
EN = INDEX["names_en_us"]
ZH = INDEX["names_zh_tw"]

# Noise filters for compact curation
NOISE_SUBSTRS = (
    "_spawn_egg", "_slab", "_stairs", "_wall", "_fence", "_button", "_pressure_plate",
    "_door", "_trapdoor", "_sign", "_boat", "_banner", "_carpet", "_stained_glass",
    "_concrete", "_terracotta", "_wool", "_bed", "_candle", "_pane", "_chiseled",
    "_cut_", "_polished_", "_cracked_", "_mossy_", "_bricks", "_pillar", "_music_disc",
    "music_disc_", "_pottery_sherd", "smithing_template", "_corrugated", "_shingle",
    "_scaffolding", "_frame", "_painting", "_planks", "_log", "_wood", "_bark",
    "_sapling", "_leaves", "_hedge", "_grate", "_bars",
)
KEEP_OVERRIDE_SUBSTRS = (
    "upgrade_smithing_template", "netherite_upgrade", "music_disc_otherside",
    "music_disc_5", "enchanting_table", "crafting_table", "chest", "barrel",
    "crate", "cabinet", "stove", "board", "pot", "skillet", "waystone",
    "sharestone", "portstone", "warp_plate", "portal", "altar", "pedestal",
    "anvil", "workbench", "furnace", "blast_furnace", "smoker", "stonecutter",
    "grindstone", "smithing_table", "loom", "cartography_table", "brewing_stand",
    "beacon", "end_crystal", "lodestone", "lectern", "bookshelf", "campfire",
    "blast_", "iron_door",
)


def fmt_item(rid: str) -> dict:
    assert rid in ALL_ITEMS, f"Item not in registry_index: {rid}"
    out = {"id": rid}
    if rid in ZH:
        out["zh"] = ZH[rid]
    if rid in EN:
        out["en"] = EN[rid]
    return out


def fmt_entity(eid: str) -> dict:
    assert eid in ALL_ENTITIES, f"Entity not in registry_index: {eid}"
    out = {"id": eid}
    k = f"entity:{eid}"
    if k in ZH:
        out["zh"] = ZH[k]
    if k in EN:
        out["en"] = EN[k]
    if eid in ALL_ENTITY_LOOT:
        out["has_loot_table"] = True
    return out


def fmt_adv(aid: str) -> dict:
    assert aid in ALL_ADVS, f"Advancement not in registry_index: {aid}"
    meta = ALL_ADVS[aid]
    out = {"id": aid}
    if "zh_tw" in meta:
        out["zh"] = meta["zh_tw"]
    if "en_us" in meta:
        out["en"] = meta["en_us"]
    return out


def fmt_biome(bid: str) -> dict:
    assert bid in ALL_BIOMES, f"Biome not in registry_index: {bid}"
    out = {"id": bid}
    k = f"biome:{bid}"
    if k in ZH:
        out["zh"] = ZH[k]
    if k in EN:
        out["en"] = EN[k]
    return out


def pick_ns_items(ns: str, include: list[str] | None = None, exclude: tuple[str, ...] = (), limit: int = 120) -> list[dict]:
    xs = [x for x in INDEX["items"] if x.startswith(f"{ns}:")]
    if include is not None:
        picked = [x for x in xs if any(kw in x.split(":", 1)[1] for kw in include)]
    else:
        picked = [
            x for x in xs
            if (any(k in x.split(":", 1)[1] for k in KEEP_OVERRIDE_SUBSTRS)
                or not any(n in x.split(":", 1)[1] for n in NOISE_SUBSTRS))
        ]
    if exclude:
        picked = [x for x in picked if not any(e in x.split(":", 1)[1] for e in exclude)]
    return [fmt_item(x) for x in picked[:limit]]


def pick_exact_items(ids: list[str]) -> list[dict]:
    return [fmt_item(x) for x in ids if x in ALL_ITEMS]


def pick_ns_entities(ns: str, exact: list[str] | None = None, exclude: tuple[str, ...] = (), limit: int = 60) -> list[dict]:
    if exact is not None:
        return [fmt_entity(x) for x in exact if x in ALL_ENTITIES]
    xs = [x for x in INDEX["entities"] if x.startswith(f"{ns}:")]
    if exclude:
        xs = [x for x in xs if not any(e in x.split(":", 1)[1] for e in exclude)]
    return [fmt_entity(x) for x in xs[:limit]]


def pick_ns_advs(ns: str, limit: int = 60) -> list[dict]:
    return [fmt_adv(a) for a in sorted(ALL_ADVS) if a.startswith(f"{ns}:")][:limit]


def pick_ns_structs(ns: str, limit: int = 60) -> list[str]:
    return [s for s in INDEX["structures"] if s.startswith(f"{ns}:")][:limit]


def pick_ns_tags(ns: str, prefix: str = "", limit: int = 30) -> list[str]:
    return [t for t in INDEX["item_tags"] if t.startswith(f"#{ns}:{prefix}")][:limit]


def write_ref(filename: str, data: dict) -> None:
    p = BUILD_DIR / filename
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {p.name:22s} {p.stat().st_size:7,d} bytes")


# ---------------------------------------------------------------------------
# 1. registry_ch12.json — Ch.1 Onboarding & Multiplayer + Ch.2 Exploration & Food
# ---------------------------------------------------------------------------
ch12_vanilla_items = [
    "minecraft:crafting_table", "minecraft:furnace", "minecraft:blast_furnace", "minecraft:smoker",
    "minecraft:chest", "minecraft:barrel", "minecraft:ender_chest", "minecraft:shulker_box",
    "minecraft:white_bed", "minecraft:red_bed", "minecraft:torch", "minecraft:lantern",
    "minecraft:campfire", "minecraft:soul_campfire", "minecraft:anvil", "minecraft:enchanting_table",
    "minecraft:bookshelf", "minecraft:grindstone", "minecraft:smithing_table", "minecraft:stonecutter",
    "minecraft:loom", "minecraft:cartography_table", "minecraft:composter", "minecraft:lectern",
    "minecraft:wooden_pickaxe", "minecraft:stone_pickaxe", "minecraft:iron_pickaxe",
    "minecraft:diamond_pickaxe", "minecraft:iron_axe", "minecraft:iron_shovel", "minecraft:iron_hoe",
    "minecraft:iron_sword", "minecraft:shield", "minecraft:bucket", "minecraft:water_bucket",
    "minecraft:flint_and_steel", "minecraft:shears", "minecraft:fishing_rod", "minecraft:compass",
    "minecraft:clock", "minecraft:spyglass", "minecraft:map", "minecraft:filled_map",
    "minecraft:book", "minecraft:paper", "minecraft:lead", "minecraft:name_tag", "minecraft:bundle",
    "minecraft:obsidian", "minecraft:crying_obsidian", "minecraft:iron_ingot", "minecraft:copper_ingot",
    "minecraft:gold_ingot", "minecraft:diamond", "minecraft:emerald", "minecraft:coal",
    "minecraft:redstone", "minecraft:lapis_lazuli", "minecraft:amethyst_shard",
    "minecraft:leather", "minecraft:string", "minecraft:feather", "minecraft:wheat", "minecraft:wheat_seeds",
    "minecraft:carrot", "minecraft:potato", "minecraft:beetroot", "minecraft:sugar_cane",
    "minecraft:bread", "minecraft:cooked_beef", "minecraft:cooked_porkchop", "minecraft:cooked_chicken",
    "minecraft:golden_carrot", "minecraft:golden_apple", "minecraft:cake", "minecraft:pumpkin_pie",
    "minecraft:honey_bottle", "minecraft:saddle", "minecraft:oak_boat", "minecraft:emerald_block",
    "minecraft:iron_helmet", "minecraft:iron_chestplate", "minecraft:iron_leggings", "minecraft:iron_boots",
    "minecraft:diamond_helmet", "minecraft:diamond_chestplate", "minecraft:diamond_leggings", "minecraft:diamond_boots",
    "minecraft:experience_bottle", "minecraft:spyglass", "minecraft:totem_of_undying",
    "minecraft:cobbled_deepslate", "minecraft:hay_block", "minecraft:bell", "minecraft:writable_book",
    "minecraft:flower_pot", "minecraft:cookie", "minecraft:apple", "minecraft:milk_bucket",
    "minecraft:egg", "minecraft:sugar", "minecraft:cocoa_beans", "minecraft:sweet_berries",
    "minecraft:glow_berries", "minecraft:melon_slice", "minecraft:pumpkin", "minecraft:brown_mushroom",
    "minecraft:red_mushroom", "minecraft:cod", "minecraft:salmon", "minecraft:beef", "minecraft:porkchop",
    "minecraft:chicken", "minecraft:mutton",
]

ch12 = {
    "chapter_scope": "Ch.1 啟程與多人同樂 & Ch.2 探索準備與農夫料理",
    "notes": {
        "xpbook": "Use xpbook:xp_tome (craftable XP Tome). DO NOT use xpbook:xp_book (legacy converter item).",
        "no_item_mods": [
            "voicechat (Simple Voice Chat - keybind V, no items)",
            "pingwheel (Ping Wheel - keybind/middle-click, no items)",
            "openpartiesandclaims (OPAC - UI/commands /opac, no items)",
            "corpse (death corpse entity corpse:corpse, no craftable items)",
            "easymagic (enhances vanilla minecraft:enchanting_table)",
            "easyanvils (enhances vanilla minecraft:anvil)",
            "visualworkbench (enhances vanilla minecraft:crafting_table)",
            "shulkerboxtooltip (tooltip UI for minecraft:shulker_box)",
            "inventoryessentials (inventory QoL keybinds)",
            "xaerominimap / xaeroworldmap (map UI, keybinds M / Y / N)",
            "jei (recipe viewer), jade (tooltip), carryon (Shift+RClick), fallingtree (chopping)",
        ],
        "recommended_tags": [t for t in ["#minecraft:logs", "#minecraft:planks", "#minecraft:coals", "#minecraft:beds", "#minecraft:fishes", "#minecraft:boats", "#c:foods", "#c:crops"] if t in ALL_TAGS],
    },
    "items": {
        "heracles": pick_ns_items("heracles"),
        "waystones": pick_ns_items("waystones", exclude=("_dye",), limit=65),
        "lootr": pick_ns_items("lootr"),
        "xpbook": pick_exact_items(["xpbook:xp_tome"]),
        "tradingpost": pick_ns_items("tradingpost"),
        "naturescompass": pick_ns_items("naturescompass"),
        "explorerscompass": pick_ns_items("explorerscompass"),
        "farmersdelight_tools_stations": pick_ns_items(
            "farmersdelight",
            include=["cooking_pot", "skillet", "cutting_board", "stove", "knife", "canvas", "basket", "crate", "rich_soil", "organic_compost", "straw", "rope", "safety_net", "tatami", "cabinet", "wild_", "rice", "tomato", "cabbage", "onion", "tomato_seeds", "cabbage_seeds", "rice_panicle"],
            exclude=("wall_", "sign"),
            limit=80,
        ),
        "farmersdelight_foods": pick_ns_items(
            "farmersdelight",
            include=["dumpling", "burger", "sandwich", "stew", "soup", "salad", "pasta", "noodle", "rice", "pie", "cake", "roast", "feast", "plate", "ham", "bacon", "fried_egg", "steak", "mutton", "salmon", "cod", "cookie", "cider", "cocoa", "juice", "tea", "popsicle", "roll", "wrap", "skewer", "broth", "sauce", "stuffed", "shepherds", "ratatouille", "grilled", "honey_glazed", "nether_salad", "dog_food", "horse_feed", "kelp"],
            exclude=("crate", "bag", "seed", "wild_"),
            limit=100,
        ),
        "minecraft": pick_exact_items(list(dict.fromkeys(ch12_vanilla_items))),
    },
    "entities": {
        "corpse": pick_ns_entities("corpse"),
        "lootr": pick_ns_entities("lootr"),
        "minecraft_passive_utility": pick_exact_items([]) or pick_ns_entities(
            "minecraft",
            exact=["minecraft:villager", "minecraft:wandering_trader", "minecraft:cow", "minecraft:pig", "minecraft:sheep", "minecraft:chicken", "minecraft:horse", "minecraft:wolf", "minecraft:cat", "minecraft:iron_golem", "minecraft:zombie", "minecraft:skeleton", "minecraft:creeper", "minecraft:spider"],
        ),
    },
    "advancements": {
        "farmersdelight": pick_ns_advs("farmersdelight"),
        "lootr": pick_ns_advs("lootr"),
        "naturescompass": pick_ns_advs("naturescompass"),
        "explorerscompass": pick_ns_advs("explorerscompass"),
        "minecraft_story": [fmt_adv(a) for a in sorted(ALL_ADVS) if a.startswith("minecraft:story/")],
        "minecraft_husbandry_sample": [fmt_adv(a) for a in sorted(ALL_ADVS) if a.startswith("minecraft:husbandry/")][:25],
    },
    "structures": {
        "minecraft_early": [s for s in INDEX["structures"] if s.startswith(("minecraft:village_", "minecraft:ruined_portal", "minecraft:shipwreck", "minecraft:pillager_outpost", "minecraft:igloo"))],
        "structure_tags": [t for t in sorted(ALL_STRUCT_TAGS) if t in ("#minecraft:village", "#minecraft:shipwreck", "#minecraft:ruined_portal", "#minecraft:mineshaft", "#minecraft:ocean_ruin")],
    },
    "dimensions": sorted(ALL_DIMS),
}
write_ref("registry_ch12.json", ch12)

# ---------------------------------------------------------------------------
# 2. registry_ch36.json — Ch.3 Combat & Artifacts + Ch.6 Dungeons & Bosses
# ---------------------------------------------------------------------------
ch36_vanilla_items = [
    "minecraft:wooden_sword", "minecraft:iron_sword", "minecraft:diamond_sword", "minecraft:netherite_sword",
    "minecraft:mace", "minecraft:trident", "minecraft:bow", "minecraft:crossbow", "minecraft:shield",
    "minecraft:arrow", "minecraft:spectral_arrow", "minecraft:tipped_arrow",
    "minecraft:iron_axe", "minecraft:diamond_axe", "minecraft:netherite_axe",
    "minecraft:diamond_helmet", "minecraft:diamond_chestplate", "minecraft:diamond_leggings", "minecraft:diamond_boots",
    "minecraft:netherite_helmet", "minecraft:netherite_chestplate", "minecraft:netherite_leggings", "minecraft:netherite_boots",
    "minecraft:netherite_ingot", "minecraft:netherite_scrap", "minecraft:netherite_upgrade_smithing_template",
    "minecraft:totem_of_undying", "minecraft:golden_apple", "minecraft:enchanted_golden_apple",
    "minecraft:ender_pearl", "minecraft:ender_eye", "minecraft:blaze_rod", "minecraft:breeze_rod",
    "minecraft:heavy_core", "minecraft:ominous_trial_key", "minecraft:trial_key", "minecraft:wind_charge",
    "minecraft:wither_skeleton_skull", "minecraft:nether_star", "minecraft:heart_of_the_sea",
    "minecraft:echo_shard", "minecraft:bone", "minecraft:rotten_flesh", "minecraft:gunpowder",
]

ch36 = {
    "chapter_scope": "Ch.3 神兵武裝與奇珍飾品 & Ch.6 地牢征途與史詩 Boss",
    "notes": {
        "dungeons_and_taverns": "Namespace is nova_structures (data) and dnt (lang only — NO real dnt:* items exist; do not use dnt:* item IDs!).",
        "bettercombat": "Adds attack animations/mechanics to vanilla & modded weapons; no standalone items.",
        "curios": "Accessory slot API; equip artifacts & magic rings/amulets/belts in Curios slots.",
        "cataclysm_eyes": "Use Cataclysm eyes (flame_eye, abyss_eye, mech_eye, monstrous_eye, void_eye, desert_eye, cursed_eye, storm_eye) to locate boss arenas.",
        "cataclysm_scyllas": "Cataclysm 3.33 includes Scylla (cataclysm:scylla) at cataclysm:acropolis and Maledictus at cataclysm:frosted_prison.",
    },
    "items": {
        "artifacts": pick_ns_items("artifacts", exclude=("spawn_egg", "umbrella_held_idle", "umbrella_idle"), limit=60),
        "simplyswords_core_mats": pick_ns_items(
            "simplyswords",
            include=["runic", "nether", "empowered", "contained", "remnant", "uniques", "gem", "awakened", "dormant", "empty", "brimstone", "hearthflame", "soulpyre", "soulkeeper", "soulstealer", "frostfall", "molten_edge", "livyatan", "icewhisper", "arcanethyst", "thunderbrand", "mjolnir", "storms_edge", "watcher_claymore", "watching_warglaive", "toxic_longsword", "emberblade", "shadowsting", "sunfire", "harbinger", "whisperwind", "wickpiercer", "tempest", "flamewind", "ribboncleaver", "decaying_relic", "magiscythe", "enigma", "hiveheart", "stars_edge", "twisted_blade", "slumbering_lichblade", "waking_lichblade", "awakened_lichblade", "bramblethorn", "mjolnir", "soulrender"],
            exclude=("iron_", "gold_", "diamond_", "netherite_", "runic_claymore", "runic_longsword", "runic_twinblade", "runic_rapier", "runic_katana", "runic_sai", "runic_spear", "runic_glaive", "runic_warglaive", "runic_cutlass", "runic_greathammer", "runic_greataxe", "runic_chakram", "runic_scythe", "runic_halberd"),
            limit=80,
        ),
        "simplyswords_iron_diamond_examples": pick_ns_items(
            "simplyswords",
            include=["iron_longsword", "iron_katana", "iron_claymore", "iron_spear", "iron_twinblade", "iron_scythe", "iron_halberd", "iron_rapier", "iron_glaive", "iron_chakram", "diamond_longsword", "diamond_katana", "diamond_claymore", "diamond_spear", "diamond_twinblade", "diamond_scythe", "diamond_halberd", "diamond_rapier", "diamond_glaive", "diamond_chakram", "netherite_longsword", "netherite_katana", "netherite_claymore", "runic_longsword", "runic_katana", "runic_claymore", "runic_spear", "runic_scythe"],
            limit=40,
        ),
        "mutantmonsters": pick_ns_items("mutantmonsters", exclude=("spawn_egg",), limit=30),
        "mowziesmobs": pick_ns_items("mowziesmobs", exclude=("spawn_egg", "_frame", "raked_sand", "painted_", "thatch", "gong"), limit=55),
        "aquamirae": pick_ns_items("aquamirae", exclude=("spawn_egg", "painting_"), limit=65),
        "cataclysm_key": pick_ns_items(
            "cataclysm",
            include=["_eye", "altar_of_", "ignitium", "cursium", "witherite", "enderite", "ancient_metal", "black_steel", "monstrous", "gauntlet", "bulwark", "incinerator", "ceraunus", "annihilator", "meat_shredder", "soul_render", "tidal", "astrape", "essence_of_the_storm", "crab_meat", "remnant_skull", "void_forge", "void_core", "void_assault", "void_jaw", "coral_spear", "coral_bardiche", "burning_ashes", "dying_ember", "athame", "khopesh", "wrath_of_the_desert", "brontes", "the_immolator", "laser_gatling", "bloom_stone", "sandstorm_in_a_bottle", "sticky_gloves", "necklace_of_the_desert", "belt_of_monstrosity", "vitality_ankh", "chitin_claw", "lacrima", "azure_seastone_wall", "wither_assault", "bone_reptile"],
            exclude=("spawn_egg", "curved_azure", "sandstone_ignite", "wall", "stairs", "slab"),
            limit=90,
        ),
        "minecraft_combat": pick_exact_items(ch36_vanilla_items),
    },
    "entities": {
        "cataclysm_bosses_minibosses": pick_ns_entities(
            "cataclysm",
            exact=[
                "cataclysm:netherite_monstrosity", "cataclysm:ignis", "cataclysm:ender_guardian",
                "cataclysm:the_harbinger", "cataclysm:the_leviathan", "cataclysm:ancient_remnant",
                "cataclysm:maledictus", "cataclysm:scylla",
                "cataclysm:ender_golem", "cataclysm:ignited_revenant", "cataclysm:ignited_berserker",
                "cataclysm:coralssus", "cataclysm:coral_golem", "cataclysm:deepling_brute",
                "cataclysm:kobolediator", "cataclysm:wadjet", "cataclysm:aptrgangr",
                "cataclysm:clawdian", "cataclysm:amethyst_crab", "cataclysm:the_prowler",
                "cataclysm:the_watcher", "cataclysm:draugr", "cataclysm:royal_draugr", "cataclysm:elite_draugr",
            ],
        ),
        "mowziesmobs_key": pick_ns_entities(
            "mowziesmobs",
            exact=[
                "mowziesmobs:ferrous_wroughtnaut", "mowziesmobs:frostmaw", "mowziesmobs:umvuthi",
                "mowziesmobs:sculptor", "mowziesmobs:naga", "mowziesmobs:foliaath",
                "mowziesmobs:grottol", "mowziesmobs:bluff", "mowziesmobs:umvuthana_raptor",
            ],
        ),
        "aquamirae_key": pick_ns_entities(
            "aquamirae",
            exact=[
                "aquamirae:captain_cornelia", "aquamirae:maze_mother", "aquamirae:maze_captain",
                "aquamirae:eel", "aquamirae:anglerfish", "aquamirae:maw", "aquamirae:shipbreaker",
                "aquamirae:tortured_soul", "aquamirae:shellback", "aquamirae:abyssal_scyphoid",
            ],
        ),
        "mutantmonsters_key": pick_ns_entities(
            "mutantmonsters",
            exact=[
                "mutantmonsters:mutant_zombie", "mutantmonsters:mutant_skeleton",
                "mutantmonsters:mutant_creeper", "mutantmonsters:mutant_enderman",
                "mutantmonsters:mutant_snow_golem", "mutantmonsters:spider_pig",
            ],
        ),
        "artifacts": pick_ns_entities("artifacts"),
        "minecraft_hostiles": pick_ns_entities(
            "minecraft",
            exact=[
                "minecraft:zombie", "minecraft:skeleton", "minecraft:creeper", "minecraft:spider",
                "minecraft:enderman", "minecraft:witch", "minecraft:pillager", "minecraft:vindicator",
                "minecraft:evoker", "minecraft:ravager", "minecraft:breeze", "minecraft:bogged",
                "minecraft:elder_guardian", "minecraft:wither_skeleton", "minecraft:blaze", "minecraft:piglin_brute",
            ],
        ),
    },
    "structures": {
        "cataclysm": pick_ns_structs("cataclysm"),
        "mowziesmobs": pick_ns_structs("mowziesmobs"),
        "aquamirae": pick_ns_structs("aquamirae"),
        "betterdungeons": pick_ns_structs("betterdungeons"),
        "betterstrongholds": pick_ns_structs("betterstrongholds"),
        "bettermineshafts": pick_ns_structs("bettermineshafts"),
        "explorify": pick_ns_structs("explorify"),
        "dungeons_arise": pick_ns_structs("dungeons_arise"),
        "nova_structures_sample": [s for s in INDEX["structures"] if s.startswith("nova_structures:") and not any(k in s for k in ("_ruin", "desert_"))][:50],
        "nova_structures_all_count": len([s for s in INDEX["structures"] if s.startswith("nova_structures:")]),
        "nova_structures_highlights": [
            s for s in INDEX["structures"]
            if s in (
                "nova_structures:tavern_oak", "nova_structures:tavern_spruce", "nova_structures:illager_manor",
                "nova_structures:illager_hideout", "nova_structures:lone_citadel", "nova_structures:toxic_lair",
                "nova_structures:creeping_crypt", "nova_structures:trident_trial_monument", "nova_structures:badlands_miner_outpost",
                "nova_structures:nether_keep", "nova_structures:piglin_donjon", "nova_structures:end_castle",
                "nova_structures:firewatch_tower_forest", "nova_structures:hamlet", "nova_structures:shrine",
                "nova_structures:undead_crypt", "nova_structures:conduit_ruin",
            )
        ],
        "minecraft": [s for s in INDEX["structures"] if s in ("minecraft:trial_chambers", "minecraft:monument", "minecraft:mansion", "minecraft:ancient_city", "minecraft:stronghold", "minecraft:pillager_outpost", "minecraft:desert_pyramid", "minecraft:jungle_pyramid")],
        "structure_tags": [t for t in sorted(ALL_STRUCT_TAGS) if any(k in t for k in ("cataclysm", "better", "nova_structures", "village", "eye_of_ender", "on_ocean", "on_woodland", "illager", "tavern"))][:35],
    },
    "advancements": {
        "cataclysm": pick_ns_advs("cataclysm"),
        "mowziesmobs": pick_ns_advs("mowziesmobs"),
        "aquamirae": pick_ns_advs("aquamirae"),
        "mutantmonsters": pick_ns_advs("mutantmonsters"),
        "artifacts": pick_ns_advs("artifacts"),
        "betterdungeons": pick_ns_advs("betterdungeons"),
        "dungeons_arise_sample": pick_ns_advs("dungeons_arise", limit=25),
        "nova_structures_sample": pick_ns_advs("nova_structures", limit=25),
    },
}
write_ref("registry_ch36.json", ch36)

# ---------------------------------------------------------------------------
# 3. registry_ch4.json — Ch.4 Dual-Track Magic: Iron's Spells × Ars Nouveau
# ---------------------------------------------------------------------------
ch4_vanilla_items = [
    "minecraft:enchanting_table", "minecraft:bookshelf", "minecraft:lectern", "minecraft:anvil",
    "minecraft:brewing_stand", "minecraft:cauldron", "minecraft:blaze_rod", "minecraft:blaze_powder",
    "minecraft:lapis_lazuli", "minecraft:amethyst_shard", "minecraft:amethyst_block", "minecraft:emerald",
    "minecraft:gold_ingot", "minecraft:diamond", "minecraft:nether_wart", "minecraft:ghast_tear",
    "minecraft:ender_pearl", "minecraft:phantom_membrane", "minecraft:ink_sac", "minecraft:glow_ink_sac",
    "minecraft:feather", "minecraft:paper", "minecraft:book", "minecraft:experience_bottle",
    "minecraft:glass_bottle", "minecraft:dragon_breath", "minecraft:crying_obsidian", "minecraft:echo_shard",
]

ch4 = {
    "chapter_scope": "Ch.4 雙軌魔法：奧術 (Iron's Spells) × 魔藝 (Ars Nouveau)",
    "notes": {
        "curios": "Spellbooks, rings, necklaces, and charms equip into Curios slots.",
        "irons_pocket_dim": "irons_spellbooks:pocket_dimension is a real registered dimension in 3.16.5!",
        "ars_glyphs": "Ars Nouveau registers many glyph_* items; pick iconic progression stations, spellbooks, armor, rituals, and source blocks.",
    },
    "items": {
        "irons_spellbooks_stations_books": pick_ns_items(
            "irons_spellbooks",
            include=["spell_book", "scroll", "inscription_table", "arcane_anvil", "alchemist_cauldron", "pedestal", "lectern", "bookshelf", "brazier", "portal", "focus", "staff", "wand", "ink", "arcane_essence", "cinder_essence", "blank_rune", "_rune", "upgrade_orb", "dragonskin", "mithril", "pyrium", "hogskin", "ruined_book", "ancient_knowledge", "shriving_stone", "energized_core", "frozen_bone", "blood_vial", "lightning_bottle", "divine_pearl", "weapon_parts", "eldritch_manuscript", "magic_cloth", "mana_ring", "cast_time", "cooldown", "concentration", "amulet", "ring", "wandering_magician", "pumpkin", "pyromancer", "cryomancer", "electromancer", "cultist", "plagued", "priest", "shadowwalker", "archevoker", "netherite_mage", "paladin"],
            exclude=("spawn_egg", "music_disc", "slab", "stairs", "wall", "tile", "bricks", "_boots", "_leggings", "_chestplate", "_helmet"),
            limit=120,
        ),
        "irons_spellbooks_armor_examples": pick_ns_items(
            "irons_spellbooks",
            include=["wandering_magician_helmet", "wandering_magician_chestplate", "pyromancer_helmet", "pyromancer_chestplate", "cryomancer_helmet", "cryomancer_chestplate", "electromancer_helmet", "electromancer_chestplate", "archevoker_helmet", "archevoker_chestplate", "priest_helmet", "priest_chestplate", "plagued_helmet", "plagued_chestplate", "cultist_helmet", "cultist_chestplate", "shadowwalker_helmet", "shadowwalker_chestplate", "netherite_mage_helmet", "netherite_mage_chestplate", "netherite_mage_leggings", "netherite_mage_boots", "paladin_chestplate"],
            limit=40,
        ),
        "ars_nouveau_core": pick_ns_items(
            "ars_nouveau",
            include=["spell_book", "worn_notebook", "scribes_table", "imbuement_chamber", "enchanting_apparatus", "arcane_core", "arcane_pedestal", "agrarian_sourcelink", "volcanic_sourcelink", "alchemical_sourcelink", "mycelial_sourcelink", "vitalic_sourcelink", "source_jar", "source_gem", "source_berry", "relay", "alteration_table", "ritual_brazier", "mob_jar", "dominion_wand", "dowsing_rod", "warp_scroll", "stable_warp_scroll", "spell_parchment", "spell_turret", "spell_prism", "arcane_stone", "magebloom", "manipulator", "abjuration_essence", "air_essence", "conjuration_essence", "earth_essence", "fire_essence", "manipulation_essence", "water_essence", "wilden_", "starbuncle_charm", "whirlisprig_charm", "drygmy_charm", "wixie_charm", "bookwyrm_charm", "amethyst_golem_charm", "enchanters_sword", "enchanters_mirror", "enchanters_shield", "spell_bow", "spell_crossbow", "wand", "jar_of_light", "void_jar", "ring_of_lesser_discount", "ring_of_greater_discount", "amulet_of_mana", "belt_of_", "sorcerer", "arcanist", "battlemage", "archmage", "sourceberry", "blank_parchment", "experience_gem", "greater_experience_gem", "den_map"],
            exclude=("glyph_", "spawn_egg", "music_disc", "slab", "stairs", "wall", "log", "leaves", "planks", "sapling", "door", "trapdoor", "fence", "button", "pressure_plate", "pod", "brick", "mosaic"),
            limit=120,
        ),
        "ars_nouveau_glyph_samples": pick_ns_items(
            "ars_nouveau",
            include=["glyph_projectile", "glyph_touch", "glyph_self", "glyph_harm", "glyph_heal", "glyph_break", "glyph_leap", "glyph_launch", "glyph_blink", "glyph_ignite", "glyph_freeze", "glyph_lightning", "glyph_light", "glyph_amplify", "glyph_aoe", "glyph_accelerate", "glyph_split", "glyph_pierce", "glyph_craft", "glyph_smelt", "glyph_harvest", "glyph_phantom_block", "glyph_fangs", "glyph_orbit", "glyph_underfoot"],
            limit=40,
        ),
        "ars_nouveau_rituals": pick_ns_items("ars_nouveau", include=["ritual_"], limit=30),
        "minecraft_magic": pick_exact_items(ch4_vanilla_items),
    },
    "entities": {
        "irons_spellbooks_key": pick_ns_entities(
            "irons_spellbooks",
            exact=[
                "irons_spellbooks:dead_king", "irons_spellbooks:pyromancer", "irons_spellbooks:cryomancer",
                "irons_spellbooks:archevoker", "irons_spellbooks:necromancer", "irons_spellbooks:priest",
                "irons_spellbooks:citadel_keeper", "irons_spellbooks:apothecarist", "irons_spellbooks:cultist",
                "irons_spellbooks:magehunter_vindicator", "irons_spellbooks:ice_spider",
            ],
        ),
        "ars_nouveau_key": pick_ns_entities(
            "ars_nouveau",
            exact=[
                "ars_nouveau:wilden_boss", "ars_nouveau:wilden_guardian", "ars_nouveau:wilden_hunter",
                "ars_nouveau:wilden_stalker", "ars_nouveau:starbuncle", "ars_nouveau:whirlisprig",
                "ars_nouveau:drygmy", "ars_nouveau:wixie", "ars_nouveau:bookwyrm", "ars_nouveau:amethyst_golem",
                "ars_nouveau:gift_starby", "ars_nouveau:alakarkinos",
            ],
        ),
    },
    "structures": {
        "irons_spellbooks": pick_ns_structs("irons_spellbooks"),
        "ars_nouveau": pick_ns_structs("ars_nouveau"),
    },
    "advancements": {
        "irons_spellbooks": pick_ns_advs("irons_spellbooks"),
        "ars_nouveau": pick_ns_advs("ars_nouveau"),
    },
    "dimensions": [d for d in sorted(ALL_DIMS) if d in ("irons_spellbooks:pocket_dimension", "minecraft:overworld")],
}
write_ref("registry_ch4.json", ch4)

# ---------------------------------------------------------------------------
# 4. registry_ch5.json — Ch.5 Lightweight Tech (Create + CEI + Jetpack) & Smart Storage
# ---------------------------------------------------------------------------
ch5_vanilla_items = [
    "minecraft:chest", "minecraft:trapped_chest", "minecraft:barrel", "minecraft:hopper",
    "minecraft:shulker_box", "minecraft:ender_chest", "minecraft:iron_ingot", "minecraft:gold_ingot",
    "minecraft:copper_ingot", "minecraft:netherite_ingot", "minecraft:diamond", "minecraft:emerald",
    "minecraft:redstone", "minecraft:quartz", "minecraft:glowstone_dust", "minecraft:andesite",
    "minecraft:oak_planks", "minecraft:cobblestone", "minecraft:obsidian", "minecraft:glass",
    "minecraft:leather", "minecraft:string", "minecraft:coal", "minecraft:charcoal", "minecraft:lava_bucket",
    "minecraft:water_bucket", "minecraft:blaze_rod", "minecraft:slime_ball", "minecraft:experience_bottle",
    "minecraft:anvil", "minecraft:enchanting_table", "minecraft:bookshelf", "minecraft:crafting_table",
    "minecraft:piston", "minecraft:comparator", "minecraft:repeater", "minecraft:observer", "minecraft:dropper",
]

ch5 = {
    "chapter_scope": "Ch.5 輕量機械與智慧倉儲 (Create / CEI / Jetpack / Sophisticated / Tom's Storage)",
    "notes": {
        "create_version": "Create 6.0.10 (MC 1.21.1) includes Post-Production / Logistics (Packager, Stock Link, Stock Ticker, Frogport, Chain Conveyor, Factory Gauge, Cardboard).",
        "cei_version": "Create: Enchantment Industry 2.4.2 uses Create: Dragons Plus (create_dragons_plus) as library/items.",
        "sophisticatedstorage_note": "Storage Connectors are wood-typed? Wait — check the exact IDs listed below (e.g., controller, storage_io, storage_link, basic_tier_upgrade)!",
        "toms_storage_note": "Core wireless storage hub: inventory_connector, storage_terminal, crafting_terminal, wireless_terminal, adv_wireless_terminal.",
    },
    "items": {
        "create_kinetics_machines": pick_ns_items(
            "create",
            include=[
                "andesite_alloy", "shaft", "cogwheel", "large_cogwheel", "gearbox", "clutch", "gearshift",
                "water_wheel", "large_water_wheel", "windmill_bearing", "sail_frame", "white_sail",
                "hand_crank", "steam_engine", "fluid_tank", "mechanical_press", "depot", "basin",
                "mechanical_mixer", "whisk", "blaze_burner", "empty_blaze_burner", "millstone",
                "crushing_wheel", "mechanical_saw", "mechanical_drill", "mechanical_harvester",
                "mechanical_plough", "mechanical_crafter", "deployer", "brass_hand", "mechanical_arm",
                "mechanical_bearing", "mechanical_piston", "gantry_carriage", "mechanical_roller",
                "belt_connector", "chute", "smart_chute", "andesite_funnel", "brass_funnel",
                "andesite_tunnel", "brass_tunnel", "wrench", "goggles", "super_glue", "blueprint",
                "encased_fan", "fluid_pipe", "mechanical_pump", "spout", "item_drain", "hose_pulley",
                "item_vault", "rotation_speed_controller", "speedometer", "stressometer",
                "iron_sheet", "golden_sheet", "copper_sheet", "brass_sheet", "brass_ingot", "zinc_ingot",
                "raw_zinc", "electron_tube", "polished_rose_quartz", "precision_mechanism",
                "sturdy_sheet", "brass_casing", "andesite_casing", "copper_casing", "railway_casing",
                "track", "train_casing", "controls", "schedule", "potato_cannon", "extendo_grip",
                "copper_backtank", "netherite_backtank", "copper_diving_helmet", "diving_boots",
                "cardboard", "packager", "repackager", "frogport", "chain_conveyor", "stock_link",
                "stock_ticker", "factory_gauge", "postbox", "clipboard", "linked_controller",
                "crafter_slot_cover", "filter", "attribute_filter", "experience_nugget",
                "blaze_cake", "cinder_flour", "sand_paper", "dough", "sweet_roll", "builders_tea",
            ],
            exclude=("vertical_slab", "oxidized", "weathered", "exposed", "waxed", "crushed_raw", "ore", "blueprint_and_quill", "copper_diving_boots", "netherite_diving_boots", "filter_pack", "window"),
            limit=220,
        ),
        "create_enchantment_industry": pick_ns_items("create_enchantment_industry", limit=40),
        "create_dragons_plus_key": pick_ns_items(
            "create_dragons_plus",
            include=["fluid_hatch", "blaze_upgrade", "dragon_breath", "experience", "hatch", "dye"],
            limit=30,
        ),
        "create_jetpack": pick_ns_items("create_jetpack"),
        "sophisticatedbackpacks_core": pick_ns_items(
            "sophisticatedbackpacks",
            include=[
                "backpack", "upgrade_base", "pickup_upgrade", "filter_upgrade", "magnet_upgrade",
                "feeding_upgrade", "compacting_upgrade", "void_upgrade", "restock_upgrade",
                "deposit_upgrade", "refill_upgrade", "inception_upgrade", "everlasting_upgrade",
                "smelting_upgrade", "smoking_upgrade", "blasting_upgrade", "crafting_upgrade",
                "stonecutter_upgrade", "stack_upgrade", "tool_swapper", "tank_upgrade", "battery_upgrade",
                "pump_upgrade", "xp_pump_upgrade", "jukebox_upgrade", "alchemy_upgrade", "anvil_upgrade",
            ],
            exclude=("advanced_jukebox", "auto_blasting", "auto_smoking", "auto_smelting"),
            limit=70,
        ),
        "sophisticatedstorage_core": pick_ns_items(
            "sophisticatedstorage",
            include=[
                "controller", "storage_link", "storage_io", "storage_input", "storage_output",
                "packing_tape", "paintbrush", "storage_tool", "basic_tier_upgrade",
                "basic_to_", "copper_to_", "iron_to_", "gold_to_", "diamond_to_",
                "limited_barrel", "shulker_box", "chest", "barrel", "upgrade_base",
                "pickup_upgrade", "magnet_upgrade", "filter_upgrade", "compacting_upgrade",
                "void_upgrade", "stack_upgrade", "hopper_upgrade", "compression_upgrade",
                "smelting_upgrade", "crafting_upgrade", "debug_tool", "copper_chest", "iron_chest",
                "gold_chest", "diamond_chest", "netherite_chest",
            ],
            exclude=("oak_", "spruce_", "birch_", "jungle_", "acacia_", "dark_oak_", "mangrove_", "cherry_", "bamboo_", "crimson_", "warped_"),
            limit=75,
        ),
        "toms_storage": pick_ns_items("toms_storage", limit=30),
        "minecraft_tech": pick_exact_items(ch5_vanilla_items),
    },
    "advancements": {
        "create_key": [
            fmt_adv(a) for a in sorted(ALL_ADVS)
            if a.startswith("create:") and any(k in a for k in (
                "root", "andesite_alloy", "water_wheel", "belt", "mechanical_press", "mechanical_mixer",
                "blaze_burner", "windmill", "brass", "precision_mechanism", "crushing_wheel",
                "steam_engine", "mechanical_crafter", "deployer", "mechanical_arm", "backtank",
                "diving", "potato_cannon", "extendo_grip", "train", "track", "hose_pulley",
                "spout", "chain_conveyor", "stock_ticker", "packager", "frogport", "cardboard",
                "factory_gauge", "super_glue", "wrench", "encased_fan", "item_vault", "rotation_speed",
            ))
        ][:45],
        "create_enchantment_industry": pick_ns_advs("create_enchantment_industry"),
        "toms_storage": pick_ns_advs("toms_storage"),
    },
}
write_ref("registry_ch5.json", ch5)

# ---------------------------------------------------------------------------
# 5. registry_ch78.json — Ch.7 Dimensions (Nether, End, Aether, Otherside) & Ch.8 Endgame
# ---------------------------------------------------------------------------
ch78_vanilla_items = [
    "minecraft:obsidian", "minecraft:crying_obsidian", "minecraft:flint_and_steel", "minecraft:glowstone",
    "minecraft:glowstone_dust", "minecraft:netherrack", "minecraft:nether_quartz_ore", "minecraft:quartz",
    "minecraft:nether_brick", "minecraft:nether_wart", "minecraft:soul_sand", "minecraft:soul_soil",
    "minecraft:magma_cream", "minecraft:ghast_tear", "minecraft:blaze_rod", "minecraft:blaze_powder",
    "minecraft:ancient_debris", "minecraft:netherite_scrap", "minecraft:netherite_ingot",
    "minecraft:netherite_upgrade_smithing_template", "minecraft:wither_skeleton_skull", "minecraft:nether_star",
    "minecraft:beacon", "minecraft:respawn_anchor", "minecraft:lodestone", "minecraft:gold_ingot",
    "minecraft:golden_boots", "minecraft:warped_fungus_on_a_stick", "minecraft:strider_spawn_egg",
    "minecraft:ender_pearl", "minecraft:ender_eye", "minecraft:end_stone", "minecraft:end_crystal",
    "minecraft:dragon_head", "minecraft:dragon_egg", "minecraft:dragon_breath", "minecraft:elytra",
    "minecraft:firework_rocket", "minecraft:shulker_shell", "minecraft:shulker_box",
    "minecraft:chorus_fruit", "minecraft:popped_chorus_fruit", "minecraft:purpur_block",
    "minecraft:echo_shard", "minecraft:recovery_compass", "minecraft:sculk", "minecraft:sculk_catalyst",
    "minecraft:sculk_sensor", "minecraft:calibrated_sculk_sensor", "minecraft:sculk_shrieker",
    "minecraft:music_disc_otherside", "minecraft:music_disc_5", "minecraft:totem_of_undying",
    "minecraft:enchanted_golden_apple", "minecraft:netherite_sword", "minecraft:netherite_pickaxe",
    "minecraft:netherite_helmet", "minecraft:netherite_chestplate", "minecraft:netherite_leggings", "minecraft:netherite_boots",
    "minecraft:conduit", "minecraft:heart_of_the_sea", "minecraft:nautilus_shell", "minecraft:trident",
    "minecraft:mace", "minecraft:heavy_core", "minecraft:end_rod", "minecraft:water_bucket",
    "minecraft:emerald_block", "minecraft:diamond_block", "minecraft:gold_block", "minecraft:iron_block",
    "minecraft:netherite_block", "minecraft:cake",
]

ch78 = {
    "chapter_scope": "Ch.7 異界維度遠征 (Nether / End / Aether / Otherside / Nullscape) & Ch.8 終局榮耀",
    "dimensions": sorted(ALL_DIMS),
    "dimension_types": INDEX["dimension_types"],
    "items": {
        "aether_key": pick_ns_items(
            "aether",
            include=[
                "aether_portal_frame", "altar", "freezer", "incubator", "ambrosium", "zanite",
                "gravitite", "skyroot_pickaxe", "holystone_pickaxe", "skyroot_sword", "holystone_sword",
                "valkyrie_", "phoenix_", "neptune_", "obsidian_helmet", "obsidian_chestplate",
                "obsidian_leggings", "obsidian_boots", "obsidian_gloves", "sentry_boots", "cloud_staff",
                "hammer_of_kingbdogz", "vampire_blade", "flaming_sword", "holy_sword", "lightning_sword",
                "pig_slayer", "candy_cane_sword", "bronze_dungeon_key", "silver_dungeon_key", "gold_dungeon_key",
                "cold_parachute", "golden_parachute", "blue_berry", "enchanted_berry", "white_apple",
                "healing_stone", "gingerbread_man", "golden_amber", "aechor_petal", "swet_ball",
                "golden_feather", "regeneration_stone", "iron_bubble", "shield_of_repulsion", "ice_ring",
                "ice_pendant", "golden_ring", "golden_pendant", "zanite_ring", "zanite_pendant",
                "invisibility_cloak", "agility_cape", "moa_egg", "blue_moa_egg", "white_moa_egg", "black_moa_egg",
                "sun_altar", "life_shard", "icestone", "book_of_lore", "nature_staff", "repulsion",
                "skyroot_bucket", "aercloud", "aether_dirt", "holystone", "quicksoil", "golden_oak_log",
            ],
            exclude=("spawn_egg", "wall_", "slab", "stairs", "fence", "door", "trapdoor", "button", "pressure_plate", "pillar", "carved", "angelic", "hellfire", "mossy", "bricks", "cape", "gloves", "ring_old", "zanite_gemstone_ore", "gravitite_ore", "ambrosium_ore", "aether_dirt_path", "decorated_holiday", "holiday_", "aercloud_", "_trim"),
            limit=220,
        ),
        "deeperdarker_key": pick_ns_items(
            "deeperdarker",
            include=[
                "heart_of_the_deep", "reinforced_echo_shard", "warden_", "soul_elytra", "soul_dust",
                "soul_crystal", "sonorous_staff", "sculk_transmitter", "resonarium", "grime_ball",
                "grime_brick", "ancient_vase", "bloom_berries", "ice_lily", "gloom_slate",
                "gloomy_cactus", "gloom_geyser", "echo_log", "bloom_log", "crystallized_amber",
                "sculk_bone", "sculk_jaw", "sculk_snapper", "sludge_ball", "angler_fish",
                "smithing_template", "key", "portal", "sculk_stone", "cobbled_sculk_stone",
            ],
            exclude=("spawn_egg", "slab", "stairs", "wall", "fence", "door", "trapdoor", "button", "pressure_plate", "sign", "boat", "ore", "planks", "stem", "hyphae", "stripped", "log", "leaves", "sapling", "cactus"),
            limit=160,
        ),
        "minecraft_nether_end_endgame": pick_exact_items(list(dict.fromkeys(ch78_vanilla_items))),
    },
    "entities": {
        "aether_key": pick_ns_entities(
            "aether",
            exact=[
                "aether:slider", "aether:valkyrie_queen", "aether:sun_spirit",
                "aether:valkyrie", "aether:sentry", "aether:mimic", "aether:cockatrice",
                "aether:zephyr", "aether:aechor_plant", "aether:blue_swet", "aether:golden_swet",
                "aether:fire_minion", "aether:moa", "aether:aerbunny", "aether:flying_cow",
                "aether:phyg", "aether:sheepuff", "aether:aerwhale",
            ],
        ),
        "deeperdarker_key": pick_ns_entities(
            "deeperdarker",
            exact=[
                "deeperdarker:stalker", "deeperdarker:shattered", "deeperdarker:shriek_worm",
                "deeperdarker:sculk_snapper", "deeperdarker:sculk_centipede", "deeperdarker:sculk_leech",
                "deeperdarker:sludge", "deeperdarker:angler_fish",
            ],
        ),
        "minecraft_bosses_dims": pick_ns_entities(
            "minecraft",
            exact=[
                "minecraft:blaze", "minecraft:ghast", "minecraft:wither_skeleton", "minecraft:magma_cube",
                "minecraft:piglin", "minecraft:piglin_brute", "minecraft:hoglin", "minecraft:strider",
                "minecraft:wither", "minecraft:enderman", "minecraft:shulker", "minecraft:ender_dragon",
                "minecraft:warden", "minecraft:elder_guardian",
            ],
        ),
    },
    "structures": {
        "aether": pick_ns_structs("aether"),
        "deeperdarker": pick_ns_structs("deeperdarker"),
        "betterfortresses": pick_ns_structs("betterfortresses"),
        "betterstrongholds": pick_ns_structs("betterstrongholds"),
        "nullscape": pick_ns_structs("nullscape"),
        "minecraft_nether_end_deep": [s for s in INDEX["structures"] if s in (
            "minecraft:fortress", "minecraft:bastion_remnant", "minecraft:stronghold",
            "minecraft:end_city", "minecraft:ancient_city", "minecraft:nether_fossil", "minecraft:ruined_portal_nether",
        )],
        "nova_nether_end": [s for s in INDEX["structures"] if s.startswith("nova_structures:") and any(k in s for k in ("nether_", "piglin_", "end_", "bastion"))],
    },
    "biomes": {
        "aether": [fmt_biome(b) for b in INDEX["biomes"] if b.startswith("aether:")],
        "deeperdarker": [fmt_biome(b) for b in INDEX["biomes"] if b.startswith("deeperdarker:")],
        "nullscape": [fmt_biome(b) for b in INDEX["biomes"] if b.startswith("nullscape:")],
        "minecraft_nether_end_deep": [fmt_biome(b) for b in INDEX["biomes"] if b in (
            "minecraft:nether_wastes", "minecraft:crimson_forest", "minecraft:warped_forest",
            "minecraft:soul_sand_valley", "minecraft:basalt_deltas",
            "minecraft:the_end", "minecraft:end_highlands", "minecraft:end_midlands",
            "minecraft:deep_dark",
        )],
    },
    "advancements": {
        "aether": pick_ns_advs("aether"),
        "deeperdarker": pick_ns_advs("deeperdarker"),
        "nullscape": pick_ns_advs("nullscape"),
        "minecraft_nether": [fmt_adv(a) for a in sorted(ALL_ADVS) if a.startswith("minecraft:nether/")],
        "minecraft_end": [fmt_adv(a) for a in sorted(ALL_ADVS) if a.startswith("minecraft:end/")],
        "minecraft_deep_dark": [fmt_adv(a) for a in sorted(ALL_ADVS) if a in ("minecraft:adventure/avoid_vibration", "minecraft:adventure/kill_mob_near_sculk_catalyst")],
    },
}
write_ref("registry_ch78.json", ch78)

# Quick verification summary
print("\nCross-check: all IDs passed assertions against registry_index.json!")
