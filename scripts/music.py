#!/usr/bin/env python3
"""Generate a music bed with ACE-Step 1.5 (turbo DiT, no language model), on GPU or CPU.

    vendor/.venvs/acestep/bin/python scripts/music.py "calm lo-fi hip hop, soft piano" \
        --duration 30 --bpm 80 --out music/bed.wav

Install first: scripts/install-ml.sh acestep. The first run downloads ~10 GB of weights into
vendor/ACE-Step-1.5/checkpoints (upstream's bundle includes a 1.7B language model this script never loads).

CPU notes (verified in a 4-core, 15 GB cloud container): ~45 s model load, then ~46 s for a 10 s clip;
peak memory ~13.5 GB because the DiT loads in float32. The VAE decode is run in small chunks
(ACESTEP_VAE_DECODE_CHUNK_SIZE=32 unless already set): upstream's default chunk was killed for memory.
Outputs can end in a second or two of silence; ask for a little more than you need and trim.
Instrumental by default; pass --lyrics with [Verse]/[Chorus] tags for vocals.
"""
import argparse
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "vendor" / "ACE-Step-1.5"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("caption", help="style description, e.g. 'uplifting corporate pop, claps, 120 bpm feel'")
    ap.add_argument("--out", required=True, help="output .wav path (never overwritten)")
    ap.add_argument("--duration", type=float, default=30, help="seconds (10-600)")
    ap.add_argument("--bpm", type=int, help="tempo; omit to let the model choose")
    ap.add_argument("--lyrics", default="[Instrumental]")
    ap.add_argument("--seed", type=int, default=-1)
    ap.add_argument("--device", default="auto", help="auto | cuda | cpu | mps")
    a = ap.parse_args()

    out = Path(a.out).resolve()   # resolve before os.chdir(SRC) below, or a relative --out is lost after generation
    if out.exists():
        ap.error(f"{out} exists; refusing to overwrite")
    out.parent.mkdir(parents=True, exist_ok=True)

    if sys.platform == "darwin":
        os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
    import torch
    from devices import available, pick_device
    device = pick_device(a.device, *available(torch))
    if device == "cpu":
        os.environ.setdefault("ACESTEP_VAE_DECODE_CHUNK_SIZE", "32")

    os.chdir(SRC)
    sys.path.insert(0, str(SRC))
    from acestep.handler import AceStepHandler
    from acestep.llm_inference import LLMHandler
    from acestep.inference import GenerationParams, GenerationConfig, generate_music

    t0 = time.time()
    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=str(SRC), config_path="acestep-v15-turbo", device=device)
    if not ok:
        sys.exit(f"model init failed:\n{msg}")
    print(f"loaded on {device} in {time.time() - t0:.0f}s", file=sys.stderr)

    instrumental = a.lyrics.strip() == "[Instrumental]"
    params = GenerationParams(caption=a.caption, lyrics=a.lyrics, instrumental=instrumental,
                              bpm=a.bpm, duration=a.duration, thinking=False, seed=a.seed)
    cfg = GenerationConfig(batch_size=1, audio_format="wav", use_random_seed=a.seed < 0,
                           seeds=None if a.seed < 0 else [a.seed])
    t1 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        r = generate_music(dit, LLMHandler(), params, cfg, save_dir=tmp)
        if not r.success or not r.audios:
            sys.exit(f"generation failed: {getattr(r, 'error', None)}")
        shutil.move(r.audios[0]["path"], out)
    print(f"generated {a.duration:g}s in {time.time() - t1:.0f}s -> {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
