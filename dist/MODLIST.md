# Aetherial Realms v1.2.1 模組清單

- **Minecraft**：`1.21.1`
- **NeoForge**：`21.1.269`
- **精選核心模組**：85 個
- **自動解析相依前置模組**：25 個
- **模組總數（含前置）**：**110 個**
- **內建光影包**：2 組（預設關閉，遊戲內按 `K` 鍵切換）

## 效能優化與光影（15）

| 模組 | 版本 | 端點 | 說明 |
| :--- | :--- | :---: | :--- |
| [Sodium](https://modrinth.com/mod/sodium) | `mc1.21.1-0.6.13-neoforge` | 僅客戶端 | 核心渲染優化（鎖定 0.6.13 以搭配穩定版 Iris 1.8.12） |
| [Iris Shaders](https://modrinth.com/mod/iris) | `1.8.12+1.21.1-neoforge` | 僅客戶端 | 光影載入引擎（預設關閉，遊戲內按 K 開關） |
| [Sodium Extra](https://modrinth.com/mod/sodium-extra) | `mc1.21.1-0.6.0+neoforge` | 僅客戶端 | Sodium 進階畫質與 FPS 顯示選項 |
| [Colorwheel](https://modrinth.com/mod/colorwheel) | `1.3.3+mc1.21.1` | 僅客戶端 | Create Flywheel 與 Iris 光影相容層 |
| [Lithium](https://modrinth.com/mod/lithium) | `mc1.21.1-0.15.4-neoforge` | 雙端 | 遊戲邏輯與伺服端效能優化 |
| [FerriteCore](https://modrinth.com/mod/ferrite-core) | `7.0.3-neoforge` | 雙端 | 大幅降低記憶體使用量 |
| [ModernFix](https://modrinth.com/mod/modernfix) | `5.29.2+mc1.21.1` | 雙端 | 加速啟動、減少記憶體與修正大量原版問題 |
| [ImmediatelyFast](https://modrinth.com/mod/immediatelyfast) | `1.6.16+1.21.1-neoforge` | 僅客戶端 | UI、文字與實體渲染加速 |
| [Entity Culling](https://modrinth.com/mod/entityculling) | `1.12.3` | 僅客戶端 | 跳過視線外實體與方塊實體渲染 |
| [BadOptimizations](https://modrinth.com/mod/badoptimizations) | `3.0.3` | 僅客戶端 | 細部渲染微優化 |
| [ScalableLux](https://modrinth.com/mod/scalablelux) | `0.1.0.1+neoforge.1cb1e91` | 雙端 | 多執行緒光照引擎優化（鎖定穩定發行版） |
| [Clumps](https://modrinth.com/mod/clumps) | `19.0.0.1` | 雙端 | 合併經驗球減少多人與打王卡頓 |
| [Krypton Reno](https://modrinth.com/mod/krypton-fnp) | `0.2.28.1-1.21.1` | 雙端 | 多人連線網路封包壓縮優化 |
| [Chunky](https://modrinth.com/mod/chunky) | `1.4.23` | 雙端 | 區塊預生成工具（開服強烈推薦） |
| [spark](https://modrinth.com/mod/spark) | `1.10.124-neoforge` | 雙端 | FPS / TPS 效能分析診斷工具 |

## 多人連線與合作（11）

| 模組 | 版本 | 端點 | 說明 |
| :--- | :--- | :---: | :--- |
| [Essential Mod](https://modrinth.com/mod/essential) | `1.5.3` | 僅客戶端 | Essential Mod：好友名單、免架服一鍵邀請進世界（與 Simple Voice Chat 相容） |
| [Simple Voice Chat](https://modrinth.com/mod/simple-voice-chat) | `neoforge-1.21.1-2.6.22` | 雙端 | 遊戲內距離語音聊天（按 V 設定，獨立伺服器需開 UDP 24454） |
| [Lootr](https://modrinth.com/mod/lootr) | `1.21.1-1.11.38.128` | 雙端 | 戰利品箱每人獨立一份，多人探險不搶寶 |
| [Open Parties and Claims](https://modrinth.com/mod/open-parties-and-claims) | `neoforge-1.21.1-0.34.1` | 雙端 | 組隊、隊友位置顯示與領地保護 |
| [Waystones](https://modrinth.com/mod/waystones) | `21.1.48+neoforge-1.21.1` | 雙端 | 傳送石碑與傳送卷軸，方便多人會合 |
| [Corpse](https://modrinth.com/mod/corpse) | `neoforge-1.21.1-1.1.22` | 雙端 | 死亡後產生屍體保存全部物品與座標 |
| [Chat Heads](https://modrinth.com/mod/chat-heads) | `0.15.9` | 僅客戶端 | 聊天欄顯示玩家頭像 |
| [Odyssey Quests](https://modrinth.com/mod/odyssey-quests) | `2.0.3` | 雙端 | Odyssey Quests (Heracles) 樹狀任務書，內建 8 章繁體中文任務與隊友 64 格同步按鈕 |
| [Ping Wheel](https://modrinth.com/mod/ping-wheel) | `1.13.1` | 雙端 | 滑鼠中鍵 3D 標記敵人、寶箱與集合位置（多人探險神物） |
| [NetherPortalFix](https://modrinth.com/mod/netherportalfix) | `21.1.1+neoforge-1.21.1` | 雙端 | 修正多人來回地獄傳送門出口錯亂問題 |
| [Simple-Warp-Tpa-Home-Back](https://modrinth.com/mod/swthb-ziy) | `1.3` | 雙端 | 免 OP 傳送指令：/tpa（可點接受/拒絕）、/sethome、/home、/homes（預設上限 5 個家、支援繁體中文與倒數防作弊） |

## 世界探索與地牢結構（10）

| 模組 | 版本 | 端點 | 說明 |
| :--- | :--- | :---: | :--- |
| [Terralith](https://modrinth.com/mod/terralith) | `2.6.2` | 雙端 | 使用原版方塊打造壯闊生態域（不塞雜物方塊） |
| [Nullscape](https://modrinth.com/mod/nullscape) | `1.2.14` | 雙端 | 終界地形全面重製（原版方塊） |
| [Dungeons and Taverns](https://modrinth.com/mod/dungeons-and-taverns) | `v4.4.4+mod` | 雙端 | 大量新地牢、酒館與冒險結構 |
| [When Dungeons Arise](https://modrinth.com/mod/when-dungeons-arise) | `2.1.68` | 雙端 | 史詩級大型地牢與空中要塞 |
| [YUNG's Better Dungeons](https://modrinth.com/mod/yungs-better-dungeons) | `1.21.1-NeoForge-5.1.4` | 雙端 | YUNG 地牢重製 |
| [YUNG's Better Strongholds](https://modrinth.com/mod/yungs-better-strongholds) | `1.21.1-NeoForge-5.1.3` | 雙端 | YUNG 要塞重製 |
| [YUNG's Better Mineshafts](https://modrinth.com/mod/yungs-better-mineshafts) | `1.21.1-NeoForge-5.1.1` | 雙端 | YUNG 廢棄礦坑重製 |
| [YUNG's Better Nether Fortresses](https://modrinth.com/mod/yungs-better-nether-fortresses) | `1.21.1-NeoForge-3.1.5` | 雙端 | YUNG 地獄要塞重製 |
| [YUNG's Better End Island](https://modrinth.com/mod/yungs-better-end-island) | `1.21.1-NeoForge-3.1.2` | 雙端 | YUNG 終界主島與終界龍戰場重製 |
| [Explorify](https://modrinth.com/mod/explorify) | `v1.6.6` | 雙端 | 自然融入原版的探索小屋與遺跡 |

## 維度、史詩 Boss 與 RPG 戰鬥（9）

| 模組 | 版本 | 端點 | 說明 |
| :--- | :--- | :---: | :--- |
| [The Aether](https://modrinth.com/mod/aether) | `1.21.1-1.5.10-neoforge` | 雙端 | 經典「天境」維度與地牢 Boss |
| [Deeper and Darker](https://modrinth.com/mod/deeperdarker) | `1.4.1-neoforge-1.21.1` | 雙端 | 深入幽匿「彼端」維度與強力裝備 |
| [L_Ender's Cataclysm](https://modrinth.com/mod/l_enders-cataclysm) | `3.33` | 雙端 | 災變：多場史詩級 Boss 戰與神話武器 |
| [Mowzie's Mobs](https://modrinth.com/mod/mowzies-mobs) | `1.8.2` | 雙端 | 特色鮮明的原創 Boss 與奇幻生物 |
| [Aquamirae](https://modrinth.com/mod/aquamirae) | `7.2.13` | 雙端 | 冰海深淵探險、幽靈船與深海 Boss |
| [Mutant Monsters](https://modrinth.com/mod/mutant-monsters) | `v21.1.1-1.21.1-NeoForge` | 雙端 | 變異怪物強化版 |
| [Better Combat](https://modrinth.com/mod/better-combat) | `2.4.0+1.21.1-neoforge` | 雙端 | 流暢的揮砍連擊與雙持戰鬥動作 |
| [Simply Swords](https://modrinth.com/mod/simply-swords) | `1.70.2-1.21.1` | 雙端 | 多樣武器類型與傳說獨特神兵 |
| [Artifacts](https://modrinth.com/mod/artifacts) | `13.2.5` | 雙端 | 地下寶箱限定飾品與特殊能力（搭配 Curios） |

## 魔法系統（2）

| 模組 | 版本 | 端點 | 說明 |
| :--- | :--- | :---: | :--- |
| [Iron's Spells 'n Spellbooks](https://modrinth.com/mod/irons-spells-n-spellbooks) | `1.21.1-3.16.5` | 雙端 | 鐵之法術與魔法書：多系法術、Boss 與法師塔（鎖定 3.16.5 以避開 4.x 缺漏相依） |
| [Ars Nouveau](https://modrinth.com/mod/ars-nouveau) | `5.14.0` | 雙端 | 新生魔藝：自訂組合法術、魔力自動化與使魔 |

## 輕量機械與便利倉儲（6）

| 模組 | 版本 | 端點 | 說明 |
| :--- | :--- | :---: | :--- |
| [Create](https://modrinth.com/mod/create) | `6.0.10+mc1.21.1` | 雙端 | 機械動力：低壓直覺的齒輪與傳送帶系統 |
| [Create: Enchantment Industry](https://modrinth.com/mod/create-enchantment-industry) | `2.4.2` | 雙端 | Create 經驗池與附魔延伸 |
| [Create Jetpack](https://modrinth.com/mod/create-jetpack) | `5.2.1` | 雙端 | Create 蒸氣噴射背包 |
| [Sophisticated Backpacks](https://modrinth.com/mod/sophisticated-backpacks) | `1.21.1-3.26.30.2330` | 雙端 | 精妙背包：可升級、自動撿取與熔煉（按 B 開啟） |
| [Sophisticated Storage](https://modrinth.com/mod/sophisticated-storage) | `1.21.1-1.6.33.2311` | 雙端 | 精妙儲存：高容量可升級儲物箱與木桶 |
| [Tom's Simple Storage Mod](https://modrinth.com/mod/toms-storage) | `1.21-2.4.2` | 雙端 | Tom 簡易倉儲：無須複雜電力的跨箱檢索系統 |

## 美食探索與便利功能（32）

| 模組 | 版本 | 端點 | 說明 |
| :--- | :--- | :---: | :--- |
| [Farmer's Delight](https://modrinth.com/mod/farmers-delight) | `1.21.1-1.3.5` | 雙端 | 農夫樂事：豐富料理與實用 Buff |
| [Just Enough Items (JEI)](https://modrinth.com/mod/jei) | `19.76.1.484` | 雙端 | 合成表與用途查詢 |
| [Jade 🔍](https://modrinth.com/mod/jade) | `15.10.6+neoforge` | 雙端 | 準星顯示方塊與生物資訊 |
| [Jade Addons (Neo/Forge)](https://modrinth.com/mod/jade-addons-forge) | `6.1.2+neoforge` | 雙端 | Jade 對 Create / 模組方塊的資訊擴充 |
| [AppleSkin](https://modrinth.com/mod/appleskin) | `3.0.9+mc1.21` | 雙端 | 顯示食物飽食度與飽和度數值 |
| [Xaero's Minimap](https://modrinth.com/mod/xaeros-minimap) | `neoforge-1.21.1-26.6.0` | 雙端 | 小地圖與座標點標記 |
| [Xaero's World Map](https://modrinth.com/mod/xaeros-world-map) | `neoforge-1.21.1-1.47.0` | 雙端 | 全螢幕世界地圖（按 M 開啟） |
| [Nature's Compass](https://modrinth.com/mod/natures-compass) | `1.21.1-3.4.0-neoforge` | 雙端 | 生態域羅盤 |
| [Explorer's Compass](https://modrinth.com/mod/explorers-compass) | `1.21.1-3.4.0-neoforge` | 雙端 | 結構與地牢羅盤 |
| [Polymorph](https://modrinth.com/mod/polymorph) | `1.1.0+1.21.1` | 雙端 | 解決配方衝突，可自由切換合成結果 |
| [Mouse Tweaks](https://modrinth.com/mod/mouse-tweaks) | `1.21-2.26.1-neoforge` | 僅客戶端 | 滑鼠拖曳與滾輪整理物品增強 |
| [Carry On](https://modrinth.com/mod/carry-on) | `2.2.8` | 雙端 | Shift+右鍵徒手搬運箱子與生物 |
| [Controlling](https://modrinth.com/mod/controlling) | `19.0.7` | 僅客戶端 | 按鍵設定搜尋與衝突篩選 |
| [Better Advancements](https://modrinth.com/mod/better-advancements) | `0.4.3.21` | 僅客戶端 | 更清晰的成就進度介面 |
| [Enchantment Descriptions](https://modrinth.com/mod/enchantment-descriptions) | `21.1.11` | 僅客戶端 | 附魔效果中文／英文說明 |
| [TrashSlot](https://modrinth.com/mod/trashslot) | `21.1.11+neoforge-1.21.1` | 雙端 | 背包內建垃圾桶欄位 |
| [Crafting Tweaks](https://modrinth.com/mod/crafting-tweaks) | `21.1.11+neoforge-1.21.1` | 雙端 | 工作台一鍵平衡、清空與旋轉 |
| [FallingTree](https://modrinth.com/mod/fallingtree) | `1.21.1-1.21.1.11` | 雙端 | 蹲下或揮斧快速砍倒整棵樹 |
| [RightClickHarvest](https://modrinth.com/mod/rightclickharvest) | `4.7.2+1.21.1` | 雙端 | 右鍵收割並自動補種作物 |
| [Leaves Be Gone](https://modrinth.com/mod/leaves-be-gone) | `v21.1.1-1.21.1-NeoForge` | 雙端 | 樹幹砍完後樹葉加速自然掉落 |
| [Overflowing Bars](https://modrinth.com/mod/overflowing-bars) | `v21.1.1-1.21.1-NeoForge` | 僅客戶端 | 多層彩色血量、護甲與韌性條（Boss 戰超清晰） |
| [Easy Anvils](https://modrinth.com/mod/easy-anvils) | `v21.1.0-1.21.1-NeoForge` | 雙端 | 解除鐵砧「過於昂貴」上限並保留物品 |
| [Easy Magic](https://modrinth.com/mod/easy-magic) | `v21.1.4-1.21.1-NeoForge` | 雙端 | 附魔台可重新洗附魔並保留物品與青金石 |
| [Visual Workbench](https://modrinth.com/mod/visual-workbench) | `21.1.2` | 雙端 | 工作台關閉不掉物品並顯示 3D 擺放 |
| [Trading Post](https://modrinth.com/mod/trading-post) | `v21.1.1-1.21.1-NeoForge` | 雙端 | 交易站：一個介面直接交易附近所有村民 |
| [Shulker Box Tooltip](https://modrinth.com/mod/shulkerboxtooltip) | `5.1.9+1.21.1-neoforge` | 雙端 | 滑鼠移到界伏盒或容器上即可預覽內容 |
| [Inventory Essentials](https://modrinth.com/mod/inventory-essentials) | `21.1.20+neoforge-1.21.1` | 雙端 | Shift 滾輪／空白鍵等快速搬運物品操作 |
| [Inventory Profiles Next](https://modrinth.com/mod/inventory-profiles-next) | `neoforge-1.21.1-2.2.5` | 僅客戶端 | 一鍵自動整理背包與箱子、自動補齊物品 |
| [XP Tome](https://modrinth.com/mod/xp-tome) | `v2.4` | 雙端 | 經驗存儲書：打王前把等級存起來不怕掉 |
| [Spyglass Improvements](https://modrinth.com/mod/spyglass-improvements) | `1.5.7+mc1.21+neoforge` | 僅客戶端 | 背包有望遠鏡時按 Z 隨時望遠縮放 |
| [Just Enough Professions (JEP)](https://modrinth.com/mod/just-enough-professions-jep) | `4.0.5` | 僅客戶端 | JEI 顯示村民職業與對應工作方塊 |
| [BetterF3](https://modrinth.com/mod/betterf3) | `11.0.3` | 僅客戶端 | 更清爽易讀的彩色 F3 座標與效能資訊 |

## 自動解析前置函式庫（25）

| 模組 | 版本 | 端點 | 來源 |
| :--- | :--- | :---: | :--- |
| [Architectury API](https://modrinth.com/mod/architectury-api) | `13.0.12+neoforge` | 雙端 | 相依自 Simply Swords |
| [Balm](https://modrinth.com/mod/balm) | `21.0.68+neoforge-1.21.1` | 雙端 | 相依自 Waystones |
| [Bookshelf](https://modrinth.com/mod/bookshelf-lib) | `21.1.81` | 僅客戶端 | 相依自 Enchantment Descriptions |
| [Cloth Config API](https://modrinth.com/mod/cloth-config) | `15.0.166+neoforge` | 雙端 | 相依自 Better Combat |
| [Create: Dragons Plus](https://modrinth.com/mod/create-dragons-plus) | `1.11.10` | 雙端 | 相依自 Create: Enchantment Industry |
| [Curios API](https://modrinth.com/mod/curios) | `9.6.1+1.21.1` | 雙端 | 相依自 L_Ender's Cataclysm |
| [Fragmentum](https://modrinth.com/mod/fragmentum) | `5.6.0` | 雙端 | 相依自 Aquamirae |
| [Fzzy Config](https://modrinth.com/mod/fzzy-config) | `0.7.7+fix1+1.21+neoforge` | 雙端 | 相依自 Simply Swords |
| [Geckolib](https://modrinth.com/mod/geckolib) | `4.9.6` | 雙端 | 相依自 Mowzie's Mobs |
| [Iron's Lib](https://modrinth.com/mod/irons-lib) | `1.21.1-2.5.1` | 雙端 | 相依自 Iron's Spells 'n Spellbooks |
| [JamLib](https://modrinth.com/mod/jamlib) | `1.3.6+1.21.1` | 雙端 | 相依自 RightClickHarvest |
| [Kotlin for Forge](https://modrinth.com/mod/kotlin-for-forge) | `5.14.0` | 雙端 | 相依自 Create Jetpack |
| [libIPN](https://modrinth.com/mod/libipn) | `neoforge-1.21.1-6.6.3` | 僅客戶端 | 相依自 Inventory Profiles Next |
| [Lionfish-API](https://modrinth.com/mod/lionfish-api) | `3.1` | 雙端 | 相依自 L_Ender's Cataclysm |
| [Lithostitched](https://modrinth.com/mod/lithostitched) | `1.8.1-neoforge-21.1` | 雙端 | 相依自 Terralith |
| [MezzConfig](https://modrinth.com/mod/mezzconfig) | `0.7.6` | 雙端 | 相依自 Just Enough Items (JEI) |
| [oωo (owo-lib)](https://modrinth.com/mod/owo-lib) | `0.12.15.6-beta.1+1.21` | 雙端 | 相依自 The Aether |
| [playerAnimator](https://modrinth.com/mod/playeranimator) | `2.0.4+1.21.1-forge` | 雙端 | 相依自 Better Combat |
| [Prickle](https://modrinth.com/mod/prickle) | `21.1.11` | 僅客戶端 | 相依自 Enchantment Descriptions |
| [Puzzles Lib](https://modrinth.com/mod/puzzles-lib) | `21.1.66` | 雙端 | 相依自 Mutant Monsters |
| [Resourceful Lib](https://modrinth.com/mod/resourceful-lib) | `3.0.12` | 雙端 | 相依自 Odyssey Quests |
| [Searchables](https://modrinth.com/mod/searchables) | `1.0.2` | 僅客戶端 | 相依自 Controlling |
| [Simply Tooltips](https://modrinth.com/mod/simply-tooltips) | `0.1.5` | 雙端 | 相依自 Simply Swords |
| [Sophisticated Core](https://modrinth.com/mod/sophisticated-core) | `1.21.1-1.5.56.2579` | 雙端 | 相依自 Sophisticated Backpacks |
| [YUNG's API](https://modrinth.com/mod/yungs-api) | `1.21.1-NeoForge-5.1.9` | 雙端 | 相依自 YUNG's Better Dungeons |

## 內建光影包（2）

| 光影 | 版本 | 說明 |
| :--- | :--- | :--- |
| [Complementary Shaders - Reimagined](https://modrinth.com/shader/complementary-reimagined) | `r5.10.1` | 最平衡經典的保留原版風格光影（預設選定但關閉） |
| [Complementary Shaders - Unbound](https://modrinth.com/shader/complementary-unbound) | `r5.10.1` | 寫實風格雲層與水面光影（可自由切換） |
