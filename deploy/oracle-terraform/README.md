# Aetherial Realms — Oracle Cloud Always Free Terraform 全自動部署指南

這套 Terraform + `cloud-init` 部署範本會幫你在 **Oracle Cloud（OCI）** 全自動建立：
- **VCN 網路、Internet Gateway、Route Table、公開子網路**
- **防火牆 Security List**（自動放行 SSH `TCP 22`、Minecraft `TCP 25565`、Simple Voice Chat `UDP 24454` 與 ICMP MTU）
- **Ampere ARM64 VM（`VM.Standard.A1.Flex`：`2 OCPU / 12 GB RAM / 100 GB`）**＋最新 Canonical Ubuntu 24.04 ARM64 映像
- **首次開機自動安裝**：透過 `cloud-init` 自動執行 `install_ubuntu_server.sh`，安裝 Java 21、NeoForge `21.1.269`、**88 個伺服端模組＋134 個任務書**、防火牆、每日備份，並在伺服器首次啟動完成後自動套用 `playersSleepingPercentage=50` 與 `/swthbconfig teleportDelay 3`！

> [!IMPORTANT]
> **2026 年 6 月起最新永久免費（Always Free）配額防呆**：
> - Oracle 已將免費 Ampere A1 配額調整為 **`2 OCPU` + `12 GB RAM`**（硬碟總計 `200 GB`）。
> - 本範本預設開啟 `enforce_always_free_limits = true`；如果誤改超過 `2 OCPU`、`12 GB RAM` 或 `200 GB` 硬碟，Terraform 會在建立前直接攔截報錯，避免 30 天試用結束後被停機刪除或產生費用。
> - **絕對不要把 `terraform.tfvars`、`.pem` 私鑰、`*.tfstate` 上傳到 GitHub 或貼給任何人**（已加入 `.gitignore`）。

---

## 方案 0（最推薦・不佔本機空間・免裝工具）：OCI Cloud Shell 一行完成

如果你的電腦容量吃緊、不想裝 Xcode Command Line Tools / Homebrew / Terraform，**也不用建立 API Key**，直接打開 Oracle Cloud 網頁右上角（區域旁邊）的 **`[>_]`（Cloud Shell）** 圖示，貼上這一行指令即可：

```bash
git clone https://github.com/yoyobreaker/aetherial-realms-modpack.git && cd aetherial-realms-modpack/deploy/oracle-terraform && ./run_in_cloud_shell.sh
```

腳本會自動完成：
- 自動偵測你的 `region`、`tenancy_ocid` 與 Cloud Shell 內建認證模式（不需手動建 API Key）
- 自動建立專用 SSH 金鑰 `~/.ssh/aetherial_mc_rsa`（RSA 4096，相容 Cloud Shell FIPS 模式，存放於內建 5 GB 加密家目錄）
- 自動執行 `terraform init` 與 `apply_with_retry.sh`，遇到 `Out of host capacity` 會自動等待重試
- 建機成功後會直接印出含 `-i ~/.ssh/aetherial_mc_rsa` 的安裝進度查詢、`mc-console` 與 SSH 登入指令

> [!NOTE]
> - Cloud Shell 視窗若**閒置超過 20 分鐘**會自動斷線（但你的檔案、Terraform state 與 SSH 金鑰都保留在 5 GB 家目錄不會不見）；如果還沒搶到機器就斷線，重新點開 `[>_]` 執行 `cd ~/aetherial-realms-modpack/deploy/oracle-terraform && ./apply_with_retry.sh` 就會接著重試！
> - 多 AD 區域可改成 `AD_COUNT=3 ./run_in_cloud_shell.sh`。
> - **想收到 Discord 通知？（3 階段：啟動測試 → 搶到主機 → 開服就緒）**：
>   在執行時加上 `DISCORD_WEBHOOK_URL` 環境變數即可（**請勿將 Webhook 網址公開貼給別人或提交到 GitHub**）：
>   ```bash
>   DISCORD_WEBHOOK_URL='貼上你的Webhook網址' ./apply_with_retry.sh
>   ```
>   *(首次執行請改用 `DISCORD_WEBHOOK_URL='貼上你的Webhook網址' ./run_in_cloud_shell.sh`；本機 `terraform.tfvars` 也可直接填入 `discord_webhook_url`。)*

---

## 方案一：本機執行 Terraform（推薦，支援缺貨自動重試搶機）

### 1. 安裝工具（Terraform 或 OpenTofu）
- **Windows（PowerShell）**：
  ```powershell
  winget install HashiCorp.Terraform
  ```
- **macOS（Homebrew）**：
  ```bash
  brew tap hashicorp/tap && brew install hashicorp/tap/terraform
  ```
- **Linux**：依官方文件安裝 `terraform` 或 `opentofu`（重試腳本會自動偵測兩者）。

### 2. 在 OCI 網頁建立 API Key（只需 3 步）
1. 登入 https://cloud.oracle.com ，確認右上角區域是你註冊時的 **Home Region**（例如 Tokyo `ap-tokyo-1`、Osaka `ap-osaka-1`、Singapore `ap-singapore-1`）。
2. 點擊右上角頭像 → **User settings** → 左側或下方 **API keys** → **Add API key**。
3. 選擇 **Generate API key pair** → 點 **Download private key**（存到 `~/.oci/oci_api_key.pem`，Windows 為 `C:\Users\你的帳號\.oci\oci_api_key.pem`）→ 點 **Add** → 複製畫面上顯示的 **Configuration File Preview**（裡面有 `tenancy`、`user`、`fingerprint`、`region`）。

### 3. 準備 SSH 金鑰（登入主機用）
若電腦上還沒有 SSH 金鑰，打開終端機執行：
```bash
ssh-keygen -t ed25519 -C "aetherial-mc"
```
一路按 Enter 即可，公鑰會存在 `~/.ssh/id_ed25519.pub`。

### 4. 填寫 `terraform.tfvars`
下載本倉庫並進入 `deploy/oracle-terraform/`：
```bash
git clone https://github.com/yoyobreaker/aetherial-realms-modpack.git
cd aetherial-realms-modpack/deploy/oracle-terraform
cp terraform.tfvars.example terraform.tfvars
```
（Windows PowerShell 請用 `Copy-Item terraform.tfvars.example terraform.tfvars`。）

打開 `terraform.tfvars` 填入剛才複製的 `tenancy_ocid`、`user_ocid`、`fingerprint`、`private_key_path` 與 `region`。其他欄位保持預設就是完整的 Always Free `2 OCPU / 12 GB / 100 GB` 配置！

### 5. 一鍵建機（遇到 `Out of host capacity` 會自動重試）
- **Linux / macOS / WSL**：
  ```bash
  chmod +x apply_with_retry.sh
  ./apply_with_retry.sh
  ```
  > 若你的區域有多個可用區域（AD，例如 3 個），可加上 `AD_COUNT=3 RETRY_INTERVAL=60 ./apply_with_retry.sh` 輪詢嘗試。
- **Windows（PowerShell）**：
  ```powershell
  Set-ExecutionPolicy -Scope Process Bypass
  .\apply_with_retry.ps1
  ```
  > 多 AD 區域可改跑 `.\apply_with_retry.ps1 -AdCount 3 -RetryInterval 60`。

腳本只會在遇到「沒庫存（`Out of host capacity`）」或暫時性限流（429/5xx）時自動等待重試；遇到金鑰錯誤或超過免費上限會立刻停下提醒你。

---

## 方案二：免裝程式・免 Cloud Shell — OCI Resource Manager（免 API Key）

如果你的電腦不想裝任何開發工具，而且 Cloud Shell 剛好暫時無法使用，這是最快的瀏覽器方案：

1. 直接下載已打包好的精簡堆疊檔（僅約 6 KB）：
   **[AetherialRealms-OCI-Terraform-Stack.zip](https://github.com/yoyobreaker/aetherial-realms-modpack/raw/refs/heads/main/deploy/AetherialRealms-OCI-Terraform-Stack.zip)**
2. 在 OCI 主控台左上角選單 → **Developer Services** → **Resource Manager** → **Stacks** → **Create stack**。
3. 選擇 **My configuration** → **`.Zip file`** → 上傳剛下載的 `AetherialRealms-OCI-Terraform-Stack.zip` → **Terraform version** 選擇 **`1.5.x`** → 按 **Next**。
4. **Configure variables** 頁面中：
   - `auth`、`config_file_profile`、`user_ocid`、`fingerprint`、`private_key_path` **全部留空**（Resource Manager 會自動帶入雲端身分）。
   - `ssh_public_key` 貼上你的 SSH 公鑰內容（macOS 內建 `ssh-keygen -t ed25519` 產生，不需裝 Xcode 工具；再用 `cat ~/.ssh/id_ed25519.pub` 複製）。
   - 確認 `region` 為你的 Home Region（例如 `ap-tokyo-1`），並維持 `ocpus = 2`、`memory_in_gbs = 12`、`boot_volume_size_in_gbs = 100`。
5. 按 **Next** → 勾選 **Run apply** → 按 **Create**，就能直接在網頁上看到建立進度！

> 小提醒：Resource Manager 遇到 `Out of host capacity` 沒庫存時不會自動循環重試（可以直接點 **Apply** 再試一次）；如果 Cloud Shell 恢復正常，可改用方案 0 自動重試搶機（或評估升級 Pay As You Go 後依然維持在免費額度內，詳見主攻略）。

---

## 建好之後要做的 3 件事

建機完成後 Terraform 會直接印出 `minecraft_address`、`ssh_command` 等資訊：

1. **查看首次自動安裝進度**（約需 3～5 分鐘下載 Java、NeoForge、88 個模組與首次生成出生點）：
   ```bash
   ssh ubuntu@<你的IP> 'sudo tail -f /var/log/aetherial-cloud-init.log'
   ```
   看到 `cloud-init 自動部署流程結束！` 就全部好了！
2. **進主控台設定白名單、OP 與預生成區塊（強烈建議）**：
   ```bash
   ssh -t ubuntu@<你的IP> 'mc-console'
   ```
   進去後輸入（按 `Ctrl+B` 放開再按 `D` 可離開主控台且伺服器繼續跑）：
   ```text
   whitelist on
   whitelist add 你的遊戲ID
   whitelist add 朋友ID
   op 你的遊戲ID
   chunky radius 2500
   chunky start
   ```
3. **把 IP 給朋友連線**：直接使用 `minecraft_address`（預設不需加連接埠，距離語音 `UDP 24454` 已自動開好）。

---

## 備份、升級與拆除

- **下載世界備份到自己電腦**（伺服器每天凌晨 `05:00` 會自動備份 7 份至 `/opt/aetherial-realms/backups/`）：
  ```bash
  scp ubuntu@<你的IP>:/opt/aetherial-realms/backups/world_*.tar.gz ./
  ```
- **未來升級整合包版本**：SSH 進伺服器先備份世界，再修改版本執行 `install_ubuntu_server.sh` 即可（會保留原有世界、`server.properties` 與白名單）。
- **整台拆除（停止使用時）**：在本機 `deploy/oracle-terraform/` 執行：
  ```bash
  terraform destroy
  ```
  > 拆除前請務必先把世界存檔備份回自己電腦，拆除後開機碟與資料會一併清除（`preserve_boot_volume = false`）。
