#!/usr/bin/env bash
set -euo pipefail

PACK_VERSION="${PACK_VERSION:-1.2.0}"
SERVER_PACK_URL="${SERVER_PACK_URL:-https://github.com/yoyobreaker/aetherial-realms-modpack/raw/refs/tags/v${PACK_VERSION}/dist/AetherialRealms-${PACK_VERSION}-ServerPack-Tools.zip}"
MEMORY_MIN="${MEMORY_MIN:-4G}"
MEMORY_MAX="${MEMORY_MAX:-8G}"
ONLINE_MODE="${ONLINE_MODE:-true}"
VIEW_DISTANCE="${VIEW_DISTANCE:-10}"
SIMULATION_DISTANCE="${SIMULATION_DISTANCE:-8}"
MAX_PLAYERS="${MAX_PLAYERS:-10}"
MOTD="${MOTD:-Aetherial Realms v${PACK_VERSION} | MC 1.21.1 NeoForge}"
VOICE_HOST="${VOICE_HOST:-}"
VOICE_PORT="${VOICE_PORT:-24454}"

if [ "${EULA:-FALSE}" != "TRUE" ] && [ "${EULA:-false}" != "true" ]; then
  echo "錯誤：必須先設定環境變數 EULA=TRUE（代表同意 Minecraft EULA：https://aka.ms/MinecraftEULA）才能啟動伺服器！" >&2
  exit 1
fi

cd /data

INSTALLED_VER=""
if [ -f ".installed_version" ]; then
  INSTALLED_VER="$(cat .installed_version)"
fi

if [ "${INSTALLED_VER}" != "${PACK_VERSION}" ] || [ ! -f "download_server_mods.sh" ]; then
  echo ">>> 正在部署 Aetherial Realms v${PACK_VERSION} 伺服端工具包..."
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "${TMP_DIR}"' EXIT

  if [ -d "/server-pack-local" ] && [ -f "/server-pack-local/download_server_mods.sh" ]; then
    echo ">>> 偵測到本地掛載 /server-pack-local，直接複製..."
    cp -a /server-pack-local/. "${TMP_DIR}/"
  else
    echo ">>> 從 GitHub 下載 ServerPack-Tools.zip：${SERVER_PACK_URL}"
    curl -fSL --retry 3 -o "${TMP_DIR}/server-pack.zip" "${SERVER_PACK_URL}"
    unzip -qo "${TMP_DIR}/server-pack.zip" -d "${TMP_DIR}/extracted"
    rm -f "${TMP_DIR}/server-pack.zip"
    cp -a "${TMP_DIR}/extracted/." "${TMP_DIR}/"
    rm -rf "${TMP_DIR}/extracted"
  fi

  # 保留既有世界、白名單、OP、server.properties 與 voicechat 設定
  cp -f "${TMP_DIR}/download_server_mods.sh" /data/download_server_mods.sh
  chmod +x /data/download_server_mods.sh
  for meta in server_mods.json server_mods.txt README_SERVER.md; do
    if [ -f "${TMP_DIR}/${meta}" ]; then
      cp -f "${TMP_DIR}/${meta}" "/data/${meta}"
    fi
  done

  if [ -d "${TMP_DIR}/config/heracles" ]; then
    mkdir -p /data/config
    rm -rf /data/config/heracles
    cp -a "${TMP_DIR}/config/heracles" /data/config/heracles
    echo ">>> 已部署 config/heracles/ 任務書（8 大章節・134 任務）"
  fi

  rm -rf "${TMP_DIR}"
  trap - EXIT
  echo "${PACK_VERSION}" > .installed_version
fi

echo ">>> 執行 download_server_mods.sh（安裝 NeoForge 與校驗伺服端模組）..."
bash ./download_server_mods.sh

echo "eula=true" > eula.txt

cat > user_jvm_args.txt << EOF
-Xms${MEMORY_MIN}
-Xmx${MEMORY_MAX}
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

if [ ! -f "server.properties" ]; then
  cat > server.properties << EOF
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
  echo ">>> 已產生預設 server.properties（已開啟 allow-flight 以支援 JetPack / 鞘翅 / 天境）"
fi

if [ -n "${VOICE_HOST}" ]; then
  mkdir -p /data/config/voicechat
  VC_PROPS="/data/config/voicechat/voicechat-server.properties"
  if [ -f "${VC_PROPS}" ]; then
    if grep -q "^voice_host=" "${VC_PROPS}"; then
      sed -i "s|^voice_host=.*|voice_host=${VOICE_HOST}|" "${VC_PROPS}"
    else
      echo "voice_host=${VOICE_HOST}" >> "${VC_PROPS}"
    fi
    if grep -q "^port=" "${VC_PROPS}"; then
      sed -i "s|^port=.*|port=${VOICE_PORT}|" "${VC_PROPS}"
    else
      echo "port=${VOICE_PORT}" >> "${VC_PROPS}"
    fi
  else
    cat > "${VC_PROPS}" << EOF
port=${VOICE_PORT}
voice_host=${VOICE_HOST}
EOF
  fi
  echo ">>> 已設定 Simple Voice Chat：voice_host=${VOICE_HOST}, port=${VOICE_PORT}"
fi

echo ">>> 啟動 Aetherial Realms v${PACK_VERSION} 伺服器（記憶體 ${MEMORY_MIN} ~ ${MEMORY_MAX}）..."
# 直接 exec java（而不經 run.sh 子行程），讓 PID 1 能直接收到 docker stop 的 SIGTERM 觸發安全存檔關閉！
UNIX_ARGS="$(ls -1 libraries/net/neoforged/neoforge/*/unix_args.txt 2>/dev/null | tail -n 1 || true)"
if [ -n "${UNIX_ARGS}" ] && [ -f "${UNIX_ARGS}" ]; then
  exec java @user_jvm_args.txt "@${UNIX_ARGS}" nogui
fi
exec ./run.sh nogui
