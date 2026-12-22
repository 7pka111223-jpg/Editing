#!/usr/bin/env bash
# Install the video-editing toolkit for this repository. Safe to run repeatedly.
#
#   scripts/bootstrap.sh            clone every repo in tools/repos.tsv into vendor/<name> at its
#                                   pinned commit, and install the rea-video CLI into vendor/.venvs
#   scripts/bootstrap.sh --with-raea  also install the raea CLI (version in tools/raea-version) into ~/.raea,
#                                   checksum-verified from GitHub Releases; on a Linux box with no Vulkan
#                                   driver and root, also apt-install Mesa's software Vulkan (lavapipe)
#   scripts/bootstrap.sh --global   also link this repo's agent skills into ~/.claude/skills so they
#                                   work in every project on this machine (skips names already there)
#
# The heavy ML tools (RobustVideoMatting, MMAudio, ACE-Step) are cloned but NOT installed:
# they need a GPU and multi-GB weights. PLAYBOOK.md gives the exact install commands for each.
set -euo pipefail

# macOS has no sha256sum; shasum -a 256 prints and checks the same format.
command -v sha256sum >/dev/null || sha256sum() {
  if [ "${1:-}" = --check ] && [ "${2:-}" = --status ]; then shift 2; shasum -a 256 -c -s "$@"; else shasum -a 256 "$@"; fi
}
# Interpreter for the venvs: $PYTHON, else the first of python3.12 / python3 / python that is >= 3.10
# (macOS's system python3 is 3.9; Git Bash on Windows usually only has `python`).
if [ -z "${PYTHON:-}" ]; then
  PYTHON=python3
  for c in python3.12 python3 python; do
    if "$c" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then PYTHON=$c; break; fi
  done
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENDOR="$ROOT/vendor"
GLOBAL=0
WITH_RAEA=0
for a in "$@"; do
  case "$a" in
    --global) GLOBAL=1 ;;
    --with-raea) WITH_RAEA=1 ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done

mkdir -p "$VENDOR"
failed=0
if ! "$PYTHON" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
  echo "[bootstrap] $PYTHON is missing or older than 3.10, the CLI installs below will likely fail. On macOS: brew install python@3.12 (or set PYTHON=...)" >&2
  failed=1
fi

# 1. Clone or move each repo to its pinned commit (shallow fetch of exactly that commit).
while IFS=$'\t' read -r name url commit _role; do
  case "$name" in ''|\#*) continue ;; esac
  dir="$VENDOR/$name"
  if [ -d "$dir/.git" ] && [ "$(git -C "$dir" rev-parse HEAD 2>/dev/null)" = "$commit" ]; then
    continue
  fi
  echo "[bootstrap] $name @ ${commit:0:7}"
  if [ ! -d "$dir/.git" ]; then
    rm -rf "$dir"
    git init -q "$dir"
    git -C "$dir" remote add origin "$url"
  fi
  git -C "$dir" config core.longpaths true 2>/dev/null || true
  if git -C "$dir" fetch -q --depth 1 origin "$commit" && git -C "$dir" checkout -q --force FETCH_HEAD; then
    :
  else
    echo "[bootstrap] FAILED to fetch $name ($url @ $commit)" >&2
    failed=1
  fi
done < "$ROOT/tools/repos.tsv"

# 2. rea-video CLI (CPU only, light): its own venv, editable so the pin is what runs.
REA_VENV="$VENDOR/.venvs/rea-video"
REA_SRC="$VENDOR/rea-video"
if [ -f "$REA_SRC/pyproject.toml" ]; then
  stamp="$REA_VENV/.installed.sha256"
  if ! sha256sum --check --status "$stamp" 2>/dev/null || [ ! -x "$REA_VENV/bin/rea-video" ]; then
    rm -f "$stamp"
    echo "[bootstrap] installing rea-video CLI into vendor/.venvs/rea-video"
    log="$VENDOR/.venvs/rea-video-install.log"
    mkdir -p "$VENDOR/.venvs"
    if { "$PYTHON" -m venv "$REA_VENV" \
         && "$REA_VENV/bin/python" -m pip install -q --upgrade pip \
         && "$REA_VENV/bin/python" -m pip install -q -e "$REA_SRC"; } >"$log" 2>&1; then
      sha256sum "$REA_SRC/pyproject.toml" "$ROOT/tools/repos.tsv" > "$stamp"
    else
      tail -20 "$log" >&2
      echo "[bootstrap] FAILED to install rea-video (full log: $log)" >&2
      failed=1
    fi
  fi
fi

# 2b. yt-dlp CLI (light, pure Python): its own venv, editable so the pin is what runs.
YTDLP_VENV="$VENDOR/.venvs/yt-dlp"
YTDLP_SRC="$VENDOR/yt-dlp"
if [ -f "$YTDLP_SRC/pyproject.toml" ]; then
  stamp="$YTDLP_VENV/.installed.sha256"
  if ! sha256sum --check --status "$stamp" 2>/dev/null || [ ! -x "$YTDLP_VENV/bin/yt-dlp" ]; then
    rm -f "$stamp"
    echo "[bootstrap] installing yt-dlp CLI into vendor/.venvs/yt-dlp"
    log="$VENDOR/.venvs/yt-dlp-install.log"
    mkdir -p "$VENDOR/.venvs"
    if { "$PYTHON" -m venv "$YTDLP_VENV" \
         && "$YTDLP_VENV/bin/python" -m pip install -q --upgrade pip \
         && "$YTDLP_VENV/bin/python" -m pip install -q -e "$YTDLP_SRC[default]"; } >"$log" 2>&1; then
      sha256sum "$YTDLP_SRC/pyproject.toml" "$ROOT/tools/repos.tsv" > "$stamp"
    else
      tail -20 "$log" >&2
      echo "[bootstrap] FAILED to install yt-dlp (full log: $log)" >&2
      failed=1
    fi
  fi
fi

# 2c. Agent-Reach CLI (light, pure Python): its own venv, editable so the pin is what runs.
AR_VENV="$VENDOR/.venvs/agent-reach"
AR_SRC="$VENDOR/Agent-Reach"
if [ -f "$AR_SRC/pyproject.toml" ]; then
  stamp="$AR_VENV/.installed.sha256"
  if ! sha256sum --check --status "$stamp" 2>/dev/null || [ ! -x "$AR_VENV/bin/agent-reach" ]; then
    rm -f "$stamp"
    echo "[bootstrap] installing Agent-Reach CLI into vendor/.venvs/agent-reach"
    log="$VENDOR/.venvs/agent-reach-install.log"
    mkdir -p "$VENDOR/.venvs"
    if { "$PYTHON" -m venv "$AR_VENV" \
         && "$AR_VENV/bin/python" -m pip install -q --upgrade pip \
         && "$AR_VENV/bin/python" -m pip install -q -e "$AR_SRC"; } >"$log" 2>&1; then
      sha256sum "$AR_SRC/pyproject.toml" "$ROOT/tools/repos.tsv" > "$stamp"
    else
      tail -20 "$log" >&2
      echo "[bootstrap] FAILED to install Agent-Reach (full log: $log)" >&2
      failed=1
    fi
  fi
fi

# 3. rea-video's face model: its built-in URL is a github.com/.../raw/ link, which some proxies refuse;
#    the same pinned file is served by media.githubusercontent.com.
FACE_DIR="${REA_VIDEO_MODELS:-$HOME/.cache/rea-video/models}"
FACE="$FACE_DIR/face_detection_yunet_2023mar.onnx"
if [ ! -s "$FACE" ]; then
  mkdir -p "$FACE_DIR"
  if curl -fsSL --max-time 120 -o "$FACE.part" \
     "https://media.githubusercontent.com/media/opencv/opencv_zoo/f12e12798e8314f7c074a6656816c048dcc95b7a/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"; then
    mv "$FACE.part" "$FACE"
  else
    rm -f "$FACE.part"; echo "[bootstrap] face model not fetched (rea-video falls back to Haar)" >&2
  fi
fi

# 4. Optional: raea CLI, the same steps as raea.io/install but pinned and without running a remote script.
if [ "$WITH_RAEA" = 1 ] && [ "$(uname -s)/$(uname -m)" = Linux/x86_64 ]; then
  RV="$(tr -d ' \n' < "$ROOT/tools/raea-version")"
  if [ "$("$HOME/.raea/bin/raea" --version 2>/dev/null)" != "$RV" ]; then
    echo "[bootstrap] installing raea $RV into ~/.raea"
    t="$(mktemp -d)"; a="raea-$RV-linux-x86_64.tar.gz"
    u="https://github.com/shinyobjectz/raea/releases/download/v$RV/$a"
    if curl -fsSL "$u" -o "$t/$a" && curl -fsSL "$u.sha256" -o "$t/$a.sha256" \
       && (cd "$t" && sha256sum -c "$a.sha256" >/dev/null) && tar -xzf "$t/$a" -C "$t"; then
      mkdir -p "$HOME/.raea" "$HOME/.local/bin"
      rm -rf "$HOME/.raea/bin" "$HOME/.raea/share"
      mv "$t/raea/bin" "$t/raea/share" "$HOME/.raea/"
      ln -sf "$HOME/.raea/bin/raea" "$HOME/.local/bin/raea"
    else
      echo "[bootstrap] FAILED to install raea $RV" >&2; failed=1
    fi
    rm -rf "$t"
  fi
  # No GPU driver: Mesa's lavapipe renders Vulkan on the CPU (raea measured ~36 ms/frame at 720p).
  if [ ! -e /usr/share/vulkan/icd.d/lvp_icd.json ] && [ ! -e /dev/nvidia0 ] && [ "$(id -u)" = 0 ] && command -v apt-get >/dev/null; then
    echo "[bootstrap] installing Mesa software Vulkan (no GPU found)"
    (apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq mesa-vulkan-drivers libvulkan1) >/dev/null 2>&1 \
      || { echo "[bootstrap] FAILED to install mesa-vulkan-drivers" >&2; failed=1; }
  fi
fi

# 5. Optional: make the repo's skills global on this machine.
if [ "$GLOBAL" = 1 ]; then
  mkdir -p "$HOME/.claude/skills"
  for s in "$ROOT"/.claude/skills/*/; do
    n="$(basename "$s")"
    t="$HOME/.claude/skills/$n"
    if [ -L "$t" ]; then ln -sfn "${s%/}" "$t"
    elif [ -e "$t" ]; then echo "[bootstrap] skip global skill $n: $t already exists"
    else ln -s "${s%/}" "$t"; echo "[bootstrap] linked ~/.claude/skills/$n"
    fi
  done
fi

exit "$failed"
