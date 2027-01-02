variable "auth" {
  description = "OCI 認證方式（選填：APIKey、InstancePrincipal、SecurityToken、ResourcePrincipal；留空由環境自動判斷）。"
  type        = string
  default     = null
}

variable "config_file_profile" {
  description = "OCI CLI 設定檔 profile 名稱（供 OCI Cloud Shell 或 ~/.oci/config 使用，例如 ap-tokyo-1）。"
  type        = string
  default     = null
}

variable "tenancy_ocid" {
  description = "OCI 租用戶 OCID（Tenancy OCID，可在 OCI 主控台右上角個人資料 → Tenancy 取得）。"
  type        = string
}

variable "compartment_ocid" {
  description = "要建立資源的 Compartment OCID（留空或 null 時預設使用 root tenancy_ocid）。"
  type        = string
  default     = null
}

variable "region" {
  description = "OCI 區域識別碼（必須為你的 Home Region 才能享有永久免費，例如 ap-tokyo-1、ap-osaka-1、ap-singapore-1）。"
  type        = string
  default     = "ap-tokyo-1"
}

variable "user_ocid" {
  description = "OCI 使用者 OCID（本機執行必填；使用 OCI Resource Manager 可保持 null）。"
  type        = string
  default     = null
}

variable "fingerprint" {
  description = "OCI API Key 指紋（本機執行必填；使用 OCI Resource Manager 可保持 null）。"
  type        = string
  default     = null
}

variable "private_key_path" {
  description = "OCI API Key 私鑰 .pem 路徑（本機執行必填；支援 ~ 家目錄展開；Resource Manager 可保持 null）。"
  type        = string
  default     = null
}

variable "ssh_public_key" {
  description = "SSH 公鑰內容（例如 ssh-ed25519 AAAA...；與 ssh_public_key_path 擇一填寫）。"
  type        = string
  default     = ""
}

variable "ssh_public_key_path" {
  description = "SSH 公鑰檔案路徑（例如 ~/.ssh/id_ed25519.pub；與 ssh_public_key 擇一填寫）。"
  type        = string
  default     = ""
}

variable "ssh_allowed_cidr" {
  description = "允許 SSH（TCP 22）連線的來源 CIDR（建議改為你的 IP/32，例如 1.2.3.4/32）。"
  type        = string
  default     = "0.0.0.0/0"

  validation {
    condition     = can(cidrnetmask(var.ssh_allowed_cidr))
    error_message = "ssh_allowed_cidr 必須是合法的 IPv4 CIDR（例如 0.0.0.0/0 或 203.0.113.10/32）。"
  }
}

variable "enforce_always_free_limits" {
  description = "啟用 Always Free 安全防呆（強制限制 VM.Standard.A1.Flex、≤2 OCPU、≤12 GB RAM、≤200 GB 硬碟）。"
  type        = bool
  default     = true
}

variable "shape" {
  description = "運算執行個體規格（永久免費請保持 VM.Standard.A1.Flex）。"
  type        = string
  default     = "VM.Standard.A1.Flex"
}

variable "ocpus" {
  description = "CPU 核心數（2026/06 起 Always Free 上限為 2 OCPU）。"
  type        = number
  default     = 2

  validation {
    condition     = var.ocpus >= 1 && var.ocpus <= 4
    error_message = "ocpus 必須介於 1 到 4 之間。"
  }
}

variable "memory_in_gbs" {
  description = "記憶體 GB（2026/06 起 Always Free 上限為 12 GB）。"
  type        = number
  default     = 12

  validation {
    condition     = var.memory_in_gbs >= 6 && var.memory_in_gbs <= 24
    error_message = "memory_in_gbs 必須介於 6 到 24 之間。"
  }
}

variable "boot_volume_size_in_gbs" {
  description = "開機碟大小 GB（Always Free 總配額 200 GB，預設 100 GB 方便存放世界與備份）。"
  type        = number
  default     = 100

  validation {
    condition     = var.boot_volume_size_in_gbs >= 50 && var.boot_volume_size_in_gbs <= 200
    error_message = "boot_volume_size_in_gbs 必須介於 50 到 200 之間。"
  }
}

variable "availability_domain_index" {
  description = "可用區域（AD）索引（從 0 開始；多 AD 區域遇到缺貨時可用重試腳本輪詢切換）。"
  type        = number
  default     = 0

  validation {
    condition     = var.availability_domain_index >= 0
    error_message = "availability_domain_index 必須大於或等於 0。"
  }
}

variable "instance_display_name" {
  description = "VM 顯示名稱。"
  type        = string
  default     = "aetherial-realms-mc"
}

variable "vcn_cidr" {
  description = "VCN CIDR 網段。"
  type        = string
  default     = "10.10.0.0/16"

  validation {
    condition     = can(cidrnetmask(var.vcn_cidr))
    error_message = "vcn_cidr 必須是合法的 IPv4 CIDR。"
  }
}

variable "subnet_cidr" {
  description = "公開子網路 CIDR 網段。"
  type        = string
  default     = "10.10.1.0/24"

  validation {
    condition     = can(cidrnetmask(var.subnet_cidr))
    error_message = "subnet_cidr 必須是合法的 IPv4 CIDR。"
  }
}

variable "minecraft_port" {
  description = "Minecraft Java 伺服端 TCP 連接埠。"
  type        = number
  default     = 25565
}

variable "voicechat_port" {
  description = "Simple Voice Chat UDP 連接埠。"
  type        = number
  default     = 24454
}

variable "pack_version" {
  description = "Aetherial Realms 整合包版本號。"
  type        = string
  default     = "1.2.1"
}

variable "online_mode" {
  description = "是否啟用正版帳號驗證（建議保持 true）。"
  type        = bool
  default     = true
}

variable "max_players" {
  description = "最大同時連線人數。"
  type        = number
  default     = 10
}

variable "view_distance" {
  description = "伺服器視距（view-distance）。"
  type        = number
  default     = 10
}

variable "simulation_distance" {
  description = "伺服器運算距離（simulation-distance）。"
  type        = number
  default     = 8
}

variable "players_sleeping_percentage" {
  description = "跳過夜晚所需的睡覺玩家比例（%）。"
  type        = number
  default     = 50
}

variable "swthb_teleport_delay" {
  description = "/tpa 與 /home 傳送前站立延遲秒數（防止打王／PvP 殘血瞬移脫戰）。"
  type        = number
  default     = 3
}

variable "motd" {
  description = "伺服器列表標題（留空時自動產生）。"
  type        = string
  default     = ""
}

variable "install_script_url" {
  description = "cloud-init 自動下載執行的 Ubuntu 一鍵安裝腳本網址。"
  type        = string
  default     = "https://raw.githubusercontent.com/yoyobreaker/aetherial-realms-modpack/main/deploy/install_ubuntu_server.sh"
}

variable "discord_webhook_url" {
  description = "選填：Discord Webhook 網址。填寫後，主機建立完成與伺服器首次開服就緒時會自動發送 Discord 通知（請勿提交至 GitHub）。"
  type        = string
  default     = ""
  sensitive   = true
}
