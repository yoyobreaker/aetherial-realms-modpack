# Aetherial Realms v1.0.0

**Minecraft `1.21.1` + NeoForge `21.1.269`** 多人冒險整合包，專注於 **冒險 RPG × 史詩 Boss × 魔法 × 輕量機械 × 多人合作**，**不含建築／裝飾雜物模組**，並保留乾淨原版方塊地形與光影支援。

## 整合包重點

| 項目 | 規格 |
| :--- | :--- |
| **Minecraft 版本** | `1.21.1`（Java 版） |
| **模組載入器** | NeoForge `21.1.269` |
| **Java 需求** | Java `21`（64-bit） |
| **模組總數** | **92 個客戶端／76 個伺服端**（69 個精選核心＋23 個自動解析前置庫） |
| **內建光影包** | 2 組（`Complementary Reimagined r5.10.1`、`Complementary Unbound r5.10.1`，預設關閉，按 `K` 切換） |
| **建議記憶體** | `6 GB ~ 8 GB` |
| **驗證狀態** | 已通過完整 TOML / Jar-in-Jar 靜態依賴驗證，以及實際 NeoForge `21.1.269` 獨立伺服器開機實測（`Done (41.916s)!`，無缺漏或崩潰） |

- 完整分類模組清單：[dist/MODLIST.md](dist/MODLIST.md)

## 下載位置

前往 **[Releases v1.0.0](https://github.com/yoyobreaker/aetherial-realms-modpack/releases/tag/v1.0.0)** 或點擊下方連結直接下載：

- **客戶端整合包（Modrinth / Prism `.mrpack`）**：[AetherialRealms-1.0.0-mc1.21.1-neoforge.mrpack](https://github.com/yoyobreaker/aetherial-realms-modpack/raw/refs/tags/v1.0.0/dist/AetherialRealms-1.0.0-mc1.21.1-neoforge.mrpack)（約 17 KB）
- **獨立伺服器工具包（Server Pack `.zip`）**：[AetherialRealms-1.0.0-ServerPack-Tools.zip](https://github.com/yoyobreaker/aetherial-realms-modpack/raw/refs/tags/v1.0.0/dist/AetherialRealms-1.0.0-ServerPack-Tools.zip)（約 41 KB）

## 客戶端安裝教學

### Modrinth App（推薦）
1. 開啟 **Modrinth App**，點選左側 **「＋（Create new instance）」**。
2. 選擇 **「From file」**，匯入 `AetherialRealms-1.0.0-mc1.21.1-neoforge.mrpack`。
3. 等待啟動器自動自 Modrinth 官方 CDN 下載全部模組與光影。
4. 在實例設定中將 **Memory allocated** 調整為 **`6144 MB` ~ `8192 MB`** 即可啟動。

### Prism Launcher
1. 開啟 **Prism Launcher** → **「新增實例（Add Instance）」** → 左側 **「匯入（Import）」**。
2. 選擇 `.mrpack` 檔案並確認匯入（啟動時會自動安裝 NeoForge `21.1.269` 與下載模組）。
3. 確認使用 Java 21 並分配 **`6144 ~ 8192 MB`** 記憶體。

## 多人連線指南

### 方案 A：房主直接開世界（內建 `e4mc`）
1. 所有人都匯入同一份 `.mrpack`。
2. 房主進入單人世界 → 按 `ESC` → **「對區網開放（Open to LAN）」**。
3. 複製聊天室自動跳出的 `.e4mc.link` 公網網址給朋友，朋友至 **「多人遊戲 → 直接連線」** 貼上即可加入。

### 方案 B：獨立伺服器（`ServerPack-Tools.zip`）
已自動剔除純客戶端模組，只留下乾淨的 **76 個伺服端模組**。

- **Linux / macOS**：解壓縮 `AetherialRealms-1.0.0-ServerPack-Tools.zip` 到空資料夾後執行：
  ```bash
  chmod +x download_server_mods.sh
  ./download_server_mods.sh
  echo "eula=true" > eula.txt
  ./start_server.sh
  ```
- **Windows（PowerShell）**：解壓縮後執行：
  ```powershell
  Set-ExecutionPolicy -Scope Process Bypass
  .\download_server_mods.ps1
  ```
  執行一次 `start_server.bat` 產生 `eula.txt`，改成 `eula=true` 後再執行一次即可開服。

- **連接埠**：遊戲主埠 `25565 / TCP`；**Simple Voice Chat 距離語音埠 `24454 / UDP`**。
- **建議預先生成區塊（Chunky）**：
  ```text
  chunky radius 2500
  chunky start
  ```

## 光影與常用快捷鍵

| 按鍵／操作 | 功能 | 模組 |
| :--- | :--- | :--- |
| `K` | 快速開關光影（預設選定 Complementary Reimagined，預設關閉） | Iris Shaders |
| `B` | 開啟裝備在飾品欄的背包 | Sophisticated Backpacks |
| `M` | 開啟全螢幕世界地圖 | Xaero's World Map |
| `V` | 距離語音聊天設定／靜音 | Simple Voice Chat |
| `Shift + 右鍵`（空手） | 搬運箱子與小型生物 | Carry On |
| `右鍵`（成熟作物） | 收割並自動補種 | RightClickHarvest |
| `蹲下砍樹` | 快速砍倒整棵樹 | FallingTree |

## 自行重新建置整合包

本倉庫保留完整宣告清單與建置腳本，安裝 Python 3（無需額外套件）後執行以下指令即可從 [`manifest_spec.json`](manifest_spec.json) 重新解析、驗證並打包所有檔案：

```bash
python3 build_modpack.py
```

## 版本鎖定與相容性備註

- **Sodium `0.6.13` + Iris `1.8.12` + Sodium Extra `0.6.0` + Colorwheel `1.3.3`**：穩定搭配組合，並讓 Create Flywheel 動態裝置相容光影。
- **Iron's Spells 'n Spellbooks `1.21.1-3.16.5`**：避開 Modrinth 上缺漏前置的 4.x 分支。
- **零衝突挑選**：未加入已知會造成 Create 倉儲介面閃退的 `Relics`，也未混裝 `Accessories Compat Layer`。
