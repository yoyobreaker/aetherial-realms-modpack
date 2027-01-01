# Aetherial Realms v1.2.0

**Minecraft `1.21.1` + NeoForge `21.1.269`** 多人冒險整合包，專注於 **冒險 RPG × 史詩 Boss × 魔法 × 輕量機械 × 多人合作**，**不含建築／裝飾雜物模組**，內建 **8 大章節・134 個繁體中文 Odyssey Quests（Heracles）任務書**、**Essential Mod 免架服好友連線**、語音、光影與 **Docker／Oracle Cloud 一鍵架服套件**。

## 整合包重點

| 項目 | 規格 |
| :--- | :--- |
| **Minecraft 版本** | `1.21.1`（Java 版） |
| **模組載入器** | NeoForge `21.1.269` |
| **Java 需求** | Java `21`（64-bit） |
| **模組總數** | **109 個客戶端／87 個伺服端**（84 個精選核心＋25 個自動解析前置庫） |
| **免架服連線** | **Essential Mod `1.5.3`**（已取代 `e4mc` 避免衝突，好友名單一鍵邀請進世界） |
| **內建任務書** | **Odyssey Quests (Heracles `2.0.3`)**：8 大章節、**134 個繁體中文任務**（58 個關鍵／Boss 任務附 **64 格隊友同步按鈕**） |
| **內建光影包** | 2 組（`Complementary Reimagined r5.10.1`、`Complementary Unbound r5.10.1`，預設關閉，按 `K` 切換） |
| **建議記憶體** | `6 GB ~ 8 GB` |
| **驗證狀態** | 134/134 任務通過 Codec／白名單／標籤／拓撲驗證（0 錯誤、0 警告）；真實 Docker 容器＋NeoForge `21.1.269` 開服實測通過（`Done (28.766s)!`、UDP `24454` 語音啟動、`SIGTERM` 8.5s 優雅停止） |

- 完整分類模組清單：[dist/MODLIST.md](dist/MODLIST.md)
- 4 大架設／免架服完整攻略：[deploy/SERVER_HOSTING_GUIDE.md](deploy/SERVER_HOSTING_GUIDE.md)

## 下載位置（v1.2.0 最新版）

前往 **[Releases v1.2.0](https://github.com/yoyobreaker/aetherial-realms-modpack/releases/tag/v1.2.0)** 或點擊下方連結直接下載：

- **客戶端整合包（Modrinth / Prism `.mrpack`）**：[AetherialRealms-1.2.0-mc1.21.1-neoforge.mrpack](https://github.com/yoyobreaker/aetherial-realms-modpack/raw/refs/tags/v1.2.0/dist/AetherialRealms-1.2.0-mc1.21.1-neoforge.mrpack)（189,828 bytes，已內建 Essential Mod `1.5.3` 與 134 任務）
- **獨立伺服器工具包（Server Pack `.zip`）**：[AetherialRealms-1.2.0-ServerPack-Tools.zip](https://github.com/yoyobreaker/aetherial-realms-modpack/raw/refs/tags/v1.2.0/dist/AetherialRealms-1.2.0-ServerPack-Tools.zip)（214,186 bytes，已內建 `config/heracles/` 任務書）

> 舊版保留於 [Releases v1.1.0](https://github.com/yoyobreaker/aetherial-realms-modpack/releases/tag/v1.1.0) 與 [Releases v1.0.0](https://github.com/yoyobreaker/aetherial-realms-modpack/releases/tag/v1.0.0)。

## 客戶端安裝教學

### Modrinth App（推薦）
1. 開啟 **Modrinth App**，點選左側 **「＋（Create new instance）」**。
2. 選擇 **「From file」**，匯入 `AetherialRealms-1.2.0-mc1.21.1-neoforge.mrpack`。
3. 等待啟動器自動自 Modrinth 官方 CDN 下載全部 109 個模組與 2 組光影。
4. 在實例設定中將 **Memory allocated** 調整為 **`6144 MB` ~ `8192 MB`** 即可啟動。

### Prism Launcher
1. 開啟 **Prism Launcher** → **「新增實例（Add Instance）」** → 左側 **「匯入（Import）」**。
2. 選擇 `.mrpack` 檔案並確認匯入（啟動時會自動安裝 NeoForge `21.1.269` 與下載模組）。
3. 確認使用 Java 21 並分配 **`6144 ~ 8192 MB`** 記憶體。

## 多人連線與架設方式（4 種方案）

完整步驟與 `playit.gg`／`Oracle Cloud` 教學請參閱 **[deploy/SERVER_HOSTING_GUIDE.md](deploy/SERVER_HOSTING_GUIDE.md)**：

1. **Essential Mod（已內建・免架服）**：房主進單人世界 → `ESC` → **「Invite（邀請）」** → 選擇好友即可一鍵進來。
2. **自家電腦 Docker Compose + `playit.gg`（免費免開埠）**：
   ```bash
   cd deploy && cp .env.example .env   # 將 EULA=FALSE 改為 TRUE
   docker compose up -d --build        # 外網隧道加上 --profile playit
   ```
3. **Oracle Cloud Always Free（永久免費 24H・4核/24G ARM64）**：開好 Ubuntu 24.04 VM 並放行 `TCP 25565` / `UDP 24454` 後一行指令架完：
   ```bash
   curl -fsSL https://raw.githubusercontent.com/yoyobreaker/aetherial-realms-modpack/main/deploy/install_ubuntu_server.sh | sudo bash
   ```
4. **Exaroton（免指令按時數計費）**：選 NeoForge `1.21.1 (21.1.269)`，上傳 `mods/` 與 `config/heracles/`。

## 內建任務書（8 大章節・134 個任務）

| 章節 | 名稱 | 任務數 | 核心內容 |
| :---: | :--- | :---: | :--- |
| **1** | 啟程與多人同樂 | 15 | 任務書教學、64 格同步、語音與 3D Ping、圈地、獨立寶箱、石碑、屍體、經驗書、附魔／鐵砧／交易站、光影、地獄整備 |
| **2** | 探索準備與農夫料理 | 13 | 世界地圖、望遠鏡縮放、砍樹／搬箱／右鍵採收、生態域／結構羅盤、農夫樂事料理與團隊盛宴 |
| **3** | 神兵武裝與奇珍飾品 | 14 | Better Combat、Simply Swords 輕／重／盧恩神兵、Curios、Artifacts 探索／戰鬥／輔助飾品、溢出護甲血條 |
| **4** | 雙軌魔法：奧術 × 魔藝 | 24 | **上線**：Iron's Spells 捲軸／墨水／魔法書／煉金／奧術 Boss；**下線**：Ars Nouveau 法術書／魔源／附魔／儀式／使魔 |
| **5** | 輕量機械與智慧倉儲 | 24 | **上線**：精妙背包／儲存＋Tom's 簡易無線倉儲；**下線**：Create 動力／加工／噴射背包／Enchantment Industry 附魔產線 |
| **6** | 地牢征途與史詩 Boss | 20 | YUNG's／Dungeons & Taverns／When Dungeons Arise、變異怪物、Mowzie's Mobs 全 Boss、Aquamirae 幽靈船長、L_Ender's Cataclysm 八大史詩 Boss |
| **7** | 異界維度遠征 | 16 | 地獄／地獄要塞／凋零、終界／終界龍／Nullscape、天境三神殿（Slider／女武神／太陽神）、監守者與彼端幽匿裝／靈魂鞘翅 |
| **8** | 終局榮耀：世界征服者 | 8 | 跨章節里程碑整合、收集與團隊大團結紀念、終極榮耀禮盒 |

- **獎勵設計**：全任務採 `collection: "AUTOMATIC"`（不吃掉你的裝備與工具），提供輕量但有感的材料、經驗等級與 **129 組 `heracles:selectable` 自選補給禮包**。
- **彈性多人同步**：**58 個關鍵／Boss／維度／里程碑任務** 附 **「同步附近隊友進度 (64格)」** 按鈕，點一下讓在場朋友同步解鎖並**各自領取一份完整獎勵**；跨距離補發指令為 `/heracles complete <任務ID> <玩家名>`。

## 常用快捷鍵

| 按鍵／操作 | 功能 | 模組 |
| :--- | :--- | :--- |
| `K` | 快速開關光影（預設選定 Complementary Reimagined，預設關閉） | Iris Shaders |
| `B` | 開啟裝備在飾品欄的背包 | Sophisticated Backpacks |
| `M` | 開啟全螢幕世界地圖 | Xaero's World Map |
| `V` | 距離語音聊天設定／靜音 | Simple Voice Chat |
| `滑鼠中鍵` | 3D 標記敵人／寶箱／集合位置 | Ping Wheel |
| `Z`（背包有望遠鏡時） | 快速望遠鏡縮放 | Spyglass Improvements |
| `Shift + 右鍵`（空手） | 搬運箱子與小型生物 | Carry On |
| `右鍵`（成熟作物） | 收割並自動補種 | RightClickHarvest |
| `蹲下砍樹` | 快速砍倒整棵樹 | FallingTree |

## 自行重新驗證與建置

```bash
python3 quests_build/extract_registries.py   # 掃描本地 .cache/ 抽取真實白名單
python3 quests_build/validate_quests.py      # 嚴格校驗全部 134 任務
python3 build_modpack.py                     # 重新打包 .mrpack、Server Pack 與 MODLIST.md
```
