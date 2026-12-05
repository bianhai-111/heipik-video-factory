#!/usr/bin/env bash
# VideoFactory v3.0 · Generic Cloud Render Burst VM Provisioner (Ubuntu 24.04 · 8 vCPU / 32 GB RAM)
# Installs Node.js 24, FFmpeg, Chromium headless deps for Remotion, CJK + English studio fonts
# (with seamless macOS PingFang/SF Pro -> Noto CJK/Inter fontconfig aliasing),
# and a 15-minute idle auto-shutdown systemd watchdog to prevent runaway billing!
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive

echo "=== [1/6] System update & core CLI tools (rsync, ffmpeg, zstd, python3) ==="
sudo apt-get update -qq
sudo apt-get install -y -qq \
  curl ca-certificates gnupg lsb-release \
  rsync zstd ffmpeg python3 python3-pip git unzip xz-utils \
  fontconfig jq bc

echo "=== [2/6] Install Node.js 24.x ==="
if ! command -v node >/dev/null 2>&1 || [[ "$(node -v)" != v24.* ]]; then
  curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash - >/dev/null
  sudo apt-get install -y -qq nodejs
fi
echo "Node: $(node -v) | npm: $(npm -v)"

echo "=== [3/6] Install Chromium Headless Shell runtime libraries ==="
PKGS=(
  libnss3 libnspr4 libdbus-1-3 libatk1.0-0t64 libatk-bridge2.0-0t64
  libcups2t64 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1
  libxfixes3 libxrandr2 libgbm1 libasound2t64 libpango-1.0-0
  libcairo2 libxshmfence1 libglib2.0-0t64 libgl1 libegl1 libopengl0
  libxi6 libxxf86vm1 libxcursor1 libxinerama1 libxrender1 libsm6 libice6
  libx11-6 libxext6 libvulkan1 mesa-vulkan-drivers libglu1-mesa
)
for p in "${PKGS[@]}"; do
  sudo apt-get install -y -qq "$p" 2>/dev/null || true
done

echo "=== [4/6] Install Studio CJK + English + Serif + Mono + Emoji Fonts ==="
sudo apt-get install -y -qq \
  fonts-noto-cjk fonts-noto-cjk-extra fonts-noto-color-emoji \
  fonts-liberation2 fonts-dejavu fonts-ebgaramond fonts-inter 2>/dev/null || \
sudo apt-get install -y -qq \
  fonts-noto-cjk fonts-noto-color-emoji fonts-liberation2 fonts-dejavu

sudo tee /etc/fonts/local.conf >/dev/null <<'EOF'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <!-- Seamlessly map macOS UI/CJK fonts to Noto Sans/Serif CJK & Inter on Linux -->
  <alias><family>PingFang SC</family><prefer><family>Noto Sans CJK SC</family><family>Inter</family></prefer></alias>
  <alias><family>Hiragino Sans GB</family><prefer><family>Noto Sans CJK SC</family></prefer></alias>
  <alias><family>SF Pro Display</family><prefer><family>Inter</family><family>Noto Sans CJK SC</family></prefer></alias>
  <alias><family>SF Pro Text</family><prefer><family>Inter</family><family>Noto Sans CJK SC</family></prefer></alias>
  <alias><family>-apple-system</family><prefer><family>Inter</family><family>Noto Sans CJK SC</family></prefer></alias>
  <alias><family>Songti SC</family><prefer><family>Noto Serif CJK SC</family></prefer></alias>
  <alias><family>Georgia</family><prefer><family>EB Garamond</family><family>Liberation Serif</family><family>Noto Serif CJK SC</family></prefer></alias>
  <alias><family>SF Mono</family><prefer><family>DejaVu Sans Mono</family></prefer></alias>
  <alias><family>Menlo</family><prefer><family>DejaVu Sans Mono</family></prefer></alias>
</fontconfig>
EOF
sudo fc-cache -f
echo "Font check PingFang SC -> $(fc-match 'PingFang SC')"

echo "=== [5/6] Create isolated workspace & job lock directory ==="
sudo mkdir -p /work/video-factory/project /work/video-factory/out /tmp/cloud_render_locks
sudo chown -R "$(whoami):$(whoami)" /work /tmp/cloud_render_locks
chmod 1777 /tmp/cloud_render_locks

echo "=== [6/6] Install 15-minute Idle Auto-Shutdown Watchdog (systemd timer) ==="
sudo tee /usr/local/bin/vf-idle-watchdog.sh >/dev/null <<'EOF'
#!/usr/bin/env bash
# Auto-poweroff VM if idle (no active render jobs/processes) for >= 15 consecutive minutes.
set -euo pipefail
STATE_FILE="/run/vf_idle_minutes"
LOCK_DIR="/tmp/cloud_render_locks"
LOG_FILE="/var/log/vf-idle-watchdog.log"
MAX_IDLE_MIN=15

# Safe 10-minute boot grace period
UPTIME_SEC=$(awk '{print int($1)}' /proc/uptime)
if [ "$UPTIME_SEC" -lt 600 ]; then
  echo 0 > "$STATE_FILE"
  exit 0
fi

# Expire orphaned locks older than 4 hours
if [ -d "$LOCK_DIR" ]; then
  find "$LOCK_DIR" -maxdepth 1 -name "*.lock" -mmin +240 -delete 2>/dev/null || true
fi

FRESH_LOCKS=$(find "$LOCK_DIR" -maxdepth 1 -name "*.lock" -mmin -3 2>/dev/null | wc -l | tr -d ' ')
ACTIVE_PROCS=$(pgrep -f "[r]emotion|[c]hrome-headless-shell|[f]fmpeg|[b]lender|[r]sync|[n]pm|[a]pt-get|[d]pkg" 2>/dev/null | wc -l | tr -d ' ')
LOAD_BUSY=$(awk '{print ($1 > 0.60) ? 1 : 0}' /proc/loadavg)

if [ "$FRESH_LOCKS" -gt 0 ] || [ "$ACTIVE_PROCS" -gt 0 ] || [ "$LOAD_BUSY" -eq 1 ]; then
  echo 0 > "$STATE_FILE"
  exit 0
fi

PREV=$(cat "$STATE_FILE" 2>/dev/null || echo 0)
CUR=$((PREV + 1))
echo "$CUR" > "$STATE_FILE"
echo "[$(date -Is)] idle=${CUR}/${MAX_IDLE_MIN}m (fresh_locks=$FRESH_LOCKS procs=$ACTIVE_PROCS load=$(cut -d' ' -f1 /proc/loadavg))" >> "$LOG_FILE"

if [ "$CUR" -ge "$MAX_IDLE_MIN" ]; then
  echo "[$(date -Is)] REACHED ${MAX_IDLE_MIN}m IDLE -> CLEARING ORPHAN LOCKS & POWEROFF!" >> "$LOG_FILE"
  rm -f "$LOCK_DIR"/*.lock 2>/dev/null || true
  /sbin/poweroff
fi
EOF
sudo chmod +x /usr/local/bin/vf-idle-watchdog.sh

sudo tee /etc/systemd/system/vf-idle-watchdog.service >/dev/null <<'EOF'
[Unit]
Description=VideoFactory Cloud Render Idle Auto-Shutdown Watchdog

[Service]
Type=oneshot
ExecStart=/usr/local/bin/vf-idle-watchdog.sh
EOF

sudo tee /etc/systemd/system/vf-idle-watchdog.timer >/dev/null <<'EOF'
[Unit]
Description=Run VideoFactory Idle Auto-Shutdown Check Every Minute

[Timer]
OnBootSec=2min
OnUnitActiveSec=1min
Unit=vf-idle-watchdog.service

[Install]
WantedBy=timers.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now vf-idle-watchdog.timer

echo "=== PROVISIONING COMPLETE! ==="
systemctl is-active vf-idle-watchdog.timer
df -h /
free -h
