#!/usr/bin/env bash
# Clone/update 8 commercial-safe MIT / Apache-2.0 Remotion motion libraries and rebuild local catalog
set -euo pipefail

WAREHOUSE="$(cd "$(dirname "$0")" && pwd)"
SRC="$WAREHOUSE/sources"
mkdir -p "$SRC"

sync_repo() {
  local repo="$1"
  local name="$2"
  if [ -d "$SRC/$name/.git" ]; then
    echo "Updating $name ..."
    git -C "$SRC/$name" pull --ff-only --depth 1 || true
  else
    echo "Cloning $repo -> $name ..."
    git clone --depth 1 "https://github.com/$repo.git" "$SRC/$name"
  fi
}

sync_repo "Remocn/remocn" "remocn"
sync_repo "lifeprompt-team/remotion-scenes" "remotion-scenes"
sync_repo "av/remotion-bits" "remotion-bits"
sync_repo "yihui-dev/skillry-skills" "skillry-skills"
sync_repo "Vincentwei1021/video-shotcraft" "video-shotcraft"
sync_repo "iart-ai/motion-skills" "iart-motion-skills"
sync_repo "iart-ai/motion-design-skills" "iart-motion-design-skills"
sync_repo "haidrrrry/claude-remotion-skill" "claude-remotion-skill"

python3 "$WAREHOUSE/build_catalog.py"
echo "✅ Commercial-safe motion warehouse synced & indexed!"
