# Aetherial Realms v1.2.1 — 伺服器架設與免架服連線全攻略

這份指南幫台灣玩家整理 **4 種最實際可行的多人遊玩與架設方案**，從「零成本免架服」到「永久免費 24 小時雲端獨立伺服器」都有現成工具可以用。
（`v1.2.1` 已內建免 OP 傳送指令 `/tpa`、`/sethome`、`/home`、`/homes`，房主與獨立服皆可直接用！）

## 方案比較總覽

| 方案 | 費用 | 24H 在線 | 設定難度 | 語音（UDP 24454） | 適合對象 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **1. Essential Mod（已內建！）** | 免費 | 否（房主開才在） | ★☆☆ 最簡單 | 視網路狀況（多數可用） | 2～6 位朋友約好同時玩 |
| **2. 自家電腦 Docker + `playit.gg`** | 免費 | 電腦開著就在 | ★★☆ 簡單 | 支援（設 UDP 隧道） | 有多餘電腦／筆電想省錢免開埠 |
| **3. Oracle Cloud Always Free** | **永久免費** | **是（24H）** | ★★☆（支援 Terraform） | **完整支援** | 想免費擁有 2核/12G RAM 24H 伺服器 |
| **4. Exaroton 按時數付費** | 用多少付多少 | 有人上線自動開 | ★☆☆ 免指令 | 支援（限預設埠） | 不想碰終端機、每週玩幾小時 |

---

## 方案 1：Essential Mod — 完全免架伺服器（最推薦新手）

**`v1.2.1` 整合包已直接內建 Essential Mod `1.5.3`（並移除 `e4mc` 避免衝突）！**

1. 你和朋友都匯入 `AetherialRealms-1.2.1-mc1.21.1-neoforge.mrpack`。
2. 進遊戲後在主畫面右上角互相加 **Essential 好友**（使用正版 Microsoft 帳號登入即可）。
3. 房主進入單人世界 → 按 `ESC` → 點擊 **「Invite（邀請）」** 選擇朋友，對方按接受就會直接進來！
4. 完全不需要租主機、不需要懂 IP、不需要設定路由器。

> 小提醒：若你們使用 Essential 遊玩，世界存檔在房主電腦上，其他玩家只有房主在線時能加入。任務書一樣完整有效，打王時點「同步附近隊友進度 (64格)」按鈕即可一起領獎。

---

## 方案 2：自家電腦用 Docker Compose + `playit.gg` 架設獨立服（免開埠）

我們已在本倉庫 `deploy/` 提供完整、**通過實機 Docker 測試**的部署檔，支援 Windows（Docker Desktop）、macOS、Linux 與 ARM64。

### 基本啟動步驟
```bash
git clone https://github.com/yoyobreaker/aetherial-realms-modpack.git
cd aetherial-realms-modpack/deploy
cp .env.example .env
# 編輯 .env，將 EULA=FALSE 改為 EULA=TRUE，並依電腦記憶體調整 MEMORY_MAX
docker compose up -d --build
```
查看啟動日誌（看到 `Done (XX.Xs)! For help, type "help"` 就開好了）：
```bash
docker compose logs -f minecraft
```

### 外網朋友免開路由器連進來（搭配 `playit.gg`）
1. 到 https://playit.gg 註冊免費帳號，建立一個 Agent 取得 `SECRET_KEY`，填入 `.env` 的 `PLAYIT_SECRET_KEY=...`。
2. 在 playit.gg 後台建立兩條隧道：
   - **Minecraft Java（TCP）**：本機 `127.0.0.1:25565` → 會給你一組 `xxx.gl.joinmc.link`（給朋友貼進多人遊戲位址）。
   - **Simple Voice Chat（Custom UDP）**：本機 `127.0.0.1:24454` → 會給你一組 `xxx.ply.gg:連接埠`，填入 `.env` 的 `VOICE_HOST=xxx.ply.gg:連接埠`。
3. 啟動含 `playit` 的服務：
   ```bash
   docker compose --profile playit up -d --build
   ```

> 若你們只想用私人區網連線，也可以改用 **Tailscale** 或 **ZeroTier**，不需要 `playit.gg`！

---

## 方案 3：Oracle Cloud Always Free（永久免費 24 小時雲端伺服器）

Oracle Cloud 永久免費方案自 **2026 年 6 月起**已調整為 **Ampere ARM64（`VM.Standard.A1.Flex`，總計 `2 OCPU + 12 GB RAM`、200 GB 儲存空間）**；台灣玩家建議註冊時將 Home Region 選在 **東京（`ap-tokyo-1`）**、**大阪（`ap-osaka-1`）** 或 **新加坡（`ap-singapore-1`）**，延遲低且跑 **88 個伺服端模組**（`4G ~ 8G` JVM）2～6 人遊玩很順！

> **重要避坑**：新帳號會附 30 天 US$300 試用金，**千萬不要在試用期開超過 `2 OCPU / 12 GB RAM`**（舊教學寫的 `4 OCPU / 24 GB` 會在試用到期後被停機並於 30 天後刪除）。若遇到熱門區域缺貨（`Out of host capacity`），除了用下方自動重試腳本外，也可評估升級 Pay As You Go（維持在免費額度內依然為 $0，但記得設定 US$1 預算警報）。

### 方式 A（推薦）：Terraform + `cloud-init` 全自動部署（自動建網路、防火牆、VM 與搶機）
免去手動點 VCN 與防火牆規則，直接前往 **[deploy/oracle-terraform/README.md](oracle-terraform/README.md)**：
- 內建 **Always Free 防呆攔截**（超過 `2 OCPU / 12 GB / 200 GB` 直接阻擋）
- 內建 **缺貨自動重試腳本**（`apply_with_retry.sh` / `apply_with_retry.ps1`）
- 同時支援本機 Terraform／OpenTofu 與免裝程式的 **OCI Resource Manager**
- 開機自動安裝 Java 21、NeoForge `21.1.269`、88 個模組、134 個任務、每日備份與建議遊戲規則（`playersSleepingPercentage=50`、`/swthbconfig teleportDelay 3`）

### 方式 B：手動開空 VM＋一行指令安裝
1. 註冊 Oracle Cloud 帳號（需要信用卡驗證身分，只要選有 `Always Free-eligible` 標籤的規格就不會扣款）。
2. 建立 Compute Instance（必須在 Home Region）：
   - Image：**Canonical Ubuntu 24.04**（ARM64 / `aarch64` 標準版）
   - Shape：**Ampere → `VM.Standard.A1.Flex`** → **`2 OCPU` / `12 GB RAM`**
   - 下載並保存 SSH 私鑰。
3. 在該 VM 的 **VCN → Security Lists → Ingress Rules** 新增兩條放行規則（Source CIDR `0.0.0.0/0`）：
   - `TCP` 目標埠 `25565`（Minecraft Java）
   - `UDP` 目標埠 `24454`（Simple Voice Chat）
4. SSH 連進去一行指令架完：
   ```bash
   curl -fsSL https://raw.githubusercontent.com/yoyobreaker/aetherial-realms-modpack/main/deploy/install_ubuntu_server.sh | sudo bash
   ```
   腳本會自動完成：
   - 安裝 Java 21、tmux、cron
   - 下載 `ServerPack-Tools.zip`、安裝 NeoForge `21.1.269` 與全部 **88 個伺服端模組＋134 個任務書**
   - 依據主機記憶體自動調整 JVM（12GB RAM 會自動設 `-Xms4G -Xmx8G`）
   - 自動放行 Ubuntu 本機 `ufw` 與 Oracle Cloud 預設阻擋的 `iptables` 規則
   - 設定 `systemd` 開機自動啟動、重啟保護與**每天凌晨 05:00 自動備份世界（保留 7 份）**

常用管理指令：
- `mc-console`（進入伺服器指令列，按 `Ctrl+B` 放開後按 `D` 離開）
- `sudo systemctl status aetherial-realms`
- `sudo systemctl restart aetherial-realms`

---

## 方案 4：Exaroton（不想碰指令、按遊玩時數計費）

1. 到 https://exaroton.com 建立新伺服器，選擇 **Software → NeoForge `1.21.1`（`21.1.269`）**。
2. 透過電腦先解壓縮 `AetherialRealms-1.2.1-ServerPack-Tools.zip` 並執行一次下載腳本取得完整 `mods/` 資料夾。
3. 將 `mods/` 內的 **88 個伺服端 `.jar`** 與 `config/heracles/` **134 個任務檔**上傳至 Exaroton 的 Files 頁面即可啟動（建議配置 6～8 GB RAM，沒人上線會自動關機停止扣點）。

---

## 開服後強烈建議：預生成區塊（Chunky）

不管你用方案 2、3 或 4，因為整合包包含 Terralith、Nullscape、When Dungeons Arise 與多個異界維度，建議大家進服前先在主控台跑一次預生成：
```text
chunky radius 2500
chunky start
```
用 `chunky progress` 看進度，跑完後多人一起跑圖會順非常多！
