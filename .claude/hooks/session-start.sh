#!/bin/bash
# SessionStart: make sure the pinned video toolkit is in vendor/ and the rea-video CLI is on PATH.
# Idempotent: when every repo is already at its pin and rea-video is installed, it does nothing.
set -euo pipefail
cd "${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"

scripts/bootstrap.sh >&2

if [ -n "${CLAUDE_ENV_FILE:-}" ] && [ -x vendor/.venvs/rea-video/bin/rea-video ]; then
  echo "export PATH=\"$PWD/vendor/.venvs/rea-video/bin:\$PATH\"" >> "$CLAUDE_ENV_FILE"
fi
