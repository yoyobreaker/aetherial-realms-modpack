#!/usr/bin/env python3
"""Deterministic generator and validator for Aetherial Realms v1.1.0 Chapters 7 & 8."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

BASE_DIR = Path("/home/antigravity/mc-modpack")
BUILD_DIR = BASE_DIR / "quests_build"
OUT_ROOT = BASE_DIR / "quests_src" / "heracles" / "quests"

CH7_FOLDER = "ch7dimensions"
CH7_GROUP = "7. 異界維度遠征"
CH8_FOLDER = "ch8endgame"
CH8_GROUP = "8. 終局榮耀：世界征服者"

BG_PREFIX = "heracles:textures/gui/quest_backgrounds/"
VALID_BACKGROUNDS = {
    f"{BG_PREFIX}default.png",
    f"{BG_PREFIX}rounded_squares.png",
    f"{BG_PREFIX}circles.png",
    f"{BG_PREFIX}diamonds.png",
    f"{BG_PREFIX}hexagons.png",
    f"{BG_PREFIX}gears.png",
    f"{BG_PREFIX}pentagons.png",
    f"{BG_PREFIX}octagons.png",
    f"{BG_PREFIX}hearts.png",
}

RESERVED_EXTERNAL_CH1_CH6 = {
    "ch1netherprep",
    "ch2coopfeast",
    "ch3fullygeared",
    "ch4ironsmaster",
    "ch4arsmaster",
    "ch5storagehub",
    "ch5createmaster",
    "ch6cataclysmconquest",
}

RESERVED_CH7 = {
    "ch7aethersunspirit",
    "ch7othersidewarden",
}

ALL_RESERVED = RESERVED_EXTERNAL_CH1_CH6 | RESERVED_CH7
ID_PATTERN = re.compile(r"^[a-z0-9]+$")


def icon_obj(item_id: str, count: int = 1) -> dict:
    return {
        "type": "heracles:item",
        "item": {
            "id": item_id,
            "count": count,
        },
    }


def item_task(title: str, item_id: str, amount: int = 1) -> dict:
    return {
        "type": "heracles:item",
        "title": title,
        "icon": icon_obj(item_id),
        "item": item_id,
        "amount": amount,
        "collection": "AUTOMATIC",
    }


def kill_task(title: str, entity_id: str, icon_item_id: str, amount: int = 1) -> dict:
    return {
        "type": "heracles:kill_entity",
        "title": title,
        "icon": icon_obj(icon_item_id),
        "entity": {
            "type": entity_id,
        },
        "amount": amount,
    }


def dim_task(title: str, dim_id: str, icon_item_id: str) -> dict:
    return {
        "type": "heracles:changed_dimension",
        "title": title,
        "icon": icon_obj(icon_item_id),
        "to": dim_id,
    }


def struct_task(title: str, structure_id: str, icon_item_id: str) -> dict:
    return {
        "type": "heracles:structure",
        "title": title,
        "icon": icon_obj(icon_item_id),
        "structures": structure_id,
    }


def check_task(title: str, icon_item_id: str) -> dict:
    return {
        "type": "heracles:check",
        "title": title,
        "icon": icon_obj(icon_item_id),
    }


def xp_reward(amount: int, xp_type: str = "LEVEL") -> dict:
    return {
        "type": "heracles:xp",
        "xptype": xp_type,
        "amount": amount,
    }


def item_reward(item_id: str, count: int = 1, title: str | None = None) -> dict:
    reward: dict = {
        "type": "heracles:item",
        "item": {
            "id": item_id,
            "count": count,
        },
    }
    if title:
        reward["title"] = title
    return reward


def selectable_reward(title: str, options: dict[str, tuple[str, int]], amount: int = 1) -> dict:
    return {
        "type": "heracles:selectable",
        "title": title,
        "amount": amount,
        "rewards": {
            key: item_reward(item_id, count)
            for key, (item_id, count) in options.items()
        },
    }


def sync_reward(quest_id: str) -> dict:
    return {
        "type": "heracles:command",
        "title": "同步附近隊友進度 (64格)",
        "icon": icon_obj("minecraft:bell"),
        "command": f"heracles complete {quest_id} @a[distance=..64]",
    }


def make_quest(
    *,
    qid: str,
    group: str,
    pos: tuple[int, int],
    deps: list[str],
    title: str,
    subtitle: str,
    description: list[str],
    icon: str,
    bg: str,
    tasks: dict,
    rewards: dict,
) -> dict:
    return {
        "dependencies": deps,
        "tasks": tasks,
        "rewards": rewards,
        "display": {
            "title": title,
            "subtitle": subtitle,
            "description": description,
            "icon": icon_obj(icon),
            "icon_background": f"{BG_PREFIX}{bg}",
            "groups": {
                group: {
                    "position": [pos[0], pos[1]],
                }
            },
        },
        "settings": {
            "individual_progress": False,
            "hidden": "LOCKED",
            "unlockNotification": True,
            "showDependencyArrow": True,
            "repeatable": False,
            "autoClaimRewards": False,
        },
    }


def build_ch7() -> dict[str, dict]:
    g = CH7_GROUP
    quests: dict[str, dict] = {}

    # Main Trunk (1)
    quests["ch7netherportal"] = make_quest(
        qid="ch7netherportal",
        group=g,
        pos=(-192, 0),
        deps=[],
        title="踏入熾熱地獄",
        subtitle="點燃黑曜石傳送門，開啟三大異界遠征。",
        description=[
            "用黑曜石搭出地獄傳送門並以打火石點燃，正式跨出主世界。",
            "",
            "小提示：記得穿上一件黃金裝備（例如黃金靴子）避免豬布林主動攻擊！",
            "地獄取得之「螢光石」可開啟上方天境線；要塞「烈焰桿」可推進終界線；深入地底則能挑戰下方伏守者與彼端線。",
        ],
        icon="minecraft:obsidian",
        bg="circles.png",
        tasks={
            "enter_nether": dim_task("進入地獄 (minecraft:the_nether)", "minecraft:the_nether", "minecraft:obsidian"),
        },
        rewards={
            "xp": xp_reward(4),
            "pack": selectable_reward(
                "地獄遠征補給包",
                {
                    "gold_boots": ("minecraft:golden_boots", 1),
                    "glowstone": ("minecraft:glowstone", 8),
                    "obsidian": ("minecraft:obsidian", 8),
                },
            ),
            "sync_nearby": sync_reward("ch7netherportal"),
        },
    )

    # Branch 1: Nether & End (4 more -> total 5 with trunk)
    quests["ch7netherfortress"] = make_quest(
        qid="ch7netherfortress",
        group=g,
        pos=(-128, 0),
        deps=["ch7netherportal"],
        title="征服強化地獄要塞",
        subtitle="探索 YUNG's 全面重製的宏偉地獄要塞。",
        description=[
            "在地獄尋找並踏入 YUNG's Better Nether Fortresses 的強化地獄要塞 (betterfortresses:fortress)。",
            "",
            "要塞中可收集烈焰桿、地獄疙瘩與凋零骷髏頭顱，是釀造藥水、開啟終界與召喚凋零怪的關鍵據點。",
            "沿途若看到 nova_structures 的地獄據點或豬布林堡壘，也別忘了順手尋寶！",
        ],
        icon="minecraft:nether_brick",
        bg="pentagons.png",
        tasks={
            "fortress": struct_task("造訪強化地獄要塞", "betterfortresses:fortress", "minecraft:nether_brick"),
        },
        rewards={
            "xp": xp_reward(5),
            "pack": selectable_reward(
                "要塞戰備補給包",
                {
                    "blaze_rod": ("minecraft:blaze_rod", 4),
                    "wither_skull": ("minecraft:wither_skeleton_skull", 1),
                    "nether_wart": ("minecraft:nether_wart", 12),
                },
            ),
            "sync_nearby": sync_reward("ch7netherfortress"),
        },
    )

    quests["ch7blazewither"] = make_quest(
        qid="ch7blazewither",
        group=g,
        pos=(-64, -52),
        deps=["ch7netherfortress"],
        title="烈焰與凋零之威",
        subtitle="肅清烈焰使者，擊敗三頭魔神「凋零怪」。",
        description=[
            "在要塞中獵殺烈焰使者，並收集 3 顆凋零骷髏頭顱與 4 個靈魂砂擺出 T 字陣召喚「凋零怪」。",
            "",
            "建議在寬敞地底隧道或黑曜石空間與隊友合力迎戰，記得準備奶桶解除凋零效果！",
            "掉落的「地獄之星」可用來合成烽火台，也是第 8 章「奇珍神兵收藏家」的重要信物。",
        ],
        icon="minecraft:nether_star",
        bg="octagons.png",
        tasks={
            "kill_blaze": kill_task("擊殺烈焰使者 ×5", "minecraft:blaze", "minecraft:blaze_rod", 5),
            "kill_wither": kill_task("擊敗凋零怪 ×1", "minecraft:wither", "minecraft:wither_skeleton_skull", 1),
        },
        rewards={
            "xp": xp_reward(10),
            "xp_bottles": item_reward("minecraft:experience_bottle", 24),
            "pack": selectable_reward(
                "地獄星光獎賞包",
                {
                    "netherite": ("minecraft:netherite_ingot", 2),
                    "skulls": ("minecraft:wither_skeleton_skull", 2),
                    "gapple": ("minecraft:enchanted_golden_apple", 1),
                },
            ),
            "sync_nearby": sync_reward("ch7blazewither"),
        },
    )

    quests["ch7enterend"] = make_quest(
        qid="ch7enterend",
        group=g,
        pos=(-64, 0),
        deps=["ch7netherfortress"],
        title="跨入終界裂隙",
        subtitle="追隨終界之眼找到要塞，踏入虛空浮島。",
        description=[
            "用烈焰粉與終界珍珠合成終界之眼，追尋 YUNG's 強化終界要塞 (betterstrongholds:stronghold) 內的傳送門房間。",
            "",
            "跨入終界前務必帶齊弓箭、墊高用方塊、水桶、慢落藥水與備用床（或重生點設於傳送門旁）。",
        ],
        icon="minecraft:ender_eye",
        bg="circles.png",
        tasks={
            "enter_end": dim_task("進入終界 (minecraft:the_end)", "minecraft:the_end", "minecraft:ender_eye"),
        },
        rewards={
            "xp": xp_reward(6),
            "pack": selectable_reward(
                "屠龍準備補給包",
                {
                    "pearls": ("minecraft:ender_pearl", 16),
                    "gapple": ("minecraft:golden_apple", 4),
                    "bottles": ("minecraft:experience_bottle", 16),
                },
            ),
            "sync_nearby": sync_reward("ch7enterend"),
        },
    )

    quests["ch7enderdragon"] = make_quest(
        qid="ch7enderdragon",
        group=g,
        pos=(0, 0),
        deps=["ch7enterend"],
        title="屠龍者與鞘翅遠征",
        subtitle="解放終界，征服 Nullscape 異星外島並奪取鞘翅。",
        description=[
            "破壞黑曜石柱上的終界水晶，與隊友合力擊敗「終界龍」，解放終界主島！",
            "",
            "接著穿過折躍門探索由 Nullscape 強化重塑的外島群系（Crystal Peaks、Shadowlands、Void Barrens），",
            "尋找終界城或 nova_structures 的終界城堡／終界船，取得夢寐以求的飛行神器「鞘翅」！（鞘翅也能用於升級第 7 章下方的「靈魂鞘翅」！）",
        ],
        icon="minecraft:dragon_head",
        bg="octagons.png",
        tasks={
            "kill_dragon": kill_task("擊敗終界龍 ×1", "minecraft:ender_dragon", "minecraft:dragon_head", 1),
            "elytra": item_task("取得鞘翅 ×1", "minecraft:elytra", 1),
        },
        rewards={
            "xp": xp_reward(12),
            "fireworks": item_reward("minecraft:firework_rocket", 32),
            "pack": selectable_reward(
                "解放終界榮耀包",
                {
                    "netherite": ("minecraft:netherite_ingot", 2),
                    "shulker": ("minecraft:shulker_shell", 4),
                    "gapple": ("minecraft:enchanted_golden_apple", 1),
                },
            ),
            "sync_nearby": sync_reward("ch7enderdragon"),
        },
    )

    # Branch 2: The Aether (6 quests, y = -104)
    quests["ch7aetherportal"] = make_quest(
        qid="ch7aetherportal",
        group=g,
        pos=(-128, -104),
        deps=["ch7netherportal"],
        title="啟程：天境之門",
        subtitle="以螢光石與水桶打開通往雲端浮島的天境。",
        description=[
            "使用在地獄取得的「螢光石」搭成 4×5 傳送門框（與地獄門相同尺寸），再用「水桶」倒入門框內點燃！",
            "",
            "踏入天境 (aether:the_aether) 時記得留意腳下邊緣，建議隨身攜帶降落傘或水桶防止墜落虛空。",
        ],
        icon="aether:aether_portal_frame",
        bg="circles.png",
        tasks={
            "enter_aether": dim_task("進入天境 (aether:the_aether)", "aether:the_aether", "aether:aether_portal_frame"),
        },
        rewards={
            "xp": xp_reward(5),
            "pack": selectable_reward(
                "天境初航補給包",
                {
                    "parachute": ("aether:cold_parachute", 1),
                    "berries": ("aether:blue_berry", 16),
                    "torches": ("aether:ambrosium_torch", 32),
                },
            ),
            "sync_nearby": sync_reward("ch7aetherportal"),
        },
    )

    quests["ch7aethersurvival"] = make_quest(
        qid="ch7aethersurvival",
        group=g,
        pos=(-64, -104),
        deps=["ch7aetherportal"],
        title="天境求生之道",
        subtitle="改用天根木與神聖石工具，適應雲端礦物。",
        description=[
            "在天境中，主世界的工具對當地礦石效率大幅降低，建議立刻砍伐天根木並開採神聖石製作專屬工具！",
            "",
            "神珀碎片 (Ambrosium Shard) 是天境的萬用能源：除了製作神珀火把外，還能直接右鍵食用回血，更是祭壇 (Altar) 的燃料。",
        ],
        icon="aether:ambrosium_shard",
        bg="rounded_squares.png",
        tasks={
            "pick": item_task("製作神聖石鎬 ×1", "aether:holystone_pickaxe", 1),
            "ambrosium": item_task("收集神珀碎片 ×8", "aether:ambrosium_shard", 8),
            "bucket": item_task("製作天根木桶 ×1", "aether:skyroot_bucket", 1),
        },
        rewards={
            "xp": xp_reward(4),
            "pack": selectable_reward(
                "雲端開拓補給包",
                {
                    "berries": ("aether:enchanted_berry", 8),
                    "golden_chute": ("aether:golden_parachute", 1),
                    "healing": ("aether:healing_stone", 2),
                },
            ),
        },
    )

    quests["ch7aethergear"] = make_quest(
        qid="ch7aethergear",
        group=g,
        pos=(0, -104),
        deps=["ch7aethersurvival"],
        title="紫晶與重力武裝",
        subtitle="建造天境祭壇，將重力礦石附魔昇華。",
        description=[
            "紫晶寶石 (Zanite Gemstone) 打造的工具與護甲具有「耐久度越低、效率／防禦越高」的特殊性質。",
            "",
            "將開採到的重力礦石放入天境祭壇 (Altar)，投入神珀碎片即可煉成「附魔重力礦石 (Enchanted Gravitite)」，用來鍛造能把敵人擊飛至半空中的頂級重力裝備！",
        ],
        icon="aether:enchanted_gravitite",
        bg="rounded_squares.png",
        tasks={
            "zanite": item_task("收集紫晶寶石 ×6", "aether:zanite_gemstone", 6),
            "altar": item_task("製作天境祭壇 ×1", "aether:altar", 1),
            "gravitite": item_task("獲得附魔重力礦石 ×4", "aether:enchanted_gravitite", 4),
        },
        rewards={
            "xp": xp_reward(6),
            "pack": selectable_reward(
                "天境鍛造補給包",
                {
                    "gravitite": ("aether:enchanted_gravitite", 2),
                    "zanite_block": ("aether:zanite_block", 1),
                    "life_shard": ("aether:life_shard", 1),
                },
            ),
        },
    )

    quests["ch7aetherbronze"] = make_quest(
        qid="ch7aetherbronze",
        group=g,
        pos=(64, -104),
        deps=["ch7aethergear"],
        title="青銅地牢：滑行者",
        subtitle="以鎬破石，挑戰天境第一座守護者地牢。",
        description=[
            "青銅地牢隱藏在浮空島側壁的洞穴入口後方，迷宮中充滿哨兵 (Sentry) 與寶箱怪 (Mimic)。",
            "",
            "Boss 攻略：巨型方塊「滑行者 (Slider)」只受到鎬子類武器的傷害（劍與弓箭完全無效！）。",
            "看準衝刺軌跡閃避並揮鎬連擊，擊敗後可取得青銅地牢鑰匙開啟寶庫！",
        ],
        icon="aether:bronze_dungeon_key",
        bg="pentagons.png",
        tasks={
            "kill_slider": kill_task("擊敗滑行者 ×1", "aether:slider", "aether:bronze_dungeon_key", 1),
        },
        rewards={
            "xp": xp_reward(7),
            "pack": selectable_reward(
                "青銅凱旋補給包",
                {
                    "zanite": ("aether:zanite_gemstone", 6),
                    "gapple": ("minecraft:golden_apple", 4),
                    "diamond": ("minecraft:diamond", 6),
                },
            ),
            "sync_nearby": sync_reward("ch7aetherbronze"),
        },
    )

    quests["ch7aethersilver"] = make_quest(
        qid="ch7aethersilver",
        group=g,
        pos=(128, -104),
        deps=["ch7aetherbronze"],
        title="白銀地牢：女武神女王",
        subtitle="征服空中神殿，通過十枚勳章的榮耀試煉。",
        description=[
            "白銀地牢是漂浮於雲海中的宏偉希臘風神殿，殿內駐守著高傲的女武神戰士。",
            "",
            "先擊敗殿內的女武神收集 10 枚勝利勳章，再與頂層王座上的「女武神女王 (Valkyrie Queen)」對話開戰！",
            "戰鬥時留意她的瞬移突襲與雷電球，擊敗她即可獲得白銀地牢鑰匙與珍稀女武神武裝。",
        ],
        icon="aether:silver_dungeon_key",
        bg="pentagons.png",
        tasks={
            "kill_valkyrie_queen": kill_task("擊敗女武神女王 ×1", "aether:valkyrie_queen", "aether:silver_dungeon_key", 1),
        },
        rewards={
            "xp": xp_reward(9),
            "pack": selectable_reward(
                "白銀凱旋補給包",
                {
                    "gravitite": ("aether:enchanted_gravitite", 4),
                    "gapple": ("minecraft:golden_apple", 6),
                    "bottles": ("minecraft:experience_bottle", 20),
                },
            ),
            "sync_nearby": sync_reward("ch7aethersilver"),
        },
    )

    quests["ch7aethersunspirit"] = make_quest(
        qid="ch7aethersunspirit",
        group=g,
        pos=(192, -104),
        deps=["ch7aethersilver"],
        title="黃金地牢：太陽神",
        subtitle="反彈冰球破防，熄滅永晝烈焰征服天境。",
        description=[
            "黃金地牢藏在圓頂浮空金島的岩石內部，裡頭盤踞著天境最強主宰「太陽神 (Sun Spirit)」。",
            "",
            "Boss 攻略：太陽神平時免疫一般近戰攻擊，必須看準他發射的「藍色冰球」並反彈砸回他身上來破防降溫，",
            "趁他暫時虛弱的空檔全力輸出並處理火焰小兵！擊敗後將取得黃金鑰匙與太陽祭壇（掌控天境日夜交替），並解鎖第 8 章「天境與彼端征服者」里程碑資格。",
        ],
        icon="aether:gold_dungeon_key",
        bg="octagons.png",
        tasks={
            "kill_sun_spirit": kill_task("擊敗太陽神 ×1", "aether:sun_spirit", "aether:gold_dungeon_key", 1),
        },
        rewards={
            "xp": xp_reward(12),
            "bottles": item_reward("minecraft:experience_bottle", 24),
            "pack": selectable_reward(
                "太陽神征服者禮包",
                {
                    "netherite": ("minecraft:netherite_ingot", 2),
                    "gapple": ("minecraft:enchanted_golden_apple", 1),
                    "life_shards": ("aether:life_shard", 2),
                },
            ),
            "sync_nearby": sync_reward("ch7aethersunspirit"),
        },
    )

    # Branch 3: Deeper & Darker / The Otherside (5 quests, y = +104)
    quests["ch7killwarden"] = make_quest(
        qid="ch7killwarden",
        group=g,
        pos=(-128, 104),
        deps=["ch7netherportal"],
        title="深淵試煉：伏守者",
        subtitle="深入遠古城市擊敗盲眼巨獸，奪取深淵之心。",
        description=[
            "前往主世界地底深淵生態域 (minecraft:deep_dark) 尋找遠古城市 (minecraft:ancient_city)。",
            "",
            "「伏守者 (Warden)」擁有極高生命值與音波攻擊，建議與隊友拉開距離、利用高台或遠程／高爆發法術分工擊敗它！",
            "拾取關鍵戰利品「深淵之心 (Heart of the Deep)」，即可打開通往基岩之下的異界大門。",
        ],
        icon="deeperdarker:heart_of_the_deep",
        bg="octagons.png",
        tasks={
            "kill_warden": kill_task("擊敗伏守者 ×1", "minecraft:warden", "minecraft:sculk_catalyst", 1),
            "heart": item_task("取得深淵之心 ×1", "deeperdarker:heart_of_the_deep", 1),
        },
        rewards={
            "xp": xp_reward(9),
            "pack": selectable_reward(
                "深淵狩獵補給包",
                {
                    "echo_shard": ("minecraft:echo_shard", 4),
                    "totem": ("minecraft:totem_of_undying", 1),
                    "gapple": ("minecraft:golden_apple", 6),
                },
            ),
            "sync_nearby": sync_reward("ch7killwarden"),
        },
    )

    quests["ch7othersideportal"] = make_quest(
        qid="ch7othersideportal",
        group=g,
        pos=(-64, 104),
        deps=["ch7killwarden"],
        title="開啟彼端裂隙",
        subtitle="點燃遠古城市中央的強化深板岩傳送門。",
        description=[
            "回到遠古城市中央龐大的「強化深板岩」門框前。",
            "",
            "先將門框內部與邊緣沾染的伏聆方塊清理乾淨，接著手持「深淵之心」對門框右鍵點燃傳送門，",
            "正式踏入基岩之下的神秘維度「彼端 (deeperdarker:otherside)」！",
        ],
        icon="minecraft:reinforced_deepslate",
        bg="circles.png",
        tasks={
            "enter_otherside": dim_task("進入彼端 (deeperdarker:otherside)", "deeperdarker:otherside", "minecraft:reinforced_deepslate"),
        },
        rewards={
            "xp": xp_reward(6),
            "pack": selectable_reward(
                "彼端照明補給包",
                {
                    "torches": ("minecraft:torch", 64),
                    "berries": ("deeperdarker:bloom_berries", 12),
                    "bottles": ("minecraft:experience_bottle", 16),
                },
            ),
            "sync_nearby": sync_reward("ch7othersideportal"),
        },
    )

    quests["ch7othersideexplore"] = make_quest(
        qid="ch7othersideexplore",
        group=g,
        pos=(0, 104),
        deps=["ch7othersideportal"],
        title="探索彼端：幽影獵殺",
        subtitle="迎戰粉碎者與潛行者，收集珍貴靈魂材料。",
        description=[
            "彼端充滿了截然不同的幽暗生態域（Echoing Forest、Deeplands、Blooming Caverns、Overcast Columns）與遠古神廟 (deeperdarker:ancient_temple)。",
            "",
            "擊殺四處巡邏的「粉碎者 (Shattered)」收集戰利品；探索時若打破遠古花瓶，有機會喚醒強大的「潛行者 (Stalker)」，",
            "擊敗它即可取得打造「靈魂鞘翅」必需的靈魂結晶與材料！",
        ],
        icon="deeperdarker:soul_dust",
        bg="pentagons.png",
        tasks={
            "kill_shattered": kill_task("擊殺粉碎者 ×4", "deeperdarker:shattered", "deeperdarker:sculk_bone", 4),
            "kill_stalker": kill_task("擊殺潛行者 ×1", "deeperdarker:stalker", "deeperdarker:soul_crystal", 1),
        },
        rewards={
            "xp": xp_reward(7),
            "pack": selectable_reward(
                "彼端探索補給包",
                {
                    "soul_crystal": ("deeperdarker:soul_crystal", 2),
                    "reinforced_echo": ("deeperdarker:reinforced_echo_shard", 2),
                    "diamond": ("minecraft:diamond", 6),
                },
            ),
            "sync_nearby": sync_reward("ch7othersideexplore"),
        },
    )

    quests["ch7resonariumgear"] = make_quest(
        qid="ch7resonariumgear",
        group=g,
        pos=(64, 104),
        deps=["ch7othersideexplore"],
        title="共鳴石與強化迴聲",
        subtitle="鍛造彼端獨特材質，為伏守者神裝鋪路。",
        description=[
            "在彼端開採「共鳴石」並鍛造「共鳴石護板」，搭配共鳴石鍛造模板在鍛造台升級你的裝備。",
            "",
            "同時收集足夠的回聲碎片與彼端掉落物，合成關鍵進階素材「強化迴聲碎片 (Reinforced Echo Shard)」，",
            "為最終的伏守者武裝做好準備！",
        ],
        icon="deeperdarker:resonarium_plate",
        bg="rounded_squares.png",
        tasks={
            "echo": item_task("獲得強化迴聲碎片 ×4", "deeperdarker:reinforced_echo_shard", 4),
            "plate": item_task("製作共鳴石護板 ×2", "deeperdarker:resonarium_plate", 2),
            "template": item_task("取得共鳴石鍛造模板 ×1", "deeperdarker:resonarium_upgrade_smithing_template", 1),
        },
        rewards={
            "xp": xp_reward(7),
            "pack": selectable_reward(
                "伏聆工匠補給包",
                {
                    "resonarium": ("deeperdarker:resonarium", 6),
                    "reinforced_echo": ("deeperdarker:reinforced_echo_shard", 2),
                    "netherite_scrap": ("minecraft:netherite_scrap", 3),
                },
            ),
        },
    )

    quests["ch7othersidewarden"] = make_quest(
        qid="ch7othersidewarden",
        group=g,
        pos=(128, 104),
        deps=["ch7resonariumgear"],
        title="伏守者武裝與靈魂鞘翅",
        subtitle="登峰造極的幽匿神裝，馳騁於無垠天際。",
        description=[
            "收集伏守者掉落的「伏守者甲殼」、強化迴聲碎片與伏守者鍛造模板，在鍛造台昇華打造「伏守者胸甲」",
            "（推薦進一步集齊整套伏守者頭盔／胸甲／護腿／靴子，獲得絕佳的深淵探索能力！）。",
            "",
            "此外，將來自終界的「鞘翅」與彼端取得的「靈魂結晶」結合，即可鍛造能自帶加速衝刺的夢幻飛行翅膀「靈魂鞘翅」！",
            "完成此任務將解鎖第 8 章「天境與彼端征服者」里程碑資格。",
        ],
        icon="deeperdarker:soul_elytra",
        bg="diamonds.png",
        tasks={
            "warden_armor": item_task("鍛造伏守者胸甲 ×1", "deeperdarker:warden_chestplate", 1),
            "soul_elytra": item_task("合成靈魂鞘翅 ×1", "deeperdarker:soul_elytra", 1),
        },
        rewards={
            "xp": xp_reward(12),
            "fireworks": item_reward("minecraft:firework_rocket", 32),
            "pack": selectable_reward(
                "彼端主宰榮耀包",
                {
                    "netherite": ("minecraft:netherite_ingot", 2),
                    "template": ("deeperdarker:warden_upgrade_smithing_template", 2),
                    "gapple": ("minecraft:enchanted_golden_apple", 1),
                },
            ),
            "sync_nearby": sync_reward("ch7othersidewarden"),
        },
    )

    return quests


def build_ch8() -> dict[str, dict]:
    g = CH8_GROUP
    quests: dict[str, dict] = {}

    quests["ch8culinaryadventure"] = make_quest(
        qid="ch8culinaryadventure",
        group=g,
        pos=(-64, -104),
        deps=["ch1netherprep", "ch2coopfeast"],
        title="料理與冒險達人",
        subtitle="致敬啟程整備與團隊共享的溫馨饗宴。",
        description=[
            "同時完成第 1 章最終里程碑「整備前往地獄」與第 2 章最終里程碑「團隊盛宴」即可解鎖！",
            "",
            "無論前方的 Boss 多麼兇險，一頓熱騰騰的佳餚與可靠的隊友，永遠是這段旅程最珍貴的起點。",
        ],
        icon="minecraft:cake",
        bg="hearts.png",
        tasks={
            "celebrate": check_task("回顧冒險起點與團隊饗宴", "minecraft:cake"),
        },
        rewards={
            "xp": xp_reward(15),
            "cakes": item_reward("minecraft:cake", 2),
            "pack": selectable_reward(
                "饗宴紀念補給包",
                {
                    "golden_carrot": ("minecraft:golden_carrot", 32),
                    "golden_apple": ("minecraft:golden_apple", 8),
                    "cookie": ("minecraft:cookie", 64),
                },
            ),
            "sync_nearby": sync_reward("ch8culinaryadventure"),
        },
    )

    quests["ch8archmage"] = make_quest(
        qid="ch8archmage",
        group=g,
        pos=(-64, -52),
        deps=["ch4ironsmaster", "ch4arsmaster"],
        title="雙系大魔導師",
        subtitle="奧術與魔藝雙修，登頂法術巔峰。",
        description=[
            "同時完成第 4 章上線「奧術宗師 (Iron's Spells)」與下線「魔藝大法師 (Ars Nouveau)」即可解鎖！",
            "",
            "你已徹底掌握兩大魔法體系的奧秘，無論是毀天滅地的禁咒還是靈活百變的魔符組合，皆在你的掌控之中。",
        ],
        icon="minecraft:enchanting_table",
        bg="hexagons.png",
        tasks={
            "celebrate": check_task("見證奧術 × 魔藝雙修巔峰", "minecraft:enchanting_table"),
        },
        rewards={
            "xp": xp_reward(20),
            "bottles": item_reward("minecraft:experience_bottle", 64),
            "pack": selectable_reward(
                "魔導師典藏補給包",
                {
                    "lapis": ("minecraft:lapis_block", 8),
                    "amethyst": ("minecraft:amethyst_shard", 64),
                    "gapple": ("minecraft:enchanted_golden_apple", 2),
                },
            ),
            "sync_nearby": sync_reward("ch8archmage"),
        },
    )

    quests["ch8industrialtycoon"] = make_quest(
        qid="ch8industrialtycoon",
        group=g,
        pos=(-64, 0),
        deps=["ch5storagehub", "ch5createmaster"],
        title="機械與倉儲巨匠",
        subtitle="以齒輪與智慧倉儲構築高效基地。",
        description=[
            "同時完成第 5 章上線「智慧倉儲中樞」與下線「機械附魔大師 (Create)」即可解鎖！",
            "",
            "從井然有序的跨維度物品調度，到轟隆運轉的自動化產線，你已是 Aetherial Realms 最令人敬佩的總工程師。",
        ],
        icon="minecraft:anvil",
        bg="gears.png",
        tasks={
            "celebrate": check_task("致敬智慧倉儲與自動化工廠", "minecraft:anvil"),
        },
        rewards={
            "xp": xp_reward(20),
            "emerald": item_reward("minecraft:emerald_block", 4),
            "pack": selectable_reward(
                "巨匠建材補給包",
                {
                    "iron": ("minecraft:iron_block", 8),
                    "gold": ("minecraft:gold_block", 6),
                    "redstone": ("minecraft:redstone_block", 8),
                },
            ),
            "sync_nearby": sync_reward("ch8industrialtycoon"),
        },
    )

    quests["ch8cataclysmbane"] = make_quest(
        qid="ch8cataclysmbane",
        group=g,
        pos=(-64, 52),
        deps=["ch3fullygeared", "ch6cataclysmconquest"],
        title="災變終結者",
        subtitle="身披神兵武裝，踏平所有災變首領。",
        description=[
            "同時完成第 3 章最終里程碑「武裝完備」與第 6 章最終里程碑「災變征服者」即可解鎖！",
            "",
            "諸多遠古巨獸與地獄霸主皆已倒在你的劍下。接著別忘了收齊烽火台與不死圖騰，完成「奇珍神兵收藏家」挑戰！",
        ],
        icon="minecraft:netherite_sword",
        bg="octagons.png",
        tasks={
            "celebrate": check_task("銘記神兵武裝與災變征服", "minecraft:netherite_sword"),
        },
        rewards={
            "xp": xp_reward(20),
            "totems": item_reward("minecraft:totem_of_undying", 2),
            "pack": selectable_reward(
                "戰神榮耀補給包",
                {
                    "netherite": ("minecraft:netherite_ingot", 4),
                    "diamond": ("minecraft:diamond_block", 4),
                    "gapple": ("minecraft:enchanted_golden_apple", 2),
                },
            ),
            "sync_nearby": sync_reward("ch8cataclysmbane"),
        },
    )

    quests["ch8realmsconqueror"] = make_quest(
        qid="ch8realmsconqueror",
        group=g,
        pos=(-64, 104),
        deps=["ch7aethersunspirit", "ch7othersidewarden"],
        title="天境與彼端征服者",
        subtitle="制霸雲端烈焰與基岩之下的雙重異界。",
        description=[
            "同時完成第 7 章天境線「黃金地牢：太陽神」與彼端線「伏守者武裝與靈魂鞘翅」即可解鎖！",
            "",
            "從主世界、地獄、終界，一路征服到雲端之上的天境與深淵之下的彼端——多元宇宙已傳頌你的名號。",
        ],
        icon="aether:sun_altar",
        bg="octagons.png",
        tasks={
            "celebrate": check_task("加冕天境太陽神與彼端征服", "aether:sun_altar"),
        },
        rewards={
            "xp": xp_reward(20),
            "fireworks": item_reward("minecraft:firework_rocket", 64),
            "pack": selectable_reward(
                "雙界凱旋禮包",
                {
                    "life_shards": ("aether:life_shard", 3),
                    "reinforced_echo": ("deeperdarker:reinforced_echo_shard", 4),
                    "netherite": ("minecraft:netherite_ingot", 4),
                },
            ),
            "sync_nearby": sync_reward("ch8realmsconqueror"),
        },
    )

    quests["ch8reliccollector"] = make_quest(
        qid="ch8reliccollector",
        group=g,
        pos=(0, 52),
        deps=["ch8cataclysmbane"],
        title="奇珍神兵收藏家",
        subtitle="親手握有地獄之星、烽火台與不死圖騰。",
        description=[
            "收藏三件象徵勝利與奇蹟的傳奇信物（皆為自動偵測，不會消耗你的物品！）：",
            "• 地獄之星 ×1",
            "• 烽火台 ×1",
            "• 不死圖騰 ×1",
            "",
            "推薦在隊伍基地中央立起一座璀璨的全滿烽火台，作為你們征服世界的永恆地標！",
        ],
        icon="minecraft:beacon",
        bg="diamonds.png",
        tasks={
            "nether_star": item_task("持有地獄之星 ×1", "minecraft:nether_star", 1),
            "beacon": item_task("持有烽火台 ×1", "minecraft:beacon", 1),
            "totem": item_task("持有不死圖騰 ×1", "minecraft:totem_of_undying", 1),
        },
        rewards={
            "xp": xp_reward(18),
            "frames": item_reward("minecraft:glow_item_frame", 8),
            "pack": selectable_reward(
                "收藏家紀念獎賞",
                {
                    "emerald": ("minecraft:emerald_block", 8),
                    "gold": ("minecraft:gold_block", 8),
                    "disc": ("minecraft:music_disc_pigstep", 1),
                },
            ),
            "sync_nearby": sync_reward("ch8reliccollector"),
        },
    )

    quests["ch8teamunity"] = make_quest(
        qid="ch8teamunity",
        group=g,
        pos=(64, 0),
        deps=[
            "ch8culinaryadventure",
            "ch8archmage",
            "ch8industrialtycoon",
            "ch8cataclysmbane",
            "ch8realmsconqueror",
        ],
        title="團隊遠征大團結",
        subtitle="召喚所有夥伴集合拍照留念，舉杯歡慶！",
        description=[
            "五大領域的終局里程碑已全數達成！",
            "",
            "趁著這歷史性的一刻，快用語音呼叫所有夥伴在基地烽火台下集合、擺出帥氣姿勢截圖留念，",
            "按下確認鍵一起分享煙火與歡呼吧！（64 格內的隊友會同步完成此任務！）",
        ],
        icon="minecraft:bell",
        bg="hearts.png",
        tasks={
            "photo": check_task("全員集合拍照留念，舉杯歡慶！", "minecraft:bell"),
        },
        rewards={
            "xp": xp_reward(20),
            "fireworks": item_reward("minecraft:firework_rocket", 64),
            "spyglass": item_reward("minecraft:spyglass", 1),
            "pack": selectable_reward(
                "慶功派對補給包",
                {
                    "cake": ("minecraft:cake", 4),
                    "disc": ("minecraft:music_disc_otherside", 1),
                    "banner": ("minecraft:white_banner", 8),
                },
            ),
            "sync_nearby": sync_reward("ch8teamunity"),
        },
    )

    quests["ch8worldconqueror"] = make_quest(
        qid="ch8worldconqueror",
        group=g,
        pos=(128, 0),
        deps=["ch8reliccollector", "ch8teamunity"],
        title="Aetherial Realms 世界征服者",
        subtitle="恭喜全破整合包！收下屬於傳奇的榮耀禮盒。",
        description=[
            "你與你的團隊已經走遍了主世界、地獄、終界、天境與彼端，征服了無數地牢、魔法、機械與遠古史詩 Boss！",
            "",
            "這份終極榮耀禮盒獻給每一位 Aetherial Realms 的傳奇冒險者：",
            "感謝你們一起創造的回憶——別忘了自由建築、挑戰更高難度或開啟下一場冒險！",
        ],
        icon="minecraft:nether_star",
        bg="diamonds.png",
        tasks={
            "claim_glory": check_task("領取「世界征服者」終極榮耀！", "minecraft:nether_star"),
        },
        rewards={
            "xp": xp_reward(30),
            "fireworks": item_reward("minecraft:firework_rocket", 64),
            "gapples": item_reward("minecraft:enchanted_golden_apple", 3),
            "luxury_keepsakes": selectable_reward(
                "奢華紀念寶物 (任選 2 項)",
                {
                    "netherite_block": ("minecraft:netherite_block", 1),
                    "diamond_blocks": ("minecraft:diamond_block", 6),
                    "beacon": ("minecraft:beacon", 1),
                    "emerald_blocks": ("minecraft:emerald_block", 12),
                },
                amount=2,
            ),
            "relic_keepsake": selectable_reward(
                "傳奇鎮館之寶 (任選 1 項)",
                {
                    "dragon_head": ("minecraft:dragon_head", 1),
                    "nether_stars": ("minecraft:nether_star", 2),
                    "conduit": ("minecraft:conduit", 1),
                },
                amount=1,
            ),
            "sync_nearby": sync_reward("ch8worldconqueror"),
        },
    )

    return quests


def collect_registry_ch78_ids(reg_ch78: dict) -> tuple[set[str], set[str], set[str], set[str], set[str], set[str]]:
    items = {entry["id"] for group in reg_ch78["items"].values() for entry in group}
    entities = {entry["id"] for group in reg_ch78["entities"].values() for entry in group}
    structures = {s for group in reg_ch78["structures"].values() for s in group}
    biomes = {entry["id"] for group in reg_ch78["biomes"].values() for entry in group}
    advancements = {entry["id"] for group in reg_ch78["advancements"].values() for entry in group}
    dimensions = set(reg_ch78["dimensions"])
    return items, entities, structures, biomes, advancements, dimensions


def validate_all(ch7: dict[str, dict], ch8: dict[str, dict]) -> None:
    idx = json.loads((BUILD_DIR / "registry_index.json").read_text(encoding="utf-8"))
    reg_ch78 = json.loads((BUILD_DIR / "registry_ch78.json").read_text(encoding="utf-8"))

    idx_items = set(idx["items"])
    idx_entities = set(idx["entities"])
    idx_structures = set(idx["structures"])
    idx_biomes = set(idx["biomes"])
    idx_advancements = set(idx["advancements"].keys())
    idx_dimensions = set(idx["dimensions"])
    idx_loot_chests = set(idx["loot_chests"])

    ch78_items, ch78_entities, ch78_structures, ch78_biomes, ch78_advs, ch78_dims = collect_registry_ch78_ids(reg_ch78)

    errors: list[str] = []

    def check_item_id(item_id: str, where: str) -> None:
        if item_id not in idx_items:
            errors.append(f"[{where}] item NOT in registry_index.json: {item_id}")
        elif item_id not in ch78_items and not item_id.startswith("minecraft:"):
            errors.append(f"[{where}] non-vanilla item NOT in registry_ch78.json: {item_id}")

    def check_icon(icon: object, where: str) -> None:
        if not isinstance(icon, dict) or icon.get("type") != "heracles:item":
            errors.append(f"[{where}] invalid icon object: {icon!r}")
            return
        item_obj = icon.get("item")
        if not isinstance(item_obj, dict) or "id" not in item_obj or "count" not in item_obj:
            errors.append(f"[{where}] icon.item must be {{id, count}} dict: {item_obj!r}")
            return
        check_item_id(item_obj["id"], where)

    def check_reward(rkey: str, rew: dict, qid: str) -> None:
        where = f"{qid}.rewards.{rkey}"
        rtype = rew.get("type")
        if "icon" in rew:
            check_icon(rew["icon"], f"{where}.icon")
        if rtype == "heracles:item":
            item_obj = rew.get("item")
            if not isinstance(item_obj, dict) or "id" not in item_obj or not isinstance(item_obj.get("count"), int):
                errors.append(f"[{where}] reward item must be {{id, count}}: {item_obj!r}")
            else:
                check_item_id(item_obj["id"], where)
        elif rtype == "heracles:xp":
            if "xpType" in rew or rew.get("xptype") not in ("LEVEL", "POINTS"):
                errors.append(f"[{where}] xp reward must use lowercase xptype in LEVEL/POINTS: {rew!r}")
        elif rtype == "heracles:selectable":
            nested = rew.get("rewards")
            if not isinstance(nested, dict) or not nested:
                errors.append(f"[{where}] selectable reward missing nested rewards map")
            else:
                for nkey, nrew in nested.items():
                    check_reward(f"{rkey}.{nkey}", nrew, qid)
        elif rtype == "heracles:command":
            if rkey == "sync_nearby":
                expected = f"heracles complete {qid} @a[distance=..64]"
                if rew.get("command") != expected:
                    errors.append(f"[{where}] sync_nearby mismatch: {rew.get('command')!r} != {expected!r}")
        elif rtype == "heracles:loottable":
            lt = rew.get("loot_table")
            if lt not in idx_loot_chests:
                errors.append(f"[{where}] loot_table NOT in registry_index.json: {lt}")
        else:
            errors.append(f"[{where}] unexpected reward type: {rtype}")

    # Exact counts
    if len(ch7) != 16:
        errors.append(f"Expected 16 quests in Ch.7, got {len(ch7)}")
    if len(ch8) != 8:
        errors.append(f"Expected 8 quests in Ch.8, got {len(ch8)}")

    # Reserved milestones present
    for rid in RESERVED_CH7:
        if rid not in ch7:
            errors.append(f"Missing reserved Ch.7 milestone ID: {rid}")

    referenced_reserved: set[str] = set()
    all_local = {}
    for ch_name, group_name, quests in [
        ("Ch.7", CH7_GROUP, ch7),
        ("Ch.8", CH8_GROUP, ch8),
    ]:
        positions: dict[tuple[int, int], str] = {}
        for qid, q in quests.items():
            if not ID_PATTERN.match(qid):
                errors.append(f"[{qid}] fails ^[a-z0-9]+$")
            if qid in all_local:
                errors.append(f"Duplicate quest ID across Ch.7/Ch.8: {qid}")
            all_local[qid] = q

            disp = q["display"]
            if disp["icon_background"] not in VALID_BACKGROUNDS:
                errors.append(f"[{qid}] invalid icon_background: {disp['icon_background']}")
            check_icon(disp["icon"], f"{qid}.display.icon")
            if not isinstance(disp["description"], list):
                errors.append(f"[{qid}] display.description must be list of strings")

            groups = disp["groups"]
            if list(groups.keys()) != [group_name]:
                errors.append(f"[{qid}] unexpected groups keys: {list(groups.keys())}")
            pos_list = groups[group_name]["position"]
            if not (isinstance(pos_list, list) and len(pos_list) == 2 and all(isinstance(v, int) for v in pos_list)):
                errors.append(f"[{qid}] position must be [int, int]: {pos_list!r}")
            else:
                pt = (pos_list[0], pos_list[1])
                if pt[0] % 64 != 0 or pt[1] % 52 != 0:
                    errors.append(f"[{qid}] position off grid (x%64, y%52): {pt}")
                if pt in positions:
                    errors.append(f"[{ch_name}] overlapping position {pt}: {positions[pt]} and {qid}")
                positions[pt] = qid

            st = q["settings"]
            if st["autoClaimRewards"] is not False:
                errors.append(f"[{qid}] autoClaimRewards must be False")
            if st["individual_progress"] is not False:
                errors.append(f"[{qid}] individual_progress must be False")
            if st["hidden"] != "LOCKED":
                errors.append(f"[{qid}] hidden must be 'LOCKED'")

            for tkey, task in q["tasks"].items():
                where = f"{qid}.tasks.{tkey}"
                ttype = task.get("type")
                if "icon" in task:
                    check_icon(task["icon"], f"{where}.icon")
                if ttype == "heracles:item":
                    if not isinstance(task.get("item"), str):
                        errors.append(f"[{where}] item task 'item' must be bare string")
                    else:
                        check_item_id(task["item"], where)
                    if task.get("collection") != "AUTOMATIC":
                        errors.append(f"[{where}] item task collection must be AUTOMATIC")
                elif ttype == "heracles:kill_entity":
                    ent = task.get("entity")
                    if not isinstance(ent, dict) or not isinstance(ent.get("type"), str):
                        errors.append(f"[{where}] kill_entity 'entity' must be {{type: str}}")
                    else:
                        eid = ent["type"]
                        if eid not in idx_entities:
                            errors.append(f"[{where}] entity NOT in registry_index.json: {eid}")
                        elif eid not in ch78_entities:
                            errors.append(f"[{where}] entity NOT in registry_ch78.json: {eid}")
                elif ttype == "heracles:changed_dimension":
                    to_dim = task.get("to")
                    if to_dim not in idx_dimensions:
                        errors.append(f"[{where}] dimension NOT in registry_index.json: {to_dim}")
                    elif to_dim not in ch78_dims:
                        errors.append(f"[{where}] dimension NOT in registry_ch78.json: {to_dim}")
                elif ttype == "heracles:structure":
                    st_id = task.get("structures")
                    if not isinstance(st_id, str):
                        errors.append(f"[{where}] structure task 'structures' must be SINGLE string")
                    elif st_id not in idx_structures:
                        errors.append(f"[{where}] structure NOT in registry_index.json: {st_id}")
                    elif st_id not in ch78_structures:
                        errors.append(f"[{where}] structure NOT in registry_ch78.json: {st_id}")
                elif ttype == "heracles:biome":
                    bm_id = task.get("biomes")
                    if not isinstance(bm_id, str):
                        errors.append(f"[{where}] biome task 'biomes' must be SINGLE string")
                    elif bm_id not in idx_biomes:
                        errors.append(f"[{where}] biome NOT in registry_index.json: {bm_id}")
                    elif bm_id not in ch78_biomes:
                        errors.append(f"[{where}] biome NOT in registry_ch78.json: {bm_id}")
                elif ttype == "heracles:advancement":
                    advs = task.get("advancements")
                    if not isinstance(advs, list) or not advs:
                        errors.append(f"[{where}] advancement task 'advancements' must be non-empty list")
                    else:
                        for aid in advs:
                            if aid not in idx_advancements:
                                errors.append(f"[{where}] advancement NOT in registry_index.json: {aid}")
                            elif aid not in ch78_advs:
                                errors.append(f"[{where}] advancement NOT in registry_ch78.json: {aid}")
                elif ttype == "heracles:xp":
                    if "xptype" in task or task.get("xpType") not in ("LEVEL", "POINTS"):
                        errors.append(f"[{where}] xp task must use camelCase xpType")
                    if task.get("collectionType") != "AUTOMATIC":
                        errors.append(f"[{where}] xp task collectionType must be AUTOMATIC")
                elif ttype == "heracles:check":
                    pass
                else:
                    errors.append(f"[{where}] unexpected task type: {ttype}")

            for rkey, rew in q["rewards"].items():
                check_reward(rkey, rew, qid)

            # Dependency checks
            for dep in q["dependencies"]:
                if dep in ALL_RESERVED:
                    referenced_reserved.add(dep)
                if ch_name == "Ch.7":
                    if dep not in ch7:
                        errors.append(f"[{qid}] dangling/external dep in Ch.7: {dep}")
                else:
                    if dep not in ch8 and dep not in RESERVED_EXTERNAL_CH1_CH6 and dep not in RESERVED_CH7:
                        errors.append(f"[{qid}] dangling dep in Ch.8: {dep}")

        # Min Euclidean spacing check
        pts = list(positions.keys())
        min_dist = float("inf")
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                if d < min_dist:
                    min_dist = d
        if min_dist < 52:
            errors.append(f"[{ch_name}] min Euclidean spacing {min_dist:.1f} < 52")

        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        print(
            f"{ch_name} ({group_name}): {len(quests)} quests | "
            f"bbox x=[{min(xs)}, {max(xs)}], y=[{min(ys)}, {max(ys)}] | "
            f"mean=({sum(xs)/len(xs):.1f}, {sum(ys)/len(ys):.1f}) | "
            f"min_dist={min_dist:.1f}"
        )

    # Check all 10 reserved milestone IDs are referenced by Ch.8
    if referenced_reserved != ALL_RESERVED:
        missing = sorted(ALL_RESERVED - referenced_reserved)
        extra = sorted(referenced_reserved - ALL_RESERVED)
        errors.append(f"Reserved ID coverage mismatch! missing={missing} extra={extra}")

    # Verify required sync_nearby presence on bosses, dimensions, major dungeons, milestones
    require_sync_ch7 = {
        "ch7netherportal", "ch7netherfortress", "ch7blazewither", "ch7enterend", "ch7enderdragon",
        "ch7aetherportal", "ch7aetherbronze", "ch7aethersilver", "ch7aethersunspirit",
        "ch7killwarden", "ch7othersideportal", "ch7othersideexplore", "ch7othersidewarden",
    }
    for qid in require_sync_ch7:
        if "sync_nearby" not in ch7[qid]["rewards"]:
            errors.append(f"[{qid}] missing required sync_nearby reward")
    for qid in ch8:
        if "sync_nearby" not in ch8[qid]["rewards"]:
            errors.append(f"[{qid}] missing required sync_nearby reward")

    # DAG cycle check across Ch.7 + Ch.8
    state: dict[str, int] = {}

    def dfs(node: str) -> None:
        if node not in all_local:
            return
        st_val = state.get(node, 0)
        if st_val == 1:
            errors.append(f"Cycle detected involving quest: {node}")
            return
        if st_val == 2:
            return
        state[node] = 1
        for dep in all_local[node]["dependencies"]:
            dfs(dep)
        state[node] = 2

    for qid in all_local:
        dfs(qid)

    if errors:
        print("\nVALIDATION FAILED:")
        for err in errors:
            print("  ERROR:", err)
        raise SystemExit(1)

    print(f"Reserved milestone IDs verified ({len(referenced_reserved)}/10): {sorted(referenced_reserved)}")
    print("VALIDATION PASSED: 0 errors!")


def write_chapter(folder: str, quests: dict[str, dict]) -> None:
    out_dir = OUT_ROOT / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    # Clean stale json files inside ONLY this assigned folder
    for existing in out_dir.glob("*.json"):
        if existing.stem not in quests:
            existing.unlink()
    for qid, qdata in quests.items():
        path = out_dir / f"{qid}.json"
        path.write_text(json.dumps(qdata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    ch7 = build_ch7()
    ch8 = build_ch8()
    validate_all(ch7, ch8)
    write_chapter(CH7_FOLDER, ch7)
    write_chapter(CH8_FOLDER, ch8)
    print(f"Wrote {len(ch7)} JSON files to {OUT_ROOT / CH7_FOLDER}")
    print(f"Wrote {len(ch8)} JSON files to {OUT_ROOT / CH8_FOLDER}")


if __name__ == "__main__":
    main()
