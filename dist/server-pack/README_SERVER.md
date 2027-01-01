# Aetherial Realms v1.1.0 — 獨立伺服器架設說明

- **Minecraft 版本**：`1.21.1`
- **模組載入器**：NeoForge `21.1.269`
- **Java 需求**：Java `21`（64-bit）
- **建議記憶體**：`6 GB ~ 8 GB`（4 人以上冒險建議 `8 GB`）
- **已自動剔除純客戶端模組**（Sodium、Iris、光影包、e4mc、聊天頭像等），伺服端共 **87 個模組**。

## 快速架設步驟

### Linux / macOS
```bash
chmod +x download_server_mods.sh
./download_server_mods.sh
# 建立 eula.txt 並將 eula=false 改成 eula=true
echo "eula=true" > eula.txt
./start_server.sh
```

### Windows
1. 在空資料夾內打開 PowerShell，執行：
   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass
   .\download_server_mods.ps1
   ```
2. 執行一次 `start_server.bat` 產生 `eula.txt`，打開改成 `eula=true`。
3. 再次執行 `start_server.bat` 即可開服。

## 多人連線與連接埠設定
- **遊戲主埠**：`25565 / TCP`
- **Simple Voice Chat 語音埠**：`24454 / UDP`（若未開放 UDP 24454，遊戲仍可正常連線，僅距離語音無法使用）

## 強烈建議：開服後預先生成區塊（Chunky）
因為本整合包包含 Terralith、Nullscape、When Dungeons Arise 與多個維度，多人同時跑圖會大量生成新地形，建議在伺服器剛開好、大家還沒進去前先跑預生成：
```text
chunky radius 2500
chunky start
```
可使用 `chunky progress` 查看進度，完成後再讓朋友進來會順暢許多！

## 內建任務書（Odyssey Quests / Heracles）
本工具包已內建 `config/heracles/` 完整 8 章繁體中文任務書：
- 解壓縮至伺服器資料夾後即自動載入，無須額外設定。
- 多人打王／進維度／里程碑任務內建 **「同步完成進度給 64 格內隊友」** 按鈕，點一下即可讓附近隊友同步解鎖並**各自領取一份完整獎勵**。
- 跨距離補發或晚加入的朋友，可由管理員輸入：`/heracles complete <任務ID> <玩家名>`（按 Tab 可自動補全任務 ID）。

## 不想自己架伺服器？
本整合包客戶端已內建 **e4mc**：房主只要直接開單人世界 → 按 `ESC` → **「對區網開放」**，聊天室就會自動跳出一組公網網址，複製給朋友貼進「多人遊戲 → 直接連線」即可一起玩！
