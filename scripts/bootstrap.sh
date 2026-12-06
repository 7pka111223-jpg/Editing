#!/usr/bin/env bash
# Install the video-editing toolkit for this repository. Safe to run repeatedly.
#
#   scripts/bootstrap.sh            clone every repo in tools/repos.tsv into vendor/<name> at its
#                                   pinned commit, and install the rea-video CLI into vendor/.venvs
#   scripts/bootstrap.sh --global   also link this repo's agent skills into ~/.claude/skills so they
#                                   work in every project on this machine (skips names already there)
#
# The heavy ML tools (RobustVideoMatting, MMAudio, ACE-Step) are cloned but NOT installed:
# they need a GPU and multi-GB weights. PLAYBOOK.md gives the exact install commands for each.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENDOR="$ROOT/vendor"
GLOBAL=0
for a in "$@"; do
  case "$a" in
    --global) GLOBAL=1 ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done

mkdir -p "$VENDOR"
failed=0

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
    if { python3 -m venv "$REA_VENV" \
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

# 3. Optional: make the repo's skills global on this machine.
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
