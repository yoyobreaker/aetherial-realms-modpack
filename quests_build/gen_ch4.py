#!/usr/bin/env python3
"""Deterministic generator and self-validator for Chapter 4 (ch4magic).

Produces 24 Heracles 2.0.3 quest JSON files in:
  /home/antigravity/mc-modpack/quests_src/heracles/quests/ch4magic/
Group display name:
  "4. 雙軌魔法：奧術 × 魔藝"

Layout:
  - Upper track (y < 0): Iron's Spells 'n Spellbooks (12 quests, y in {-52, -104})
  - Lower track (y > 0): Ars Nouveau (12 quests, y in {52, 104})
  - Horizontal columns: [-224, -160, -96, -32, 32, 96, 160, 224] (step 64, centered at x=0)
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

ROOT = Path("/home/antigravity/mc-modpack")
OUT_DIR = ROOT / "quests_src" / "heracles" / "quests" / "ch4magic"
REGISTRY_INDEX_PATH = ROOT / "quests_build" / "registry_index.json"
REGISTRY_CH4_PATH = ROOT / "quests_build" / "registry_ch4.json"

GROUP_NAME = "4. 雙軌魔法：奧術 × 魔藝"

BG_HEXAGONS = "heracles:textures/gui/quest_backgrounds/hexagons.png"
BG_DIAMONDS = "heracles:textures/gui/quest_backgrounds/diamonds.png"
BG_OCTAGONS = "heracles:textures/gui/quest_backgrounds/octagons.png"

VALID_BACKGROUNDS = {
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

RESERVED_IDS = {"ch4ironsmaster", "ch4arsmaster"}


def item_icon(item_id: str, count: int = 1) -> dict[str, Any]:
    return {
        "type": "heracles:item",
        "item": {"id": item_id, "count": count},
    }


def task_item(
    item: str,
    title: str,
    amount: int = 1,
    icon_item: str | None = None,
) -> dict[str, Any]:
    icon_id = icon_item if icon_item is not None else item
    return {
        "type": "heracles:item",
        "title": title,
        "icon": item_icon(icon_id, 1),
        "item": item,
        "amount": amount,
        "collection": "AUTOMATIC",
    }


def task_kill(entity_id: str, title: str, icon_item: str, amount: int = 1) -> dict[str, Any]:
    return {
        "type": "heracles:kill_entity",
        "title": title,
        "icon": item_icon(icon_item, 1),
        "entity": {"type": entity_id},
        "amount": amount,
    }


def task_advancement(adv_ids: list[str], title: str, icon_item: str) -> dict[str, Any]:
    return {
        "type": "heracles:advancement",
        "title": title,
        "icon": item_icon(icon_item, 1),
        "advancements": adv_ids,
    }


def rew_xp(levels: int) -> dict[str, Any]:
    return {
        "type": "heracles:xp",
        "xptype": "LEVEL",
        "amount": levels,
    }


def rew_item(item_id: str, count: int = 1) -> dict[str, Any]:
    return {
        "type": "heracles:item",
        "item": {"id": item_id, "count": count},
    }


def rew_selectable(title: str, options: dict[str, dict[str, Any]], amount: int = 1) -> dict[str, Any]:
    return {
        "type": "heracles:selectable",
        "title": title,
        "amount": amount,
        "rewards": options,
    }


def rew_sync_nearby(quest_id: str) -> dict[str, Any]:
    return {
        "type": "heracles:command",
        "title": "同步附近隊友進度 (64格)",
        "icon": item_icon("minecraft:bell", 1),
        "command": f"heracles complete {quest_id} @a[distance=..64]",
    }


def make_quest(
    qid: str,
    title: str,
    subtitle: str,
    description: list[str],
    icon_id: str,
    pos: list[int],
    deps: list[str],
    tasks: dict[str, dict[str, Any]],
    rewards: dict[str, dict[str, Any]],
    bg: str = BG_HEXAGONS,
    sync_nearby: bool = False,
) -> tuple[str, dict[str, Any]]:
    final_rewards = dict(rewards)
    if sync_nearby:
        final_rewards["sync_nearby"] = rew_sync_nearby(qid)
    data = {
        "dependencies": deps,
        "tasks": tasks,
        "rewards": final_rewards,
        "display": {
            "title": title,
            "subtitle": {"text": subtitle},
            "description": description,
            "icon": item_icon(icon_id, 1),
            "icon_background": bg,
            "groups": {
                GROUP_NAME: {
                    "position": pos,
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


def build_quests() -> dict[str, dict[str, Any]]:
    entries = [
        # =====================================================================
        # Upper Track (y < 0): Iron's Spells 'n Spellbooks — 12 Quests
        # Columns: -224, -160, -96, -32, 32, 96, 160, 224
        # =====================================================================
        make_quest(
            qid="ch4ironsstart",
            title="奧術啟蒙",
            subtitle="收集奧術源質與空白符文，踏入奧術施法之道。",
            description=[
                "Iron's Spells 'n Spellbooks 的世界裡，所有魔法設備與強化都離不開「奧術源質」與「符文」。",
                "",
                "在各地高塔、地下墓穴或擊敗施法者怪物皆可獲得奧術源質，搭配石磚類材料就能合成空白符文。",
                "小提示：可先製作歸途指南針或搭配自然／結構指南針尋找魔法建築！",
            ],
            icon_id="irons_spellbooks:arcane_essence",
            pos=[-224, -52],
            deps=[],
            tasks={
                "arcane_essence": task_item("irons_spellbooks:arcane_essence", "取得奧術源質 ×4", 4),
                "blank_rune": task_item("irons_spellbooks:blank_rune", "取得空白符文 ×1", 1),
            },
            rewards={
                "xp": rew_xp(3),
                "pack": rew_selectable(
                    "奧術新手補給包",
                    {
                        "opt_essence": rew_item("irons_spellbooks:arcane_essence", 8),
                        "opt_scribe": rew_item("minecraft:paper", 24),
                        "opt_food": rew_item("farmersdelight:beef_stew", 4),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4ironsscrollforge",
            title="捲軸撰寫台",
            subtitle="消耗紙張、墨水與符文親手打造法術捲軸。",
            description=[
                "製作捲軸撰寫台，這是生產指定學派法術捲軸的核心工作台。",
                "",
                "放入「紙＋對應學派的聚魔材料＋任意稀有度墨水」即可寫出法術捲軸；墨水品質越高，能產出的法術等級上限就越高。",
            ],
            icon_id="irons_spellbooks:scroll_forge",
            pos=[-160, -52],
            deps=["ch4ironsstart"],
            tasks={
                "scroll_forge": task_item("irons_spellbooks:scroll_forge", "製作捲軸撰寫台 ×1", 1),
            },
            rewards={
                "xp": rew_xp(3),
                "pack": rew_selectable(
                    "撰寫耗材自選包",
                    {
                        "opt_ink_sac": rew_item("minecraft:ink_sac", 12),
                        "opt_lapis": rew_item("minecraft:lapis_lazuli", 16),
                        "opt_essence": rew_item("irons_spellbooks:arcane_essence", 8),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4ironsinscription",
            title="法術抄寫台",
            subtitle="將強力的法術捲軸謄錄進專屬法術書。",
            description=[
                "法術捲軸單獨使用為消耗品，但只要放上「法術抄寫台」，就能把捲軸永久寫入裝備中的法術書，無限次消耗魔力施放！",
                "",
                "小提示：也可以在抄寫台內自由拆下或重新排序法術書中的法術，方便針對不同 Boss 調整技能組合。",
            ],
            icon_id="irons_spellbooks:inscription_table",
            pos=[-96, -52],
            deps=["ch4ironsscrollforge"],
            tasks={
                "inscription_table": task_item("irons_spellbooks:inscription_table", "製作法術抄寫台 ×1", 1),
            },
            rewards={
                "xp": rew_xp(3),
                "pack": rew_selectable(
                    "裝訂書材自選包",
                    {
                        "opt_hogskin": rew_item("irons_spellbooks:hogskin", 3),
                        "opt_book": rew_item("minecraft:book", 6),
                        "opt_leather": rew_item("minecraft:leather", 10),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4ironsfirstbook",
            title="初探魔導書",
            subtitle="打造初學者日誌與鐵箍書卷，解放常駐法術欄位。",
            description=[
                "將法術書裝備到飾品欄（Curios）的法術書欄位後，就能隨時按快速鍵施法！",
                "",
                "「初學者日誌（銅製法術書）」適合剛入門的新手，「鐵箍書卷（鐵製法術書）」則提供更多法術欄位。記得配合法術抄寫台填入攻擊、防禦與位移法術。",
            ],
            icon_id="irons_spellbooks:iron_spell_book",
            pos=[-32, -52],
            deps=["ch4ironsinscription"],
            tasks={
                "copper_book": task_item("irons_spellbooks:copper_spell_book", "製作初學者日誌 ×1", 1),
                "iron_book": task_item("irons_spellbooks:iron_spell_book", "製作鐵箍書卷 ×1", 1),
            },
            rewards={
                "xp": rew_xp(4),
                "pack": rew_selectable(
                    "施法者進階物資",
                    {
                        "opt_arcane_ingot": rew_item("irons_spellbooks:arcane_ingot", 4),
                        "opt_emerald": rew_item("minecraft:emerald", 8),
                        "opt_xp_bottle": rew_item("minecraft:experience_bottle", 8),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4ironsinkbasic",
            title="墨水之道：基礎調配",
            subtitle="蒐集普通、卓越與稀有墨水，邁向中階法術。",
            description=[
                "在 Iron's Spells 中，墨水分為普通、卓越、稀有、史詩、傳說五個品階，直接決定捲軸撰寫台的產出上限。",
                "",
                "基礎墨水主要靠探索魔法結構寶箱、擊敗法師敵人或透過煉金鍋將低階墨水升級取得，別忘了善用 JEI 查詢升級配方。",
            ],
            icon_id="irons_spellbooks:rare_ink",
            pos=[-96, -104],
            deps=["ch4ironsscrollforge"],
            tasks={
                "common_ink": task_item("irons_spellbooks:common_ink", "取得普通墨水 ×2", 2),
                "uncommon_ink": task_item("irons_spellbooks:uncommon_ink", "取得卓越墨水 ×2", 2),
                "rare_ink": task_item("irons_spellbooks:rare_ink", "取得稀有墨水 ×1", 1),
            },
            rewards={
                "xp": rew_xp(3),
                "pack": rew_selectable(
                    "墨水坊補給包",
                    {
                        "opt_rare_ink": rew_item("irons_spellbooks:rare_ink", 2),
                        "opt_glow_ink": rew_item("minecraft:glow_ink_sac", 8),
                        "opt_bottles": rew_item("minecraft:glass_bottle", 16),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4ironsinkhigh",
            title="高階墨水：史詩與傳說",
            subtitle="掌握最高品質的奧術墨水，解鎖毀滅級法術。",
            description=[
                "史詩墨水與傳說墨水是撰寫高階法術捲軸與強化捲軸等級的關鍵資源。",
                "",
                "除了挑戰地下墓穴、高塔與試煉密室寶箱外，也可以在煉金鍋中提煉升級，並保留下來用於主力輸出法術！",
            ],
            icon_id="irons_spellbooks:legendary_ink",
            pos=[-32, -104],
            deps=["ch4ironsinkbasic"],
            tasks={
                "epic_ink": task_item("irons_spellbooks:epic_ink", "取得史詩墨水 ×1", 1),
                "legendary_ink": task_item("irons_spellbooks:legendary_ink", "取得傳說墨水 ×1", 1),
            },
            rewards={
                "xp": rew_xp(5),
                "pack": rew_selectable(
                    "傳說調墨自選包",
                    {
                        "opt_epic_ink": rew_item("irons_spellbooks:epic_ink", 2),
                        "opt_gold": rew_item("minecraft:gold_ingot", 12),
                        "opt_amethyst": rew_item("minecraft:amethyst_shard", 16),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4ironsanvil",
            title="奧術鐵砧與強化",
            subtitle="合併相同法術捲軸、替裝備嵌入升級法球。",
            description=[
                "奧術鐵砧是後期法師質變的關鍵設備：將兩張同等級、同法術的捲軸合而為一，就能提升法術等級！",
                "",
                "搭配「空白升級法球」與各學派符文合成專屬升級法球（如法力上限、冷卻縮減或單一學派法強），就能直接強化法師裝備與武器。",
            ],
            icon_id="irons_spellbooks:arcane_anvil",
            pos=[32, -52],
            deps=["ch4ironsfirstbook", "ch4ironsinkhigh"],
            tasks={
                "arcane_anvil": task_item("irons_spellbooks:arcane_anvil", "製作奧術鐵砧 ×1", 1),
                "upgrade_orb": task_item("irons_spellbooks:upgrade_orb", "製作空白升級法球 ×1", 1),
            },
            rewards={
                "xp": rew_xp(4),
                "pack": rew_selectable(
                    "法球鍛造自選包",
                    {
                        "opt_mana_orb": rew_item("irons_spellbooks:mana_upgrade_orb", 1),
                        "opt_cinder": rew_item("irons_spellbooks:cinder_essence", 4),
                        "opt_diamond": rew_item("minecraft:diamond", 3),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4ironsmidbook",
            title="學徒與附魔法典",
            subtitle="升級金製與鑽石法術書，大幅擴充法術容量。",
            description=[
                "隨著戰鬥愈發艱難，你會需要更多的法術欄位與更高的法術容量。",
                "",
                "製作「學徒法術書（金製）」與「附魔法術書（鑽石製）」，準備同時攜帶控場、護盾、治療與範圍轟炸法術。",
            ],
            icon_id="irons_spellbooks:diamond_spell_book",
            pos=[96, -52],
            deps=["ch4ironsanvil"],
            tasks={
                "gold_book": task_item("irons_spellbooks:gold_spell_book", "製作學徒法術書 ×1", 1),
                "diamond_book": task_item("irons_spellbooks:diamond_spell_book", "製作附魔法術書 ×1", 1),
            },
            rewards={
                "xp": rew_xp(6),
                "pack": rew_selectable(
                    "大魔導士進階禮",
                    {
                        "opt_diamond": rew_item("minecraft:diamond", 4),
                        "opt_rare_ink": rew_item("irons_spellbooks:rare_ink", 3),
                        "opt_arcane_ingot": rew_item("irons_spellbooks:arcane_ingot", 6),
                    },
                ),
            },
            bg=BG_DIAMONDS,
            sync_nearby=True,
        ),
        make_quest(
            qid="ch4ironshighbook",
            title="遠古與龍鱗法典",
            subtitle="打造獄髓與龍鱗等級的頂尖奧術法術書。",
            description=[
                "「遠古法典（獄髓級）」需要獄髓錠、猩紅精華與雷電瓶；「龍鱗法術書」則需要終界探索與龍鱗、頹殘之書。",
                "",
                "擁有這兩本頂級典籍後，你的法術欄位與屬性加成將足以正面迎戰三大法師與災變 Boss！",
            ],
            icon_id="irons_spellbooks:dragonskin_spell_book",
            pos=[160, -52],
            deps=["ch4ironsmidbook"],
            tasks={
                "netherite_book": task_item("irons_spellbooks:netherite_spell_book", "製作遠古法典 ×1", 1),
                "dragonskin_book": task_item("irons_spellbooks:dragonskin_spell_book", "製作龍鱗法術書 ×1", 1),
            },
            rewards={
                "xp": rew_xp(8),
                "pack": rew_selectable(
                    "終極法典自選禮",
                    {
                        "opt_netherite_scrap": rew_item("minecraft:netherite_scrap", 2),
                        "opt_legendary_ink": rew_item("irons_spellbooks:legendary_ink", 1),
                        "opt_dragonskin": rew_item("irons_spellbooks:dragonskin", 2),
                    },
                ),
            },
            bg=BG_DIAMONDS,
            sync_nearby=True,
        ),
        make_quest(
            qid="ch4ironsgear",
            title="法師袍與奧術飾品",
            subtitle="穿戴學派法袍與飾品欄戒指，堆疊法力與法強。",
            description=[
                "Iron's Spells 的法師防具能提供大量法力值與各學派專屬加成，飾品欄（Curios）則可配戴戒指與護身符。",
                "",
                "任務條件採標籤判定：任意一件 Iron's Spells 法師袍（如流浪法師、熾焰／冰霜／雷霆術士法袍等）加上「奧術之戒」即可完成！",
            ],
            icon_id="irons_spellbooks:wandering_magician_chestplate",
            pos=[96, -104],
            deps=["ch4ironsanvil"],
            tasks={
                "robe": task_item(
                    "#irons_spellbooks:armors/chestplates",
                    "取得任意一件奧術法師袍 ×1",
                    1,
                    icon_item="irons_spellbooks:wandering_magician_chestplate",
                ),
                "mana_ring": task_item("irons_spellbooks:mana_ring", "製作奧術之戒 ×1", 1),
            },
            rewards={
                "xp": rew_xp(4),
                "pack": rew_selectable(
                    "奧術飾品自選包",
                    {
                        "opt_cloth": rew_item("irons_spellbooks:magic_cloth", 6),
                        "opt_cd_ring": rew_item("irons_spellbooks:cooldown_ring", 1),
                        "opt_conc_amulet": rew_item("irons_spellbooks:concentration_amulet", 1),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4ironscauldron",
            title="煉金鍋與法師藥劑",
            subtitle="用煉金鍋煮出施法者茶飲、治療藥水與各類強化藥劑。",
            description=[
                "「煉金鍋」需架設於營火或熱源上方使用，能煉製高階墨水、施法者茶飲、強效治療藥水，以及橡膚／閃避／隱身等戰鬥藥劑！",
                "",
                "準備好充足藥劑再深入地下墓穴挑戰死者之王，生存能力將大幅提升。",
            ],
            icon_id="irons_spellbooks:alchemist_cauldron",
            pos=[160, -104],
            deps=["ch4ironsgear"],
            tasks={
                "cauldron": task_item("irons_spellbooks:alchemist_cauldron", "製作煉金鍋 ×1", 1),
                "casters_tea": task_item("irons_spellbooks:casters_tea", "取得施法者茶飲 ×1", 1),
                "healing_potion": task_item("irons_spellbooks:greater_healing_potion", "取得強效治療藥水 ×1", 1),
            },
            rewards={
                "xp": rew_xp(5),
                "pack": rew_selectable(
                    "戰鬥藥劑自選包",
                    {
                        "opt_oakskin": rew_item("irons_spellbooks:oakskin_elixir", 2),
                        "opt_evasion": rew_item("irons_spellbooks:evasion_elixir", 2),
                        "opt_cake": rew_item("farmersdelight:sweet_berry_cheesecake", 4),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4ironsmaster",
            title="奧術宗師：三大法師狩獵",
            subtitle="討伐死者之王、冰霜術士與熾焰術士，登頂奧術殿堂。",
            description=[
                "真正配得上「奧術宗師」之名的冒險者，必須征服三大魔法強敵：",
                "• 死者之王 — 盤踞於「地下墓穴」最深處",
                "• 冰霜術士 — 駐守於雪山「冰霜高塔」",
                "• 熾焰術士 — 鎮守於「熾焰高塔」",
                "",
                "小提示：請於本任務解鎖後再完成擊殺以計入進度；擊敗後可使用獎勵同步 64 格內的隊友！",
            ],
            icon_id="irons_spellbooks:necronomicon_spell_book",
            pos=[224, -52],
            deps=["ch4ironshighbook", "ch4ironscauldron"],
            tasks={
                "dead_king": task_kill("irons_spellbooks:dead_king", "討伐死者之王 ×1", "irons_spellbooks:necronomicon_spell_book", 1),
                "cryomancer": task_kill("irons_spellbooks:cryomancer", "討伐冰霜術士 ×1", "irons_spellbooks:frozen_bone", 1),
                "pyromancer": task_kill("irons_spellbooks:pyromancer", "討伐熾焰術士 ×1", "irons_spellbooks:cinder_essence", 1),
            },
            rewards={
                "xp": rew_xp(10),
                "xp_bottles": rew_item("minecraft:experience_bottle", 24),
                "trophy_pack": rew_selectable(
                    "奧術宗師榮耀自選包",
                    {
                        "opt_netherite": rew_item("minecraft:netherite_ingot", 2),
                        "opt_egapple": rew_item("minecraft:enchanted_golden_apple", 1),
                        "opt_ink": rew_item("irons_spellbooks:legendary_ink", 2),
                    },
                ),
            },
            bg=BG_OCTAGONS,
            sync_nearby=True,
        ),
        # =====================================================================
        # Lower Track (y > 0): Ars Nouveau — 12 Quests
        # Columns: -224, -160, -96, -32, 32, 96, 160, 224
        # =====================================================================
        make_quest(
            qid="ch4arsstart",
            title="魔藝啟蒙：法典與魔源莓",
            subtitle="取得破舊法典與魔源莓，開啟自由編織法術之旅。",
            description=[
                "Ars Nouveau（魔藝）最大的魅力在於將「形態＋效果＋增益」符文自由排列組合，創造只屬於你的原創法術！",
                "",
                "翻閱「破舊法典」即可檢視所有儀式、魔源鏈與符文教學；在主世界採集紫色「魔源莓」種下，就能穩定量產魔法食材與魔源原料。",
            ],
            icon_id="ars_nouveau:worn_notebook",
            pos=[-224, 52],
            deps=[],
            tasks={
                "notebook": task_item("ars_nouveau:worn_notebook", "取得破舊法典 ×1", 1),
                "sourceberry": task_item("ars_nouveau:sourceberry_bush", "採集魔源莓 ×4", 4),
            },
            rewards={
                "xp": rew_xp(3),
                "pack": rew_selectable(
                    "魔藝入門補給包",
                    {
                        "opt_pie": rew_item("ars_nouveau:source_berry_pie", 6),
                        "opt_bush": rew_item("ars_nouveau:sourceberry_bush", 8),
                        "opt_book": rew_item("minecraft:book", 4),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4arsnovicebook",
            title="入門魔法書",
            subtitle="合成你的第一本魔藝法術書，體驗自訂法術。",
            description=[
                "合成入門魔法書（Novice Spell Book）後，預設已解鎖「投射」、「觸碰」、「自身」、「挖掘」、「傷害」等基礎符文。",
                "",
                "手持魔法書按 C（或預設鍵位）開啟法術編輯介面，就能立刻做出遠距離採礦或自療小魔法！",
            ],
            icon_id="ars_nouveau:novice_spell_book",
            pos=[-160, 52],
            deps=["ch4arsstart"],
            tasks={
                "novice_book": task_item("ars_nouveau:novice_spell_book", "製作入門魔法書 ×1", 1),
            },
            rewards={
                "xp": rew_xp(3),
                "pack": rew_selectable(
                    "初級魔藝資源包",
                    {
                        "opt_amethyst": rew_item("minecraft:amethyst_shard", 12),
                        "opt_lapis": rew_item("minecraft:lapis_lazuli", 16),
                        "opt_dowsing": rew_item("ars_nouveau:dowsing_rod", 1),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4arsimbuement",
            title="賦能室與魔源寶石",
            subtitle="將青金石或紫水晶灌注轉化為魔源寶石。",
            description=[
                "賦能室（Imbuement Chamber）是將世界能量化為實體魔源寶石的核心裝置。",
                "",
                "初期不需接通魔源罐也能自動緩慢運作！放上青金石或紫水晶碎片，稍候片刻就能獲得魔源寶石；後期周邊接滿魔源罐更會大幅加速。",
            ],
            icon_id="ars_nouveau:imbuement_chamber",
            pos=[-96, 52],
            deps=["ch4arsnovicebook"],
            tasks={
                "chamber": task_item("ars_nouveau:imbuement_chamber", "製作賦能室 ×1", 1),
                "source_gem": task_item("ars_nouveau:source_gem", "取得魔源寶石 ×4", 4),
            },
            rewards={
                "xp": rew_xp(3),
                "pack": rew_selectable(
                    "寶石工坊自選包",
                    {
                        "opt_gem": rew_item("ars_nouveau:source_gem", 8),
                        "opt_gold": rew_item("minecraft:gold_ingot", 10),
                        "opt_roll": rew_item("ars_nouveau:source_berry_roll", 6),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4arssourcelink",
            title="魔源鏈與魔源罐",
            subtitle="建立魔源採集與儲存網路，驅動所有魔藝設備。",
            description=[
                "魔藝中的機器與合成多半需要消耗「魔源」（Source），並儲存在「魔源罐」裡。",
                "",
                "「熔煉魔源鏈」會燃燒煤炭、木頭與至高木原木來產出大量魔源（副產物還能把附近石頭變成岩漿！）；若偏好田園風，也可以在獎勵中挑選「農業源鏈」，透過農作物生長自動產能。",
            ],
            icon_id="ars_nouveau:source_jar",
            pos=[-96, 104],
            deps=["ch4arsimbuement"],
            tasks={
                "sourcelink": task_item("ars_nouveau:volcanic_sourcelink", "製作熔煉魔源鏈 ×1", 1),
                "source_jar": task_item("ars_nouveau:source_jar", "製作魔源罐 ×1", 1),
            },
            rewards={
                "xp": rew_xp(4),
                "pack": rew_selectable(
                    "魔源擴建自選包",
                    {
                        "opt_agronomic": rew_item("ars_nouveau:agronomic_sourcelink", 1),
                        "opt_gem_block": rew_item("ars_nouveau:source_gem_block", 2),
                        "opt_jars": rew_item("ars_nouveau:source_jar", 2),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4arsapparatus",
            title="附魔裝置與奧術基座",
            subtitle="架設多方塊合成祭壇，鍛造魔法裝備與魔寵符印。",
            description=[
                "將「奧術核心」放在地上，「附魔裝置」疊在其正上方，並在周圍 3 格內擺放「奧術基座」，就能組成魔藝最重要的祭壇！",
                "",
                "大部分高階裝備、魔法飾品、魔寵符印、附魔與傳送卷軸都在此處合成，記得在附近放置裝滿魔源的魔源罐供應能量。",
            ],
            icon_id="ars_nouveau:enchanting_apparatus",
            pos=[-32, 52],
            deps=["ch4arsimbuement", "ch4arssourcelink"],
            tasks={
                "apparatus": task_item("ars_nouveau:enchanting_apparatus", "製作附魔裝置 ×1", 1),
                "core": task_item("ars_nouveau:arcane_core", "製作奧術核心 ×1", 1),
                "pedestal": task_item("ars_nouveau:arcane_pedestal", "製作奧術基座 ×4", 4),
            },
            rewards={
                "xp": rew_xp(4),
                "pack": rew_selectable(
                    "祭壇擴張自選包",
                    {
                        "opt_pedestals": rew_item("ars_nouveau:arcane_pedestal", 4),
                        "opt_magebloom": rew_item("ars_nouveau:magebloom_crop", 4),
                        "opt_diamond": rew_item("minecraft:diamond", 3),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4arsapprenticebook",
            title="學徒魔法書",
            subtitle="解鎖二階符文與抄寫桌，打造強效複合魔法。",
            description=[
                "升級「學徒魔法書（Mage's Spell Book）」後，就能解鎖並使用二階符文（如「範圍 AOE」、「加速」、「強化」、「連鎖」等）！",
                "",
                "同步準備一張「抄寫桌」，將你珍藏的法術寫入法術羊皮紙與裝備，也能在桌上直接學習新的符文。",
            ],
            icon_id="ars_nouveau:apprentice_spell_book",
            pos=[32, 52],
            deps=["ch4arsapparatus"],
            tasks={
                "apprentice_book": task_item("ars_nouveau:apprentice_spell_book", "製作學徒魔法書 ×1", 1),
                "scribes_table": task_item("ars_nouveau:scribes_table", "製作抄寫桌 ×1", 1),
            },
            rewards={
                "xp": rew_xp(5),
                "pack": rew_selectable(
                    "魔藝學徒加值包",
                    {
                        "opt_ring": rew_item("ars_nouveau:ring_of_lesser_discount", 1),
                        "opt_amulet": rew_item("ars_nouveau:amulet_of_mana_boost", 1),
                        "opt_exp_gem": rew_item("ars_nouveau:greater_experience_gem", 8),
                    },
                ),
            },
            bg=BG_DIAMONDS,
            sync_nearby=True,
        ),
        make_quest(
            qid="ch4arsgear",
            title="魔藝法袍與紋理改造",
            subtitle="種植魔法花、穿戴魔藝防具，並在改造台鑲嵌紋理。",
            description=[
                "Ars Nouveau 的法師套裝（奧術師、巫師、戰鬥法師）不僅能自動緩慢回復耐久，還擁有「紋理插槽」！",
                "",
                "使用魔法纖維製作空白紋理，再於附魔裝置升級成魔法容量、法術強化、滑翔、星兔／旋葉妖精等專屬紋理，最後放上「改造台」鑲嵌即可生效。",
            ],
            icon_id="ars_nouveau:arcanist_robes",
            pos=[32, 104],
            deps=["ch4arsapprenticebook"],
            tasks={
                "robe": task_item(
                    "#ars_nouveau:magic_robe",
                    "取得任意一件魔藝法袍 ×1",
                    1,
                    icon_item="ars_nouveau:arcanist_robes",
                ),
                "alteration_table": task_item("ars_nouveau:alteration_table", "製作改造台 ×1", 1),
                "blank_thread": task_item("ars_nouveau:blank_thread", "製作空白紋理 ×1", 1),
            },
            rewards={
                "xp": rew_xp(4),
                "pack": rew_selectable(
                    "紋理織造自選包",
                    {
                        "opt_cap": rew_item("ars_nouveau:thread_magic_capacity", 1),
                        "opt_pow": rew_item("ars_nouveau:thread_spellpower", 1),
                        "opt_fiber": rew_item("ars_nouveau:magebloom_fiber", 12),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4arsfamiliars",
            title="魔寵符印與自動採集",
            subtitle="契約星兔、德萊格米與旋葉妖精，實現魔法自動化。",
            description=[
                "Ars Nouveau 的可愛魔寵是基地自動化的得力助手：",
                "• 星兔符印（Starbuncle）：高速搬運物品與採集果實",
                "• 德萊格米符印（Drygmy）：在圍欄旁溫和蒐集生物戰利品",
                "• 旋葉妖精符印（Whirlisprig）：無損採收周邊植物與農作物",
                "",
                "善用統御魔杖（Dominion Wand）即可綁定儲物箱、花盆與工作站！",
            ],
            icon_id="ars_nouveau:starbuncle_charm",
            pos=[96, 104],
            deps=["ch4arsgear"],
            tasks={
                "starbuncle": task_item("ars_nouveau:starbuncle_charm", "製作星兔符印 ×1", 1),
                "drygmy": task_item("ars_nouveau:drygmy_charm", "製作德萊格米符印 ×1", 1),
                "whirlisprig": task_item("ars_nouveau:whirlisprig_charm", "製作旋葉妖精符印 ×1", 1),
            },
            rewards={
                "xp": rew_xp(5),
                "pack": rew_selectable(
                    "魔寵工坊自選包",
                    {
                        "opt_wixie": rew_item("ars_nouveau:wixie_charm", 1),
                        "opt_wand": rew_item("ars_nouveau:dominion_wand", 1),
                        "opt_gem_block": rew_item("ars_nouveau:source_gem_block", 3),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4arsautomation",
            title="法術砲塔與空間傳送",
            subtitle="結合紅石自動施法與穩定傳送門網路。",
            description=[
                "把寫有法術的羊皮紙套用在「基礎法術砲塔」上，就能透過紅石訊號自動對農田收割、敵人轟炸或隊友治療！",
                "",
                "「傳送卷軸」與「穩定傳送卷軸」則能記錄座標：將綁定後的傳送卷軸投入由魔源石圍成的框架中（並備妥充足魔源），就能開啟永久性的雙向傳送門！",
            ],
            icon_id="ars_nouveau:basic_spell_turret",
            pos=[160, 104],
            deps=["ch4arsfamiliars"],
            tasks={
                "turret": task_item("ars_nouveau:basic_spell_turret", "製作基礎法術砲塔 ×1", 1),
                "warp_scroll": task_item("ars_nouveau:warp_scroll", "製作傳送卷軸 ×1", 1),
                "stable_warp": task_item("ars_nouveau:stable_warp_scroll", "製作穩定傳送卷軸 ×1", 1),
            },
            rewards={
                "xp": rew_xp(5),
                "pack": rew_selectable(
                    "魔法物流自選包",
                    {
                        "opt_turret": rew_item("ars_nouveau:spell_turret", 1),
                        "opt_stable": rew_item("ars_nouveau:stable_warp_scroll", 2),
                        "opt_waystone": rew_item("waystones:warp_scroll", 4),
                    },
                ),
            },
            bg=BG_HEXAGONS,
        ),
        make_quest(
            qid="ch4arsritual",
            title="儀式火盆與荒靈奇美拉",
            subtitle="點燃召喚荒靈儀式，迎戰空陸雙棲的荒靈奇美拉。",
            description=[
                "「儀式火盆」是舉行大型世界魔法的祭壇：放上儀式石板後空手右鍵即可啟動。",
                "",
                "將「荒靈角、荒靈之刺、荒靈之翼」各一個投入裝有「召喚荒靈」石板的儀式火盆，就會喚出強敵「荒靈奇美拉」！",
                "擊敗它後掉落的「荒靈貢品」正是大法師魔法書的關鍵材料，也記得使用獎勵同步隊友！",
            ],
            icon_id="ars_nouveau:ritual_brazier",
            pos=[96, 52],
            deps=["ch4arsapprenticebook"],
            tasks={
                "brazier": task_item("ars_nouveau:ritual_brazier", "製作儀式火盆 ×1", 1),
                "tablet": task_item("ars_nouveau:ritual_wilden_summon", "製作召喚荒靈石板 ×1", 1),
                "wilden_boss": task_kill("ars_nouveau:wilden_boss", "討伐荒靈奇美拉 ×1", "ars_nouveau:wilden_tribute", 1),
            },
            rewards={
                "xp": rew_xp(7),
                "pack": rew_selectable(
                    "荒靈狩獵戰利包",
                    {
                        "opt_gapple": rew_item("minecraft:golden_apple", 4),
                        "opt_totem": rew_item("minecraft:totem_of_undying", 1),
                        "opt_gem_block": rew_item("ars_nouveau:source_gem_block", 4),
                    },
                ),
            },
            bg=BG_OCTAGONS,
            sync_nearby=True,
        ),
        make_quest(
            qid="ch4arsarchmagebook",
            title="大法師魔法書",
            subtitle="融合荒靈貢品，解鎖魔藝最高階的三階符文。",
            description=[
                "用荒靈奇美拉掉落的「荒靈貢品」將魔法書升級為「大法師魔法書（進階魔法書 / Archmage Spell Book）」！",
                "",
                "解鎖三階符文（如「分裂」、「閃現」、「雷擊」等）後，無論是清場、機動或是輔助團隊都能隨心編織出史詩級連鎖法術。",
            ],
            icon_id="ars_nouveau:archmage_spell_book",
            pos=[160, 52],
            deps=["ch4arsritual"],
            tasks={
                "tribute": task_item("ars_nouveau:wilden_tribute", "取得荒靈貢品 ×1", 1),
                "archmage_book": task_item("ars_nouveau:archmage_spell_book", "製作大法師魔法書 ×1", 1),
            },
            rewards={
                "xp": rew_xp(8),
                "pack": rew_selectable(
                    "大法師晉升禮包",
                    {
                        "opt_netherite_scrap": rew_item("minecraft:netherite_scrap", 2),
                        "opt_diamond": rew_item("minecraft:diamond", 4),
                        "opt_gem_block": rew_item("ars_nouveau:source_gem_block", 6),
                    },
                ),
            },
            bg=BG_DIAMONDS,
            sync_nearby=True,
        ),
        make_quest(
            qid="ch4arsmaster",
            title="魔藝大法師",
            subtitle="集齊三階法典、荒靈貢品與大節能戒指，登峰造極。",
            description=[
                "你已經徹底掌握魔源網路、魔寵自動化、法術砲塔、傳送門與三階自由編織魔法的精髓！",
                "",
                "完成「大節能戒指」以大幅降低施法魔力消耗，並同時擁有「更強的魔法！」與「荒靈貢品」兩項成就進度，成為名副其實的魔藝大法師。",
            ],
            icon_id="ars_nouveau:ring_of_greater_discount",
            pos=[224, 52],
            deps=["ch4arsarchmagebook", "ch4arsautomation"],
            tasks={
                "adv_book": task_advancement(
                    ["ars_nouveau:archmage_spell_book"],
                    "完成進度：更強的魔法！",
                    "ars_nouveau:archmage_spell_book",
                ),
                "adv_tribute": task_advancement(
                    ["ars_nouveau:wilden_tribute"],
                    "完成進度：荒靈貢品",
                    "ars_nouveau:wilden_tribute",
                ),
                "ring": task_item("ars_nouveau:ring_of_greater_discount", "製作大節能戒指 ×1", 1),
            },
            rewards={
                "xp": rew_xp(10),
                "xp_bottles": rew_item("minecraft:experience_bottle", 24),
                "trophy_pack": rew_selectable(
                    "魔藝大法師榮耀自選包",
                    {
                        "opt_netherite": rew_item("minecraft:netherite_ingot", 2),
                        "opt_egapple": rew_item("minecraft:enchanted_golden_apple", 1),
                        "opt_dblock": rew_item("minecraft:diamond_block", 1),
                    },
                ),
            },
            bg=BG_DIAMONDS,
            sync_nearby=True,
        ),
    ]
    return dict(entries)


def validate_rewards(qid: str, rewards: dict[str, Any], items: set[str], loot_chests: set[str], errors: list[str]) -> None:
    for rk, rv in rewards.items():
        rtype = rv.get("type")
        if "icon" in rv:
            ic = rv["icon"]
            if not (isinstance(ic, dict) and ic.get("type") == "heracles:item" and isinstance(ic.get("item"), dict)):
                errors.append(f"{qid}.rewards.{rk}: invalid icon format {ic!r}")
            else:
                iid = ic["item"].get("id")
                if iid not in items:
                    errors.append(f"{qid}.rewards.{rk}: icon item not in registry_index: {iid}")
        if rtype == "heracles:item":
            it = rv.get("item")
            if not (isinstance(it, dict) and isinstance(it.get("id"), str) and isinstance(it.get("count"), int)):
                errors.append(f"{qid}.rewards.{rk}: invalid item reward {it!r}")
            elif it["id"] not in items:
                errors.append(f"{qid}.rewards.{rk}: reward item not in registry_index: {it['id']}")
        elif rtype == "heracles:xp":
            if "xptype" not in rv or rv["xptype"] not in {"LEVEL", "POINTS"}:
                errors.append(f"{qid}.rewards.{rk}: invalid xptype {rv.get('xptype')!r}")
            if "xpType" in rv:
                errors.append(f"{qid}.rewards.{rk}: reward must use lowercase xptype, not xpType")
        elif rtype == "heracles:selectable":
            sub = rv.get("rewards")
            if not isinstance(sub, dict) or len(sub) < 2:
                errors.append(f"{qid}.rewards.{rk}: selectable must have >=2 options")
            else:
                validate_rewards(qid, sub, items, loot_chests, errors)
        elif rtype == "heracles:command":
            cmd = rv.get("command", "")
            if rk == "sync_nearby":
                expected = f"heracles complete {qid} @a[distance=..64]"
                if cmd != expected:
                    errors.append(f"{qid}.rewards.sync_nearby: expected {expected!r}, got {cmd!r}")
        elif rtype == "heracles:loottable":
            lt = rv.get("loot_table")
            if lt not in loot_chests:
                errors.append(f"{qid}.rewards.{rk}: loot_table not in registry_index: {lt}")
        else:
            errors.append(f"{qid}.rewards.{rk}: unsupported reward type {rtype!r}")


def validate_all(quests: dict[str, dict[str, Any]]) -> dict[str, Any]:
    idx = json.loads(REGISTRY_INDEX_PATH.read_text(encoding="utf-8"))
    ch4 = json.loads(REGISTRY_CH4_PATH.read_text(encoding="utf-8"))
    items = set(idx["items"])
    item_tags = set(idx["item_tags"])
    entities = set(idx["entities"])
    structures = set(idx["structures"])
    biomes = set(idx["biomes"])
    advancements = set(idx["advancements"].keys())
    dimensions = set(idx["dimensions"])
    loot_chests = set(idx["loot_chests"])

    ch4_entities = {e["id"] for lst in ch4["entities"].values() for e in lst}
    ch4_advs = {e["id"] for lst in ch4["advancements"].values() for e in lst}

    errors: list[str] = []

    if len(quests) != 24:
        errors.append(f"Expected 24 quests, got {len(quests)}")

    for rid in RESERVED_IDS:
        if rid not in quests:
            errors.append(f"Missing reserved milestone ID: {rid}")
        elif "sync_nearby" not in quests[rid]["rewards"]:
            errors.append(f"Reserved milestone {rid} missing sync_nearby reward")

    coords: dict[tuple[int, int], str] = {}
    upper_count = 0
    lower_count = 0
    sync_ids: list[str] = []
    selectable_count = 0

    for qid, q in quests.items():
        if not re.fullmatch(r"[a-z0-9]+", qid):
            errors.append(f"Quest ID {qid!r} violates ^[a-z0-9]+$")

        # Display checks
        disp = q["display"]
        bg = disp["icon_background"]
        if bg not in VALID_BACKGROUNDS:
            errors.append(f"{qid}: invalid background {bg}")
        icon = disp["icon"]
        if not (isinstance(icon, dict) and icon.get("type") == "heracles:item" and icon["item"]["id"] in items):
            errors.append(f"{qid}: invalid display icon {icon!r}")
        groups = disp["groups"]
        if list(groups.keys()) != [GROUP_NAME]:
            errors.append(f"{qid}: unexpected group keys {list(groups.keys())}")
        pos = groups[GROUP_NAME]["position"]
        if not (isinstance(pos, list) and len(pos) == 2 and all(isinstance(v, int) for v in pos)):
            errors.append(f"{qid}: invalid position {pos!r}")
        pt = (pos[0], pos[1])
        if pt in coords:
            errors.append(f"Duplicate position {pt}: {coords[pt]} and {qid}")
        coords[pt] = qid
        if pos[1] < 0:
            upper_count += 1
        elif pos[1] > 0:
            lower_count += 1
        else:
            errors.append(f"{qid}: y=0 should be open divider between tracks")

        # Settings checks
        st = q["settings"]
        if st.get("individual_progress") is not False:
            errors.append(f"{qid}: individual_progress must be False")
        if st.get("autoClaimRewards") is not False:
            errors.append(f"{qid}: autoClaimRewards must be False")

        # Dependencies exist
        for d in q["dependencies"]:
            if d not in quests:
                errors.append(f"{qid}: missing dependency {d}")

        # Tasks checks
        for tk, tv in q["tasks"].items():
            ic = tv.get("icon")
            if not (isinstance(ic, dict) and ic.get("type") == "heracles:item" and ic["item"]["id"] in items):
                errors.append(f"{qid}.tasks.{tk}: invalid task icon {ic!r}")
            tt = tv.get("type")
            if tt == "heracles:item":
                if tv.get("collection") != "AUTOMATIC":
                    errors.append(f"{qid}.tasks.{tk}: collection must be AUTOMATIC")
                it = tv.get("item", "")
                if it.startswith("#"):
                    if it not in item_tags:
                        errors.append(f"{qid}.tasks.{tk}: item tag not in registry_index: {it}")
                elif it not in items:
                    errors.append(f"{qid}.tasks.{tk}: item not in registry_index: {it}")
            elif tt == "heracles:kill_entity":
                ent = tv.get("entity")
                if not isinstance(ent, dict) or ent.get("type") not in entities:
                    errors.append(f"{qid}.tasks.{tk}: invalid entity {ent!r}")
                elif ent["type"] not in ch4_entities:
                    errors.append(f"{qid}.tasks.{tk}: entity not in ch4 whitelist: {ent['type']}")
            elif tt == "heracles:structure":
                s = tv.get("structures")
                if not isinstance(s, str) or s not in structures:
                    errors.append(f"{qid}.tasks.{tk}: invalid structure {s!r}")
            elif tt == "heracles:biome":
                b = tv.get("biomes")
                if not isinstance(b, str) or b not in biomes:
                    errors.append(f"{qid}.tasks.{tk}: invalid biome {b!r}")
            elif tt == "heracles:advancement":
                advs = tv.get("advancements")
                if not isinstance(advs, list) or not advs:
                    errors.append(f"{qid}.tasks.{tk}: advancements must be non-empty list")
                else:
                    for a in advs:
                        if a not in advancements:
                            errors.append(f"{qid}.tasks.{tk}: advancement not in registry_index: {a}")
                        elif a not in ch4_advs:
                            errors.append(f"{qid}.tasks.{tk}: advancement not in ch4 whitelist: {a}")
            elif tt == "heracles:changed_dimension":
                if tv.get("to") and tv["to"] not in dimensions:
                    errors.append(f"{qid}.tasks.{tk}: invalid dimension {tv['to']}")
            elif tt == "heracles:xp":
                if tv.get("collectionType") != "AUTOMATIC":
                    errors.append(f"{qid}.tasks.{tk}: xp task collectionType must be AUTOMATIC")
            elif tt != "heracles:check":
                errors.append(f"{qid}.tasks.{tk}: unsupported task type {tt!r}")

        # Rewards checks
        validate_rewards(qid, q["rewards"], items, loot_chests, errors)
        if "sync_nearby" in q["rewards"]:
            sync_ids.append(qid)
        if any(rv.get("type") == "heracles:selectable" for rv in q["rewards"].values()):
            selectable_count += 1

    # Distance check
    pts = list(coords.keys())
    min_dist = math.inf
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
            if d < min_dist:
                min_dist = d
    if min_dist < 52:
        errors.append(f"Minimum Euclidean spacing {min_dist:.2f} < 52")

    # DAG cycle check (Kahn's algorithm)
    indeg = {qid: 0 for qid in quests}
    children: dict[str, list[str]] = {qid: [] for qid in quests}
    for qid, q in quests.items():
        for d in q["dependencies"]:
            if d in quests:
                indeg[qid] += 1
                children[d].append(qid)
    queue = [qid for qid, deg in indeg.items() if deg == 0]
    visited = 0
    while queue:
        cur = queue.pop(0)
        visited += 1
        for nxt in children[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    if visited != len(quests):
        errors.append(f"DAG cycle detected! Visited {visited}/{len(quests)}")

    # Edge crossing check within each track (non-incident segments)
    def orient(a: tuple[int, int], b: tuple[int, int], c: tuple[int, int]) -> int:
        val = (b[1] - a[1]) * (c[0] - b[0]) - (b[0] - a[0]) * (c[1] - b[1])
        return 0 if val == 0 else (1 if val > 0 else 2)

    def on_seg(a: tuple[int, int], b: tuple[int, int], c: tuple[int, int]) -> bool:
        return min(a[0], c[0]) <= b[0] <= max(a[0], c[0]) and min(a[1], c[1]) <= b[1] <= max(a[1], c[1])

    def intersects(p1: tuple[int, int], q1: tuple[int, int], p2: tuple[int, int], q2: tuple[int, int]) -> bool:
        o1, o2 = orient(p1, q1, p2), orient(p1, q1, q2)
        o3, o4 = orient(p2, q2, p1), orient(p2, q2, q1)
        if o1 != o2 and o3 != o4:
            return True
        if o1 == 0 and on_seg(p1, p2, q1):
            return True
        if o2 == 0 and on_seg(p1, q2, q1):
            return True
        if o3 == 0 and on_seg(p2, p1, q2):
            return True
        if o4 == 0 and on_seg(p2, q1, q2):
            return True
        return False

    edges = []
    for qid, q in quests.items():
        p_dst = tuple(q["display"]["groups"][GROUP_NAME]["position"])
        for d in q["dependencies"]:
            if d in quests:
                p_src = tuple(quests[d]["display"]["groups"][GROUP_NAME]["position"])
                edges.append((d, qid, p_src, p_dst))
    for i in range(len(edges)):
        for j in range(i + 1, len(edges)):
            u1, v1, a1, b1 = edges[i]
            u2, v2, a2, b2 = edges[j]
            if len({u1, v1, u2, v2}) < 4:
                continue
            if intersects(a1, b1, a2, b2):
                errors.append(f"Edge crossing: {u1}->{v1} crosses {u2}->{v2}")

    # Segment passes through unrelated node check
    for u, v, a, b in edges:
        for nid, nq in quests.items():
            if nid in (u, v):
                continue
            p = tuple(nq["display"]["groups"][GROUP_NAME]["position"])
            if orient(a, p, b) == 0 and on_seg(a, p, b):
                errors.append(f"Edge {u}->{v} passes straight through node {nid} at {p}")

    if upper_count != 12 or lower_count != 12:
        errors.append(f"Track split must be 12/12, got upper={upper_count}, lower={lower_count}")

    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]

    if errors:
        raise SystemExit("VALIDATION FAILED:\n" + "\n".join(f"  - {e}" for e in errors))

    return {
        "total": len(quests),
        "upper_count": upper_count,
        "lower_count": lower_count,
        "selectable_count": selectable_count,
        "sync_nearby_ids": sorted(sync_ids),
        "reserved_ids": sorted(RESERVED_IDS),
        "bbox": {"x_min": min(xs), "x_max": max(xs), "y_min": min(ys), "y_max": max(ys)},
        "center": [(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2],
        "min_spacing": round(min_dist, 2),
        "edge_count": len(edges),
    }


def main() -> None:
    quests = build_quests()
    summary = validate_all(quests)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Remove only stale files inside OUT_DIR that don't belong to this chapter generation
    expected_files = {f"{qid}.json" for qid in quests}
    for existing in OUT_DIR.glob("*.json"):
        if existing.name not in expected_files:
            existing.unlink()

    for qid, data in quests.items():
        target = OUT_DIR / f"{qid}.json"
        target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("Chapter 4 generation & validation PASSED!")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
