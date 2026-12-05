#!/usr/bin/env bash
# VideoFactory 外部持久化浏览器后台静默启动与保活脚本
# 作用：通过 macOS LaunchServices (open -g -n -a) 在后台静默启动独立 Chrome（PPID=1），
#      1) 与 AI IDE / MCP 生命周期完全解耦 —— 关闭或重启 IDE 绝不关闭该浏览器；
#      2) 强制 `-g` 后台启动 —— 绝不抢占你当前工作窗口的前台焦点！
# 端口：http://127.0.0.1:9322 （专属端口，避开系统默认 9222 冲突）
# 配置：保留 --password-store=basic --use-mock-keychain 以保持独立 profile 登录态持久化

set -euo pipefail

PORT="${VIDEO_FACTORY_CHROME_PORT:-${HEIPIK_CHROME_PORT:-9322}}"
PROFILE_DIR="${CHROME_OPS_PROFILE_DIR:-$HOME/.video-factory-chrome-profile}"
CHROME_APP="${CHROME_APP_PATH:-/Applications/Google Chrome Beta.app}"
START_URL="${1:-https://flow.google.com/}"

if curl -sf "http://127.0.0.1:${PORT}/json/version" >/dev/null 2>&1; then
  echo "[OK] VideoFactory 独立发布浏览器已在 http://127.0.0.1:${PORT} 运行中"
  curl -sf "http://127.0.0.1:${PORT}/json/version"
  exit 0
fi

if [ ! -d "${CHROME_APP}" ]; then
  echo "[ERROR] 未找到 ${CHROME_APP}" >&2
  exit 1
fi

# 检查是否有旧的 pipe 模式（未开放调试端口）占着同一个 profile 锁
OLD_PIDS=$(pgrep -f "Google Chrome Beta.*--user-data-dir=${PROFILE_DIR}" || true)
if [ -n "${OLD_PIDS}" ]; then
  echo "[INFO] 检测到旧版进程占用 ${PROFILE_DIR} 且未监听 ${PORT}，正在平滑关闭后以独立持久模式重启..."
  kill -TERM ${OLD_PIDS} 2>/dev/null || true
  for _ in $(seq 1 20); do
    if ! pgrep -f "Google Chrome Beta.*--user-data-dir=${PROFILE_DIR}" >/dev/null 2>&1; then
      break
    fi
    sleep 0.25
  done
fi

mkdir -p "${PROFILE_DIR}"

# 通过 macOS open -g -n -a 后台静默拉起：父进程归属 launchd (PID 1) 且绝不抢占桌面焦点！
open -g -n -a "${CHROME_APP}" --args \
  --remote-debugging-port="${PORT}" \
  --user-data-dir="${PROFILE_DIR}" \
  --password-store=basic \
  --use-mock-keychain \
  --no-first-run \
  --no-default-browser-check \
  --hide-crash-restore-bubble \
  --window-size=1440,900 \
  "${START_URL}"

for i in $(seq 1 40); do
  if curl -sf "http://127.0.0.1:${PORT}/json/version" >/dev/null 2>&1; then
    echo "[OK] VideoFactory 独立持久化发布浏览器已启动（PPID=1，不随反重力关闭）：http://127.0.0.1:${PORT}"
    curl -sf "http://127.0.0.1:${PORT}/json/version"
    exit 0
  fi
  sleep 0.25
done

echo "[ERROR] 等待 http://127.0.0.1:${PORT} 超时，请检查 Chrome Beta 窗口状态" >&2
exit 1
