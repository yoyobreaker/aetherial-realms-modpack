#!/usr/bin/env python3
"""Deterministic generator & validator for Odyssey Quests (Heracles 2.0.3) Chapters 1 & 2.

Outputs ONLY into:
  - /home/antigravity/mc-modpack/quests_src/heracles/quests/ch1onboarding/ (15 quests)
  - /home/antigravity/mc-modpack/quests_src/heracles/quests/ch2explorationfood/ (13 quests)
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path("/home/antigravity/mc-modpack")
REGISTRY_PATH = ROOT / "quests_build" / "registry_index.json"
OUT_ROOT = ROOT / "quests_src" / "heracles" / "quests"

CH1_FOLDER = "ch1onboarding"
CH1_GROUP = "1. 啟程與多人同樂"
CH2_FOLDER = "ch2explorationfood"
CH2_GROUP = "2. 探索準備與農夫料理"

BG_BASE = "heracles:textures/gui/quest_backgrounds/"
VALID_BGS = {
    f"{BG_BASE}default.png",
    f"{BG_BASE}rounded_squares.png",
    f"{BG_BASE}circles.png",
    f"{BG_BASE}diamonds.png",
    f"{BG_BASE}hexagons.png",
    f"{BG_BASE}gears.png",
    f"{BG_BASE}pentagons.png",
    f"{BG_BASE}octagons.png",
    f"{BG_BASE}hearts.png",
}

ID_RE = re.compile(r"^[a-z0-9]+$")


def icon(item_id: str, count: int = 1) -> dict[str, Any]:
    return {
        "type": "heracles:item",
        "item": {
            "id": item_id,
            "count": count,
        },
    }


def task_check(title: str, icon_id: str) -> dict[str, Any]:
    return {
        "type": "heracles:check",
        "title": title,
        "icon": icon(icon_id),
    }


def task_item(
    item: str,
    amount: int = 1,
    title: str | None = None,
    icon_id: str | None = None,
) -> dict[str, Any]:
    if icon_id is None:
        if item.startswith("#"):
            raise ValueError(f"Tag task {item} requires an explicit concrete icon_id")
        icon_id = item
    obj: dict[str, Any] = {
        "type": "heracles:item",
        "icon": icon(icon_id),
        "item": item,
        "amount": amount,
        "collection": "AUTOMATIC",
    }
    if title:
        obj["title"] = title
    return obj


def rew_item(item_id: str, count: int = 1, title: str | None = None) -> dict[str, Any]:
    obj: dict[str, Any] = {
        "type": "heracles:item",
        "item": {
            "id": item_id,
            "count": count,
        },
    }
    if title:
        obj["title"] = title
    return obj


def rew_xp(levels: int) -> dict[str, Any]:
    return {
        "type": "heracles:xp",
        "xptype": "LEVEL",
        "amount": levels,
    }


def rew_selectable(
    title: str,
    rewards: dict[str, dict[str, Any]],
    amount: int = 1,
) -> dict[str, Any]:
    return {
        "type": "heracles:selectable",
        "title": title,
        "amount": amount,
        "rewards": rewards,
    }


def rew_sync(quest_id: str) -> dict[str, Any]:
    return {
        "type": "heracles:command",
        "title": "同步附近隊友進度 (64格)",
        "icon": icon("minecraft:bell"),
        "command": f"heracles complete {quest_id} @a[distance=..64]",
    }


def make_quest(
    *,
    qid: str,
    group: str,
    pos: tuple[int, int],
    title: str,
    subtitle: str,
    description: list[str],
    icon_id: str,
    bg: str,
    dependencies: list[str],
    tasks: dict[str, dict[str, Any]],
    rewards: dict[str, dict[str, Any]],
    sync_nearby: bool = False,
) -> tuple[str, dict[str, Any]]:
    final_rewards = dict(rewards)
    if sync_nearby:
        final_rewards["sync_nearby"] = rew_sync(qid)
    data: dict[str, Any] = {
        "dependencies": dependencies,
        "tasks": tasks,
        "rewards": final_rewards,
        "display": {
            "title": title,
            "subtitle": subtitle,
            "description": description,
            "icon": icon(icon_id),
            "icon_background": f"{BG_BASE}{bg}",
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
    return qid, data


def build_ch1() -> dict[str, dict[str, Any]]:
    g = CH1_GROUP
    quests = [
        # Column -192
        make_quest(
            qid="ch1welcome",
            group=g,
            pos=(-192, 0),
            title="歡迎來到 Aetherial Realms！",
            subtitle="翻開任務日誌，展開八大篇章的奇幻冒險。",
            description=[
                "歡迎加入 Aetherial Realms v1.1.0 冒險整合包！",
                "",
                "本任務書共分為 8 個篇章，從啟程、農夫料理、武裝飾品、雙軌魔法（Iron's Spells × Ars Nouveau）、機械與智慧倉儲，一路延伸到史詩 Boss 討伐、異界維度與終局榮耀。",
                "",
                "新手小提示：",
                "• 所有物品任務皆採「自動偵測（不消耗道具）」，請安心持有裝備與材料。",
                "• 開啟背包右側的 JEI 可查詢合成配方（游標移到物品上按 R 查合成、按 U 查用途）。",
                "• 畫面頂端的 Jade 提示列會即時顯示準星指向的方塊與生物資訊。",
            ],
            icon_id="heracles:quest_book",
            bg="diamonds.png",
            dependencies=[],
            tasks={
                "check_read": task_check("閱讀歡迎指南並勾選完成", "heracles:quest_book"),
            },
            rewards={
                "xp": rew_xp(2),
                "bread": rew_item("minecraft:bread", 8),
                "torch": rew_item("minecraft:torch", 16),
            },
        ),
        # Column -128
        make_quest(
            qid="ch1teamsync",
            group=g,
            pos=(-128, 0),
            title="多人同樂與進度同步",
            subtitle="瞭解 64 格自動隊友同步與手動補發指令。",
            description=[
                "這是一份專為多人連線設計的整合包，一起冒險不用每個人重複刷素材或卡關！",
                "",
                "• 自動隊友同步：重要里程碑、Boss 討伐與維度任務皆附帶「同步附近隊友進度 (64格)」獎勵按鈕。完成者點擊領獎時，會自動替半徑 64 格內的隊友標記該任務完成（隊友仍可親自點開領取自己的獎勵！）。",
                "• 手動補發指令：若有隊友當時不在範圍內或離線，擁有管理員權限（OP）的玩家可輸入：",
                "  /heracles complete <任務ID> <玩家名稱>",
                "  例如：/heracles complete ch1netherprep Steve",
                "",
                "快按下這個任務的獎勵領取，試試 64 格隊友同步吧！",
            ],
            icon_id="minecraft:bell",
            bg="rounded_squares.png",
            dependencies=["ch1welcome"],
            tasks={
                "check_sync": task_check("瞭解 64 格同步與 /heracles 補發指令", "minecraft:bell"),
            },
            rewards={
                "xp": rew_xp(1),
                "starter_pack": rew_selectable(
                    "營地小物自選包",
                    {
                        "opt_bed": rew_item("minecraft:white_bed", 1),
                        "opt_lantern": rew_item("minecraft:lantern", 4),
                    },
                ),
            },
            sync_nearby=True,
        ),
        # Column -64 (Upper / Middle / Lower launch)
        make_quest(
            qid="ch1voiceping",
            group=g,
            pos=(-64, -52),
            title="語音聊天與 3D 標記",
            subtitle="一鍵開麥、中鍵標點，團隊溝通零距離。",
            description=[
                "本整合包內建兩大連線溝通神器：",
                "",
                "• Simple Voice Chat（近距離語音）：按下 V 鍵開啟語音設定選單，即可調整麥克風、音量與群組頻道。走近隊友就能聽到彼此的聲音！",
                "• Ping Wheel（3D 標記輪盤）：準星對準礦物、箱子、敵人或入口後按下「滑鼠中鍵」，就能在隊友畫面上標出清楚的 3D 位置指示與距離。",
                "",
                "小提示：若按鍵與其他模組衝突，可隨時到「選項 → 控制 → 按鍵綁定」重新調整。",
            ],
            icon_id="minecraft:compass",
            bg="rounded_squares.png",
            dependencies=["ch1teamsync"],
            tasks={
                "check_voice": task_check("確認語音 (V) 與中鍵標記操作方式", "minecraft:compass"),
            },
            rewards={
                "xp": rew_xp(1),
                "steak": rew_item("minecraft:cooked_beef", 6),
            },
        ),
        make_quest(
            qid="ch1workbench",
            group=g,
            pos=(-64, 0),
            title="視覺化工作台",
            subtitle="製作第一張工作台，材料留在桌面不怕散落。",
            description=[
                "在這個世界裡，工作台升級成了 Visual Workbench！",
                "",
                "• 關閉工作台介面後，放在合成格裡的材料不會再噴滿地，還會直接以 3D 樣貌陳列在桌面上，方便繼續合成或當作基地裝飾。",
                "• 搭配 JEI 的配方查詢，點擊右下角「+」號即可快速將材料填入工作台。",
            ],
            icon_id="minecraft:crafting_table",
            bg="rounded_squares.png",
            dependencies=["ch1teamsync"],
            tasks={
                "craft_table": task_item("minecraft:crafting_table", 1, "擁有工作台 ×1"),
            },
            rewards={
                "xp": rew_xp(1),
                "wood_or_fuel": rew_selectable(
                    "開荒物資自選包",
                    {
                        "opt_log": rew_item("minecraft:oak_log", 16),
                        "opt_coal": rew_item("minecraft:coal", 12),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch1corpse",
            group=g,
            pos=(-64, 52),
            title="死亡屍體與裝備找回",
            subtitle="不小心倒下了？別慌，你的戰利品都好好留著。",
            description=[
                "本整合包安裝了 Corpse 模組，讓探索不再因為意外掉落而崩潰：",
                "",
                "• 死亡時所有物品都會安全保存在原地生成的屍體（corpse:corpse）中，不會因為五分鐘倒數消失，也不會被岩漿燒光。",
                "• 可透過預設按鍵 U 開啟死亡紀錄查詢座標（或查看 Xaero 小地圖自動標記的死亡點）。",
                "• 回到現場對著自己的屍體按右鍵，就能一鍵拿回原本的所有裝備與道具！",
            ],
            icon_id="minecraft:bone",
            bg="rounded_squares.png",
            dependencies=["ch1teamsync"],
            tasks={
                "check_corpse": task_check("瞭解 Corpse 屍體保留與拾回機制", "minecraft:bone"),
            },
            rewards={
                "xp": rew_xp(1),
                "bed": rew_item("minecraft:white_bed", 1),
                "bread": rew_item("minecraft:bread", 6),
            },
        ),
        # Column 0
        make_quest(
            qid="ch1opac",
            group=g,
            pos=(0, -52),
            title="隊伍與領地保護",
            subtitle="建立團隊、圈下基地，告別誤爆與惡意破壞。",
            description=[
                "使用 Open Parties and Claims（OPAC）管理多人基地：",
                "",
                "• 輸入指令 /opac 或按下預設 UI 熱鍵（' 鍵，可於設定確認）即可建立隊伍並邀請好友。",
                "• 在地圖上點擊即可認領區塊（Claim），保護基地箱子與建築免受苦力怕爆炸、火勢蔓延或其他玩家誤拆。",
                "• 記得在隊伍設定中勾選允許隊友互動箱子與開關門，合作建設才會順暢喔！",
            ],
            icon_id="minecraft:shield",
            bg="rounded_squares.png",
            dependencies=["ch1voiceping"],
            tasks={
                "check_opac": task_check("熟悉 OPAC 組隊與領地保護介面", "minecraft:shield"),
            },
            rewards={
                "xp": rew_xp(2),
                "emerald": rew_item("minecraft:emerald", 4),
            },
        ),
        make_quest(
            qid="ch1storage",
            group=g,
            pos=(0, 0),
            title="安全儲物與背包整理",
            subtitle="製作儲物箱與木桶，善用一鍵整理與滑鼠手勢。",
            description=[
                "冒險背包很快就會爆炸，先在基地準備好基礎儲物空間吧！",
                "",
                "內建三大背包便利模組：",
                "• Inventory Profiles Next（IPN）：提供一鍵整理背包/箱子、鎖定欄位與工具耐久耗盡自動補充功能。",
                "• Inventory Essentials：支援快速轉移同類物品與便利快捷鍵。",
                "• Mouse Tweaks：按住左鍵拖曳快速平分物品，對著物品滾動滑鼠滾輪即可單件存取。",
            ],
            icon_id="minecraft:chest",
            bg="rounded_squares.png",
            dependencies=["ch1workbench"],
            tasks={
                "chests": task_item("minecraft:chest", 2, "擁有儲物箱 ×2"),
                "barrel": task_item("minecraft:barrel", 1, "擁有木桶 ×1"),
            },
            rewards={
                "xp": rew_xp(2),
                "storage_pack": rew_selectable(
                    "整理補給自選包",
                    {
                        "opt_iron": rew_item("minecraft:iron_ingot", 6),
                        "opt_chests": rew_item("minecraft:chest", 4),
                        "opt_torches": rew_item("minecraft:torch", 32),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch1xptome",
            group=g,
            pos=(0, 52),
            title="經驗典籍：安全存經驗",
            subtitle="把辛辛苦苦累積的等級存起來，再也不怕噴光！",
            description=[
                "在進入危險地牢或挑戰 Boss 之前，先把經驗存進經驗典籍（xpbook:xp_tome）吧！",
                "",
                "• 合成方式：4 個終界珍珠環繞 1 本書。",
                "• 手持右鍵可存入經驗值（最多 30 等），潛行（Shift）＋右鍵即可領出使用。",
                "• 小提醒：若要買終界珍珠，也可以先把上方路線的「集中交易站」做出來向牧師村民交易喔！",
            ],
            icon_id="xpbook:xp_tome",
            bg="rounded_squares.png",
            dependencies=["ch1corpse"],
            tasks={
                "tome": task_item("xpbook:xp_tome", 1, "擁有經驗典籍 ×1"),
            },
            rewards={
                "xp": rew_xp(3),
                "xp_pack": rew_selectable(
                    "經驗修煉自選包",
                    {
                        "opt_bottles": rew_item("minecraft:experience_bottle", 8),
                        "opt_lapis": rew_item("minecraft:lapis_lazuli", 16),
                    },
                ),
            },
        ),
        # Column 64
        make_quest(
            qid="ch1lootr",
            group=g,
            pos=(64, -52),
            title="人人有份的戰利品箱",
            subtitle="認識 Lootr 獨立戰利品，隊友再也不用搶箱子。",
            description=[
                "探索地牢、沉船或村莊時，你會看到發著金光的 Lootr 戰利品箱（lootr:lootr_chest）！",
                "",
                "• 每位玩家打開同一個 Lootr 容器時，都會獨立生成專屬戰利品，不會被先跑進去探險的隊友搜刮一空。",
                "• 箱子外觀顏色代表狀態：金色＝你還沒開過；一般深色＝你已經領取過了。",
                "• 相同機制也適用於戰利品木桶、界伏盒、儲物箱礦車與飾紋陶罐。",
            ],
            icon_id="lootr:lootr_chest",
            bg="circles.png",
            dependencies=["ch1opac"],
            tasks={
                "check_lootr": task_check("瞭解 Lootr 獨立戰利品機制", "lootr:lootr_chest"),
            },
            rewards={
                "xp": rew_xp(2),
                "loot_pack": rew_selectable(
                    "尋寶啟動自選包",
                    {
                        "opt_gold": rew_item("minecraft:gold_ingot", 6),
                        "opt_iron": rew_item("minecraft:iron_ingot", 8),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch1waystones",
            group=g,
            pos=(64, 0),
            title="傳送石碑與傳送石",
            subtitle="串聯團隊據點，從此跑圖回村只要一瞬間。",
            description=[
                "在村莊探索時記得對野生的傳送石碑（waystones:waystone）按右鍵啟動綁定！",
                "",
                "• 傳送石（waystones:warp_stone）：以 4 紫水晶碎片 + 4 終界珍珠 + 1 綠寶石合成，冷卻完畢後即可無限次傳送至已綁定的石碑。",
                "• 想要在自己家蓋一座石碑？用 1 顆傳送石 + 3 個石磚 + 3 個黑曜石就能合成！",
                "• 多人連線時也能製作專用石碑（Sharestone），讓同一顏色的石碑彼此互通。",
                "",
                "免 OP 傳送指令小提示：隨時可用 /tpa <玩家> 請求傳送到朋友身邊（對方點擊聊天欄 [接受]/[拒絕]），或用 /sethome <名稱>、/home <名稱>、/homes 設定個人家傳送點（預設每人上限 5 個，支援中文與跨維度）。",
            ],
            icon_id="waystones:waystone",
            bg="circles.png",
            dependencies=["ch1storage"],
            tasks={
                "warp_stone": task_item("waystones:warp_stone", 1, "擁有傳送石 ×1"),
            },
            rewards={
                "xp": rew_xp(3),
                "scroll_pack": rew_selectable(
                    "傳送補給自選包",
                    {
                        "opt_warp": rew_item("waystones:warp_scroll", 3),
                        "opt_return": rew_item("waystones:return_scroll", 4),
                        "opt_dust": rew_item("waystones:warp_dust", 6),
                    },
                ),
            },
            sync_nearby=True,
        ),
        make_quest(
            qid="ch1easymagic",
            group=g,
            pos=(64, 52),
            title="簡易附魔台",
            subtitle="預覽更透明、青金石自動留存，還有重骰功能！",
            description=[
                "本整合包加入 Easy Magic，大幅改善原版附魔台體驗：",
                "",
                "• 關閉介面後青金石與裝備會留在附魔台內，不用每次重新放置。",
                "• 提供清楚的附魔結果提示與低成本重骰（Re-roll）按鈕，不怕卡住爛詞條。",
                "• 記得在周圍擺滿 15 個書櫃（minecraft:bookshelf），才能解鎖 30 等最高階附魔！",
            ],
            icon_id="minecraft:enchanting_table",
            bg="hexagons.png",
            dependencies=["ch1xptome"],
            tasks={
                "ench_table": task_item("minecraft:enchanting_table", 1, "擁有附魔台 ×1"),
            },
            rewards={
                "xp": rew_xp(3),
                "magic_pack": rew_selectable(
                    "附魔準備自選包",
                    {
                        "opt_lapis": rew_item("minecraft:lapis_lazuli", 24),
                        "opt_shelves": rew_item("minecraft:bookshelf", 4),
                        "opt_books": rew_item("minecraft:book", 8),
                    },
                ),
            },
        ),
        # Column 128
        make_quest(
            qid="ch1tradingpost",
            group=g,
            pos=(128, -52),
            title="集中交易站",
            subtitle="不用追著村民跑，一個介面就能跟整座村莊交易。",
            description=[
                "Trading Post 是後期村莊與交易所的核心神器！",
                "",
                "• 合成超親民：只要 1 綠寶石 + 3 木板 + 2 木棒。",
                "• 放置後右鍵開啟，即可在單一介面瀏覽並搜尋附近 24 格內所有村民的交易清單（包含附魔書、終界珍珠、食物與裝備）。",
                "• 再也不必把村民一個個塞進礦車和格子裡痛苦點選啦！",
            ],
            icon_id="tradingpost:trading_post",
            bg="rounded_squares.png",
            dependencies=["ch1lootr"],
            tasks={
                "post": task_item("tradingpost:trading_post", 1, "擁有交易站 ×1"),
            },
            rewards={
                "xp": rew_xp(3),
                "trade_pack": rew_selectable(
                    "村莊商貿自選包",
                    {
                        "opt_emerald": rew_item("minecraft:emerald", 8),
                        "opt_books": rew_item("minecraft:book", 6),
                    },
                ),
            },
            sync_nearby=True,
        ),
        make_quest(
            qid="ch1qolshaders",
            group=g,
            pos=(128, 0),
            title="界伏盒預覽與光影設定",
            subtitle="滑鼠懸停直接看箱內物，按 K 鍵快速切換光影。",
            description=[
                "兩個讓遊玩體驗瞬間升級的小技巧：",
                "",
                "• Shulker Box Tooltip：以後拿到界伏盒（minecraft:shulker_box）時，把滑鼠移過去就能直接預覽裡面裝了什麼，不用一直放下再開開關關；按住 Shift 或 Alt 還能展開完整格位檢視。",
                "• Iris 光影快捷鍵：預設按下 K 鍵即可快速開關光影（Shaders）！若在多人地牢想衝刺最高幀數或需要更清楚的暗處視野，隨時按 K 就能一秒切換。",
                "• 別忘了日後也能合成終界箱（minecraft:ender_chest），享有跨維度的個人安全倉庫。",
            ],
            icon_id="minecraft:ender_chest",
            bg="rounded_squares.png",
            dependencies=["ch1waystones"],
            tasks={
                "check_qol": task_check("瞭解界伏盒預覽與光影開關 (K 鍵)", "minecraft:ender_chest"),
            },
            rewards={
                "xp": rew_xp(2),
                "glow": rew_item("minecraft:glow_berries", 8),
                "lantern": rew_item("minecraft:lantern", 4),
            },
        ),
        make_quest(
            qid="ch1easyanvils",
            group=g,
            pos=(128, 52),
            title="簡易鐵砧升級",
            subtitle="告別「過於昂貴！」噩夢，自由修補與命名神裝。",
            description=[
                "打造一把鐵砧來強化、合併附魔與幫心愛的武器取名字吧！",
                "",
                "Easy Anvils 幫你省下無數心血：",
                "• 物品會留在鐵砧上，關閉視窗不會掉出。",
                "• 解除討厭的「過於昂貴！（Too Expensive!）」限制，高階附魔書合併更自由。",
                "• 命名道具更划算，且受損鐵砧也能用鐵方塊右鍵修復，不用一直重做！",
            ],
            icon_id="minecraft:anvil",
            bg="rounded_squares.png",
            dependencies=["ch1easymagic"],
            tasks={
                "anvil": task_item("minecraft:anvil", 1, "擁有鐵砧 ×1"),
            },
            rewards={
                "xp": rew_xp(3),
                "smith_pack": rew_selectable(
                    "鍛造修繕自選包",
                    {
                        "opt_iron": rew_item("minecraft:iron_ingot", 12),
                        "opt_xp": rew_item("minecraft:experience_bottle", 10),
                        "opt_tag": rew_item("minecraft:name_tag", 2),
                    },
                ),
            },
        ),
        # Column 192 — RESERVED MILESTONE: ch1netherprep
        make_quest(
            qid="ch1netherprep",
            group=g,
            pos=(192, 0),
            title="整備前往地獄",
            subtitle="備齊黑曜石與打火石，點燃通往烈焰地獄的傳送門。",
            description=[
                "第一章終極里程碑！收集至少 10 顆黑曜石與 1 把打火石，準備好進軍地獄（minecraft:the_nether）。",
                "",
                "• NetherPortalFix 已為多人連線修好地獄門配對問題：以後從哪座主世界傳送門進去，回來就會準確從同一座出來，不會再莫名傳送到隊友幾百格外的傳送門！",
                "• 出發前建議準備一件金裝防豬布林敵對，並帶上足夠食物與方塊。",
                "• 完成後領獎將自動同步 64 格內隊友進度！",
            ],
            icon_id="minecraft:obsidian",
            bg="diamonds.png",
            dependencies=["ch1tradingpost", "ch1qolshaders", "ch1easyanvils"],
            tasks={
                "obsidian": task_item("minecraft:obsidian", 10, "擁有黑曜石 ×10"),
                "flint_steel": task_item("minecraft:flint_and_steel", 1, "擁有打火石 ×1"),
            },
            rewards={
                "xp": rew_xp(6),
                "nether_pack": rew_selectable(
                    "地獄遠征自選包",
                    {
                        "opt_gold": rew_item("minecraft:gold_ingot", 12),
                        "opt_apple": rew_item("minecraft:golden_apple", 3),
                        "opt_diamond": rew_item("minecraft:diamond", 3),
                    },
                ),
            },
            sync_nearby=True,
        ),
    ]
    return dict(quests)


def build_ch2() -> dict[str, dict[str, Any]]:
    g = CH2_GROUP
    quests = [
        # Upper Track (y = -52): Exploration & QoL
        make_quest(
            qid="ch2xaeromap",
            group=g,
            pos=(-192, -52),
            title="世界地圖與路標系統",
            subtitle="善用 Xaero 地圖與路徑點，再大的世界都不迷路。",
            description=[
                "探索廣闊世界前，先熟悉 Xaero's World Map 與 Xaero's Minimap：",
                "",
                "• 按 M 鍵開啟全螢幕世界地圖，拖曳即可瀏覽所有已探索區域。",
                "• 在地圖上按右鍵可快速建立路徑點（Waypoint）標記村莊、地牢入口與礦脈，還能看到隊友位置與死亡座標！",
                "• 透過路徑點清單管理顏色與開關，多人遠征集合超輕鬆（預設也可按 Y／N 開啟小地圖相關設定與路徑點選單）。",
            ],
            icon_id="minecraft:filled_map",
            bg="circles.png",
            dependencies=[],
            tasks={
                "check_map": task_check("熟悉 Xaero 地圖 (M) 與路徑點操作", "minecraft:filled_map"),
            },
            rewards={
                "xp": rew_xp(2),
                "compass": rew_item("minecraft:compass", 1),
                "paper": rew_item("minecraft:paper", 8),
            },
        ),
        make_quest(
            qid="ch2spyglass",
            group=g,
            pos=(-128, -52),
            title="千里眼望遠鏡",
            subtitle="做一支望遠鏡，隨時按 Z 鍵一鍵放大偵察地形。",
            description=[
                "使用 2 個銅錠與 1 個紫水晶碎片合成望遠鏡吧！",
                "",
                "• 安裝了 Spyglass Improvements 之後，望遠鏡不必一直佔著快捷欄，只要放在背包或飾品欄裡，隨時按下 Z 鍵就能立刻啟動縮放偵察！",
                "• 縮放時滾動滑鼠滾輪還能自由調整倍率，提前觀察遠方村莊、塔樓或 Boss 場地。",
            ],
            icon_id="minecraft:spyglass",
            bg="circles.png",
            dependencies=["ch2xaeromap"],
            tasks={
                "spyglass": task_item("minecraft:spyglass", 1, "擁有望遠鏡 ×1"),
            },
            rewards={
                "xp": rew_xp(2),
                "spyglass_pack": rew_selectable(
                    "觀測素材自選包",
                    {
                        "opt_amethyst": rew_item("minecraft:amethyst_shard", 6),
                        "opt_copper": rew_item("minecraft:copper_ingot", 10),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch2fallingtree",
            group=g,
            pos=(-64, -52),
            title="連鎖伐木與樹葉消散",
            subtitle="打造鐵斧體驗一刀整棵倒樹的暢快手感！",
            description=[
                "收集木材再也不用搭高台慢慢砍啦：",
                "",
                "• FallingTree：拿著斧頭砍伐樹幹底部一格，整棵樹的原木會瞬間連鎖倒下（溫馨提醒：蓋木屋修牆時記得按住 Shift 切回單格破壞，避免整棟拆掉！）。",
                "• Leaves Be Gone：原木清空後，懸浮的樹葉會在數秒內快速自動消散，樹苗與蘋果掉落超省心。",
            ],
            icon_id="minecraft:iron_axe",
            bg="rounded_squares.png",
            dependencies=["ch2spyglass"],
            tasks={
                "iron_axe": task_item("minecraft:iron_axe", 1, "擁有鐵斧 ×1"),
            },
            rewards={
                "xp": rew_xp(2),
                "lumber_pack": rew_selectable(
                    "伐木補給自選包",
                    {
                        "opt_oak": rew_item("minecraft:oak_log", 24),
                        "opt_coal": rew_item("minecraft:coal", 16),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch2carryharvest",
            group=g,
            pos=(0, -52),
            title="搬運神器與右鍵採收",
            subtitle="空手 Shift+右鍵直接搬箱子與動物，種田右鍵即收。",
            description=[
                "蓋基地與當農夫必學的兩項神技：",
                "",
                "• Carry On（搬運）：空手狀態下按住 Shift + 右鍵，即可整座抱起箱子（內容物會一起帶著走！）、熔爐、甚至牛羊與豬等動物，輕鬆搬家佈置農場。",
                "• RightClickHarvest（右鍵採收）：對成熟的農作物直接按右鍵，就會自動收割並原地補種，維持農田整齊超療癒！",
            ],
            icon_id="minecraft:iron_hoe",
            bg="rounded_squares.png",
            dependencies=["ch2fallingtree"],
            tasks={
                "check_carry": task_check("瞭解搬運 (Shift+右鍵) 與右鍵採收", "minecraft:iron_hoe"),
            },
            rewards={
                "xp": rew_xp(2),
                "seed_pack": rew_selectable(
                    "田園種子自選包",
                    {
                        "opt_wheat": rew_item("minecraft:wheat_seeds", 16),
                        "opt_tomato": rew_item("farmersdelight:tomato_seeds", 8),
                        "opt_cabbage": rew_item("farmersdelight:cabbage_seeds", 8),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch2naturescompass",
            group=g,
            pos=(64, -52),
            title="自然羅盤：搜尋生態域",
            subtitle="精準定位櫻花林、沙漠或任何你想去的地形。",
            description=[
                "還在盲目跑圖找特定生態域嗎？合成一個自然羅盤（Nature's Compass）吧！",
                "",
                "• 合成方式：4 個任意樹苗 + 4 根任意原木 + 1 個羅盤。",
                "• 手持右鍵開啟搜尋清單，選定目標生態域（如櫻花樹林、紅樹林沼澤、雪原、蘑菇島等）後，畫面就會清楚指引方位與距離。",
            ],
            icon_id="naturescompass:naturescompass",
            bg="circles.png",
            dependencies=["ch2carryharvest"],
            tasks={
                "natures": task_item("naturescompass:naturescompass", 1, "擁有自然羅盤 ×1"),
            },
            rewards={
                "xp": rew_xp(3),
                "travel_pack": rew_selectable(
                    "長途跋涉自選包",
                    {
                        "opt_steak": rew_item("farmersdelight:steak_and_potatoes", 4),
                        "opt_apple": rew_item("minecraft:golden_apple", 2),
                    },
                ),
            },
            sync_nearby=True,
        ),
        make_quest(
            qid="ch2explorerscompass",
            group=g,
            pos=(128, -52),
            title="探險家羅盤：鎖定遺蹟",
            subtitle="一鍵偵測村莊、要塞與各大史詩地牢位置。",
            description=[
                "想找地牢刷寶或直衝 Boss 據點？探險家羅盤（Explorer's Compass）就是你的最佳嚮導！",
                "",
                "• 合成方式：4 個蜘蛛網 + 4 個裂石磚 + 1 個羅盤。",
                "• 手持右鍵即可搜尋並定位各類結構（村莊、廢棄傳送門、地獄堡壘、終界要塞、Dungeons and Taverns 結構與 Cataclysm Boss 遺蹟等）。",
                "• 找到地點後別忘了順手在地圖上插個路徑點，或帶隊友一起傳送出發！",
            ],
            icon_id="explorerscompass:explorerscompass",
            bg="circles.png",
            dependencies=["ch2naturescompass"],
            tasks={
                "explorers": task_item("explorerscompass:explorerscompass", 1, "擁有探險家羅盤 ×1"),
            },
            rewards={
                "xp": rew_xp(4),
                "expedition_pack": rew_selectable(
                    "遺蹟遠征自選包",
                    {
                        "opt_emerald": rew_item("minecraft:emerald", 8),
                        "opt_scroll": rew_item("waystones:warp_scroll", 2),
                        "opt_lantern": rew_item("minecraft:lantern", 8),
                    },
                ),
            },
            sync_nearby=True,
        ),
        # Lower Track (y = 52): Farmer's Delight Cooking
        make_quest(
            qid="ch2knife",
            group=g,
            pos=(-192, 52),
            title="農夫起步：燧石刀與稻梗",
            subtitle="揮舞廚房小刀收割野草，累積製作材料與作物。",
            description=[
                "歡迎踏入農夫樂事（Farmer's Delight）的美食天地！",
                "",
                "• 先製作一把燧石刀（1 燧石 + 1 木棒），或任何農夫樂事刀具。",
                "• 用刀割除野草、小麥或野生水稻就能取得稻梗（farmersdelight:straw）。",
                "• 稻梗可以編織成繩索（rope）、帆布（canvas），更能製作有機堆肥進一步轉化為加速作物生長的「沃土（rich_soil）」！",
            ],
            icon_id="farmersdelight:flint_knife",
            bg="hearts.png",
            dependencies=[],
            tasks={
                "knife": task_item(
                    "#farmersdelight:tools/knives",
                    1,
                    "擁有任意廚刀 ×1",
                    icon_id="farmersdelight:flint_knife",
                ),
                "straw": task_item("farmersdelight:straw", 4, "收集稻梗 ×4"),
            },
            rewards={
                "xp": rew_xp(1),
                "crop_pack": rew_selectable(
                    "新鮮蔬果自選包",
                    {
                        "opt_rice": rew_item("farmersdelight:rice", 8),
                        "opt_onion": rew_item("farmersdelight:onion", 6),
                        "opt_tomato": rew_item("farmersdelight:tomato", 6),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch2cuttingboard",
            group=g,
            pos=(-128, 52),
            title="砧板備料",
            subtitle="切肉切片、高麗菜切葉、還能用斧頭削原木！",
            description=[
                "製作一張砧板（farmersdelight:cutting_board）放在廚房裡吧。",
                "",
                "• 右鍵把食材放到砧板上，再用廚刀右鍵處理即可切出培根、魚片、高麗菜葉、生義麵等精緻備料，產量往往比直接烹調更划算！",
                "• 除了料理，砧板也能用斧頭劈木取樹皮，或用剪刀拆解馬鞍與皮甲回收資源。",
            ],
            icon_id="farmersdelight:cutting_board",
            bg="hearts.png",
            dependencies=["ch2knife"],
            tasks={
                "board": task_item("farmersdelight:cutting_board", 1, "擁有砧板 ×1"),
            },
            rewards={
                "xp": rew_xp(2),
                "prep_pack": rew_selectable(
                    "砧板食材自選包",
                    {
                        "opt_beef": rew_item("minecraft:beef", 6),
                        "opt_salmon": rew_item("minecraft:salmon", 6),
                        "opt_cabbage": rew_item("farmersdelight:cabbage", 6),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch2stoveandpot",
            group=g,
            pos=(-64, 52),
            title="爐灶與烹飪鍋",
            subtitle="架起冒著熱氣的大鍋，開啟星級家常料理之路。",
            description=[
                "廚房的靈魂組合就是爐灶與烹飪鍋！",
                "",
                "• 把烹飪鍋（farmersdelight:cooking_pot）放在點燃的爐灶（farmersdelight:stove）或營火正上方即可加熱。",
                "• 烹飪鍋能熬煮各種湯品、燉菜、拌飯與番茄醬，還能先放入容器槽的碗來自動裝盤。",
                "• 爐灶頂面本身也能直接煎烤最多 6 份食材，完全不耗額外燃料喔！",
            ],
            icon_id="farmersdelight:cooking_pot",
            bg="hearts.png",
            dependencies=["ch2cuttingboard"],
            tasks={
                "stove": task_item("farmersdelight:stove", 1, "擁有爐灶 ×1"),
                "pot": task_item("farmersdelight:cooking_pot", 1, "擁有烹飪鍋 ×1"),
            },
            rewards={
                "xp": rew_xp(3),
                "kitchen_pack": rew_selectable(
                    "廚房擴充自選包",
                    {
                        "opt_bowls": rew_item("minecraft:bowl", 16),
                        "opt_cabinet": rew_item("farmersdelight:oak_cabinet", 2),
                        "opt_coal": rew_item("minecraft:coal", 16),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch2skillet",
            group=g,
            pos=(0, 52),
            title="平底鍋與營火野炊",
            subtitle="出門在外也能架著營火現煎培根與荷包蛋。",
            description=[
                "平底鍋（farmersdelight:skillet）是探險野炊的好夥伴！",
                "",
                "• 放在熱源（爐灶或營火）上可以高速煎烤大量肉品與煎蛋。",
                "• 拿在手上靠近營火附近右鍵長按，甚至能隨時隨地進行「行動烹飪」。",
                "• 遇到怪物貼臉時，它也是一把帶有清脆敲擊聲的防身鍋具！",
            ],
            icon_id="farmersdelight:skillet",
            bg="hearts.png",
            dependencies=["ch2stoveandpot"],
            tasks={
                "skillet": task_item("farmersdelight:skillet", 1, "擁有平底鍋 ×1"),
                "campfire": task_item("minecraft:campfire", 1, "擁有營火 ×1"),
            },
            rewards={
                "xp": rew_xp(2),
                "brunch_pack": rew_selectable(
                    "野炊早午餐自選包",
                    {
                        "opt_bacon": rew_item("farmersdelight:cooked_bacon", 6),
                        "opt_egg": rew_item("farmersdelight:fried_egg", 6),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch2adventuremeals",
            group=g,
            pos=(64, 52),
            title="冒險家的豐盛主餐",
            subtitle="燉肉湯配大漢堡，吃下超實用的舒適與營養增益！",
            description=[
                "別再只啃烤馬鈴薯了！農夫樂事的料理能帶來極強的續戰增益：",
                "",
                "• 舒適（Comfort）：只要飽食度健康，就無視自然回血條件緩慢恢復生命。",
                "• 營養（Nourishment）：奔跑與跳躍幾乎不再消耗飢餓值與飽和度。",
                "• 煮出任意 2 份餐點（如燉牛肉、雞湯、馬鈴薯牛排、菜湯等），再親手做一份多汁的漢堡（farmersdelight:hamburger）吧！",
            ],
            icon_id="farmersdelight:hamburger",
            bg="hearts.png",
            dependencies=["ch2skillet"],
            tasks={
                "meals": task_item(
                    "#farmersdelight:meals",
                    2,
                    "製作任意餐點／燉湯 ×2",
                    icon_id="farmersdelight:beef_stew",
                ),
                "burger": task_item("farmersdelight:hamburger", 1, "製作漢堡 ×1"),
            },
            rewards={
                "xp": rew_xp(3),
                "meal_pack": rew_selectable(
                    "冒險便當自選包",
                    {
                        "opt_steak": rew_item("farmersdelight:steak_and_potatoes", 4),
                        "opt_soup": rew_item("farmersdelight:chicken_soup", 4),
                        "opt_rice": rew_item("farmersdelight:fried_rice", 4),
                    },
                ),
            },
        ),
        make_quest(
            qid="ch2sweetsdrinks",
            group=g,
            pos=(128, 52),
            title="飯後甜點與特調飲品",
            subtitle="派餅切塊與功能飲料，讓團隊野餐充滿戰鬥 Buff。",
            description=[
                "飯後怎麼能少了甜點和飲料？它們在 Boss 戰裡可是意外實用的輔助品！",
                "",
                "• 蘋果派、巧克力派、甜莓起司蛋糕擺在地上用刀切，可以分成 4 片與隊友共享。",
                "• 飲品推薦：蘋果酒（apple_cider，提供額外吸收效果）、熱可可（hot_cocoa，解除 1 個負面狀態）、西瓜汁（melon_juice，立即回血）。",
                "• 準備任意 2 份甜點與 1 杯飲品，一起享受午茶時光！",
            ],
            icon_id="farmersdelight:apple_cider",
            bg="hearts.png",
            dependencies=["ch2adventuremeals"],
            tasks={
                "sweets": task_item(
                    "#farmersdelight:sweets",
                    2,
                    "準備任意甜點 ×2",
                    icon_id="farmersdelight:sweet_berry_cheesecake_slice",
                ),
                "drinks": task_item(
                    "#farmersdelight:drinks",
                    1,
                    "準備任意特調飲品 ×1",
                    icon_id="farmersdelight:apple_cider",
                ),
            },
            rewards={
                "xp": rew_xp(3),
                "tea_pack": rew_selectable(
                    "午茶點心自選包",
                    {
                        "opt_cider": rew_item("farmersdelight:apple_cider", 3),
                        "opt_cocoa": rew_item("farmersdelight:hot_cocoa", 3),
                        "opt_cake": rew_item("farmersdelight:sweet_berry_cheesecake", 1),
                    },
                ),
            },
        ),
        # Column 192 — RESERVED MILESTONE: ch2coopfeast
        make_quest(
            qid="ch2coopfeast",
            group=g,
            pos=(192, 0),
            title="團隊盛宴：開飯啦！",
            subtitle="擺出一整道豪華大餐，揪隊友一起拿碗盛裝享用！",
            description=[
                "第二章終極里程碑！完成一道可擺放在餐桌上的農夫樂事盛宴方塊：",
                "",
                "• 任意盛宴皆可完成：烤全雞（roast_chicken_block）、南瓜餡（stuffed_pumpkin_block）、蜜汁火腿（honey_glazed_ham_block）、牧羊人派（shepherds_pie_block）或壽司拼盤（rice_roll_medley_block）。",
                "• 將盛宴放在基地餐桌上，多數盛宴可手持木碗右鍵盛裝 4 份豪華餐點（壽司拼盤可直接取用），獲得長效「營養」增益！",
                "• 完成後領獎將自動同步 64 格內隊友進度！",
            ],
            icon_id="farmersdelight:roast_chicken_block",
            bg="hearts.png",
            dependencies=["ch2explorerscompass", "ch2sweetsdrinks"],
            tasks={
                "feast": task_item(
                    "#farmersdelight:feasts",
                    1,
                    "製作任意團隊盛宴方塊 ×1",
                    icon_id="farmersdelight:roast_chicken_block",
                ),
            },
            rewards={
                "xp": rew_xp(6),
                "diamond": rew_item("minecraft:diamond", 2),
                "feast_pack": rew_selectable(
                    "主廚加菜自選包",
                    {
                        "opt_roast": rew_item("farmersdelight:roast_chicken_block", 1),
                        "opt_ham": rew_item("farmersdelight:honey_glazed_ham_block", 1),
                        "opt_pumpkin": rew_item("farmersdelight:stuffed_pumpkin_block", 1),
                    },
                ),
            },
            sync_nearby=True,
        ),
    ]
    return dict(quests)


def point_strictly_on_segment(
    px: int, py: int, ax: int, ay: int, bx: int, by: int
) -> bool:
    if (px, py) == (ax, ay) or (px, py) == (bx, by):
        return False
    cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    if cross != 0:
        return False
    dot = (px - ax) * (bx - ax) + (py - ay) * (by - ay)
    if dot <= 0:
        return False
    sq_len = (bx - ax) ** 2 + (by - ay) ** 2
    return dot < sq_len


def validate_reward(
    qid: str,
    rkey: str,
    rew: dict[str, Any],
    items: set[str],
    loot_chests: set[str],
) -> None:
    rtype = rew["type"]
    if rtype == "heracles:item":
        item_obj = rew["item"]
        assert isinstance(item_obj, dict), f"{qid}.{rkey}: reward item must be dict"
        iid = item_obj["id"]
        assert iid in items, f"{qid}.{rkey}: unknown reward item {iid}"
        assert iid != "xpbook:xp_book", f"{qid}.{rkey}: forbidden legacy xpbook:xp_book"
        assert isinstance(item_obj.get("count"), int) and item_obj["count"] >= 1
    elif rtype == "heracles:xp":
        assert "xptype" in rew and "xpType" not in rew, f"{qid}.{rkey}: xp reward must use lowercase xptype"
        assert rew["xptype"] in ("LEVEL", "POINTS")
        assert isinstance(rew["amount"], int) and rew["amount"] >= 1
    elif rtype == "heracles:selectable":
        assert isinstance(rew.get("amount"), int) and rew["amount"] >= 1
        assert isinstance(rew.get("rewards"), dict) and len(rew["rewards"]) >= 2
        for sub_k, sub_v in rew["rewards"].items():
            validate_reward(qid, f"{rkey}.{sub_k}", sub_v, items, loot_chests)
    elif rtype == "heracles:command":
        assert isinstance(rew.get("command"), str) and rew["command"]
        if "icon" in rew:
            assert isinstance(rew["icon"], dict) and rew["icon"]["type"] == "heracles:item"
            assert rew["icon"]["item"]["id"] in items
        if rkey == "sync_nearby":
            expected = f"heracles complete {qid} @a[distance=..64]"
            assert rew["command"] == expected, f"{qid}: sync_nearby mismatch: {rew['command']} != {expected}"
    elif rtype == "heracles:loottable":
        assert rew["loot_table"] in loot_chests, f"{qid}.{rkey}: unknown loot_table"
    else:
        raise AssertionError(f"{qid}.{rkey}: unsupported reward type {rtype}")


def validate_chapter(
    name: str,
    group: str,
    expected_count: int,
    required_ids: list[str],
    quests: dict[str, dict[str, Any]],
    registry: dict[str, Any],
) -> dict[str, Any]:
    items = set(registry["items"])
    item_tags = set(registry["item_tags"])
    entities = set(registry["entities"])
    structures = set(registry["structures"])
    structure_tags = set(registry["structure_tags"])
    biomes = set(registry["biomes"])
    advancements = set(registry["advancements"].keys())
    dimensions = set(registry["dimensions"])
    loot_chests = set(registry["loot_chests"])

    assert len(quests) == expected_count, f"{name}: expected {expected_count} quests, got {len(quests)}"
    for rid in required_ids:
        assert rid in quests, f"{name}: missing reserved milestone ID {rid}"

    positions: dict[tuple[int, int], str] = {}
    for qid, q in quests.items():
        assert ID_RE.match(qid), f"{qid}: violates ^[a-z0-9]+$"
        disp = q["display"]
        assert isinstance(disp["title"], str) and disp["title"]
        assert isinstance(disp["subtitle"], str) and disp["subtitle"]
        assert isinstance(disp["description"], list) and all(isinstance(x, str) for x in disp["description"])
        assert disp["icon_background"] in VALID_BGS, f"{qid}: invalid bg {disp['icon_background']}"

        # Icon check
        d_icon = disp["icon"]
        assert isinstance(d_icon, dict) and d_icon["type"] == "heracles:item"
        assert d_icon["item"]["id"] in items, f"{qid}: invalid display icon {d_icon['item']['id']}"
        assert d_icon["item"]["id"] != "xpbook:xp_book"

        # Group & position check
        assert list(disp["groups"].keys()) == [group], f"{qid}: bad group keys {disp['groups'].keys()}"
        pos_list = disp["groups"][group]["position"]
        assert isinstance(pos_list, list) and len(pos_list) == 2 and all(isinstance(v, int) for v in pos_list)
        pos = (pos_list[0], pos_list[1])
        assert pos not in positions, f"{qid}: overlaps {positions[pos]} at {pos}"
        positions[pos] = qid

        # Settings check
        st = q["settings"]
        assert st["individual_progress"] is False
        assert st["hidden"] == "LOCKED"
        assert st["unlockNotification"] is True
        assert st["showDependencyArrow"] is True
        assert st["repeatable"] is False
        assert st["autoClaimRewards"] is False

        # Dependencies check
        for dep in q["dependencies"]:
            assert dep in quests, f"{qid}: dangling dependency {dep}"
            assert dep != qid, f"{qid}: self dependency"

        # Tasks check
        assert len(q["tasks"]) >= 1, f"{qid}: must have >= 1 task"
        for tkey, task in q["tasks"].items():
            ttype = task["type"]
            if "icon" in task:
                assert isinstance(task["icon"], dict) and task["icon"]["type"] == "heracles:item"
                assert task["icon"]["item"]["id"] in items, f"{qid}.{tkey}: bad icon {task['icon']['item']['id']}"
            if ttype == "heracles:item":
                assert task["collection"] == "AUTOMATIC", f"{qid}.{tkey}: collection must be AUTOMATIC"
                it = task["item"]
                assert isinstance(it, str), f"{qid}.{tkey}: task item must be bare string"
                if it.startswith("#"):
                    assert it in item_tags, f"{qid}.{tkey}: unknown item tag {it}"
                else:
                    assert it in items, f"{qid}.{tkey}: unknown item {it}"
                    assert it != "xpbook:xp_book"
            elif ttype == "heracles:check":
                pass
            elif ttype == "heracles:kill_entity":
                et = task["entity"]
                assert isinstance(et, dict) and et["type"] in entities
            elif ttype == "heracles:structure":
                sv = task["structures"]
                assert isinstance(sv, str)
                assert sv in (structure_tags if sv.startswith("#") else structures)
            elif ttype == "heracles:biome":
                bv = task["biomes"]
                assert isinstance(bv, str) and bv in biomes
            elif ttype == "heracles:advancement":
                av = task["advancements"]
                assert isinstance(av, list) and all(a in advancements for a in av)
            elif ttype == "heracles:changed_dimension":
                assert task["to"] in dimensions
            elif ttype == "heracles:xp":
                assert task["xpType"] in ("LEVEL", "POINTS")
                assert task["collectionType"] == "AUTOMATIC"
            else:
                raise AssertionError(f"{qid}.{tkey}: unknown task type {ttype}")

        # Rewards check
        assert len(q["rewards"]) >= 1, f"{qid}: must have >= 1 reward"
        for rkey, rew in q["rewards"].items():
            validate_reward(qid, rkey, rew, items, loot_chests)

    # Pairwise spacing check
    pos_list_all = list(positions.items())
    min_dist = float("inf")
    for i in range(len(pos_list_all)):
        (x1, y1), id1 = pos_list_all[i]
        for j in range(i + 1, len(pos_list_all)):
            (x2, y2), id2 = pos_list_all[j]
            d = math.hypot(x2 - x1, y2 - y1)
            if d < min_dist:
                min_dist = d
            assert d >= 52, f"{name}: nodes {id1} and {id2} too close ({d:.1f} < 52)"

    # Collinear edge-through-node check
    for qid, q in quests.items():
        bx, by = q["display"]["groups"][group]["position"]
        for dep in q["dependencies"]:
            ax, ay = quests[dep]["display"]["groups"][group]["position"]
            for (px, py), oid in positions.items():
                if oid in (qid, dep):
                    continue
                assert not point_strictly_on_segment(px, py, ax, ay, bx, by), (
                    f"{name}: edge {dep}->{qid} passes directly through node {oid} at {(px, py)}"
                )

    # DAG cycle check (Kahn's algorithm)
    indeg = {qid: len(q["dependencies"]) for qid, q in quests.items()}
    children: dict[str, list[str]] = {qid: [] for qid in quests}
    for qid, q in quests.items():
        for dep in q["dependencies"]:
            children[dep].append(qid)
    queue = [qid for qid, deg in indeg.items() if deg == 0]
    visited = 0
    while queue:
        cur = queue.pop()
        visited += 1
        for nxt in children[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    assert visited == len(quests), f"{name}: cycle detected in dependency DAG!"

    # Bounding box
    xs = [p[0] for p in positions]
    ys = [p[1] for p in positions]
    return {
        "count": len(quests),
        "min_x": min(xs),
        "max_x": max(xs),
        "min_y": min(ys),
        "max_y": max(ys),
        "center": ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2),
        "min_dist": min_dist,
        "sync_ids": [qid for qid, q in quests.items() if "sync_nearby" in q["rewards"]],
    }


def write_chapter(folder: str, quests: dict[str, dict[str, Any]]) -> None:
    out_dir = OUT_ROOT / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    # Remove any stale JSON files ONLY inside this assigned chapter folder
    for existing in out_dir.glob("*.json"):
        if existing.stem not in quests:
            existing.unlink()
    for qid, data in sorted(quests.items()):
        path = out_dir / f"{qid}.json"
        with path.open("w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")


def main() -> int:
    with REGISTRY_PATH.open("r", encoding="utf-8") as f:
        registry = json.load(f)

    ch1 = build_ch1()
    ch2 = build_ch2()

    overlap = set(ch1) & set(ch2)
    assert not overlap, f"Duplicate quest IDs across Ch.1 & Ch.2: {overlap}"

    s1 = validate_chapter(CH1_FOLDER, CH1_GROUP, 15, ["ch1netherprep"], ch1, registry)
    s2 = validate_chapter(CH2_FOLDER, CH2_GROUP, 13, ["ch2coopfeast"], ch2, registry)

    # Ensure sync_nearby is definitely on required milestones
    assert "ch1netherprep" in s1["sync_ids"]
    assert "ch2coopfeast" in s2["sync_ids"]

    write_chapter(CH1_FOLDER, ch1)
    write_chapter(CH2_FOLDER, ch2)

    print("=== VALIDATION PASSED ===")
    print(f"{CH1_FOLDER} ({CH1_GROUP}): {s1['count']} quests | x=[{s1['min_x']}, {s1['max_x']}], y=[{s1['min_y']}, {s1['max_y']}], center={s1['center']}, min_dist={s1['min_dist']:.1f}")
    print(f"  sync_nearby: {s1['sync_ids']}")
    print(f"{CH2_FOLDER} ({CH2_GROUP}): {s2['count']} quests | x=[{s2['min_x']}, {s2['max_x']}], y=[{s2['min_y']}, {s2['max_y']}], center={s2['center']}, min_dist={s2['min_dist']:.1f}")
    print(f"  sync_nearby: {s2['sync_ids']}")
    print(f"Total quests written: {s1['count'] + s2['count']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
