#!/usr/bin/env bash
set -euo pipefail

# Aetherial Realms — OCI Ampere A1 Always Free 自動重試搶機腳本（Linux / macOS / WSL）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

RETRY_INTERVAL="${RETRY_INTERVAL:-60}"
AD_COUNT="${AD_COUNT:-1}"
MAX_RETRIES="${MAX_RETRIES:-0}" # 0 表示無限重試直到成功或手動 Ctrl+C

if command -v terraform >/dev/null 2>&1; then
  TF_BIN="terraform"
elif command -v tofu >/dev/null 2>&1; then
  TF_BIN="tofu"
else
  echo "錯誤：找不到 terraform 或 tofu 指令，請先安裝 Terraform 或 OpenTofu！" >&2
  exit 1
fi

if [ ! -f "terraform.tfvars" ]; then
  echo "錯誤：找不到 terraform.tfvars！請先執行：" >&2
  echo "  cp terraform.tfvars.example terraform.tfvars" >&2
  echo "並填入你的 OCI API Key 與 SSH 公鑰資訊。" >&2
  exit 1
fi

# 讀取選填的 Discord Webhook 網址（優先使用環境變數，其次讀取 terraform.tfvars）
WEBHOOK_URL="${DISCORD_WEBHOOK_URL:-}"
if [ -z "${WEBHOOK_URL}" ]; then
  WEBHOOK_URL="$(sed -nE 's/^[[:space:]]*discord_webhook_url[[:space:]]*=[[:space:]]*"([^"]*)".*/\1/p' terraform.tfvars | head -n 1 || true)"
fi

send_discord() {
  local msg="$1"
  if [ -z "${WEBHOOK_URL}" ]; then
    return 0
  fi
  local payload
  if command -v python3 >/dev/null 2>&1; then
    payload="$(python3 -c 'import json,sys; print(json.dumps({"content": sys.argv[1]}))' "${msg}")"
  else
    local esc="${msg//\\/\\\\}"
    esc="${esc//\"/\\\"}"
    esc="${esc//$'\n'/\\n}"
    payload="{\"content\":\"${esc}\"}"
  fi
  curl -fsS --max-time 10 -H "Content-Type: application/json" \
    -d "${payload}" "${WEBHOOK_URL}" >/dev/null 2>&1 || true
}

if [ -n "${WEBHOOK_URL}" ]; then
  export TF_VAR_discord_webhook_url="${WEBHOOK_URL}"
  echo ">>> 已啟用 Discord Webhook 通知，正在發送測試訊息..."
  send_discord "🔔 **已開始監控 Oracle Cloud 搶機！** 搶到主機與 Minecraft 架設完成時都會通知你。"
  echo ">>> 已送出測試通知（請確認你的 Discord 頻道是否有收到）。"
fi

if [ ! -d ".terraform" ]; then
  echo ">>> 尚未初始化，執行 ${TF_BIN} init..."
  "${TF_BIN}" init
fi

echo ">>> 開始嘗試建立 OCI 主機（工具=${TF_BIN}、AD 輪詢數=${AD_COUNT}、重試間隔=${RETRY_INTERVAL}s）..."
echo ">>> 若遇到「Out of host capacity」缺貨將自動等待重試；遇到驗證或防呆錯誤會立刻停止。"

ATTEMPT=0
while true; do
  AD_INDEX=$((ATTEMPT % AD_COUNT))
  ATTEMPT=$((ATTEMPT + 1))

  echo ""
  echo "[$(date '+%F %T')] 第 ${ATTEMPT} 次嘗試（availability_domain_index=${AD_INDEX}）..."

  set +e
  "${TF_BIN}" apply -auto-approve -var="availability_domain_index=${AD_INDEX}" 2>&1 | tee tfapply.log
  RC=${PIPESTATUS[0]}
  set -e

  if [ "${RC}" -eq 0 ]; then
    echo ""
    echo "================================================================"
    echo " 成功建立 Oracle Cloud Always Free Minecraft 伺服器！"
    echo "================================================================"
    "${TF_BIN}" output
    PUB_IP="$("${TF_BIN}" output -raw public_ip 2>/dev/null || true)"
    send_discord "🎉 **成功搶到 Oracle Cloud 主機！**
- 伺服器 IP：\`${PUB_IP:-請查看 OCI 主控台}\`
- 正在背景自動安裝 Minecraft（約 3～5 分鐘），架好開服會再通知你！"
    CS_KEY=""
    if [ -f "${HOME}/.ssh/aetherial_mc_rsa" ]; then
      CS_KEY="~/.ssh/aetherial_mc_rsa"
    elif [ -f "${HOME}/.ssh/aetherial_mc_ed25519" ]; then
      CS_KEY="~/.ssh/aetherial_mc_ed25519"
    fi
    if [ -n "${CS_KEY}" ] && [ -n "${PUB_IP}" ]; then
      echo ""
      echo ">>> 偵測到 Cloud Shell 專用 SSH 金鑰（${CS_KEY}），後續管理指令如下："
      echo "  1. 查看首次自動安裝進度："
      echo "     ssh -i ${CS_KEY} ubuntu@${PUB_IP} 'sudo tail -f /var/log/aetherial-cloud-init.log'"
      echo "  2. 進入 Minecraft 伺服器主控台（離開按 Ctrl+B 放開再按 D）："
      echo "     ssh -t -i ${CS_KEY} ubuntu@${PUB_IP} 'mc-console'"
      echo "  3. 一般 SSH 登入："
      echo "     ssh -i ${CS_KEY} ubuntu@${PUB_IP}"
    fi
    rm -f tfapply.log
    exit 0
  fi

  if grep -Eqi 'Out of host capacity|OutOfHostCapacity|TooManyRequests|HTTP 429|status code: 429|InternalError|status code: 500|status code: 502|status code: 503' tfapply.log; then
    if [ "${MAX_RETRIES}" -gt 0 ] && [ "${ATTEMPT}" -ge "${MAX_RETRIES}" ]; then
      echo "已達最大重試次數 (${MAX_RETRIES})，停止重試。" >&2
      exit 1
    fi
    echo ">>> 目前該區缺貨或遭遇暫時性限制，等待 ${RETRY_INTERVAL} 秒後重試（Ctrl+C 可中止）..."
    sleep "${RETRY_INTERVAL}"
  else
    echo "" >&2
    echo ">>> 偵測到非缺貨錯誤（例如認證錯誤、Always Free 防呆攔截或語法問題），已停止重試！請檢查上方訊息與 tfapply.log。" >&2
    exit "${RC}"
  fi
done
