#!/usr/bin/env bash
set -euo pipefail

# Aetherial Realms v1.2.1 — Ubuntu 22.04 / 24.04 一鍵部署腳本
# 支援 x86_64 與 Oracle Cloud Always Free Ampere ARM64 (2 OCPU / 12GB RAM Always Free)

PACK_VERSION="${PACK_VERSION:-1.2.1}"
INSTALL_DIR="${INSTALL_DIR:-/opt/aetherial-realms}"
SERVICE_NAME="aetherial-realms"
SERVER_USER="${SERVER_USER:-minecraft}"
SERVER_PACK_URL="https://github.com/yoyobreaker/aetherial-realms-modpack/raw/refs/tags/v${PACK_VERSION}/dist/AetherialRealms-${PACK_VERSION}-ServerPack-Tools.zip"
ONLINE_MODE="${ONLINE_MODE:-true}"
VIEW_DISTANCE="${VIEW_DISTANCE:-10}"
SIMULATION_DISTANCE="${SIMULATION_DISTANCE:-8}"
MAX_PLAYERS="${MAX_PLAYERS:-10}"
MOTD="${MOTD:-Aetherial Realms v${PACK_VERSION} | MC 1.21.1 NeoForge}"

if [ "$(id -u)" -ne 0 ]; then
  echo "請使用 root 或 sudo 執行此腳本：sudo bash $0" >&2
  exit 1
fi

export DEBIAN_FRONTEND=noninteractive
echo ">>> [1/6] 安裝必要套件（Java 21、curl、unzip、tmux、cron）..."
apt-get -o DPkg::Lock::Timeout=120 update -y
apt-get -o DPkg::Lock::Timeout=120 install -y --no-install-recommends openjdk-21-jre-headless curl unzip tmux cron ca-certificates

if ! id -u "${SERVER_USER}" >/dev/null 2>&1; then
  useradd -r -m -d "${INSTALL_DIR}" -s /bin/bash "${SERVER_USER}"
fi
mkdir -p "${INSTALL_DIR}" "${INSTALL_DIR}/backups"

echo ">>> [2/6] 下載 Aetherial Realms v${PACK_VERSION} 伺服端工具包..."
TMP_ZIP="$(mktemp --suffix=.zip)"
curl -fSL --retry 3 -o "${TMP_ZIP}" "${SERVER_PACK_URL}"
unzip -oq "${TMP_ZIP}" -d "${INSTALL_DIR}"
rm -f "${TMP_ZIP}"
chmod +x "${INSTALL_DIR}/download_server_mods.sh"
chown -R "${SERVER_USER}:${SERVER_USER}" "${INSTALL_DIR}"

echo ">>> [3/6] 安裝 NeoForge 21.1.269 並下載校驗全部伺服端模組..."
su -s /bin/bash "${SERVER_USER}" -c "cd '${INSTALL_DIR}' && bash ./download_server_mods.sh"

echo "eula=true" > "${INSTALL_DIR}/eula.txt"

# 依據主機總記憶體自動調整 JVM 配置
TOTAL_MEM_GB=$(awk '/MemTotal/ {printf "%d", $2/1024/1024}' /proc/meminfo)
if [ "${TOTAL_MEM_GB}" -ge 16 ]; then
  MEM_MIN="6G"
  MEM_MAX="12G"
elif [ "${TOTAL_MEM_GB}" -ge 10 ]; then
  MEM_MIN="4G"
  MEM_MAX="8G"
elif [ "${TOTAL_MEM_GB}" -ge 7 ]; then
  MEM_MIN="4G"
  MEM_MAX="6G"
else
  MEM_MIN="2G"
  MEM_MAX="4G"
fi
echo ">>> 偵測到系統記憶體約 ${TOTAL_MEM_GB} GB，設定 JVM 為 ${MEM_MIN} ~ ${MEM_MAX}"

cat > "${INSTALL_DIR}/user_jvm_args.txt" << EOF
-Xms${MEM_MIN}
-Xmx${MEM_MAX}
-XX:+UseG1GC
-XX:+ParallelRefProcEnabled
-XX:MaxGCPauseMillis=200
-XX:+UnlockExperimentalVMOptions
-XX:+DisableExplicitGC
-XX:+AlwaysPreTouch
-XX:G1NewSizePercent=30
-XX:G1MaxNewSizePercent=40
-XX:G1HeapRegionSize=8M
-XX:G1ReservePercent=20
-XX:G1HeapWastePercent=5
-XX:G1MixedGCCountTarget=4
-XX:InitiatingHeapOccupancyPercent=15
-XX:G1MixedGCLiveThresholdPercent=90
-XX:G1RSetUpdatingPauseTimePercent=5
-XX:SurvivorRatio=32
-XX:+PerfDisableSharedMem
-XX:MaxTenuringThreshold=1
EOF

if [ ! -f "${INSTALL_DIR}/server.properties" ]; then
  cat > "${INSTALL_DIR}/server.properties" << EOF
online-mode=${ONLINE_MODE}
view-distance=${VIEW_DISTANCE}
simulation-distance=${SIMULATION_DISTANCE}
max-players=${MAX_PLAYERS}
motd=${MOTD}
difficulty=normal
spawn-protection=0
allow-flight=true
max-tick-time=120000
level-name=world
enable-command-block=true
EOF
fi
chown -R "${SERVER_USER}:${SERVER_USER}" "${INSTALL_DIR}"

echo ">>> [4/6] 設定防火牆（TCP 25565 遊戲主埠 + UDP 24454 距離語音）..."
if command -v ufw >/dev/null 2>&1 && ufw status | grep -q "Status: active"; then
  ufw allow 25565/tcp comment "Minecraft Java" || true
  ufw allow 24454/udp comment "Simple Voice Chat" || true
fi
if command -v iptables >/dev/null 2>&1; then
  # Oracle Cloud Ubuntu 映像預設在 iptables 內擋住連接埠，需插入 ACCEPT 規則
  iptables -C INPUT -p tcp --dport 25565 -j ACCEPT 2>/dev/null || iptables -I INPUT 6 -p tcp --dport 25565 -j ACCEPT || iptables -A INPUT -p tcp --dport 25565 -j ACCEPT
  iptables -C INPUT -p udp --dport 24454 -j ACCEPT 2>/dev/null || iptables -I INPUT 6 -p udp --dport 24454 -j ACCEPT || iptables -A INPUT -p udp --dport 24454 -j ACCEPT
  if command -v netfilter-persistent >/dev/null 2>&1; then
    netfilter-persistent save || true
  fi
fi

echo ">>> [5/6] 建立 systemd 服務與每日自動備份..."
cat > "/etc/systemd/system/${SERVICE_NAME}.service" << EOF
[Unit]
Description=Aetherial Realms v${PACK_VERSION} Minecraft NeoForge Server
After=network.target

[Service]
Type=forking
User=${SERVER_USER}
WorkingDirectory=${INSTALL_DIR}
ExecStart=/usr/bin/tmux new-session -d -s ${SERVICE_NAME} 'bash ${INSTALL_DIR}/run.sh nogui'
ExecStop=/usr/bin/tmux send-keys -t ${SERVICE_NAME} "save-all" Enter
ExecStop=/bin/sleep 3
ExecStop=/usr/bin/tmux send-keys -t ${SERVICE_NAME} "stop" Enter
ExecStop=/bin/sh -c 'for i in \$(seq 1 60); do tmux has-session -t ${SERVICE_NAME} 2>/dev/null || exit 0; sleep 1; done; exit 0'
Restart=on-failure
RestartSec=15

[Install]
WantedBy=multi-user.target
EOF

cat > /usr/local/bin/mc-console << EOF
#!/usr/bin/env bash
exec sudo -u ${SERVER_USER} tmux attach -t ${SERVICE_NAME}
EOF
chmod +x /usr/local/bin/mc-console

cat > "${INSTALL_DIR}/backup_world.sh" << EOF
#!/usr/bin/env bash
set -euo pipefail
BACKUP_DIR="${INSTALL_DIR}/backups"
WORLD_DIR="${INSTALL_DIR}/world"
[ -d "\${WORLD_DIR}" ] || exit 0
STAMP="\$(date +%Y%m%d_%H%M%S)"
tar -czf "\${BACKUP_DIR}/world_\${STAMP}.tar.gz" -C "${INSTALL_DIR}" world
ls -1t "\${BACKUP_DIR}"/world_*.tar.gz | tail -n +8 | xargs -r rm -f
EOF
chmod +x "${INSTALL_DIR}/backup_world.sh"
chown "${SERVER_USER}:${SERVER_USER}" "${INSTALL_DIR}/backup_world.sh"

cat > "/etc/cron.d/${SERVICE_NAME}-backup" << EOF
0 5 * * * ${SERVER_USER} ${INSTALL_DIR}/backup_world.sh
EOF
chmod 644 "/etc/cron.d/${SERVICE_NAME}-backup"

echo ">>> [6/6] 啟動並設定開機自動啟動 ${SERVICE_NAME}.service..."
systemctl daemon-reload
systemctl enable --now "${SERVICE_NAME}.service"

echo ""
echo "================================================================"
echo " Aetherial Realms v${PACK_VERSION} 部署完成並已在背景啟動！"
echo "================================================================"
echo " - 查看主控台：mc-console（離開按 Ctrl+B 放開後按 D）"
echo " - 服務狀態  ：sudo systemctl status ${SERVICE_NAME}"
echo " - 重啟伺服器：sudo systemctl restart ${SERVICE_NAME}"
echo " - 停止伺服器：sudo systemctl stop ${SERVICE_NAME}"
echo " - 每日備份  ：每天 05:00 自動備份至 ${INSTALL_DIR}/backups/（保留 7 份）"
echo " - 雲端提醒  ：若使用 Oracle Cloud，別忘了在後台 VCN Ingress Rules"
echo "               同步放行 TCP 25565 與 UDP 24454！"
echo " - 預生成區塊：進入 mc-console 後建議執行："
echo "               chunky radius 2500"
echo "               chunky start"
echo "================================================================"
