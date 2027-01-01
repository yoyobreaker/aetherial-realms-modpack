#!/usr/bin/env python3
"""Deterministic Heracles 2.0.3 quest generator for Chapter 5:
5. 輕量機械與智慧倉儲 (ch5techstorage) — 24 quests.

Two parallel horizontal tracks centered around [0, 0]:
  - Upper track (y = -52, 10 quests): Smart Storage (Sophisticated + Tom's)
  - Lower track (y =  52, 14 quests): Create Light Kinetics + Jetpack + CEI 2.4.2
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

ROOT = Path("/home/antigravity/mc-modpack")
BUILD_DIR = ROOT / "quests_build"
OUT_DIR = ROOT / "quests_src" / "heracles" / "quests" / "ch5techstorage"
REGISTRY_INDEX_PATH = BUILD_DIR / "registry_index.json"
REGISTRY_CH5_PATH = BUILD_DIR / "registry_ch5.json"

GROUP_NAME = "5. 輕量機械與智慧倉儲"
QUEST_ID_RE = re.compile(r"^[a-z0-9]+$")

BG_ROUNDED = "heracles:textures/gui/quest_backgrounds/rounded_squares.png"
BG_GEARS = "heracles:textures/gui/quest_backgrounds/gears.png"
BG_DIAMONDS = "heracles:textures/gui/quest_backgrounds/diamonds.png"

VALID_BACKGROUNDS = {
    "heracles:textures/gui/quest_backgrounds/default.png",
    BG_ROUNDED,
    "heracles:textures/gui/quest_backgrounds/circles.png",
    BG_DIAMONDS,
    "heracles:textures/gui/quest_backgrounds/hexagons.png",
    BG_GEARS,
    "heracles:textures/gui/quest_backgrounds/pentagons.png",
    "heracles:textures/gui/quest_backgrounds/octagons.png",
    "heracles:textures/gui/quest_backgrounds/hearts.png",
}


def item_icon(item_id: str, count: int = 1) -> dict[str, Any]:
    return {
        "type": "heracles:item",
        "item": {"id": item_id, "count": count},
    }


def item_task(item_id: str, amount: int = 1, title: str | None = None) -> dict[str, Any]:
    task: dict[str, Any] = {
        "type": "heracles:item",
        "icon": item_icon(item_id, 1),
        "item": item_id,
        "amount": amount,
        "collection": "AUTOMATIC",
    }
    if title:
        task["title"] = title
    return task


def xp_reward(levels: int) -> dict[str, Any]:
    return {
        "type": "heracles:xp",
        "xptype": "LEVEL",
        "amount": levels,
    }


def item_reward(item_id: str, count: int = 1, title: str | None = None) -> dict[str, Any]:
    rew: dict[str, Any] = {
        "type": "heracles:item",
        "item": {"id": item_id, "count": count},
    }
    if title:
        rew["title"] = title
    return rew


def selectable_pack(
    title: str,
    options: list[tuple[str, str, int, str | None]],
    amount: int = 1,
) -> dict[str, Any]:
    rewards_map: dict[str, Any] = {}
    for key, item_id, count, opt_title in options:
        rewards_map[key] = item_reward(item_id, count, opt_title)
    return {
        "type": "heracles:selectable",
        "title": title,
        "amount": amount,
        "rewards": rewards_map,
    }


def sync_nearby_reward(quest_id: str) -> dict[str, Any]:
    return {
        "type": "heracles:command",
        "title": "同步附近隊友進度 (64格)",
        "icon": item_icon("minecraft:bell", 1),
        "command": f"heracles complete {quest_id} @a[distance=..64]",
    }


def make_quest(
    qid: str,
    pos: tuple[int, int],
    deps: list[str],
    icon_id: str,
    bg: str,
    title: str,
    subtitle: str,
    description: list[str],
    tasks: dict[str, Any],
    rewards: dict[str, Any],
) -> tuple[str, dict[str, Any]]:
    data = {
        "dependencies": deps,
        "tasks": tasks,
        "rewards": rewards,
        "display": {
            "title": title,
            "subtitle": {"text": subtitle},
            "description": description,
            "icon": item_icon(icon_id, 1),
            "icon_background": bg,
            "groups": {
                GROUP_NAME: {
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
    return qid, data


def build_quests() -> list[tuple[str, dict[str, Any]]]:
    quests: list[tuple[str, dict[str, Any]]] = []

    # =========================================================================
    # Upper Track: Smart Storage (y = -52, 10 quests)
    # x = [-288, -224, -160, -96, -32, 32, 96, 160, 224, 288] (step 64, center 0)
    # =========================================================================
    uy = -52
    ux = [-288 + 64 * i for i in range(10)]

    quests.append(
        make_quest(
            "ch5backpack",
            (ux[0], uy),
            [],
            "sophisticatedbackpacks:backpack",
            BG_ROUNDED,
            "隨身行囊：精製背包",
            "從第一個可升級背包開啟冒險收納時代。",
            [
                "製作一個精製背包（Sophisticated Backpack），解放你爆滿的物品欄。",
                "",
                "小技巧：可將背包裝備在背部飾品槽，按下預設快捷鍵 B 即可直接開啟；手持並蹲下右鍵還能放在地上讓隊友共同查看。",
            ],
            {
                "backpack": item_task("sophisticatedbackpacks:backpack", 1, "製作精製背包"),
            },
            {
                "xp1": xp_reward(2),
                "pack1": selectable_pack(
                    "行囊補給包",
                    [
                        ("opt_leather", "minecraft:leather", 12, "皮革 ×12"),
                        ("opt_string", "minecraft:string", 16, "線 ×16"),
                        ("opt_base", "sophisticatedbackpacks:upgrade_base", 1, "基礎升級模組 ×1"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5backpacktiers",
            (ux[1], uy),
            ["ch5backpack"],
            "sophisticatedbackpacks:gold_backpack",
            BG_ROUNDED,
            "容量擴張：銅鐵金背包",
            "逐級擴充格子與升級槽，再多戰利品也裝得下。",
            [
                "將精製背包依序升級為銅背包、鐵背包與黃金背包。",
                "",
                "升級會完整保留背包內的物品與已安裝模組；記得每個階級完成後先放入背包欄位一次，以確保自動偵測進度。",
            ],
            {
                "copper": item_task("sophisticatedbackpacks:copper_backpack", 1, "取得銅背包"),
                "iron": item_task("sophisticatedbackpacks:iron_backpack", 1, "取得鐵背包"),
                "gold": item_task("sophisticatedbackpacks:gold_backpack", 1, "取得黃金背包"),
            },
            {
                "xp1": xp_reward(3),
                "pack1": selectable_pack(
                    "金屬擴容補給",
                    [
                        ("opt_copper", "minecraft:copper_ingot", 16, "銅錠 ×16"),
                        ("opt_iron", "minecraft:iron_ingot", 12, "鐵錠 ×12"),
                        ("opt_gold", "minecraft:gold_ingot", 10, "金錠 ×10"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5backpackend",
            (ux[2], uy),
            ["ch5backpacktiers"],
            "sophisticatedbackpacks:netherite_backpack",
            BG_ROUNDED,
            "終極容量：鑽石與獄髓背包",
            "防火耐岩漿的冒險者頂級行動倉庫。",
            [
                "將背包升級為鑽石背包，再於鍛造台搭配獄髓升級鍛造模板與獄髓錠進化為獄髓背包。",
                "",
                "獄髓背包不僅提供最寬敞的容量與最多升級槽，掉進岩漿也不會燒毀，是深入地獄與異界遠征的最佳後盾。",
            ],
            {
                "diamond": item_task("sophisticatedbackpacks:diamond_backpack", 1, "取得鑽石背包"),
                "netherite": item_task("sophisticatedbackpacks:netherite_backpack", 1, "取得獄髓背包"),
            },
            {
                "xp1": xp_reward(5),
                "pack1": selectable_pack(
                    "頂級行囊素材包",
                    [
                        ("opt_diamond", "minecraft:diamond", 4, "鑽石 ×4"),
                        ("opt_scrap", "minecraft:netherite_scrap", 2, "獄髓碎片 ×2"),
                        ("opt_base", "sophisticatedbackpacks:upgrade_base", 2, "基礎升級模組 ×2"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5bpcollect",
            (ux[3], uy),
            ["ch5backpackend"],
            "sophisticatedbackpacks:magnet_upgrade",
            BG_ROUNDED,
            "智慧拾取與自動補給",
            "讓背包幫你撿戰利品、吃飯與壓縮礦物。",
            [
                "製作以下四款最實用的探索升級模組：",
                "• 拾取升級（Pickup）：拾取物品直接收進背包。",
                "• 磁鐵升級（Magnet）：自動吸附周遭掉落物。",
                "• 餵食升級（Feeding）：飢餓時自動享用背包料理。",
                "• 壓縮升級（Compacting）：自動將錠類壓縮為方塊。",
                "",
                "搭配過濾設定使用，下礦與刷怪從此清爽俐落！",
            ],
            {
                "pickup": item_task("sophisticatedbackpacks:pickup_upgrade", 1, "拾取升級"),
                "magnet": item_task("sophisticatedbackpacks:magnet_upgrade", 1, "磁鐵升級"),
                "feeding": item_task("sophisticatedbackpacks:feeding_upgrade", 1, "餵食升級"),
                "compacting": item_task("sophisticatedbackpacks:compacting_upgrade", 1, "壓縮升級"),
            },
            {
                "xp1": xp_reward(4),
                "pack1": selectable_pack(
                    "升級模組補給包",
                    [
                        ("opt_food", "farmersdelight:steak_and_potatoes", 6, "馬鈴薯牛排 ×6"),
                        ("opt_base", "sophisticatedbackpacks:upgrade_base", 3, "基礎升級模組 ×3"),
                        ("opt_iron", "minecraft:iron_ingot", 16, "鐵錠 ×16"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5bputility",
            (ux[4], uy),
            ["ch5bpcollect"],
            "sophisticatedbackpacks:stack_upgrade_tier_1",
            BG_ROUNDED,
            "行動工坊：合成、熔煉與堆疊",
            "把工作台、熔爐與倍率堆疊直接塞進背包。",
            [
                "打造讓背包化身為移動基地的三項核心模組：",
                "• 合成升級（Crafting）：隨時開啟 3×3 合成格。",
                "• 熔煉升級（Smelting）：旅途中自動燒製礦石與食物。",
                "• 堆疊升級 T1（Stack Upgrade Tier 1）：單格堆疊上限翻倍。",
                "",
                "後續也可挑戰更高階堆疊升級（T2～T4）、高爐／煙燻升級、經驗泵與永恆升級！",
            ],
            {
                "crafting": item_task("sophisticatedbackpacks:crafting_upgrade", 1, "合成升級"),
                "smelting": item_task("sophisticatedbackpacks:smelting_upgrade", 1, "熔煉升級"),
                "stack1": item_task("sophisticatedbackpacks:stack_upgrade_tier_1", 1, "堆疊升級 T1"),
            },
            {
                "xp1": xp_reward(4),
                "pack1": selectable_pack(
                    "工坊強化補給包",
                    [
                        ("opt_ironblk", "minecraft:iron_block", 2, "鐵方塊 ×2"),
                        ("opt_gold", "minecraft:gold_ingot", 12, "金錠 ×12"),
                        ("opt_exp", "minecraft:experience_bottle", 12, "經驗瓶 ×12"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5storagebox",
            (ux[5], uy),
            ["ch5bputility"],
            "sophisticatedstorage:chest",
            BG_ROUNDED,
            "基地倉儲：精製儲物箱與木桶",
            "把隨身背包的擴充智慧帶回基地倉庫。",
            [
                "製作精製儲物箱與精製木桶（任何木種皆可），為基地建立可無限擴充的收納系統。",
                "",
                "小提示：使用封箱膠帶（Packing Tape）就能連同內部物品打包搬移箱子；油漆刷（Paintbrush）則可替箱體上色分類。",
            ],
            {
                "chest": item_task("sophisticatedstorage:chest", 1, "精製儲物箱"),
                "barrel": item_task("sophisticatedstorage:barrel", 1, "精製木桶"),
            },
            {
                "xp1": xp_reward(3),
                "pack1": selectable_pack(
                    "倉庫建置補給包",
                    [
                        ("opt_oak", "minecraft:oak_log", 32, "橡木原木 ×32"),
                        ("opt_tape", "sophisticatedstorage:packing_tape", 2, "封箱膠帶 ×2"),
                        ("opt_base", "sophisticatedstorage:upgrade_base", 2, "倉儲升級基底 ×2"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5storagectrl",
            (ux[6], uy),
            ["ch5storagebox"],
            "sophisticatedstorage:controller",
            BG_ROUNDED,
            "倉儲中樞：階級升級與控制器",
            "串聯整面倉庫牆，統一進出物資。",
            [
                "製作基礎階級升級（可直接右鍵原地升級原版箱子／木桶）、倉儲控制器（Storage Controller）與倉儲連結器（Storage Link）。",
                "",
                "小提示：使用倉儲工具（Storage Tool）將分散的箱子綁定至控制器後，只需連接控制器便能一次管理所有相連容器；搭配倉儲 I/O（Storage I/O）更方便接管漏斗與輸送帶。",
            ],
            {
                "tier": item_task("sophisticatedstorage:basic_tier_upgrade", 1, "基礎階級升級"),
                "ctrl": item_task("sophisticatedstorage:controller", 1, "倉儲控制器"),
                "link": item_task("sophisticatedstorage:storage_link", 1, "倉儲連結器"),
            },
            {
                "xp1": xp_reward(5),
                "pack1": selectable_pack(
                    "中樞擴充禮包",
                    [
                        ("opt_goldtier", "sophisticatedstorage:basic_to_gold_tier_upgrade", 1, "基礎升黃金階級升級 ×1"),
                        ("opt_tool", "sophisticatedstorage:storage_tool", 1, "倉儲工具 ×1"),
                        ("opt_diamond", "minecraft:diamond", 4, "鑽石 ×4"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5tomsstart",
            (ux[7], uy),
            ["ch5storagectrl"],
            "toms_storage:storage_terminal",
            BG_ROUNDED,
            "萬箱一線：儲存終端",
            "告別翻箱倒櫃，一鍵搜尋全基地庫存。",
            [
                "製作湯姆簡易倉儲（Tom's Simple Storage）的庫存連接器（Inventory Connector）與儲存終端（Storage Terminal）。",
                "",
                "將庫存連接器緊貼倉儲控制器或相連箱群，再於側面裝上儲存終端即可統一檢索與存取所有物品；遠處倉庫可用庫存纜線（Inventory Cable）串接。",
            ],
            {
                "conn": item_task("toms_storage:inventory_connector", 1, "庫存連接器"),
                "term": item_task("toms_storage:storage_terminal", 1, "儲存終端"),
            },
            {
                "xp1": xp_reward(4),
                "pack1": selectable_pack(
                    "佈線材料補給包",
                    [
                        ("opt_cable", "toms_storage:inventory_cable", 16, "庫存纜線 ×16"),
                        ("opt_pearl", "minecraft:ender_pearl", 6, "終界珍珠 ×6"),
                        ("opt_glow", "minecraft:glowstone_dust", 24, "螢石粉 ×24"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5tomscraft",
            (ux[8], uy),
            ["ch5tomsstart"],
            "toms_storage:crafting_terminal",
            BG_ROUNDED,
            "合成終端：一站式造物",
            "直接從倉庫拉取材料，配合 JEI 秒速合成。",
            [
                "將儲存終端升級為合成終端（Crafting Terminal），從此再也不用為了做一個活塞跑遍五個箱子。",
                "",
                "小技巧：在終端介面點擊 JEI 配方的「+」號，系統會自動把倉庫內的材料補入合成格，大幅節省整理時間！",
            ],
            {
                "craft_term": item_task("toms_storage:crafting_terminal", 1, "合成終端"),
            },
            {
                "xp1": xp_reward(5),
                "pack1": selectable_pack(
                    "連線升級禮包",
                    [
                        ("opt_cconn", "toms_storage:inventory_cable_connector", 2, "纜線連接器 ×2"),
                        ("opt_diamond", "minecraft:diamond", 4, "鑽石 ×4"),
                        ("opt_emerald", "minecraft:emerald", 10, "綠寶石 ×10"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5storagehub",
            (ux[9], uy),
            ["ch5tomscraft"],
            "toms_storage:adv_wireless_terminal",
            BG_DIAMONDS,
            "智慧倉儲中樞：無線終端",
            "隨時隨地連線基地總倉，多人共享資源網！",
            [
                "製作無線終端（Wireless Terminal），並在鍛造台搭配獄髓升級鍛造模板與獄髓錠升級為進階無線終端（Advanced Wireless Terminal）。",
                "",
                "一般無線終端可延伸靠近終端時的操作距離；對著儲存／合成終端蹲下右鍵即可綁定進階無線終端。於終端 8 格內建造烽火台可解鎖全維度甚至跨維度存取——別忘了用 Open Parties & Claims 強制載入基地區塊！",
                "",
                "完成此里程碑將自動同步給附近 64 格內的隊友！",
            ],
            {
                "wireless": item_task("toms_storage:wireless_terminal", 1, "無線終端"),
                "adv_wireless": item_task("toms_storage:adv_wireless_terminal", 1, "進階無線終端"),
            },
            {
                "xp1": xp_reward(8),
                "bonus": item_reward("minecraft:golden_apple", 4, "金蘋果 ×4"),
                "pack1": selectable_pack(
                    "倉儲里程碑寶藏",
                    [
                        ("opt_netherite", "minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                        ("opt_diablk", "minecraft:diamond_block", 1, "鑽石方塊 ×1"),
                        ("opt_exp", "minecraft:experience_bottle", 24, "經驗瓶 ×24"),
                    ],
                ),
                "sync_nearby": sync_nearby_reward("ch5storagehub"),
            },
        )
    )

    # =========================================================================
    # Lower Track: Create Light Kinetics & Enchantment Industry (y = 52, 14 quests)
    # x = [-416, -352, -288, -224, -160, -96, -32, 32, 96, 160, 224, 288, 352, 416]
    # =========================================================================
    ly = 52
    lx = [-416 + 64 * i for i in range(14)]

    quests.append(
        make_quest(
            "ch5createinit",
            (lx[0], ly),
            [],
            "create:wrench",
            BG_GEARS,
            "機械動力啟程：扳手與護目鏡",
            "轉動齒輪之前，先備齊工程師的雙眼與雙手。",
            [
                "製作機械動力（Create 6.0.10）的兩樣必備工具：扳手與工程師護目鏡。",
                "",
                "• 扳手：右鍵旋轉方塊方向，蹲下右鍵瞬間拆卸機械零件。",
                "• 工程師護目鏡：戴在頭上即可檢視各機器的應力（SU）與轉速（RPM）。",
                "• 強大內建教學：游標移到任何 Create 物品上長按 W 鍵，就能觀看動態思索（Ponder）教學！",
            ],
            {
                "wrench": item_task("create:wrench", 1, "製作扳手"),
                "goggles": item_task("create:goggles", 1, "製作工程師護目鏡"),
            },
            {
                "xp1": xp_reward(2),
                "pack1": selectable_pack(
                    "工程新手工具包",
                    [
                        ("opt_andesite", "minecraft:andesite", 32, "安山岩 ×32"),
                        ("opt_iron", "minecraft:iron_ingot", 8, "鐵錠 ×8"),
                        ("opt_roll", "create:sweet_roll", 4, "蛋糕捲 ×4"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5andesite",
            (lx[1], ly),
            ["ch5createinit"],
            "create:andesite_alloy",
            BG_GEARS,
            "安山合金與基礎傳動",
            "所有齒輪與機械臂的起點。",
            [
                "用安山岩搭配鐵粒或鋅粒合成安山合金，並製作首批傳動桿與小齒輪。",
                "",
                "傳動桿負責直線傳遞旋轉動能；將「大齒輪」與「小齒輪」斜角嚙合時，轉速會直接加倍（相反則減半），是最直覺的變速方式。",
            ],
            {
                "alloy": item_task("create:andesite_alloy", 16, "安山合金 ×16"),
                "shaft": item_task("create:shaft", 8, "傳動桿 ×8"),
                "cog": item_task("create:cogwheel", 8, "齒輪 ×8"),
            },
            {
                "xp1": xp_reward(3),
                "pack1": selectable_pack(
                    "傳動擴充包",
                    [
                        ("opt_lcog", "create:large_cogwheel", 4, "大齒輪 ×4"),
                        ("opt_alloy", "create:andesite_alloy", 16, "安山合金 ×16"),
                        ("opt_zinc", "create:zinc_ingot", 12, "鋅錠 ×12"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5waterwheel",
            (lx[2], ly),
            ["ch5andesite"],
            "create:large_water_wheel",
            BG_GEARS,
            "穩定動能：大小水車",
            "讓永不止息的水流推動你的工坊。",
            [
                "建造水車與大型水車，為工坊提供 24 小時穩定運轉的旋轉應力。",
                "",
                "讓水流順著葉片方向包覆側面即可最大化輸出；大型水車轉速較慢但應力強勁，搭配大齒輪帶動小齒輪就能輕鬆拉高轉速。",
            ],
            {
                "small": item_task("create:water_wheel", 1, "製作水車"),
                "large": item_task("create:large_water_wheel", 1, "製作大型水車"),
            },
            {
                "xp1": xp_reward(3),
                "pack1": selectable_pack(
                    "水力工坊補給包",
                    [
                        ("opt_belt", "create:belt_connector", 8, "輸送帶 ×8"),
                        ("opt_kelp", "minecraft:dried_kelp", 24, "海帶乾 ×24"),
                        ("opt_tea", "create:builders_tea", 4, "建築工人茶 ×4"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5casing",
            (lx[3], ly),
            ["ch5waterwheel"],
            "create:andesite_casing",
            BG_GEARS,
            "機殼結構與轉向齒輪箱",
            "整潔佈線，讓軸線隨心轉向 90 度。",
            [
                "手持安山合金右鍵去皮原木即可取得安山機殼，這是前期大多數機器的核心材料。",
                "",
                "利用十字齒輪箱（Gearbox）與豎直十字齒輪箱，可以把原本僵硬的旋轉軸線整齊拐彎，工坊再也不會變成義大利麵！",
            ],
            {
                "casing": item_task("create:andesite_casing", 4, "安山機殼 ×4"),
                "gearbox": item_task("create:gearbox", 1, "十字齒輪箱"),
            },
            {
                "xp1": xp_reward(3),
                "pack1": selectable_pack(
                    "軸線整理包",
                    [
                        ("opt_vgear", "create:vertical_gearbox", 2, "豎直十字齒輪箱 ×2"),
                        ("opt_casing", "create:andesite_casing", 8, "安山機殼 ×8"),
                        ("opt_clutch", "create:clutch", 2, "離合器 ×2"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5press",
            (lx[4], ly),
            ["ch5casing"],
            "create:mechanical_press",
            BG_GEARS,
            "衝壓成形：金屬板材",
            "鏗！把錠類壓成所有進階機械必需的金屬板。",
            [
                "組裝機械衝壓機，將它放置在置物台（Depot）或輸送帶上方並空出一格空氣。",
                "",
                "通入動能後把鐵錠放上置物台，即可壓製成鐵板；銅錠、金錠與黃銅錠同樣能藉此加工為板材！",
            ],
            {
                "press": item_task("create:mechanical_press", 1, "機械衝壓機"),
                "sheets": item_task("create:iron_sheet", 8, "壓製鐵板 ×8"),
            },
            {
                "xp1": xp_reward(3),
                "pack1": selectable_pack(
                    "板材補給包",
                    [
                        ("opt_depot", "create:depot", 2, "置物台 ×2"),
                        ("opt_csheet", "create:copper_sheet", 12, "銅板 ×12"),
                        ("opt_gsheet", "create:golden_sheet", 8, "金板 ×8"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5mixer",
            (lx[5], ly),
            ["ch5press"],
            "create:mechanical_mixer",
            BG_GEARS,
            "攪拌工藝：混和與工作盆",
            "高速旋轉，開啟合金熔煉與批次加工。",
            [
                "製作機械攪拌器與工作盆（Basin），兩者之間同樣留出一格空氣。",
                "",
                "重要提示：機械攪拌器至少需要 30 RPM 才會運轉！如果用大型水車驅動，記得先以齒輪比加速後再接入攪拌器側邊的齒輪。",
            ],
            {
                "mixer": item_task("create:mechanical_mixer", 1, "機械攪拌器"),
                "basin": item_task("create:basin", 1, "工作盆"),
            },
            {
                "xp1": xp_reward(3),
                "pack1": selectable_pack(
                    "混和產線補給",
                    [
                        ("opt_funnel", "create:andesite_funnel", 4, "安山漏斗 ×4"),
                        ("opt_zinc", "create:zinc_ingot", 12, "鋅錠 ×12"),
                        ("opt_copper", "minecraft:copper_ingot", 16, "銅錠 ×16"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5fan",
            (lx[6], ly),
            ["ch5mixer"],
            "create:encased_fan",
            BG_GEARS,
            "御風加工：批量洗熔燻",
            "零燃料消耗，一次處理一整組物資的神器。",
            [
                "製作鼓風機（Encased Fan），讓氣流吹過不同介質來進行免費批量加工：",
                "• 吹過水：批量洗滌（礫石→鐵粒、沙子→黏土）。",
                "• 吹過火／營火：批量煙燻（瞬熟食物）。",
                "• 吹過岩漿：批量熔煉（免煤炭燒整組礦石）。",
                "• 吹過靈魂火／靈魂營火：批量纏魂。",
            ],
            {
                "fan": item_task("create:encased_fan", 1, "製作鼓風機"),
            },
            {
                "xp1": xp_reward(3),
                "pack1": selectable_pack(
                    "風力產線補給",
                    [
                        ("opt_chute", "create:chute", 8, "滑槽 ×8"),
                        ("opt_iron", "minecraft:iron_ingot", 12, "鐵錠 ×12"),
                        ("opt_stew", "farmersdelight:beef_stew", 6, "燉牛肉 ×6"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5sawdrill",
            (lx[7], ly),
            ["ch5fan"],
            "create:mechanical_saw",
            BG_GEARS,
            "自動化採集：機械鋸與鑽頭",
            "解放雙手，從原木收割到隧道掘進一手包辦。",
            [
                "製作機械鋸與機械鑽頭，打造你的第一個動態裝置！",
                "",
                "• 機械鋸：定點可加工原木與木板；裝在動力軸承（Mechanical Bearing）上更能一秒整棵砍伐樹木。",
                "• 機械鑽頭：可輕鬆破壞鵝卵石機產出或打造自動礦道掘進機；用強力膠（Super Glue）即可黏合多格結構。",
            ],
            {
                "saw": item_task("create:mechanical_saw", 1, "製作機械鋸"),
                "drill": item_task("create:mechanical_drill", 1, "製作機械鑽頭"),
            },
            {
                "xp1": xp_reward(4),
                "pack1": selectable_pack(
                    "動態裝置工具包",
                    [
                        ("opt_glue", "create:super_glue", 2, "強力膠 ×2"),
                        ("opt_bearing", "create:mechanical_bearing", 1, "動力軸承 ×1"),
                        ("opt_slime", "minecraft:slime_ball", 12, "史萊姆球 ×12"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5brass",
            (lx[8], ly),
            ["ch5sawdrill"],
            "create:brass_ingot",
            BG_GEARS,
            "烈焰加熱：黃銅時代",
            "捕捉烈焰使者，正式跨越自動化科技門檻。",
            [
                "前往地獄用「空的烈焰使者燃燒室」右鍵烈焰使者（或烈焰生怪磚）將牠捕獲，製成烈焰使者燃燒室。",
                "",
                "將它放在工作盆正下方並投入煤炭或岩漿加熱，再放入銅錠與鋅錠以機械攪拌器加熱混和，即可冶煉出開啟中後期科技的黃銅錠！",
            ],
            {
                "burner": item_task("create:blaze_burner", 1, "烈焰使者燃燒室"),
                "brass": item_task("create:brass_ingot", 8, "冶煉黃銅錠 ×8"),
            },
            {
                "xp1": xp_reward(5),
                "pack1": selectable_pack(
                    "黃銅冶煉禮包",
                    [
                        ("opt_brass", "create:brass_ingot", 12, "黃銅錠 ×12"),
                        ("opt_rod", "minecraft:blaze_rod", 8, "烈焰桿 ×8"),
                        ("opt_bsheet", "create:brass_sheet", 8, "黃銅板 ×8"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5deployer",
            (lx[9], ly),
            ["ch5brass"],
            "create:precision_mechanism",
            BG_GEARS,
            "精密裝配：黃銅機殼與機械手",
            "迎接你的第一條序列組裝生產線。",
            [
                "用黃銅錠右鍵去皮原木取得黃銅機殼，打造機械手（Deployer），並組裝出象徵工業里程碑的精密構件！",
                "",
                "序列組裝做法：讓金板沿輸送帶依序經過「裝有齒輪的機械手 → 裝有大齒輪的機械手 → 裝有鐵粒的機械手」，循環 5 次即可完成精密構件（有 80% 成功率，建議一次多放幾片金板）。",
            ],
            {
                "casing": item_task("create:brass_casing", 4, "黃銅機殼 ×4"),
                "deployer": item_task("create:deployer", 1, "機械手"),
                "mech": item_task("create:precision_mechanism", 1, "精密構件"),
            },
            {
                "xp1": xp_reward(5),
                "pack1": selectable_pack(
                    "精密工程禮包",
                    [
                        ("opt_mech", "create:precision_mechanism", 2, "精密構件 ×2"),
                        ("opt_tube", "create:electron_tube", 4, "真空管 ×4"),
                        ("opt_bfunnel", "create:brass_funnel", 4, "黃銅漏斗 ×4"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5crafter",
            (lx[10], ly),
            ["ch5deployer"],
            "create:crushing_wheel",
            BG_GEARS,
            "重型工業：機械合成與粉碎輪",
            "解鎖超大規格合成陣列與雙倍礦物粉碎。",
            [
                "先組裝至少 6 台機械合成器熟悉箭頭指向輸出端（用扳手調整方向，空位可用蓋板封閉），接著拼出 21 格陣列打造一對粉碎輪！",
                "",
                "讓兩顆粉碎輪相向內轉，即可高效率粉碎原礦產出額外礦粒與副產物，也是後續製作噴射背包大型配方的關鍵設施。",
            ],
            {
                "crafter": item_task("create:mechanical_crafter", 6, "機械合成器 ×6"),
                "wheel": item_task("create:crushing_wheel", 2, "粉碎輪 ×2"),
            },
            {
                "xp1": xp_reward(6),
                "pack1": selectable_pack(
                    "重工產線禮包",
                    [
                        ("opt_crafter", "create:mechanical_crafter", 9, "機械合成器 ×9"),
                        ("opt_cover", "create:crafter_slot_cover", 16, "合成器蓋板 ×16"),
                        ("opt_rsc", "create:rotation_speed_controller", 1, "轉速控制器 ×1"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5diving",
            (lx[11], ly),
            ["ch5crafter"],
            "create:copper_backtank",
            BG_GEARS,
            "高壓裝備：銅製背罐與潛水裝",
            "靠壓縮空氣自由潛入深海遺跡！",
            [
                "製作銅製背罐、銅製潛水頭盔與銅製潛水靴子。",
                "",
                "將背罐放在地上並從頂部通入旋轉動能（轉速越快充氣越快）即可蓄壓；穿戴整套潛水裝不僅能水下呼吸，還能在海底靈活行走。日後可進一步升級為耐熔岩的獄髓潛水裝！",
            ],
            {
                "tank": item_task("create:copper_backtank", 1, "銅製背罐"),
                "helm": item_task("create:copper_diving_helmet", 1, "銅製潛水頭盔"),
                "boots": item_task("create:copper_diving_boots", 1, "銅製潛水靴子"),
            },
            {
                "xp1": xp_reward(5),
                "pack1": selectable_pack(
                    "深潛裝備補給",
                    [
                        ("opt_copper", "minecraft:copper_ingot", 24, "銅錠 ×24"),
                        ("opt_scrap", "minecraft:netherite_scrap", 2, "獄髓碎片 ×2"),
                        ("opt_brass", "create:brass_ingot", 12, "黃銅錠 ×12"),
                    ],
                ),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5jetpack",
            (lx[12], ly),
            ["ch5diving"],
            "create_jetpack:jetpack",
            BG_GEARS,
            "衝破天際：機械噴射背包",
            "壓縮空氣推動自由飛行，建築與探索利器！",
            [
                "在大型機械合成器陣列中，結合終界取得的鞘翅（Elytra）、銅製背罐、精密構件、黃銅板、滑槽與傳動桿，打造機械噴射背包（Create Jetpack）。",
                "",
                "與銅製背罐一樣透過旋轉動能充氣，穿戴後支援懸停與動力飛行，也能在鍛造台升級為獄髓噴射背包！",
                "",
                "完成此任務將自動同步給附近 64 格內的隊友！",
            ],
            {
                "jetpack": item_task("create_jetpack:jetpack", 1, "機械噴射背包"),
            },
            {
                "xp1": xp_reward(8),
                "pack1": selectable_pack(
                    "空中征服者補給",
                    [
                        ("opt_diamond", "minecraft:diamond", 6, "鑽石 ×6"),
                        ("opt_netherite", "minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                        ("opt_tpl", "create_dragons_plus:blaze_upgrade_smithing_template", 1, "烈焰升級鍛造模板 ×1"),
                    ],
                ),
                "sync_nearby": sync_nearby_reward("ch5jetpack"),
            },
        )
    )

    quests.append(
        make_quest(
            "ch5createmaster",
            (lx[13], ly),
            ["ch5jetpack"],
            "create_enchantment_industry:blaze_enchanter",
            BG_DIAMONDS,
            "附魔工業大師：烈焰附魔與複製",
            "回收液態經驗、烈焰強化、無限複製附魔書！",
            [
                "精通機械動力：附魔工業（CEI 2.4.2）核心設備：",
                "• 機械砂輪（Mechanical Grindstone）：安山合金×8＋傳動桿，研磨拋光並剝離附魔回收液態經驗。",
                "• 烈焰附魔師（Blaze Enchanter）：於鍛造台以烈焰升級鍛造模板＋烈焰燃燒室＋附魔台升級，供應液態經驗即可進行強化與模板附魔。",
                "• 印刷機（Printer）：黃銅板＋注液器＋鐵方塊，消耗液態經驗輕鬆複製附魔書、成書與旗幟圖案！",
                "",
                "進階玩法：再於鍛造台搭配鐵砧升級出烈焰鍛造師（Blaze Forger）無懲罰融合裝備、製作經驗艙口（Experience Hatch）存取儲罐，並將超級經驗方塊壓製成超級附魔模板（Super Enchanting Template），突破附魔等級上限！",
                "",
                "完成此里程碑將自動同步給附近 64 格內的隊友！",
            ],
            {
                "grindstone": item_task(
                    "create_enchantment_industry:mechanical_grindstone",
                    1,
                    "機械砂輪",
                ),
                "enchanter": item_task(
                    "create_enchantment_industry:blaze_enchanter",
                    1,
                    "烈焰附魔師",
                ),
                "printer": item_task(
                    "create_enchantment_industry:printer",
                    1,
                    "印刷機",
                ),
            },
            {
                "xp1": xp_reward(10),
                "exp_bottles": item_reward("minecraft:experience_bottle", 24, "經驗瓶 ×24"),
                "pack1": selectable_pack(
                    "附魔宗師典藏禮包",
                    [
                        ("opt_superxp", "create_enchantment_industry:super_experience_nugget", 8, "超級經驗顆粒 ×8"),
                        ("opt_netherite", "minecraft:netherite_ingot", 2, "獄髓錠 ×2"),
                        ("opt_diablk", "minecraft:diamond_block", 1, "鑽石方塊 ×1"),
                    ],
                ),
                "sync_nearby": sync_nearby_reward("ch5createmaster"),
            },
        )
    )

    return quests


def collect_item_ids(obj: Any, found: list[tuple[str, str]], path: str = "") -> None:
    if isinstance(obj, dict):
        t = obj.get("type")
        if t == "heracles:item":
            item_val = obj.get("item")
            if isinstance(item_val, str):
                found.append((path + ".item", item_val))
            elif isinstance(item_val, dict):
                found.append((path + ".item.id", str(item_val.get("id", ""))))
        for k, v in obj.items():
            collect_item_ids(v, found, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            collect_item_ids(v, found, f"{path}[{i}]")


def validate(quests: list[tuple[str, dict[str, Any]]]) -> None:
    with REGISTRY_INDEX_PATH.open("r", encoding="utf-8") as f:
        idx = json.load(f)
    valid_items = set(idx["items"])
    valid_tags = {t if t.startswith("#") else f"#{t}" for t in idx["item_tags"]}

    with REGISTRY_CH5_PATH.open("r", encoding="utf-8") as f:
        ch5_reg = json.load(f)
    ch5_items = {
        entry["id"]
        for group in ch5_reg["items"].values()
        for entry in group
    }

    assert len(quests) == 24, f"Expected 24 quests, got {len(quests)}"

    ids = [q[0] for q in quests]
    assert len(set(ids)) == len(ids), "Duplicate quest IDs!"
    for qid in ids:
        assert QUEST_ID_RE.match(qid), f"Invalid quest ID format: {qid}"

    for reserved in ("ch5storagehub", "ch5createmaster"):
        assert reserved in ids, f"Missing reserved ID: {reserved}"

    quest_map = dict(quests)
    coords: dict[tuple[int, int], str] = {}
    upper_count = 0
    lower_count = 0
    not_in_ch5_reg: set[str] = set()

    for qid, qdata in quests:
        # Dependencies check
        for dep in qdata["dependencies"]:
            assert dep in quest_map, f"{qid}: unknown dependency {dep}"

        # Display & coordinates
        disp = qdata["display"]
        assert disp["title"].strip(), f"{qid}: empty title"
        assert isinstance(disp["description"], list) and len(disp["description"]) >= 1
        assert disp["icon_background"] in VALID_BACKGROUNDS, f"{qid}: invalid icon_background"
        assert disp["icon"]["type"] == "heracles:item"
        assert isinstance(disp["icon"]["item"], dict), f"{qid}: icon must be object"

        pos_list = disp["groups"][GROUP_NAME]["position"]
        assert isinstance(pos_list, list) and len(pos_list) == 2
        pos = (pos_list[0], pos_list[1])
        assert pos not in coords, f"Coordinate collision at {pos}: {coords[pos]} vs {qid}"
        coords[pos] = qid
        if pos[1] < 0:
            upper_count += 1
        elif pos[1] > 0:
            lower_count += 1

        # Settings
        settings = qdata["settings"]
        assert settings["individual_progress"] is False
        assert settings["autoClaimRewards"] is False

        # Tasks
        assert len(qdata["tasks"]) >= 1, f"{qid}: no tasks"
        for tk, tv in qdata["tasks"].items():
            assert tv["type"] == "heracles:item", f"{qid}.{tk}: unexpected task type"
            assert tv["collection"] == "AUTOMATIC", f"{qid}.{tk}: must be AUTOMATIC"
            assert isinstance(tv["item"], str), f"{qid}.{tk}: task item must be bare string"
            assert isinstance(tv["icon"]["item"], dict), f"{qid}.{tk}: task icon must be object"

        # Rewards
        for rk, rv in qdata["rewards"].items():
            if rv["type"] == "heracles:xp":
                assert "xptype" in rv and "xpType" not in rv, f"{qid}.{rk}: use lowercase xptype"
                assert rv["xptype"] in ("LEVEL", "POINTS")
            elif rv["type"] == "heracles:item":
                assert isinstance(rv["item"], dict), f"{qid}.{rk}: reward item must be object"
            elif rv["type"] == "heracles:selectable":
                assert len(rv["rewards"]) >= 2, f"{qid}.{rk}: selectable needs >= 2 options"
                for ok, ov in rv["rewards"].items():
                    if ov["type"] == "heracles:item":
                        assert isinstance(ov["item"], dict), f"{qid}.{rk}.{ok}: must be object"
            elif rv["type"] == "heracles:command":
                if rk == "sync_nearby":
                    expected = f"heracles complete {qid} @a[distance=..64]"
                    assert rv["command"] == expected, f"{qid}: bad sync_nearby command: {rv['command']}"
                    assert isinstance(rv["icon"]["item"], dict)

        # Item ID registry check
        found_items: list[tuple[str, str]] = []
        collect_item_ids(qdata, found_items)
        for path, item_id in found_items:
            if item_id.startswith("#"):
                assert item_id in valid_tags, f"{qid} {path}: unknown tag {item_id}"
            else:
                assert item_id in valid_items, f"{qid} {path}: unknown item {item_id}"
                if item_id not in ch5_items:
                    not_in_ch5_reg.add(item_id)

    # Check required sync_nearby quests
    for must_sync in ("ch5storagehub", "ch5jetpack", "ch5createmaster"):
        assert "sync_nearby" in quest_map[must_sync]["rewards"], f"Missing sync_nearby on {must_sync}"

    # Check track counts
    assert upper_count == 10, f"Expected 10 upper quests, got {upper_count}"
    assert lower_count == 14, f"Expected 14 lower quests, got {lower_count}"

    # Check minimum Euclidean spacing
    pos_items = list(coords.items())
    min_dist = float("inf")
    for i in range(len(pos_items)):
        for j in range(i + 1, len(pos_items)):
            (x1, y1), q1 = pos_items[i]
            (x2, y2), q2 = pos_items[j]
            d = math.hypot(x2 - x1, y2 - y1)
            if d < min_dist:
                min_dist = d
            assert d >= 52, f"Spacing too tight ({d:.1f}) between {q1} and {q2}"

    # DAG topological sort (cycle check)
    indeg = {qid: 0 for qid in ids}
    adj: dict[str, list[str]] = {qid: [] for qid in ids}
    for qid, qdata in quests:
        for dep in qdata["dependencies"]:
            adj[dep].append(qid)
            indeg[qid] += 1
    queue = [qid for qid, deg in indeg.items() if deg == 0]
    visited = 0
    while queue:
        cur = queue.pop(0)
        visited += 1
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    assert visited == len(ids), f"Cycle detected in DAG! visited={visited}/{len(ids)}"

    xs = [p[0] for p in coords]
    ys = [p[1] for p in coords]
    cx = sum(xs) / len(xs)
    cy = sum(ys) / len(ys)

    print(f"VALIDATION PASSED: {len(quests)} quests (upper={upper_count}, lower={lower_count})")
    print(f"Bounding box: x=[{min(xs)}, {max(xs)}], y=[{min(ys)}, {max(ys)}], centroid=({cx:.1f}, {cy:.1f})")
    print(f"Min Euclidean spacing: {min_dist:.1f}")
    print(f"Verified items outside registry_ch5.json (present in registry_index.json): {sorted(not_in_ch5_reg)}")
    print(f"Reserved milestones: ch5storagehub, ch5createmaster (+ sync_nearby on ch5jetpack)")


def write_quests(quests: list[tuple[str, dict[str, Any]]]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any stale JSON inside our assigned folder only
    for old in OUT_DIR.glob("*.json"):
        old.unlink()
    for qid, qdata in quests:
        out_path = OUT_DIR / f"{qid}.json"
        with out_path.open("w", encoding="utf-8") as f:
            json.dump(qdata, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(f"Wrote {len(quests)} quest files to {OUT_DIR}")


def main() -> None:
    quests = build_quests()
    validate(quests)
    write_quests(quests)


if __name__ == "__main__":
    main()
