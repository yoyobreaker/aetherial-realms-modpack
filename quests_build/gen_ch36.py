#!/usr/bin/env python3
"""Deterministic Heracles 2.0.3 quest generator & validator for Chapters 3 and 6.

Outputs ONLY into:
  - /home/antigravity/mc-modpack/quests_src/heracles/quests/ch3combatloot/  (14 quests)
  - /home/antigravity/mc-modpack/quests_src/heracles/quests/ch6dungeonsbosses/ (20 quests)
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

ROOT = Path("/home/antigravity/mc-modpack")
REGISTRY_PATH = ROOT / "quests_build" / "registry_index.json"
QUESTS_OUT = ROOT / "quests_src" / "heracles" / "quests"

CH3_FOLDER = "ch3combatloot"
CH3_GROUP = "3. 神兵武裝與奇珍飾品"

CH6_FOLDER = "ch6dungeonsbosses"
CH6_GROUP = "6. 地牢征途與史詩 Boss"

BG = {
    "default": "heracles:textures/gui/quest_backgrounds/default.png",
    "rounded": "heracles:textures/gui/quest_backgrounds/rounded_squares.png",
    "circles": "heracles:textures/gui/quest_backgrounds/circles.png",
    "diamonds": "heracles:textures/gui/quest_backgrounds/diamonds.png",
    "pentagons": "heracles:textures/gui/quest_backgrounds/pentagons.png",
    "octagons": "heracles:textures/gui/quest_backgrounds/octagons.png",
}

ID_RE = re.compile(r"^[a-z0-9]+$")


def icon_item(item_id: str, count: int = 1) -> dict[str, Any]:
    return {
        "type": "heracles:item",
        "item": {"id": item_id, "count": count},
    }


def task_item(
    item_id: str,
    amount: int = 1,
    *,
    title: str | None = None,
    icon: str | None = None,
) -> dict[str, Any]:
    obj: dict[str, Any] = {
        "type": "heracles:item",
        "item": item_id,
        "amount": amount,
        "collection": "AUTOMATIC",
    }
    if title:
        obj["title"] = title
    if icon:
        obj["icon"] = icon_item(icon)
    elif not item_id.startswith("#"):
        obj["icon"] = icon_item(item_id)
    return obj


def task_check(title: str, icon: str) -> dict[str, Any]:
    return {
        "type": "heracles:check",
        "title": title,
        "icon": icon_item(icon),
    }


def task_kill(
    entity_id: str,
    amount: int = 1,
    *,
    title: str,
    icon: str,
) -> dict[str, Any]:
    return {
        "type": "heracles:kill_entity",
        "title": title,
        "icon": icon_item(icon),
        "entity": {"type": entity_id},
        "amount": amount,
    }


def task_structure(
    structure_id: str,
    *,
    title: str,
    icon: str,
) -> dict[str, Any]:
    return {
        "type": "heracles:structure",
        "title": title,
        "icon": icon_item(icon),
        "structures": structure_id,
    }


def task_advancement(
    adv_ids: list[str],
    *,
    title: str,
    icon: str,
) -> dict[str, Any]:
    return {
        "type": "heracles:advancement",
        "title": title,
        "icon": icon_item(icon),
        "advancements": adv_ids,
    }


def reward_xp(levels: int) -> dict[str, Any]:
    return {
        "type": "heracles:xp",
        "xptype": "LEVEL",
        "amount": levels,
    }


def reward_item(item_id: str, count: int = 1, title: str | None = None) -> dict[str, Any]:
    obj: dict[str, Any] = {
        "type": "heracles:item",
        "item": {"id": item_id, "count": count},
    }
    if title:
        obj["title"] = title
    return obj


def reward_selectable(
    title: str,
    options: list[tuple[str, int, str | None]],
    amount: int = 1,
) -> dict[str, Any]:
    keys = ["opt_a", "opt_b", "opt_c", "opt_d"]
    rewards_map: dict[str, Any] = {}
    for idx, (item_id, count, opt_title) in enumerate(options):
        rewards_map[keys[idx]] = reward_item(item_id, count, opt_title)
    return {
        "type": "heracles:selectable",
        "title": title,
        "amount": amount,
        "rewards": rewards_map,
    }


def reward_sync_nearby(quest_id: str) -> dict[str, Any]:
    return {
        "type": "heracles:command",
        "title": "同步附近隊友進度 (64格)",
        "icon": icon_item("minecraft:bell"),
        "command": f"heracles complete {quest_id} @a[distance=..64]",
    }


def build_quest(
    *,
    quest_id: str,
    group: str,
    pos: tuple[int, int],
    deps: list[str],
    title: str,
    subtitle: str,
    description: list[str],
    icon: str,
    bg: str,
    tasks: dict[str, Any],
    xp_levels: int,
    pack_title: str,
    pack_options: list[tuple[str, int, str | None]],
    extra_rewards: dict[str, Any] | None = None,
    sync_nearby: bool = False,
) -> tuple[str, dict[str, Any]]:
    rewards: dict[str, Any] = {
        "xp1": reward_xp(xp_levels),
        "pack1": reward_selectable(pack_title, pack_options),
    }
    if extra_rewards:
        rewards.update(extra_rewards)
    if sync_nearby:
        rewards["sync_nearby"] = reward_sync_nearby(quest_id)

    data: dict[str, Any] = {
        "dependencies": deps,
        "tasks": tasks,
        "rewards": rewards,
        "display": {
            "title": title,
            "subtitle": subtitle,
            "description": description,
            "icon": icon_item(icon),
            "icon_background": bg,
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
    return quest_id, data


def build_ch3() -> dict[str, dict[str, Any]]:
    g = CH3_GROUP
    quests = [
        # 1. Better Combat Fundamentals
        build_quest(
            quest_id="ch3bettercombat",
            group=g,
            pos=(-256, 0),
            deps=[],
            title="連擊藝術：戰鬥革新",
            subtitle="熟悉連段揮砍、攻擊距離與雙持戰鬥節奏。",
            description=[
                "本模組包搭載了 Better Combat 戰鬥系統，所有原版與模組近戰武器都擁有全新的動態揮砍動作與真實判定範圍。",
                "",
                "• 連擊機制：按住左鍵即可流暢打出多段連續攻擊，不同武器會有橫掃、突刺或重劈等招式。",
                "• 雙持武器：在副手裝備單手武器（例如細劍、彎刀、短刃）時，攻擊會自動交替揮出左右手連擊！",
                "• 攻擊距離：長槍、長戟與大劍能先發制人保持距離，但揮速較慢，請善用走位與盾牌節奏。",
                "",
                "閱讀並了解基礎機制後，即可勾選完成本任務。",
            ],
            icon="minecraft:wooden_sword",
            bg=BG["default"],
            tasks={
                "check_bc": task_check(
                    "已了解 Better Combat 連擊與雙持機制",
                    "minecraft:wooden_sword",
                )
            },
            xp_levels=2,
            pack_title="新人習武補給包",
            pack_options=[
                ("minecraft:bread", 8, "麵包 ×8"),
                ("minecraft:torch", 32, "火把 ×32"),
                ("minecraft:iron_ingot", 4, "鐵錠 ×4"),
            ],
        ),
        # 2. Iron Armor & Shield Kit
        build_quest(
            quest_id="ch3ironkit",
            group=g,
            pos=(-192, 0),
            deps=["ch3bettercombat"],
            title="鋼鐵守護套裝",
            subtitle="鍛造完整鐵甲與盾牌，穩固前線生存能力。",
            description=[
                "在挑戰地牢與各類模組神兵之前，一套可靠的鐵製防具加上盾牌是最穩健的起手裝備。",
                "",
                "盾牌能在關鍵時刻擋下骷髏箭矢、苦力怕爆炸與強敵重擊；配合單手劍還能進退自如。",
                "所有物品任務皆為自動偵測，不會消耗你的裝備。",
            ],
            icon="minecraft:iron_chestplate",
            bg=BG["default"],
            tasks={
                "helm": task_item("minecraft:iron_helmet", 1, title="擁有鐵製頭盔"),
                "chest": task_item("minecraft:iron_chestplate", 1, title="擁有鐵製胸甲"),
                "legs": task_item("minecraft:iron_leggings", 1, title="擁有鐵製護腿"),
                "boots": task_item("minecraft:iron_boots", 1, title="擁有鐵製靴子"),
                "shield": task_item("minecraft:shield", 1, title="擁有盾牌"),
            },
            xp_levels=3,
            pack_title="前線整備補給包",
            pack_options=[
                ("minecraft:iron_ingot", 8, "鐵錠 ×8"),
                ("farmersdelight:beef_stew", 4, "牛肉燉湯 ×4"),
                ("minecraft:coal", 24, "煤炭 ×24"),
            ],
        ),
        # 3. Simply Swords Entry
        build_quest(
            quest_id="ch3simplyentry",
            group=g,
            pos=(-128, -52),
            deps=["ch3ironkit"],
            title="簡易神兵入門",
            subtitle="鍛造第一把 Simply Swords 鐵製武器。",
            description=[
                "Simply Swords 擴充了十多種風格各異的冷兵器，每種武器都與 Better Combat 深度連動。",
                "",
                "推薦起手武器：",
                "• 長劍（Longsword）：平衡的攻擊距離與揮速，適合正面對決。",
                "• 雙刃劍（Twinblade）：華麗的雙手旋轉連擊，手感極佳。",
                "• 彎刀（Cutlass）：輕快俐落的單手武器，非常適合搭配盾牌或雙持。",
                "",
                "只要獲得任意一把鐵製 Simply Swords 武器即可完成任務（可使用 JEI 查詢合成表）。",
            ],
            icon="simplyswords:iron_longsword",
            bg=BG["default"],
            tasks={
                "any_iron_ss": task_item(
                    "#simplyswords:iron_gear",
                    1,
                    title="擁有任意一把鐵製 Simply Swords 武器",
                    icon="simplyswords:iron_longsword",
                )
            },
            xp_levels=3,
            pack_title="兵器工匠補給包",
            pack_options=[
                ("minecraft:iron_ingot", 10, "鐵錠 ×10"),
                ("minecraft:gold_ingot", 6, "金錠 ×6"),
                ("minecraft:experience_bottle", 6, "附魔之瓶 ×6"),
            ],
        ),
        # 4. Heavy Weapons
        build_quest(
            quest_id="ch3heavyweapons",
            group=g,
            pos=(-64, -104),
            deps=["ch3simplyentry"],
            title="重型兵刃：破陣之力",
            subtitle="揮舞大劍、巨斧或巨錘，享受範圍壓制感。",
            description=[
                "重型雙手武器犧牲副手盾牌與部分攻速，換取驚人的單擊傷害、擊退距離與大範圍橫掃。",
                "",
                "代表武器類型：",
                "• 大劍（Claymore）：極具魄力的寬廣弧形劈砍。",
                "• 巨斧（Greataxe）：毀滅性的重擊，對付群聚怪物十分痛快。",
                "• 巨錘（Greathammer）：厚重砸擊手感，搭配擊退走位效果拔群。",
                "• 其他選擇：長戟（Halberd）、長刀（Glaive）、巨鐮（Scythe）。",
                "",
                "取得任意一把重型武器（不限鐵／金／鑽石／獄髓材質）即可完成！",
            ],
            icon="simplyswords:iron_claymore",
            bg=BG["default"],
            tasks={
                "heavy_weapon": task_item(
                    "#simplyswords:heavy_weapons",
                    1,
                    title="擁有任意一把 Simply Swords 重型武器",
                    icon="simplyswords:iron_claymore",
                )
            },
            xp_levels=4,
            pack_title="重裝戰士補給包",
            pack_options=[
                ("minecraft:diamond", 2, "鑽石 ×2"),
                ("farmersdelight:steak_and_potatoes", 4, "牛排與馬鈴薯 ×4"),
                ("minecraft:emerald", 6, "綠寶石 ×6"),
            ],
        ),
        # 5. Agile Weapons
        build_quest(
            quest_id="ch3agileweapons",
            group=g,
            pos=(-64, 0),
            deps=["ch3simplyentry"],
            title="輕靈之刃：疾風連斬",
            subtitle="駕馭細劍、十手、戰輪與疾風太刀。",
            description=[
                "偏好靈活走位與高速連段的玩家，絕不能錯過輕量與敏捷型武器！",
                "",
                "代表武器類型：",
                "• 細劍（Rapier）：極快的直線突刺連擊，適合單體爆發。",
                "• 十手（Sai）：超輕巧短兵，雙持左右連打爽度滿點。",
                "• 戰輪（Chakram）：獨特環形雙持連斬，兼顧機動與風格。",
                "• 太刀（Katana）：中型兵器中以瀟灑滑順的拔刀連段著稱。",
                "",
                "取得任意一把輕量武器（#simplyswords:light_weapons）即可完成！",
            ],
            icon="simplyswords:iron_rapier",
            bg=BG["default"],
            tasks={
                "light_weapon": task_item(
                    "#simplyswords:light_weapons",
                    1,
                    title="擁有任意一把 Simply Swords 輕量武器",
                    icon="simplyswords:iron_rapier",
                )
            },
            xp_levels=4,
            pack_title="疾風劍士補給包",
            pack_options=[
                ("minecraft:diamond", 2, "鑽石 ×2"),
                ("minecraft:emerald", 6, "綠寶石 ×6"),
                ("minecraft:golden_carrot", 8, "金胡蘿蔔 ×8"),
            ],
        ),
        # 6. Diamond Arsenal
        build_quest(
            quest_id="ch3diamondarsenal",
            group=g,
            pos=(0, -52),
            deps=["ch3heavyweapons", "ch3agileweapons"],
            title="鑽石武裝躍升",
            subtitle="升級至鑽石胸甲與鑽石階級神兵。",
            description=[
                "當你熟悉各種武器節奏並收集足夠鑽石後，就可以打造主力鑽石武裝。",
                "",
                "推薦趁此階段準備附魔台與書櫃，為武器加上鋒利／耐久，為護甲加上保護，大幅降低探索地牢的風險。",
            ],
            icon="simplyswords:diamond_longsword",
            bg=BG["default"],
            tasks={
                "d_weapon": task_item(
                    "#simplyswords:diamond_gear",
                    1,
                    title="擁有任意一把鑽石 Simply Swords 武器",
                    icon="simplyswords:diamond_longsword",
                ),
                "d_chest": task_item(
                    "minecraft:diamond_chestplate",
                    1,
                    title="擁有鑽石胸甲",
                ),
            },
            xp_levels=5,
            pack_title="鑽石強化補給包",
            pack_options=[
                ("minecraft:diamond", 4, "鑽石 ×4"),
                ("minecraft:lapis_lazuli", 24, "青金石 ×24"),
                ("minecraft:experience_bottle", 10, "附魔之瓶 ×10"),
            ],
        ),
        # 7. Netherite Arsenal
        build_quest(
            quest_id="ch3netheritearsenal",
            group=g,
            pos=(64, -52),
            deps=["ch3diamondarsenal"],
            title="獄髓神兵鍛造",
            subtitle="使用鍛造模板將主力武器與胸甲晉升為獄髓。",
            description=[
                "前往地獄堡壘與豬布林堡壘收集獄髓升級鍛造模板，並於熔岩層挖掘遠古遺骸合成獄髓錠。",
                "",
                "獄髓階級的 Simply Swords 武器不僅火力大幅躍升，更是後續在鍛造台升級為「符文武器」的必備基底！",
            ],
            icon="simplyswords:netherite_claymore",
            bg=BG["default"],
            tasks={
                "n_weapon": task_item(
                    "#simplyswords:netherite_gear",
                    1,
                    title="擁有任意一把獄髓 Simply Swords 武器",
                    icon="simplyswords:netherite_claymore",
                ),
                "n_chest": task_item(
                    "minecraft:netherite_chestplate",
                    1,
                    title="擁有獄髓胸甲",
                ),
            },
            xp_levels=6,
            pack_title="符文前導補給包",
            pack_options=[
                ("simplyswords:runic_tablet", 1, "符文石板 ×1"),
                ("minecraft:netherite_scrap", 2, "獄髓碎片 ×2"),
                ("minecraft:experience_bottle", 16, "附魔之瓶 ×16"),
            ],
        ),
        # 8. Runic & Unique Legendary Weapons
        build_quest(
            quest_id="ch3runicuniques",
            group=g,
            pos=(128, -52),
            deps=["ch3netheritearsenal"],
            title="符文與傳說神器",
            subtitle="親手鍛造符文武器，並尋獲一把傳說獨特神兵。",
            description=[
                "Simply Swords 的巔峰在於兩大傳奇系統：",
                "",
                "1. 符文武器（Runic Weapons）：在鍛造台使用【符文石板（Runic Tablet）】＋【獄髓 Simply Swords 武器】＋【鑽石】即可鍛造！也可合成「符文熔爐（Runic Forge）」進一步探索。",
                "2. 獨特傳說武器（Uniques）：散落於各大強化地牢、廢棄礦坑、地獄與終界寶箱，部分亦由強敵掉落，如餘燼之刃（Emberblade）、霜降（Frostfall）、雷神之錘（Mjolnir）、星辰之鋒（Star's Edge）、噬魂者（Soulstealer）、守望者大劍（Watcher Claymore）與沉眠巫妖刃（Slumbering Lichblade）。",
                "",
                "同時獲得一把符文武器與一把傳說獨特武器，即可向隊友炫耀你的神兵收藏！",
            ],
            icon="simplyswords:emberblade",
            bg=BG["pentagons"],
            tasks={
                "runic": task_item(
                    "#simplyswords:runic_weapons",
                    1,
                    title="擁有任意一把符文武器",
                    icon="simplyswords:runic_katana",
                ),
                "unique": task_item(
                    "#simplyswords:uniques",
                    1,
                    title="擁有任意一把傳說獨特武器",
                    icon="simplyswords:emberblade",
                ),
            },
            xp_levels=8,
            pack_title="傳奇鍛造大禮包",
            pack_options=[
                ("minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                ("minecraft:golden_apple", 4, "金蘋果 ×4"),
                ("minecraft:diamond_block", 1, "鑽石方塊 ×1"),
            ],
            sync_nearby=True,
        ),
        # 9. Curios Accessories Slot Guide
        build_quest(
            quest_id="ch3curiosguide",
            group=g,
            pos=(-128, 52),
            deps=["ch3ironkit"],
            title="奇珍飾品欄位指南",
            subtitle="認識 Curios 飾品欄，裝備奇珍異寶獲得常駐被動。",
            description=[
                "打開背包介面，在人物立繪左上角可開啟 Curios 飾品欄位！",
                "",
                "可穿戴的飾品類型包括：頭部、臉部、項鍊、背部、腰帶、手部、腳部、戒指與護符等。",
                "• 奇珍飾品（Artifacts）無法直接合成，主要藏在地底營地的寶箱怪（Mimic）身上，或透過探索強化地牢寶箱取得。",
                "• 看到地底營地裡的孤單木箱要多加小心——敲開它可能會跳出兇猛的寶箱怪！",
                "",
                "了解飾品欄位置與寶箱怪來源後，即可勾選完成本任務。",
            ],
            icon="artifacts:crystal_heart",
            bg=BG["rounded"],
            tasks={
                "check_curios": task_check(
                    "已了解 Curios 飾品欄與寶箱怪機制",
                    "artifacts:crystal_heart",
                )
            },
            xp_levels=2,
            pack_title="尋寶啟程補給包",
            pack_options=[
                ("minecraft:gold_ingot", 6, "金錠 ×6"),
                ("waystones:warp_scroll", 2, "傳送捲軸 ×2"),
                ("minecraft:lantern", 8, "燈籠 ×8"),
            ],
        ),
        # 10. Artifacts Mobility
        build_quest(
            quest_id="ch3artmobility",
            group=g,
            pos=(-64, 104),
            deps=["ch3curiosguide"],
            title="奇珍機動：健步如飛",
            subtitle="收集足部移動飾品，大幅提升跑圖與閃避手感。",
            description=[
                "探索廣大世界與史詩地牢時，移動型奇珍飾品能帶來天翻地覆的便利：",
                "",
                "• 足部飾品：跑步鞋（Running Shoes）、水上疾衝靴（Aqua-Dashers）、兔子彈跳靴（Bunny Hoppers）、漫步者之靴（Strider Shoes）、雪靴（Snowshoes）、蛙鞋（Flippers）、貓咪拖鞋（Kitty Slippers）。",
                "• 其他超強機動好物：瓶裝雲（Cloud in a Bottle，空中二段跳）、氦氣紅鶴（Helium Flamingo，短暫漂浮）、雨傘（Umbrella，手持緩降兼擋箭）。",
                "",
                "獲得任意一件 Artifacts 足部飾品（#artifacts:slot/feet）即可完成！",
            ],
            icon="artifacts:running_shoes",
            bg=BG["default"],
            tasks={
                "feet_art": task_item(
                    "#artifacts:slot/feet",
                    1,
                    title="擁有任意一件足部奇珍飾品",
                    icon="artifacts:running_shoes",
                )
            },
            xp_levels=4,
            pack_title="疾行探險補給包",
            pack_options=[
                ("minecraft:emerald", 8, "綠寶石 ×8"),
                ("minecraft:golden_carrot", 8, "金胡蘿蔔 ×8"),
                ("minecraft:firework_rocket", 16, "煙火 ×16"),
            ],
        ),
        # 11. Artifacts Combat
        build_quest(
            quest_id="ch3artcombat",
            group=g,
            pos=(0, 52),
            deps=["ch3artmobility"],
            title="奇珍武藝：手套與項鍊",
            subtitle="搭配手部強化與項鍊圍巾，全面拉升實戰數值。",
            description=[
                "進攻與防禦型奇珍能與 Simply Swords 武器產生絕佳連鎖效果：",
                "",
                "• 手部飾品（Hands）：強力手套（Power Glove）、火焰護手（Fire Gauntlet）、野性之爪（Feral Claws，提高攻速）、吸血鬼手套（Vampiric Glove，攻擊回血）、枯萎手環（Withered Bracelet）。",
                "• 項鍊與圍巾（Necklace）：十字項鍊（Cross Necklace，延長無敵時間）、火焰／電擊／荊棘墜飾、驚恐項鍊（Panic Necklace）、幸運圍巾（Lucky Scarf，額外幸運挖掘）、隱形圍巾（Scarf of Invisibility）。",
                "",
                "分別取得一件手部飾品與一件項鍊／圍巾飾品即可完成。",
            ],
            icon="artifacts:power_glove",
            bg=BG["default"],
            tasks={
                "hands_art": task_item(
                    "#artifacts:slot/hands",
                    1,
                    title="擁有任意一件手部奇珍飾品",
                    icon="artifacts:power_glove",
                ),
                "neck_art": task_item(
                    "#artifacts:slot/necklace",
                    1,
                    title="擁有任意一件項鍊或圍巾飾品",
                    icon="artifacts:cross_necklace",
                ),
            },
            xp_levels=4,
            pack_title="實戰奇珍補給包",
            pack_options=[
                ("minecraft:diamond", 3, "鑽石 ×3"),
                ("minecraft:golden_apple", 2, "金蘋果 ×2"),
                ("minecraft:experience_bottle", 10, "附魔之瓶 ×10"),
            ],
        ),
        # 12. Artifacts Utility
        build_quest(
            quest_id="ch3artutility",
            group=g,
            pos=(64, 52),
            deps=["ch3artcombat"],
            title="奇珍實用：探勘神器",
            subtitle="取得臉部與腰帶飾品，從容面對黑暗、深海與熔岩。",
            description=[
                "實用型奇珍能替你的冒險省下大量麻煩：",
                "",
                "• 臉部飾品（Face）：夜視鏡（Night Vision Goggles，地底探險神物）與呼吸管（Snorkel，延長水下閉氣）。",
                "• 腰帶飾品（Belt）：萬能吸引器（Universal Attractor，自動吸附掉落物）、水晶之心（Crystal Heart，永久增加最大生命值）、黑曜石頭顱（Obsidian Skull，短暫防火抗性）、解毒瓶（Antidote Vessel）、瓶裝雲（Cloud in a Bottle）、歌萊圖騰（Chorus Totem）。",
                "",
                "分別取得一件臉部飾品與一件腰帶飾品即可完成。",
            ],
            icon="artifacts:night_vision_goggles",
            bg=BG["default"],
            tasks={
                "face_art": task_item(
                    "#artifacts:slot/face",
                    1,
                    title="擁有任意一件臉部奇珍飾品",
                    icon="artifacts:night_vision_goggles",
                ),
                "belt_art": task_item(
                    "#artifacts:slot/belt",
                    1,
                    title="擁有任意一件腰帶奇珍飾品",
                    icon="artifacts:universal_attractor",
                ),
            },
            xp_levels=4,
            pack_title="地底探勘補給包",
            pack_options=[
                ("minecraft:gold_ingot", 10, "金錠 ×10"),
                ("minecraft:emerald", 8, "綠寶石 ×8"),
                ("minecraft:obsidian", 8, "黑曜石 ×8"),
            ],
        ),
        # 13. Overflowing Bars & High Armor Milestone
        build_quest(
            quest_id="ch3higharmor",
            group=g,
            pos=(128, 52),
            deps=["ch3netheritearsenal", "ch3artutility"],
            title="鐵壁之軀：多層生命與護甲",
            subtitle="湊齊全套獄髓護甲，見證 Overflowing Bars 的視覺突破。",
            description=[
                "本模組包內建 Overflowing Bars，當你的生命值超過 20 點或護甲值突破上限時，狀態列不會塞滿整個螢幕，而是自動以不同顏色疊加顯示第二層、第三層血條與護甲值！",
                "",
                "搭配水晶之心（Crystal Heart）、全套獄髓裝備、保護附魔與抗性增益，能讓你在 Cataclysm 史詩 Boss 的連環猛攻下依然站得住腳。",
                "",
                "達成原版【用殘骸遮蔽我（全套獄髓盔甲）】進度，並勾選確認了解多層狀態列機制即可完成！",
            ],
            icon="minecraft:netherite_chestplate",
            bg=BG["rounded"],
            tasks={
                "netherite_set": task_advancement(
                    ["minecraft:nether/netherite_armor"],
                    title="獲得全套獄髓護甲（成就：用殘骸遮蔽我）",
                    icon="minecraft:netherite_helmet",
                ),
                "check_ob": task_check(
                    "已確認 Overflowing Bars 多層血量與護甲機制",
                    "minecraft:netherite_chestplate",
                ),
            },
            xp_levels=6,
            pack_title="鐵壁防護補給包",
            pack_options=[
                ("minecraft:golden_apple", 4, "金蘋果 ×4"),
                ("minecraft:netherite_scrap", 2, "獄髓碎片 ×2"),
                ("minecraft:diamond_block", 1, "鑽石方塊 ×1"),
            ],
        ),
        # 14. Reserved Milestone: ch3fullygeared
        build_quest(
            quest_id="ch3fullygeared",
            group=g,
            pos=(192, 0),
            deps=["ch3runicuniques", "ch3higharmor"],
            title="武裝完備",
            subtitle="神兵、重甲、奇珍與保命物資就位，隨時迎戰史詩 Boss！",
            description=[
                "恭喜你將戰力推向全新境界！手中的符文神兵、傳說武器、全套獄髓護甲與全身 Curios 奇珍飾品已能應對絕大多數威脅。",
                "",
                "踏進大型地牢或挑戰災變 Boss 前，別忘了隨身帶上不死圖騰與金蘋果以防萬一。",
                "此為第三章最終里程碑，也是邁向第八章【世界征服者】的重要基石！",
            ],
            icon="minecraft:netherite_sword",
            bg=BG["diamonds"],
            tasks={
                "totem": task_item(
                    "minecraft:totem_of_undying",
                    1,
                    title="隨身備有不死圖騰 ×1",
                ),
                "gapple": task_item(
                    "minecraft:golden_apple",
                    4,
                    title="隨身備有金蘋果 ×4",
                ),
            },
            xp_levels=10,
            pack_title="武裝完備榮耀禮包",
            pack_options=[
                ("minecraft:netherite_ingot", 2, "獄髓錠 ×2"),
                ("minecraft:enchanted_golden_apple", 1, "附魔金蘋果 ×1"),
                ("minecraft:experience_bottle", 24, "附魔之瓶 ×24"),
            ],
            sync_nearby=True,
        ),
    ]
    return {qid: q for qid, q in quests}


def build_ch6() -> dict[str, dict[str, Any]]:
    g = CH6_GROUP
    quests = [
        # 1. Overworld Dungeon Crawl
        build_quest(
            quest_id="ch6dungeoncrawl",
            group=g,
            pos=(-256, 0),
            deps=[],
            title="地底試煉：地牢與廢礦",
            subtitle="探索強化版地下地牢與廢棄礦坑。",
            description=[
                "在 YUNG's Better Dungeons 與 Better Mineshafts 的翻新下，地底不再只有單調的方盒刷怪籠！",
                "",
                "你會遇見多層結構的骷髏地牢、殭屍地牢、蜘蛛洞穴，以及隨著生態域改變風格的巨大廢棄礦坑。",
                "裡面不僅有豐富礦物與戰利品寶箱，也是尋找奇珍飾品與 Simply Swords 獨特武器的好去處！",
            ],
            icon="minecraft:lantern",
            bg=BG["circles"],
            tasks={
                "bd": task_structure(
                    "#betterdungeons:better_dungeons",
                    title="探索一座 Better Dungeons 強化地牢",
                    icon="minecraft:bone",
                ),
                "bm": task_structure(
                    "#bettermineshafts:better_mineshafts",
                    title="探索一座 Better Mineshafts 廢棄礦坑",
                    icon="minecraft:iron_axe",
                ),
            },
            xp_levels=4,
            pack_title="地底探險補給包",
            pack_options=[
                ("minecraft:torch", 48, "火把 ×48"),
                ("minecraft:iron_ingot", 10, "鐵錠 ×10"),
                ("farmersdelight:beef_stew", 4, "牛肉燉湯 ×4"),
            ],
        ),
        # 2. Stronghold & Ruins
        build_quest(
            quest_id="ch6stronghold",
            group=g,
            pos=(-192, -156),
            deps=["ch6dungeoncrawl"],
            title="遠古要塞之門",
            subtitle="投擲終界之眼，尋訪宏偉的強化終界要塞。",
            description=[
                "YUNG's Better Strongholds 將通往終界的要塞全面升級成迷宮般的地下堡壘，包含圖書館、軍械庫、監獄、儲藏室與莊嚴的傳送門大廳。",
                "",
                "探索時記得做好路標記號，也可以攜帶 Waystone 傳送石，方便日後與隊友隨時集結前往終界！",
            ],
            icon="minecraft:ender_eye",
            bg=BG["circles"],
            tasks={
                "sh": task_structure(
                    "betterstrongholds:stronghold",
                    title="發現一座強化終界要塞",
                    icon="minecraft:ender_eye",
                )
            },
            xp_levels=5,
            pack_title="要塞遠征補給包",
            pack_options=[
                ("minecraft:ender_eye", 4, "終界之眼 ×4"),
                ("minecraft:diamond", 4, "鑽石 ×4"),
                ("waystones:warp_scroll", 2, "傳送捲軸 ×2"),
            ],
            sync_nearby=True,
        ),
        # 3. Dungeons & Taverns Expedition
        build_quest(
            quest_id="ch6taverns",
            group=g,
            pos=(-192, 0),
            deps=["ch6dungeoncrawl"],
            title="酒館與荒原秘境",
            subtitle="走訪冒險者酒館，並攻陷掠奪者或荒野前哨。",
            description=[
                "Dungeons & Taverns（命名空間 nova_structures）在主世界、地獄與終界增添了數十座風格獨具的結構。",
                "",
                "• 各地生態域會出現溫馨的「冒險者酒館（Tavern）」，內有製圖師交易線索、物資箱與休整據點。",
                "• 主世界還隱藏著掠奪者莊園（Illager Manor）、秘密藏身處（Illager Hideout）、劇毒巢穴（Toxic Lair）、寒霜堡壘（Lone Citadel）等高難度據點。",
                "",
                "造訪任意一座酒館與任意一座掠奪者相關結構即可完成！",
            ],
            icon="minecraft:emerald",
            bg=BG["circles"],
            tasks={
                "tavern": task_structure(
                    "#nova_structures:taverns",
                    title="造訪任意一座冒險者酒館",
                    icon="farmersdelight:roast_chicken",
                ),
                "illager": task_structure(
                    "#nova_structures:illager_structures",
                    title="探索任意一座掠奪者據點結構",
                    icon="minecraft:crossbow",
                ),
            },
            xp_levels=4,
            pack_title="酒館休整補給包",
            pack_options=[
                ("minecraft:emerald", 8, "綠寶石 ×8"),
                ("farmersdelight:roast_chicken", 4, "烤雞大餐 ×4"),
                ("minecraft:gold_ingot", 8, "金錠 ×8"),
            ],
        ),
        # 4. Mutant Monsters I
        build_quest(
            quest_id="ch6mutantbrutes",
            group=g,
            pos=(-192, 156),
            deps=["ch6dungeoncrawl"],
            title="變異獵殺 I：殭屍與骷髏",
            subtitle="討伐夜幕中狂暴的變異殭屍與變異骷髏。",
            description=[
                "Mutant Monsters 讓經典怪物經歷可怕的突變，體型暴漲且擁有毀滅性技能！",
                "",
                "• 變異殭屍（Mutant Zombie）：會將你高高砸飛並震擊地面，倒地後若未點火燒盡，還會一次次爬起復活！",
                "• 變異骷髏（Mutant Skeleton）：連射多重箭雨並揮舞肋骨橫掃，擊敗後會掉落骨塊素材，可合成「變異骷髏護甲」。",
                "",
                "小提示：夜晚會在主世界低機率生成，也可用「X 化學藥劑（Chemical X）」親自誘導變異！",
            ],
            icon="mutantmonsters:hulk_hammer",
            bg=BG["pentagons"],
            tasks={
                "mz": task_kill(
                    "mutantmonsters:mutant_zombie",
                    1,
                    title="擊敗變異殭屍",
                    icon="mutantmonsters:hulk_hammer",
                ),
                "ms": task_kill(
                    "mutantmonsters:mutant_skeleton",
                    1,
                    title="擊敗變異骷髏",
                    icon="mutantmonsters:mutant_skeleton_skull",
                ),
            },
            xp_levels=6,
            pack_title="變異狩獵補給包",
            pack_options=[
                ("minecraft:diamond", 4, "鑽石 ×4"),
                ("minecraft:golden_apple", 3, "金蘋果 ×3"),
                ("mutantmonsters:chemical_x", 2, "X 化學藥劑 ×2"),
            ],
            sync_nearby=True,
        ),
        # 5. When Dungeons Arise Conquest
        build_quest(
            quest_id="ch6dungeonsarise",
            group=g,
            pos=(-128, 0),
            deps=["ch6taverns"],
            title="雄偉遺蹟：荒原劫匪塔",
            subtitle="挑戰 When Dungeons Arise 的壯闊巨型建築。",
            description=[
                "When Dungeons Arise 在世界各地生成令人屏息的史詩級巨型遺蹟，例如天空飛艇、劫匪高塔、鍛造熔爐、修道院與設拉子宮殿。",
                "",
                "本任務目標為攻克【劫匪高塔（Bandit Towers）】！",
                "• 尋找秘訣：可在村莊與製圖師村民購買對應的探險家地圖（支援 Bandit Towers、Illager Fort、Foundry、Keep Kayra、Shiraz Palace 等）。",
                "• 塔內敵人數量極多、火力密集，建議與隊友攜帶盾牌與恢復料理並肩攻略！",
            ],
            icon="minecraft:compass",
            bg=BG["pentagons"],
            tasks={
                "bt": task_structure(
                    "dungeons_arise:bandit_towers",
                    title="發現並攻略荒原劫匪塔",
                    icon="minecraft:compass",
                )
            },
            xp_levels=6,
            pack_title="遺蹟遠征補給包",
            pack_options=[
                ("minecraft:diamond", 5, "鑽石 ×5"),
                ("minecraft:golden_apple", 3, "金蘋果 ×3"),
                ("minecraft:experience_bottle", 12, "附魔之瓶 ×12"),
            ],
            sync_nearby=True,
        ),
        # 6. Mutant Monsters II
        build_quest(
            quest_id="ch6mutantterrors",
            group=g,
            pos=(-128, 156),
            deps=["ch6mutantbrutes"],
            title="變異獵殺 II：苦力怕與終界",
            subtitle="迎戰最具破壞力的變異苦力怕與變異終界使者。",
            description=[
                "相較於前兩種，變異苦力怕與變異終界使者更加詭譎致命：",
                "",
                "• 變異苦力怕（Mutant Creeper）：四足躍擊、召喚迷你苦力怕，死亡後會留下劇烈內爆的苦力怕蛋，獲得的碎片可打造「苦力怕碎片」。",
                "• 變異終界使者（Mutant Enderman）：會製造分身、瞬移並抓起方塊投擲！擊敗後會掉落強力的「終界之魂手（Endersoul Hand）」。",
                "",
                "建議帶著水桶、弓箭與充足血量再挑戰牠們！",
            ],
            icon="mutantmonsters:endersoul_hand",
            bg=BG["pentagons"],
            tasks={
                "mc": task_kill(
                    "mutantmonsters:mutant_creeper",
                    1,
                    title="擊敗變異苦力怕",
                    icon="mutantmonsters:creeper_shard",
                ),
                "me": task_kill(
                    "mutantmonsters:mutant_enderman",
                    1,
                    title="擊敗變異終界使者",
                    icon="mutantmonsters:endersoul_hand",
                ),
            },
            xp_levels=7,
            pack_title="變異終獵補給包",
            pack_options=[
                ("minecraft:netherite_scrap", 2, "獄髓碎片 ×2"),
                ("minecraft:totem_of_undying", 1, "不死圖騰 ×1"),
                ("minecraft:ender_pearl", 8, "終界珍珠 ×8"),
            ],
            sync_nearby=True,
        ),
        # 7. Mowzie's Mobs 1: Ferrous Wroughtnaut
        build_quest(
            quest_id="ch6wroughtnaut",
            group=g,
            pos=(-64, -52),
            deps=["ch6dungeonsarise"],
            title="鍛鋼守護者：鍛鋼盔甲",
            subtitle="深入地下密室，尋找背部破綻擊敗鋼鐵騎士。",
            description=[
                "鍛鋼盔甲（Ferrous Wroughtnaut）沉睡於地底深處的【鍛鋼密室（Wrought Chamber）】，全身幾乎刀槍不入。",
                "",
                "攻略要點：",
                "• 正面攻擊只會被金屬鎧甲彈開，你必須引誘牠揮出垂直重劈，趁巨斧卡進地面時繞到身後猛攻背部！",
                "• 擊敗後必掉極具特色的【千金之斧（Axe of a Thousand Metals）】與【鍛鋼頭盔（Wrought Helm）】。",
            ],
            icon="mowziesmobs:wrought_axe",
            bg=BG["pentagons"],
            tasks={
                "kill_fw": task_kill(
                    "mowziesmobs:ferrous_wroughtnaut",
                    1,
                    title="擊敗鍛鋼盔甲",
                    icon="mowziesmobs:wrought_helmet",
                )
            },
            xp_levels=6,
            pack_title="鍛鋼戰利補給包",
            pack_options=[
                ("minecraft:iron_ingot", 24, "鐵錠 ×24"),
                ("minecraft:diamond", 4, "鑽石 ×4"),
                ("minecraft:golden_apple", 3, "金蘋果 ×3"),
            ],
            sync_nearby=True,
        ),
        # 8. Mowzie's Mobs 2: Umvuthi the Sunbird
        build_quest(
            quest_id="ch6umvuthi",
            group=g,
            pos=(-64, 52),
            deps=["ch6dungeonsarise"],
            title="烈陽之鳥：烏姆武希",
            subtitle="造訪莽原太陽祭壇，對決太陽鳥酋長。",
            description=[
                "烏姆武希（Umvuthi, the Sunbird）統治著熱帶莽原的【烏姆武薩那聖林（Umvuthana Grove）】。",
                "",
                "• 牠會召喚戴面具的族人護衛，並釋放炙熱的太陽射線與烈焰爆炸。",
                "• 若配戴面具靠近可和平交易換取【太陽的祝福（Receive Sun's Blessing）】，但本任務挑戰的是正面擊敗這位太陽鳥領袖並奪取【日炎面具（Sol Visage）】！",
            ],
            icon="mowziesmobs:sol_visage",
            bg=BG["pentagons"],
            tasks={
                "kill_um": task_kill(
                    "mowziesmobs:umvuthi",
                    1,
                    title="擊敗烏姆武希（太陽鳥）",
                    icon="mowziesmobs:sol_visage",
                )
            },
            xp_levels=7,
            pack_title="烈陽戰利補給包",
            pack_options=[
                ("minecraft:gold_ingot", 16, "金錠 ×16"),
                ("minecraft:golden_apple", 4, "金蘋果 ×4"),
                ("minecraft:experience_bottle", 14, "附魔之瓶 ×14"),
            ],
            sync_nearby=True,
        ),
        # 9. Mowzie's Mobs 3: Frostmaw
        build_quest(
            quest_id="ch6frostmaw",
            group=g,
            pos=(0, -52),
            deps=["ch6dungeonsarise"],
            title="極寒巨獸：冬之靈",
            subtitle="踏入積雪荒原，喚醒並戰勝守護冰晶的巨獸。",
            description=[
                "冬之靈（Frostmaw）沉眠於冰原雪山（Frostmaw Spawn），雙掌緊抱著珍貴的【冰之結晶（Ice Crystal）】。",
                "",
                "• 戰鬥時牠會噴出冰霜吐息凍結敵人、揮掌猛拍並製造冰刺突襲，務必善用掩體與走位拉開距離。",
                "• 擊敗後可取得強力的冰之結晶（能施放寒冰吐息攻擊敵人！）。",
            ],
            icon="mowziesmobs:ice_crystal",
            bg=BG["pentagons"],
            tasks={
                "kill_fm": task_kill(
                    "mowziesmobs:frostmaw",
                    1,
                    title="擊敗冬之靈",
                    icon="mowziesmobs:ice_crystal",
                )
            },
            xp_levels=7,
            pack_title="極寒戰利補給包",
            pack_options=[
                ("minecraft:diamond", 5, "鑽石 ×5"),
                ("minecraft:totem_of_undying", 1, "不死圖騰 ×1"),
                ("minecraft:experience_bottle", 14, "附魔之瓶 ×14"),
            ],
            sync_nearby=True,
        ),
        # 10. Mowzie's Mobs 4: Tongbi the Sculptor
        build_quest(
            quest_id="ch6sculptor",
            group=g,
            pos=(0, 52),
            deps=["ch6dungeonsarise"],
            title="巖石雕師：通比之試",
            subtitle="登上山頂修道院，完成通比的大地試煉。",
            description=[
                "通比（Tongbi, the Sculptor）隱居在高山之巔的【修道院（Monastery）】。",
                "",
                "與其他直接開戰的頭目不同，通比會邀請你參加限時平台跳躍試煉：",
                "• 試煉規則：禁止放置方塊、破壞方塊、傳送或飛行，必須憑實力抵達終點並右鍵點擊通比！",
                "• 通過試煉即可獲得成就【You Must Believe】並贏得神妙武器【裂地護臂（Earthrend Gauntlet）】，能抬起巨石投擲、鑽地潛行並升起土柱！",
            ],
            icon="mowziesmobs:earthrend_gauntlet",
            bg=BG["pentagons"],
            tasks={
                "sculptor_trial": task_advancement(
                    ["mowziesmobs:sculptor_challenge"],
                    title="完成通比的修道院試煉",
                    icon="mowziesmobs:earthrend_gauntlet",
                )
            },
            xp_levels=7,
            pack_title="地術修煉補給包",
            pack_options=[
                ("minecraft:emerald", 16, "綠寶石 ×16"),
                ("minecraft:diamond", 5, "鑽石 ×5"),
                ("minecraft:golden_apple", 4, "金蘋果 ×4"),
            ],
            sync_nearby=True,
        ),
        # 11. Aquamirae: Ice Maze & Captain Cornelia
        build_quest(
            quest_id="ch6aquamirae",
            group=g,
            pos=(-64, 156),
            deps=["ch6mutantterrors"],
            title="冰封船塚：柯妮莉雅船長",
            subtitle="勇闖死海冰迷宮，吹響貝殼號角召喚幽靈船長。",
            description=[
                "在寒冷海洋的冰封深處，隱藏著 Aquamirae 的詭譎領域——【冰之迷宮 / 船隻墳場】！",
                "",
                "攻略步驟：",
                "1. 在冰迷宮探索擱淺海盜船與前哨，尋找【貝殼號角（Shell Horn）】與【海盜袋】物資。",
                "2. 在冰迷宮水域吹響貝殼號角，召喚極具壓迫感的 Boss【柯妮莉雅船長幽靈（Captain Cornelia）】！",
                "3. 擊敗後有機會取得船隻墳場迴聲、深淵升級模板與傳奇深海兵刃。",
            ],
            icon="aquamirae:shell_horn",
            bg=BG["octagons"],
            tasks={
                "find_maze": task_advancement(
                    ["aquamirae:adventure/find_ice_maze"],
                    title="發現冰之迷宮",
                    icon="aquamirae:echo_compass",
                ),
                "kill_cc": task_kill(
                    "aquamirae:captain_cornelia",
                    1,
                    title="擊敗柯妮莉雅船長幽靈",
                    icon="aquamirae:tidepiercer",
                ),
            },
            xp_levels=8,
            pack_title="死海掠寶補給包",
            pack_options=[
                ("aquamirae:pirate_pouch", 2, "海盜袋 ×2"),
                ("minecraft:diamond_block", 1, "鑽石方塊 ×1"),
                ("minecraft:netherite_scrap", 2, "獄髓碎片 ×2"),
            ],
            sync_nearby=True,
        ),
        # 12. Cataclysm 1: Netherite Monstrosity
        build_quest(
            quest_id="ch6monstrosity",
            group=g,
            pos=(128, -208),
            deps=["ch6stronghold"],
            title="災變：獄髓巨獸",
            subtitle="追尋巨獸之眼，擊潰靈魂鐵匠鋪的戰爭機器。",
            description=[
                "【定位方式】：使用【巨獸之眼（Eye of Monstrous）】尋找地獄中的【靈魂鐵匠鋪（Soul Black Smith）】。",
                "",
                "【戰鬥重點】：",
                "• 獄髓巨獸會噴吐岩漿炸彈、砸地震波並在半血後吸收熔岩回血。",
                "• 建議裝備防火藥水、高機動力飾品與遠程牽制手段，團隊分工拉開仇恨更穩妥！",
                "• 掉落重點：巨獸犄角（可鍛造【獄髓鍛錘】或【巨獸頭盔】）。",
            ],
            icon="cataclysm:monstrous_helm",
            bg=BG["octagons"],
            tasks={
                "kill": task_kill(
                    "cataclysm:netherite_monstrosity",
                    1,
                    title="擊敗獄髓巨獸",
                    icon="cataclysm:monstrous_eye",
                )
            },
            xp_levels=9,
            pack_title="巨獸凱旋補給包",
            pack_options=[
                ("minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                ("minecraft:golden_apple", 4, "金蘋果 ×4"),
                ("minecraft:experience_bottle", 20, "附魔之瓶 ×20"),
            ],
            sync_nearby=True,
        ),
        # 13. Cataclysm 2: Ignis
        build_quest(
            quest_id="ch6ignis",
            group=g,
            pos=(128, -156),
            deps=["ch6stronghold"],
            title="災變：焚世焰魔",
            subtitle="點燃烈焰祭壇，於地獄競技場直面不滅烈炎。",
            description=[
                "【定位方式】：使用【燃燒之眼（Eye of Flame）】尋找地獄中的【烈焰競技場（Burning Arena）】。",
                "【召喚方式】：先擊敗競技場上的燃燼盾魂取得【燃燒灰燼（Burning Ashes）】，再對【烈焰祭壇（Altar of Fire）】使用即可喚醒焰魔！",
                "",
                "【戰鬥重點】：",
                "• 焰魔揮舞灼熱巨刃【炎葬】，命中會為自身回復血量，務必抓準翻滾與盾擋時機。",
                "• 掉落重點：【焰魔錠（Ignitium Ingot）】與鍛造模板，可打造焰魔盔甲與炎葬！",
            ],
            icon="cataclysm:the_incinerator",
            bg=BG["octagons"],
            tasks={
                "kill": task_kill(
                    "cataclysm:ignis",
                    1,
                    title="擊敗焰魔 (Ignis)",
                    icon="cataclysm:flame_eye",
                )
            },
            xp_levels=10,
            pack_title="烈焰凱旋補給包",
            pack_options=[
                ("minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                ("cataclysm:ignitium_ingot", 1, "焰魔錠 ×1"),
                ("minecraft:enchanted_golden_apple", 1, "附魔金蘋果 ×1"),
            ],
            sync_nearby=True,
        ),
        # 14. Cataclysm 3: Ancient Remnant
        build_quest(
            quest_id="ch6ancientremnant",
            group=g,
            pos=(128, -104),
            deps=["ch6stronghold"],
            title="災變：遠古遺骸",
            subtitle="深入詛咒金字塔，平息黃沙中的史前暴龍霸主。",
            description=[
                "【定位方式】：使用【沙漠之眼（Eye of Desert）】尋找沙漠中的【詛咒金字塔（Cursed Pyramid）】。",
                "【召喚方式】：使用【沙漠項鍊（Necklace of the Desert）】喚醒沉睡的遠古遺骸。",
                "",
                "【戰鬥重點】：",
                "• 遺骸會召喚沙龍捲、連續啃咬並震裂地板；記得攜帶足量回復藥水並靈活閃避龍捲風！",
                "• 掉落重點：【遺骸頭骨】、【沙龍捲瓶】與大量遠古金屬素材。",
            ],
            icon="cataclysm:remnant_skull",
            bg=BG["octagons"],
            tasks={
                "kill": task_kill(
                    "cataclysm:ancient_remnant",
                    1,
                    title="擊敗遠古遺骸",
                    icon="cataclysm:desert_eye",
                )
            },
            xp_levels=10,
            pack_title="黃沙凱旋補給包",
            pack_options=[
                ("cataclysm:ancient_metal_ingot", 4, "遠古金屬錠 ×4"),
                ("minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                ("minecraft:enchanted_golden_apple", 1, "附魔金蘋果 ×1"),
            ],
            sync_nearby=True,
        ),
        # 15. Cataclysm 4: The Harbinger
        build_quest(
            quest_id="ch6harbinger",
            group=g,
            pos=(128, -52),
            deps=["ch6stronghold"],
            title="災變：機械先驅者",
            subtitle="啟動遠古工廠的終極兵器，化解凋零雷射風暴。",
            description=[
                "【定位方式】：使用【機械之眼（Eye of Mech）】尋找地底的【遠古工廠（Ancient Factory）】。",
                "【啟動方式】：準備一顆【地獄之星（Nether Star）】右鍵喚醒沉睡中的先驅者！",
                "",
                "【戰鬥重點】：",
                "• 先驅者擅長高速衝撞、追蹤飛彈與毀滅性凋零光束；利用工廠柱體掩護與團隊牽制可大幅提高勝率。",
                "• 掉落重點：【凋零合金錠（Witherite Ingot）】，可製作凋零突擊砲、碎肉鋸刃與雷射機槍！",
            ],
            icon="cataclysm:wither_assault_shoulder_weapon",
            bg=BG["octagons"],
            tasks={
                "kill": task_kill(
                    "cataclysm:the_harbinger",
                    1,
                    title="擊敗先驅者 (The Harbinger)",
                    icon="cataclysm:mech_eye",
                )
            },
            xp_levels=10,
            pack_title="機械凱旋補給包",
            pack_options=[
                ("cataclysm:witherite_ingot", 1, "凋零合金錠 ×1"),
                ("minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                ("minecraft:experience_bottle", 24, "附魔之瓶 ×24"),
            ],
            sync_nearby=True,
        ),
        # 16. Cataclysm 5: Ender Guardian
        build_quest(
            quest_id="ch6enderguardian",
            group=g,
            pos=(128, 52),
            deps=["ch6aquamirae"],
            title="災變：終界守衛者",
            subtitle="征服廢棄終界要塞，擊敗掌控重力的守護巨像。",
            description=[
                "【定位方式】：前往終界外島並使用【虛空之眼（Eye of Void）】尋找【廢棄堡壘（Ruined Citadel）】。",
                "",
                "【戰鬥重點】：",
                "• 終界守衛者能掀起虛空震波、重拳擊飛並召喚界伏蚌飛彈；建議攜帶瓶裝雲或鞘翅／緩降藥水防止墜落虛空！",
                "• 掉落重點：【守衛者護臂（Gauntlet of Guard）】與虛空鍛錘素材。",
            ],
            icon="cataclysm:gauntlet_of_guard",
            bg=BG["octagons"],
            tasks={
                "kill": task_kill(
                    "cataclysm:ender_guardian",
                    1,
                    title="擊敗終界守衛者",
                    icon="cataclysm:void_eye",
                )
            },
            xp_levels=10,
            pack_title="虛空凱旋補給包",
            pack_options=[
                ("minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                ("minecraft:totem_of_undying", 1, "不死圖騰 ×1"),
                ("minecraft:experience_bottle", 24, "附魔之瓶 ×24"),
            ],
            sync_nearby=True,
        ),
        # 17. Cataclysm 6: The Leviathan
        build_quest(
            quest_id="ch6leviathan",
            group=g,
            pos=(128, 104),
            deps=["ch6aquamirae"],
            title="災變：深淵利維坦",
            subtitle="潛入沉沒之城，挑戰跨維度深海巨龍。",
            description=[
                "【定位方式】：使用【深淵之眼（Eye of Abyss）】尋找深海中的【沉沒之城（Sunken City）】。",
                "【召喚方式】：備妥【深淵祭品（Abyssal Sacrifice）】獻祭於【深淵祭壇（Altar of Abyss）】。",
                "",
                "【戰鬥重點】：",
                "• 強烈建議配戴水下呼吸（呼吸管／海靈核心／打撈者潛裝）與深海漫遊附魔，利維坦的深淵光束與黑洞撕裂極具破壞力！",
                "• 掉落重點：【潮汐利爪（Tidal Claws）】與【深淵之卵】等珍寶。",
            ],
            icon="cataclysm:tidal_claws",
            bg=BG["octagons"],
            tasks={
                "kill": task_kill(
                    "cataclysm:the_leviathan",
                    1,
                    title="擊敗利維坦 (The Leviathan)",
                    icon="cataclysm:abyss_eye",
                )
            },
            xp_levels=11,
            pack_title="深淵凱旋補給包",
            pack_options=[
                ("minecraft:diamond_block", 1, "鑽石方塊 ×1"),
                ("minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                ("minecraft:enchanted_golden_apple", 1, "附魔金蘋果 ×1"),
            ],
            sync_nearby=True,
        ),
        # 18. Cataclysm 7: Maledictus
        build_quest(
            quest_id="ch6maledictus",
            group=g,
            pos=(128, 156),
            deps=["ch6aquamirae"],
            title="災變：咒翼靈骸",
            subtitle="闖入苦寒監牢，破除幽冥騎士的詛咒連斬。",
            description=[
                "【定位方式】：使用【詛咒之眼（Eye of Curse）】尋找冰原中的【苦寒監牢（Frosted Prison）】。",
                "",
                "【戰鬥重點】：",
                "• 咒翼靈骸（Maledictus）擅長長戟衝刺、弓箭連射、靈魂旋風與飛躍重擊，節奏緊湊且極具壓迫感！",
                "• 掉落重點：【咒靈錠（Cursium Ingot）】與咒靈裝備模板，可打造【咒靈護甲】、【裂魂咒戟】與【殲滅靈鎚】。",
            ],
            icon="cataclysm:soul_render",
            bg=BG["octagons"],
            tasks={
                "kill": task_kill(
                    "cataclysm:maledictus",
                    1,
                    title="擊敗咒翼靈骸 (Maledictus)",
                    icon="cataclysm:cursed_eye",
                )
            },
            xp_levels=11,
            pack_title="咒靈凱旋補給包",
            pack_options=[
                ("cataclysm:cursium_ingot", 1, "咒靈錠 ×1"),
                ("minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                ("minecraft:enchanted_golden_apple", 1, "附魔金蘋果 ×1"),
            ],
            sync_nearby=True,
        ),
        # 19. Cataclysm 8: Scylla
        build_quest(
            quest_id="ch6scylla",
            group=g,
            pos=(128, 208),
            deps=["ch6aquamirae"],
            title="災變：風暴女皇斯庫拉",
            subtitle="登上雲端衛城，迎接 Cataclysm 3.33 雷霆風暴。",
            description=[
                "【定位方式】：使用【風暴之眼（Eye of Storm）】尋找高空浮島上的【衛城（Acropolis）】。",
                "",
                "【戰鬥重點】：",
                "• 斯庫拉（Scylla）是 Cataclysm 3.33 新增的強大風暴 Boss，能操控浪潮、海蛇幻影、巨錨與雷電轟擊！",
                "• 浮空場地開闊但容易被擊飛，請保持機動並留意隊友位置。",
                "• 掉落重點：【風暴精華（Essence of the Storm）】，可鍛造【霆浪之錨（Ceraunus）】、【雷光電矛（Astrape）】等傳奇神兵！",
            ],
            icon="cataclysm:ceraunus",
            bg=BG["octagons"],
            tasks={
                "kill": task_kill(
                    "cataclysm:scylla",
                    1,
                    title="擊敗斯庫拉 (Scylla)",
                    icon="cataclysm:storm_eye",
                )
            },
            xp_levels=11,
            pack_title="風暴凱旋補給包",
            pack_options=[
                ("cataclysm:essence_of_the_storm", 1, "風暴精華 ×1"),
                ("minecraft:netherite_ingot", 1, "獄髓錠 ×1"),
                ("minecraft:enchanted_golden_apple", 1, "附魔金蘋果 ×1"),
            ],
            sync_nearby=True,
        ),
        # 20. Reserved Milestone: ch6cataclysmconquest
        build_quest(
            quest_id="ch6cataclysmconquest",
            group=g,
            pos=(256, 0),
            deps=[
                "ch6monstrosity",
                "ch6ignis",
                "ch6ancientremnant",
                "ch6harbinger",
                "ch6enderguardian",
                "ch6leviathan",
                "ch6maledictus",
                "ch6scylla",
            ],
            title="災變征服者",
            subtitle="八大災變盡數俯首，你們的傳奇已響徹整片大陸！",
            description=[
                "不可思議的壯舉！你與隊友已攜手討伐 L_Ender's Cataclysm 全數八位史詩 Boss：",
                "獄髓巨獸、焰魔、遠古遺骸、先驅者、終界守衛者、利維坦、咒翼靈骸與風暴女皇斯庫拉！",
                "",
                "• 透過團隊 64 格同步機制，所有並肩作戰的夥伴皆可共同見證這份榮耀，免去搶尾刀的遺憾。",
                "• 此為第六章最終里程碑，亦是第八章【世界征服者】的核心條件之一！",
            ],
            icon="cataclysm:ignitium_block",
            bg=BG["diamonds"],
            tasks={
                "conquest_check": task_check(
                    "宣誓達成八大災變征服，領取傳奇榮耀！",
                    "cataclysm:ignitium_block",
                )
            },
            xp_levels=15,
            pack_title="災變征服者至尊禮包",
            pack_options=[
                ("minecraft:netherite_ingot", 3, "獄髓錠 ×3"),
                ("minecraft:enchanted_golden_apple", 2, "附魔金蘋果 ×2"),
                ("minecraft:experience_bottle", 32, "附魔之瓶 ×32"),
            ],
            extra_rewards={
                "feast": reward_item("farmersdelight:honey_glazed_ham", 4, "蜜汁火腿 ×4"),
            },
            sync_nearby=True,
        ),
    ]
    return {qid: q for qid, q in quests}


def point_to_seg_dist(
    px: float, py: float, x1: float, y1: float, x2: float, y2: float
) -> float:
    dx, dy = x2 - x1, y2 - y1
    seg_len_sq = dx * dx + dy * dy
    if seg_len_sq == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / seg_len_sq))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def validate_chapter(
    name: str,
    folder: str,
    group: str,
    quests: dict[str, dict[str, Any]],
    expected_count: int,
    required_milestones: list[str],
    reg: dict[str, Any],
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    items = set(reg["items"])
    item_tags = set(reg["item_tags"])
    entities = set(reg["entities"])
    structures = set(reg["structures"])
    structure_tags = set(reg["structure_tags"])
    biomes = set(reg["biomes"])
    advancements = set(reg["advancements"].keys())
    dimensions = set(reg["dimensions"])
    loot_chests = set(reg["loot_chests"])

    if len(quests) != expected_count:
        errors.append(f"{name}: expected {expected_count} quests, got {len(quests)}")

    for m in required_milestones:
        if m not in quests:
            errors.append(f"{name}: missing reserved milestone {m}")

    def check_item_or_tag(val: str, ctx: str, allow_tag: bool = True) -> None:
        if val.startswith("dnt:"):
            errors.append(f"{ctx}: forbidden dnt:* ID {val}")
        elif val.startswith("#"):
            if not allow_tag:
                errors.append(f"{ctx}: tag not allowed here: {val}")
            elif val not in item_tags:
                errors.append(f"{ctx}: unknown item tag {val}")
        elif val not in items:
            errors.append(f"{ctx}: unknown item ID {val}")

    def check_icon(icon_obj: Any, ctx: str) -> None:
        if not isinstance(icon_obj, dict) or icon_obj.get("type") != "heracles:item":
            errors.append(f"{ctx}: icon must be heracles:item object")
            return
        itm = icon_obj.get("item")
        if not isinstance(itm, dict) or "id" not in itm or not isinstance(itm.get("count"), int):
            errors.append(f"{ctx}: icon.item must be {{id, count}} object, got {itm}")
            return
        check_item_or_tag(itm["id"], f"{ctx}.icon")

    def check_reward(rk: str, r: dict[str, Any], ctx: str) -> None:
        rtype = r.get("type")
        if "icon" in r:
            check_icon(r["icon"], f"{ctx}.{rk}")
        if rtype == "heracles:item":
            itm = r.get("item")
            if not isinstance(itm, dict) or "id" not in itm or not isinstance(itm.get("count"), int):
                errors.append(f"{ctx}.{rk}: reward item must be {{id, count}}")
            else:
                check_item_or_tag(itm["id"], f"{ctx}.{rk}.item", allow_tag=False)
        elif rtype == "heracles:xp":
            if "xpType" in r or r.get("xptype") not in ("LEVEL", "POINTS"):
                errors.append(f"{ctx}.{rk}: xp reward must use lowercase xptype LEVEL/POINTS")
        elif rtype == "heracles:selectable":
            for sk, sr in r.get("rewards", {}).items():
                check_reward(sk, sr, f"{ctx}.{rk}.rewards")
        elif rtype == "heracles:loottable":
            lt = r.get("loot_table", "")
            if lt not in loot_chests:
                errors.append(f"{ctx}.{rk}: unknown loot_table {lt}")
        elif rtype == "heracles:command":
            if not isinstance(r.get("command"), str):
                errors.append(f"{ctx}.{rk}: command must be string")
        else:
            errors.append(f"{ctx}.{rk}: unsupported reward type {rtype}")

    coords: dict[tuple[int, int], str] = {}
    boss_entities: list[str] = []

    for qid, q in quests.items():
        if not ID_RE.match(qid):
            errors.append(f"{name}/{qid}: ID fails ^[a-z0-9]+$")
        disp = q["display"]
        check_icon(disp["icon"], f"{qid}.display")
        if disp["icon_background"] not in BG.values():
            errors.append(f"{qid}: invalid icon_background {disp['icon_background']}")
        pos_list = disp["groups"][group]["position"]
        if not (isinstance(pos_list, list) and len(pos_list) == 2 and all(isinstance(n, int) for n in pos_list)):
            errors.append(f"{qid}: position must be [int, int], got {pos_list}")
        pos = (pos_list[0], pos_list[1])
        if pos in coords:
            errors.append(f"{name}: coordinate overlap {pos} between {coords[pos]} and {qid}")
        coords[pos] = qid

        # Check settings casing
        st = q["settings"]
        for req_k in ("individual_progress", "hidden", "unlockNotification", "showDependencyArrow", "repeatable", "autoClaimRewards"):
            if req_k not in st:
                errors.append(f"{qid}: missing settings.{req_k}")
        if st.get("autoClaimRewards") is not False:
            errors.append(f"{qid}: autoClaimRewards must be false")

        # Check tasks
        if not q["tasks"]:
            errors.append(f"{qid}: has no tasks")
        for tk, t in q["tasks"].items():
            tt = t.get("type")
            if "icon" in t:
                check_icon(t["icon"], f"{qid}.tasks.{tk}")
            if tt == "heracles:item":
                if t.get("collection") != "AUTOMATIC":
                    errors.append(f"{qid}.tasks.{tk}: collection must be AUTOMATIC, got {t.get('collection')}")
                if not isinstance(t.get("item"), str):
                    errors.append(f"{qid}.tasks.{tk}: item must be bare string")
                else:
                    check_item_or_tag(t["item"], f"{qid}.tasks.{tk}.item")
            elif tt == "heracles:kill_entity":
                ent = t.get("entity")
                if not isinstance(ent, dict) or "type" not in ent:
                    errors.append(f"{qid}.tasks.{tk}: entity must be {{type: ...}}")
                elif ent["type"] not in entities:
                    errors.append(f"{qid}.tasks.{tk}: unknown entity {ent['type']}")
                else:
                    boss_entities.append(ent["type"])
            elif tt == "heracles:structure":
                sv = t.get("structures")
                if not isinstance(sv, str):
                    errors.append(f"{qid}.tasks.{tk}: structures must be SINGLE string, got {type(sv)}")
                elif sv.startswith("#"):
                    if sv not in structure_tags:
                        errors.append(f"{qid}.tasks.{tk}: unknown structure tag {sv}")
                elif sv not in structures:
                    errors.append(f"{qid}.tasks.{tk}: unknown structure {sv}")
            elif tt == "heracles:biome":
                bv = t.get("biomes")
                if not isinstance(bv, str):
                    errors.append(f"{qid}.tasks.{tk}: biomes must be SINGLE string")
                elif not bv.startswith("#") and bv not in biomes:
                    errors.append(f"{qid}.tasks.{tk}: unknown biome {bv}")
            elif tt == "heracles:advancement":
                av = t.get("advancements")
                if not isinstance(av, list) or not av:
                    errors.append(f"{qid}.tasks.{tk}: advancements must be non-empty list")
                else:
                    for a in av:
                        if a not in advancements:
                            errors.append(f"{qid}.tasks.{tk}: unknown advancement {a}")
            elif tt == "heracles:changed_dimension":
                if "to" in t and t["to"] not in dimensions:
                    errors.append(f"{qid}.tasks.{tk}: unknown dimension {t['to']}")
            elif tt == "heracles:xp":
                if t.get("xpType") not in ("LEVEL", "POINTS") or t.get("collectionType") != "AUTOMATIC":
                    errors.append(f"{qid}.tasks.{tk}: xp task must use xpType & collectionType AUTOMATIC")
            elif tt == "heracles:check":
                pass
            else:
                errors.append(f"{qid}.tasks.{tk}: unsupported task type {tt}")

        # Check rewards
        for rk, r in q["rewards"].items():
            check_reward(rk, r, f"{qid}.rewards")

        # Check sync_nearby command exactness
        needs_sync = disp["icon_background"] in (BG["octagons"], BG["pentagons"], BG["diamonds"])
        if needs_sync:
            sn = q["rewards"].get("sync_nearby")
            expected_cmd = f"heracles complete {qid} @a[distance=..64]"
            if not sn or sn.get("command") != expected_cmd:
                errors.append(f"{qid}: missing/mismatched sync_nearby command (expected '{expected_cmd}')")
        elif "sync_nearby" in q["rewards"]:
            expected_cmd = f"heracles complete {qid} @a[distance=..64]"
            if q["rewards"]["sync_nearby"].get("command") != expected_cmd:
                errors.append(f"{qid}: mismatched sync_nearby command")

    # DAG checks
    indeg: dict[str, int] = {qid: 0 for qid in quests}
    adj: dict[str, list[str]] = {qid: [] for qid in quests}
    for qid, q in quests.items():
        for d in q["dependencies"]:
            if d == qid:
                errors.append(f"{qid}: self dependency")
            elif d not in quests:
                errors.append(f"{qid}: missing dependency {d}")
            else:
                adj[d].append(qid)
                indeg[qid] += 1

    queue = [qid for qid, deg in indeg.items() if deg == 0]
    visited = 0
    while queue:
        u = queue.pop(0)
        visited += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
    if visited != len(quests):
        errors.append(f"{name}: cycle detected in DAG ({visited}/{len(quests)} visited)")

    # Geometry checks
    pos_map = {qid: tuple(q["display"]["groups"][group]["position"]) for qid, q in quests.items()}
    xs = [p[0] for p in pos_map.values()]
    ys = [p[1] for p in pos_map.values()]
    min_dist = float("inf")
    min_pair = None
    ids = list(pos_map.keys())
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            p1, p2 = pos_map[ids[i]], pos_map[ids[j]]
            d = math.hypot(p1[0] - p2[0], p1[1] - p2[1])
            if d < min_dist:
                min_dist = d
                min_pair = (ids[i], ids[j])
    if min_dist < 52:
        errors.append(f"{name}: min Euclidean spacing {min_dist:.1f} < 52 ({min_pair})")

    # Edge-to-unrelated-node clearance check
    min_clearance = float("inf")
    min_clear_info = None
    for qid, q in quests.items():
        x2, y2 = pos_map[qid]
        for dep in q["dependencies"]:
            if dep not in pos_map:
                continue
            x1, y1 = pos_map[dep]
            for other, (ox, oy) in pos_map.items():
                if other == qid or other == dep:
                    continue
                d = point_to_seg_dist(ox, oy, x1, y1, x2, y2)
                if d < min_clearance:
                    min_clearance = d
                    min_clear_info = (f"{dep}->{qid}", other, d)
                if d < 18.0:
                    warnings.append(f"{name}: edge {dep}->{qid} passes close ({d:.1f}px) to {other}")

    if errors:
        raise SystemExit(f"VALIDATION FAILED for {name}:\n  - " + "\n  - ".join(errors))

    return {
        "folder": folder,
        "group": group,
        "count": len(quests),
        "bbox_x": [min(xs), max(xs)],
        "bbox_y": [min(ys), max(ys)],
        "center": [round((min(xs) + max(xs)) / 2, 1), round((min(ys) + max(ys)) / 2, 1)],
        "min_spacing": round(min_dist, 1),
        "min_edge_clearance": round(min_clearance, 1) if min_clearance < float("inf") else None,
        "min_edge_info": min_clear_info,
        "boss_entities": boss_entities,
        "warnings": warnings,
    }


def write_chapter(folder: str, quests: dict[str, dict[str, Any]]) -> None:
    out_dir = QUESTS_OUT / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    # Remove any stale json files ONLY inside this assigned chapter folder
    for stale in out_dir.glob("*.json"):
        if stale.stem not in quests:
            stale.unlink()
    for qid, data in quests.items():
        path = out_dir / f"{qid}.json"
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def main() -> None:
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))

    ch3 = build_ch3()
    ch6 = build_ch6()

    # Cross-check zero ID collisions between Ch.3 and Ch.6
    overlap = set(ch3.keys()) & set(ch6.keys())
    if overlap:
        raise SystemExit(f"Quest ID collision between Ch.3 and Ch.6: {overlap}")

    r3 = validate_chapter(
        "Ch.3", CH3_FOLDER, CH3_GROUP, ch3, 14, ["ch3fullygeared"], reg
    )
    r6 = validate_chapter(
        "Ch.6", CH6_FOLDER, CH6_GROUP, ch6, 20, ["ch6cataclysmconquest"], reg
    )

    write_chapter(CH3_FOLDER, ch3)
    write_chapter(CH6_FOLDER, ch6)

    print("=== GENERATION & SELF-VALIDATION PASSED ===")
    print(json.dumps({"ch3": r3, "ch6": r6}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
