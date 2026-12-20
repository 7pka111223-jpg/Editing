#!/bin/bash
# SessionStart: make sure the pinned video toolkit is in vendor/ and its CLIs (rea-video, yt-dlp, agent-reach,
# raea) are on PATH. Idempotent: when every repo is already at its pin and the CLIs are installed, it does nothing.
set -euo pipefail
cd "${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"

# In cloud sessions also install raea (+ software Vulkan); on your own machine use its installer or app.
if [ "${CLAUDE_CODE_REMOTE:-}" = "true" ]; then
  scripts/bootstrap.sh --with-raea >&2
else
  scripts/bootstrap.sh >&2
fi

if [ -n "${CLAUDE_ENV_FILE:-}" ]; then
  p="$HOME/.local/bin"
  for t in rea-video yt-dlp agent-reach; do
    [ -x "vendor/.venvs/$t/bin/$t" ] && p="$PWD/vendor/.venvs/$t/bin:$p"
  done
  echo "export PATH=\"$p:\$PATH\"" >> "$CLAUDE_ENV_FILE"
fi
