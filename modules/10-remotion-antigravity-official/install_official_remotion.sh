#!/usr/bin/env bash
# Install official Remotion plugin & agent skills for Google Antigravity
set -euo pipefail

echo "==> 1. Installing official Remotion plugin for Google Antigravity..."
if command -v agy >/dev/null 2>&1; then
  agy plugin install https://github.com/remotion-dev/antigravity-plugin
  echo "==> Installed plugins:"
  agy plugin list
else
  echo "[WARN] 'agy' CLI not found in PATH. Install manually inside Antigravity CLI:"
  echo "  agy plugin install https://github.com/remotion-dev/antigravity-plugin"
fi

echo "==> 2. Adding official Remotion Agent Skills (remotion-dev/skills)..."
if command -v npx >/dev/null 2>&1; then
  if [ -f "package.json" ] && grep -q '"remotion"' package.json; then
    npx remotion skills add || npx skills add remotion-dev/skills
  else
    echo "[INFO] Run this inside your Remotion project folder:"
    echo "  npx create-video@latest --skills"
    echo "  # or inside an existing Remotion project:"
    echo "  npx remotion skills add"
  fi
fi

echo "✅ Official Remotion + Antigravity base setup complete."
