#!/usr/bin/env bash
set -euo pipefail

# Aetherial Realms — OCI Cloud Shell 零安裝一鍵啟動腳本（不佔用本機任何硬碟空間）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

if command -v terraform >/dev/null 2>&1; then
  TF_BIN="terraform"
elif command -v tofu >/dev/null 2>&1; then
  TF_BIN="tofu"
else
  echo "錯誤：找不到 terraform 或 tofu 指令，請確認你是在 Oracle Cloud 右上角的 [>_] Cloud Shell 內執行此腳本！" >&2
  exit 1
fi

REGION="${OCI_REGION:-${OCI_CLI_REGION:-${OCI_CLI_PROFILE:-ap-tokyo-1}}}"
PROFILE="${OCI_CLI_PROFILE:-${REGION}}"

# 自動偵測 Tenancy OCID
TENANCY_OCID="${OCI_TENANCY:-}"
if [ -z "${TENANCY_OCID}" ]; then
  for cfg in "${OCI_CLI_CONFIG_FILE:-}" /etc/oci/config "${HOME}/.oci/config"; do
    if [ -n "${cfg}" ] && [ -f "${cfg}" ]; then
      FOUND="$(awk -F= '/^[[:space:]]*tenancy[[:space:]]*=/ {gsub(/[[:space:]]/, "", $2); print $2; exit}' "${cfg}" || true)"
      if [ -n "${FOUND}" ]; then
        TENANCY_OCID="${FOUND}"
        break
      fi
    fi
  done
fi
if [ -z "${TENANCY_OCID}" ] && command -v oci >/dev/null 2>&1; then
  TENANCY_OCID="$(oci iam compartment list --query 'data[0]."compartment-id"' --raw-output 2>/dev/null || true)"
fi
if [ -z "${TENANCY_OCID}" ]; then
  echo "錯誤：無法自動偵測 Tenancy OCID！" >&2
  echo "請手動指定後重跑：OCI_TENANCY='ocid1.tenancy.oc1..xxxx' ./run_in_cloud_shell.sh" >&2
  exit 1
fi

echo ">>> 偵測環境：region=${REGION}、profile=${PROFILE}、tenancy=${TENANCY_OCID}"

# 讓 oracle/oci provider 可以讀到 Cloud Shell 內建設定檔
if [ ! -e "${HOME}/.oci/config" ] && [ -f "/etc/oci/config" ]; then
  mkdir -p "${HOME}/.oci"
  ln -sf /etc/oci/config "${HOME}/.oci/config"
  echo ">>> 已連結 /etc/oci/config -> ~/.oci/config"
fi

# 自動產生 Cloud Shell 專用 SSH 金鑰（已有則重用；改用 RSA 4096 以相容 Cloud Shell FIPS 模式）
SSH_KEY_PATH="${HOME}/.ssh/aetherial_mc_rsa"
if [ ! -f "${SSH_KEY_PATH}" ]; then
  mkdir -p "${HOME}/.ssh"
  chmod 700 "${HOME}/.ssh"
  ssh-keygen -t rsa -b 4096 -N "" -f "${SSH_KEY_PATH}" -C "aetherial-mc-cloud-shell" >/dev/null
  echo ">>> 已建立專用 SSH 金鑰（RSA 4096）：${SSH_KEY_PATH}（請妥善保留 Cloud Shell 家目錄）"
else
  echo ">>> 重用既有 SSH 金鑰：${SSH_KEY_PATH}"
fi

write_tfvars() {
  local auth_val="$1"
  local profile_val="$2"
  {
    echo "# 由 run_in_cloud_shell.sh 自動產生（勿上傳 GitHub）"
    echo "tenancy_ocid = \"${TENANCY_OCID}\""
    echo "region       = \"${REGION}\""
    if [ -n "${auth_val}" ]; then
      echo "auth = \"${auth_val}\""
    fi
    if [ -n "${profile_val}" ]; then
      echo "config_file_profile = \"${profile_val}\""
    fi
    echo "ssh_public_key_path = \"~/.ssh/aetherial_mc_rsa.pub\""
    echo ""
    echo "# Always Free 配額（2026/06 起最新上限：2 OCPU / 12 GB / 200 GB）"
    echo "enforce_always_free_limits = true"
    echo "shape                      = \"VM.Standard.A1.Flex\""
    echo "ocpus                      = 2"
    echo "memory_in_gbs              = 12"
    echo "boot_volume_size_in_gbs    = 100"
    echo "pack_version               = \"1.2.1\""
    echo "online_mode                = true"
    echo "max_players                = 10"
    echo "players_sleeping_percentage = 50"
    echo "swthb_teleport_delay       = 3"
  } > terraform.tfvars
}

if [ ! -d ".terraform" ]; then
  echo ">>> 執行 ${TF_BIN} init..."
  "${TF_BIN}" init -input=false
fi

if [ ! -f "terraform.tfvars" ] || [ "${REGENERATE_TFVARS:-0}" = "1" ]; then
  echo ">>> 自動探測 OCI Cloud Shell 最佳認證模式（使用唯讀 terraform plan）..."
  MATCHED=""
  PROBE_LOG="$(mktemp)"
  trap 'rm -f "${PROBE_LOG}"' EXIT

  CANDIDATES=(
    ":${PROFILE}:config_file_profile=${PROFILE}"
    "InstancePrincipal::auth=InstancePrincipal"
    "SecurityToken:${PROFILE}:auth=SecurityToken + profile=${PROFILE}"
    "::環境變數自動偵測"
  )

  for cand in "${CANDIDATES[@]}"; do
    IFS=':' read -r c_auth c_profile c_label <<< "${cand}"
    echo "  -> 測試認證模式：${c_label} ..."
    write_tfvars "${c_auth}" "${c_profile}"
    if "${TF_BIN}" plan -input=false -no-color >"${PROBE_LOG}" 2>&1; then
      MATCHED="${c_label}"
      echo "  [OK] 認證模式成功：${MATCHED}！"
      break
    fi
  done

  if [ -z "${MATCHED}" ]; then
    echo "" >&2
    echo "錯誤：4 種 Cloud Shell 認證探測皆失敗，最後一次錯誤訊息如下：" >&2
    cat "${PROBE_LOG}" >&2
    rm -f "${PROBE_LOG}"
    trap - EXIT
    exit 1
  fi
  rm -f "${PROBE_LOG}"
  trap - EXIT
else
  echo ">>> 偵測到既有 terraform.tfvars，直接沿用（如需重新探測可加 REGENERATE_TFVARS=1）。"
fi

chmod +x ./apply_with_retry.sh
echo ">>> 啟動自動搶機與部署腳本（Ctrl+C 可隨時中止）..."
exec ./apply_with_retry.sh
