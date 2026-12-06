#!/usr/bin/env bash
# Install the heavy ML tools on demand, each in its own venv under vendor/.venvs/. Safe to rerun.
#
#   scripts/install-ml.sh mmaudio    MMAudio (video -> synced sound), Python 3, ~3 min build
#   scripts/install-ml.sh acestep    ACE-Step 1.5 (music), Python 3.12 via uv, ~10 s
#   scripts/install-ml.sh all
#
# Picks the PyTorch build for the machine: CUDA wheels when `nvidia-smi` works, CPU-only wheels
# otherwise (a fraction of the size; the default Linux wheels bundle ~3 GB of CUDA).
# Model weights are NOT downloaded here: each tool fetches them on first run (MMAudio into
# vendor/MMAudio/{weights,ext_weights}, ACE-Step into vendor/ACE-Step-1.5/checkpoints), from GitHub
# Releases and Hugging Face. Run scripts/bootstrap.sh first so vendor/ exists.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V="$ROOT/vendor"
[ "$#" -gt 0 ] || { sed -n '2,12p' "$0"; exit 2; }

if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi >/dev/null 2>&1; then GPU=1; else GPU=0; fi

stamp_ok() { sha256sum --check --status "$1" 2>/dev/null; }

install_mmaudio() {
  local venv="$V/.venvs/mmaudio" src="$V/MMAudio" stamp
  stamp="$venv/.installed.sha256"
  [ -f "$src/pyproject.toml" ] || { echo "run scripts/bootstrap.sh first" >&2; return 1; }
  if stamp_ok "$stamp"; then echo "mmaudio: already installed"; return; fi
  rm -f "$stamp"
  python3 -m venv "$venv"
  "$venv/bin/python" -m pip install -q --upgrade pip
  if [ "$GPU" = 1 ]; then
    "$venv/bin/python" -m pip install -q torch torchvision torchaudio torchcodec
  else
    # torchcodec too: its PyPI wheel is a CUDA build that fails to load without libnvrtc.
    "$venv/bin/python" -m pip install -q torch torchvision torchaudio torchcodec --index-url https://download.pytorch.org/whl/cpu
  fi
  "$venv/bin/python" -m pip install -q -e "$src"
  sha256sum "$src/pyproject.toml" "$0" > "$stamp"
  echo "mmaudio: installed (GPU=$GPU) -> $venv"
}

install_acestep() {
  local venv="$V/.venvs/acestep" src="$V/ACE-Step-1.5" stamp ov
  stamp="$venv/.installed.sha256"
  [ -f "$src/pyproject.toml" ] || { echo "run scripts/bootstrap.sh first" >&2; return 1; }
  command -v uv >/dev/null || { echo "acestep needs uv: curl -LsSf https://astral.sh/uv/install.sh | sh" >&2; return 1; }
  if stamp_ok "$stamp"; then echo "acestep: already installed"; return; fi
  rm -f "$stamp"
  if [ "$GPU" = 1 ]; then
    # Upstream's own path: its lockfile pins the CUDA 12.8 wheels.
    (cd "$src" && uv sync)
    rm -rf "$venv"; ln -s "$src/.venv" "$venv"   # rm: ln into an old CPU venv dir would nest the link
  else
    # CPU: same torch version as upstream pins, CPU build; nano-vllm comes from the repo's own folder.
    uv venv -q --clear -p 3.12 "$venv"
    ov="$(mktemp)"
    printf 'torch==2.10.0+cpu\ntorchvision==0.25.0+cpu\ntorchaudio==2.10.0+cpu\n' > "$ov"
    VIRTUAL_ENV="$venv" uv pip install -q --no-sources --override "$ov" \
      --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple \
      --index-strategy unsafe-best-match \
      -e "$src/acestep/third_parts/nano-vllm" -e "$src"
    rm -f "$ov"
  fi
  sha256sum "$src/pyproject.toml" "$0" > "$stamp"
  echo "acestep: installed (GPU=$GPU) -> $venv"
}

for t in "$@"; do
  case "$t" in
    mmaudio) install_mmaudio ;;
    acestep) install_acestep ;;
    all) install_mmaudio; install_acestep ;;
    *) echo "unknown tool: $t (mmaudio | acestep | all)" >&2; exit 2 ;;
  esac
done
