#!/usr/bin/env bash
# Install the heavy ML tools on demand, each in its own venv under vendor/.venvs/. Safe to rerun.
#
#   scripts/install-ml.sh mmaudio    MMAudio (video -> synced sound), Python 3, ~3 min build
#   scripts/install-ml.sh acestep    ACE-Step 1.5 (music), Python 3.12 via uv, ~10 s
#   scripts/install-ml.sh asr        speech-to-text for Egyptian Arabic: Whisper large-v3 + an Egyptian/English
#                                    code-switching model (faster-whisper), ~4 GB of weights, a few minutes
#   scripts/install-ml.sh roto       rotoscoping: SAM 2.1 (any object, from points/box; scripts/roto.py) +
#                                    rembg (still cutouts) + onnxruntime (scripts/matte.py), ~0.3 GB of weights
#   scripts/install-ml.sh tobreels   tob-reels skill (.claude/skills/tob-reels): vendor/.venvs/track (opencv, mediapipe,
#                                    numpy, pillow, pytest, fonttools, brotli, truststore, jsonschema), npm install in
#                                    its engine, MediaPipe Pose Landmarker model (~9 MB) into $TOB_MEDIA/models.
#                                    Optional extra, only for captions.py --allow-whisper: pip install openai-whisper
#   scripts/install-ml.sh all
#
# macOS (Apple Silicon): needs Homebrew python@3.12 (PYTHON=... overrides); installs PyPI torch (MPS), no CUDA.
# Picks the PyTorch build for the machine: CUDA wheels when `nvidia-smi` works, CPU-only wheels
# otherwise (a fraction of the size; the default Linux wheels bundle ~3 GB of CUDA).
# Model weights are NOT downloaded here, except for asr: each tool fetches them on first run (MMAudio into
# vendor/MMAudio/{weights,ext_weights}, ACE-Step into vendor/ACE-Step-1.5/checkpoints), from GitHub
# Releases and Hugging Face. Run scripts/bootstrap.sh first so vendor/ exists.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V="$ROOT/vendor"
[ "$#" -gt 0 ] || { sed -n '2,18p' "$0"; exit 2; }

# macOS has no sha256sum; shasum -a 256 prints and checks the same format.
command -v sha256sum >/dev/null || sha256sum() {
  if [ "${1:-}" = --check ] && [ "${2:-}" = --status ]; then shift 2; shasum -a 256 -c -s "$@"; else shasum -a 256 "$@"; fi
}

DARWIN=0; [ "$(uname -s)" = Darwin ] && DARWIN=1
if [ "$DARWIN" = 1 ]; then
  # Apple Silicon: PyPI's macOS wheels are MPS-capable; the cpu/cu128 indexes have no macOS builds.
  GPU=0; CPU_INDEX=""; CPU_EXTRA=""
else
  if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi >/dev/null 2>&1; then GPU=1; else GPU=0; fi
  CPU_INDEX="--index-url https://download.pytorch.org/whl/cpu"; CPU_EXTRA="--extra-index-url https://download.pytorch.org/whl/cpu"
fi

# Interpreter for the venvs: $PYTHON, else the first of python3.12 / python3 / python that is >= 3.10
# (macOS's system python3 is 3.9; Git Bash on Windows usually only has `python`).
if [ -z "${PYTHON:-}" ]; then
  PYTHON=python3
  for c in python3.12 python3 python; do
    if "$c" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then PYTHON=$c; break; fi
  done
fi
need_python() {
  "$PYTHON" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null && return 0
  echo "$PYTHON is missing or older than 3.10 (SAM 2 needs 3.10+, ACE-Step 3.11-3.12). On macOS: brew install python@3.12, or set PYTHON=/path/to/python3.12" >&2
  return 1
}

stamp_ok() { sha256sum --check --status "$1" 2>/dev/null; }

install_mmaudio() {
  local venv="$V/.venvs/mmaudio" src="$V/MMAudio" stamp
  stamp="$venv/.installed.sha256"
  [ -f "$src/pyproject.toml" ] || { echo "run scripts/bootstrap.sh first" >&2; return 1; }
  if stamp_ok "$stamp"; then echo "mmaudio: already installed"; return; fi
  need_python || return 1
  rm -f "$stamp"
  "$PYTHON" -m venv "$venv"
  "$venv/bin/python" -m pip install -q --upgrade pip
  if [ "$GPU" = 1 ]; then
    "$venv/bin/python" -m pip install -q torch torchvision torchaudio torchcodec
  else
    # torchcodec too: its PyPI wheel is a CUDA build that fails to load without libnvrtc (Linux/Windows; untested on macOS).
    "$venv/bin/python" -m pip install -q torch torchvision torchaudio torchcodec $CPU_INDEX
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
  elif [ "$DARWIN" = 1 ]; then
    # Apple Silicon: PyPI torch (MPS-capable), no nano-vllm (CUDA-only). Upstream's MLX backend for the language
    # model is selected at run time with ACESTEP_LM_BACKEND=mlx (unverified here; see PLAYBOOK macOS section).
    uv venv -q --clear -p 3.12 "$venv"
    VIRTUAL_ENV="$venv" uv pip install -q torch torchvision torchaudio
    VIRTUAL_ENV="$venv" uv pip install -q --no-sources -e "$src"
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

install_asr() {
  local venv="$V/.venvs/asr" models="$V/models/asr" stamp cs
  stamp="$venv/.installed.sha256"; cs="$models/egy-codeswitch-turbo-ct2"
  if stamp_ok "$stamp" && [ -f "$cs/model.bin" ]; then echo "asr: already installed"; return; fi
  need_python || return 1
  rm -f "$stamp"
  "$PYTHON" -m venv "$venv"
  "$venv/bin/python" -m pip install -q --upgrade pip
  # av<19: PyAV 19 dropped an argument faster-whisper 1.2 still passes (TypeError: metadata_errors).
  "$venv/bin/python" -m pip install -q faster-whisper "av<19" huggingface_hub
  # 1) Whisper large-v3 (MIT), already in CTranslate2 format: the most accurate licensed local model here.
  "$venv/bin/python" -c "from huggingface_hub import snapshot_download as d; print(d('Systran/faster-whisper-large-v3'))" >/dev/null
  # 2) Egyptian Arabic + English code-switching fine-tune of large-v3-turbo (MIT). Writes English words in
  #    Latin script and numbers as digits: the better choice for captions. Converted to int8 CTranslate2 here;
  #    the converter needs torch + transformers, which go in a throwaway venv.
  if [ ! -f "$cs/model.bin" ]; then
    local conv; conv="$(mktemp -d)"
    "$PYTHON" -m venv "$conv/venv"
    "$conv/venv/bin/python" -m pip install -q --upgrade pip
    "$conv/venv/bin/python" -m pip install -q ctranslate2 transformers torch $CPU_EXTRA
    mkdir -p "$models"
    # HF_HOME inside $conv: the 1.6 GB source weights are deleted with the throwaway venv.
    HF_HOME="$conv/hf" "$conv/venv/bin/ct2-transformers-converter" --model mohammedaly22/whisper-large-v3-turbo-egyptian-code-switching \
      --output_dir "$cs" --copy_files tokenizer.json --quantization int8 --force >/dev/null
    # The fine-tune ships processor_config.json only; faster-whisper needs the base model's (128 mel bins).
    curl -fsSL -o "$cs/preprocessor_config.json" https://huggingface.co/openai/whisper-large-v3-turbo/resolve/main/preprocessor_config.json
    rm -rf "$conv"
  fi
  sha256sum "$0" > "$stamp"
  echo "asr: installed -> $venv (models: large-v3 in the Hugging Face cache, $cs)"
}

install_roto() {
  local venv="$V/.venvs/roto" src="$V/sam2" stamp py
  stamp="$venv/.installed.sha256"
  [ -f "$src/setup.py" ] || { echo "run scripts/bootstrap.sh first (vendor/sam2 missing)" >&2; return 1; }
  if stamp_ok "$stamp"; then echo "roto: already installed"; return; fi
  need_python || return 1
  rm -f "$stamp"
  "$PYTHON" -m venv "$venv"
  py="$venv/bin/python"; [ -x "$py" ] || py="$venv/Scripts/python.exe"   # Git Bash on Windows
  "$py" -m pip install -q --upgrade pip
  if [ "$GPU" = 1 ]; then
    "$py" -m pip install -q torch torchvision --index-url https://download.pytorch.org/whl/cu128
  else
    "$py" -m pip install -q torch torchvision $CPU_INDEX
  fi
  # Meta's package from the pinned repo: the PyPI name "sam2" belongs to a third party. No CUDA extension
  # (it only fills small holes in masks; SAM 2 runs without it).
  SAM2_BUILD_CUDA=0 "$py" -m pip install -q -e "$src"
  "$py" -m pip install -q "rembg[cpu,cli]" onnxruntime numpy pillow
  mkdir -p "$V/models"
  for m in tiny small; do
    f="$V/models/sam2.1_hiera_$m.pt"
    if [ ! -s "$f" ]; then
      curl -fsSL -o "$f.part" "https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_$m.pt"
      mv "$f.part" "$f"
    fi
  done
  sha256sum "$src/setup.py" "$0" > "$stamp"
  echo "roto: installed (GPU=$GPU) -> $venv (weights in vendor/models)"
}

install_tobreels() {
  local venv="$V/.venvs/track" eng="$ROOT/.claude/skills/tob-reels/engine" stamp py media model url
  stamp="$venv/.tobreels.sha256"
  media="${TOB_MEDIA:-$HOME/video-research/tob-reels}"; model="$media/models/pose_landmarker_full.task"
  url="https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task"
  command -v npm >/dev/null || { echo "tobreels needs Node.js (npm)" >&2; return 1; }
  if ! ffmpeg -hide_banner -filters 2>/dev/null | grep -qw zscale; then
    echo "tobreels needs ffmpeg with the zscale filter (zimg)." >&2
    [ "$DARWIN" = 1 ] && echo "  macOS: brew install ffmpeg-full && export PATH=\"\$(brew --prefix ffmpeg-full)/bin:\$PATH\"" >&2
    return 1
  fi
  if stamp_ok "$stamp" && [ -s "$model" ] && [ -d "$eng/node_modules" ]; then
    echo "tobreels: already installed"
    py="$venv/bin/python"; [ -x "$py" ] || py="$venv/Scripts/python.exe"
    tobreels_sfx "$py"
    return
  fi
  need_python || return 1
  rm -f "$stamp"
  [ -d "$venv" ] || "$PYTHON" -m venv "$venv"
  py="$venv/bin/python"; [ -x "$py" ] || py="$venv/Scripts/python.exe"   # Git Bash on Windows
  "$py" -m pip install -q --upgrade pip
  "$py" -m pip install -q opencv-python mediapipe numpy pillow pytest fonttools brotli truststore jsonschema
  (cd "$eng" && npm install --no-audit --no-fund)
  mkdir -p "$media/models"
  if [ ! -s "$model" ]; then
    curl -fsSL -o "$model.part" "$url"
    mv "$model.part" "$model"
  fi
  sha256sum "$eng/package.json" "$0" > "$stamp"
  echo "tobreels: installed -> $venv (pose model: $model; optional: pip install openai-whisper for --allow-whisper)"
  tobreels_sfx "$py"
}

# Sound effects: download the committed manifest's CC0/CC-BY files into TOB_MEDIA/sfx (skips files already there).
# A network failure only warns, so the rest of the install still counts; rerun the command it prints.
tobreels_sfx() {
  local sk="$ROOT/.claude/skills/tob-reels/scripts/sfx_kit.py"
  echo "tobreels: syncing sound effects"
  "$1" "$sk" sync || echo "tobreels: WARNING some sound effects are missing; rerun: $1 $sk sync" >&2
}

for t in "$@"; do
  case "$t" in
    mmaudio) install_mmaudio ;;
    acestep) install_acestep ;;
    asr) install_asr ;;
    roto) install_roto ;;
    tobreels) install_tobreels ;;
    all) install_mmaudio; install_acestep; install_asr; install_roto ;;
    *) echo "unknown tool: $t (mmaudio | acestep | asr | roto | tobreels | all)" >&2; exit 2 ;;
  esac
done
