#!/usr/bin/env python3
"""Remove the background from people in a video with RobustVideoMatting, on the CPU.

Uses RVM's official ONNX weights through onnxruntime, so it needs no PyTorch and no GPU.
Frames stream through ffmpeg; nothing is held in memory but the current frame.

    vendor/.venvs/rea-video/bin/python scripts/matte.py in.mp4 --green out_green.mp4
    vendor/.venvs/rea-video/bin/python scripts/matte.py in.mp4 --alpha-mov out.mov   # ProRes 4444 with alpha
    vendor/.venvs/rea-video/bin/python scripts/matte.py in.mp4 --matte out_matte.mp4 # grey alpha matte

Any interpreter with numpy and onnxruntime works; the rea-video venv made by scripts/bootstrap.sh has both.
Weights download once from RVM's GitHub release into vendor/models/.

--downsample: RVM's own guidance is 0.25 for 1080p-4K close-ups, 0.4 for 720p, 0.6 for <=512px and
full-body shots; the default picks from the frame height. Output never overwrites an existing file.
"""
import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np
import onnxruntime as ort

ROOT = Path(__file__).resolve().parents[1]
RELEASE = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/"


def model_path(variant: str) -> Path:
    path = ROOT / "vendor" / "models" / f"rvm_{variant}_fp32.onnx"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".part")
        print(f"downloading {path.name} ...", file=sys.stderr)
        urllib.request.urlretrieve(RELEASE + path.name, tmp)
        tmp.rename(path)
    return path


def probe(src: str):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", src])
    s = json.loads(out)["streams"][0]
    return s["width"], s["height"], s["r_frame_rate"]


def writer(path: str, w: int, h: int, fps: str, pix_in: str, codec_args, audio_src=None):
    cmd = ["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", pix_in,
           "-s", f"{w}x{h}", "-r", fps, "-i", "-"]
    if audio_src:
        cmd += ["-i", audio_src, "-map", "0:v", "-map", "1:a?", "-c:a", "copy", "-shortest"]
    return subprocess.Popen(cmd + codec_args + [path], stdin=subprocess.PIPE)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--green", help="composite on green (#78FF9A, RVM's default) as H.264 MP4, original audio kept")
    ap.add_argument("--alpha-mov", help="foreground with alpha as ProRes 4444 .mov, for overlaying in an editor")
    ap.add_argument("--matte", help="the alpha matte alone as greyscale H.264 MP4")
    ap.add_argument("--model", choices=["mobilenetv3", "resnet50"], default="mobilenetv3")
    ap.add_argument("--downsample", type=float, help="RVM downsample_ratio (default: by frame height)")
    a = ap.parse_args()
    if not (a.green or a.alpha_mov or a.matte):
        ap.error("give at least one of --green, --alpha-mov, --matte")
    for p in (a.green, a.alpha_mov, a.matte):
        if p and Path(p).exists():
            ap.error(f"{p} exists; refusing to overwrite")

    w, h, fps = probe(a.input)
    ratio = a.downsample or (0.25 if h >= 1080 else 0.4 if h >= 720 else 0.6)
    threads = max(1, min(8, (__import__("os").cpu_count() or 2)))
    so = ort.SessionOptions()
    so.intra_op_num_threads = threads
    sess = ort.InferenceSession(str(model_path(a.model)), so, providers=["CPUExecutionProvider"])

    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.input, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                              stdout=subprocess.PIPE)
    outs = []
    if a.green:
        outs.append(("green", writer(a.green, w, h, fps, "rgb24",
                                     ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18"], a.input)))
    if a.alpha_mov:
        outs.append(("rgba", writer(a.alpha_mov, w, h, fps, "rgba",
                                    ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"], a.input)))
    if a.matte:
        outs.append(("matte", writer(a.matte, w, h, fps, "gray",
                                     ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18"])))

    rec = [np.zeros([1, 1, 1, 1], dtype=np.float32)] * 4
    dr = np.array([ratio], dtype=np.float32)
    bg = np.array([120, 255, 155], dtype=np.float32).reshape(1, 1, 3) / 255
    frame_bytes = w * h * 3
    n = 0
    while True:
        buf = reader.stdout.read(frame_bytes)
        if len(buf) < frame_bytes:
            break
        rgb = np.frombuffer(buf, np.uint8).reshape(h, w, 3).astype(np.float32) / 255
        src = rgb.transpose(2, 0, 1)[None]
        fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2],
                                         "r4i": rec[3], "downsample_ratio": dr})
        fg = fgr[0].transpose(1, 2, 0)
        al = pha[0].transpose(1, 2, 0)
        for kind, proc in outs:
            if kind == "green":
                img = fg * al + bg * (1 - al)
                proc.stdin.write((img * 255).clip(0, 255).astype(np.uint8).tobytes())
            elif kind == "rgba":
                proc.stdin.write((np.concatenate([fg, al], 2) * 255).clip(0, 255).astype(np.uint8).tobytes())
            else:
                proc.stdin.write((al[..., 0] * 255).clip(0, 255).astype(np.uint8).tobytes())
        n += 1
        if n % 50 == 0:
            print(f"{n} frames", file=sys.stderr)
    reader.wait()
    bad = 0
    for _, proc in outs:
        proc.stdin.close()
        bad |= proc.wait()
    print(f"matted {n} frames (downsample_ratio={ratio}, model={a.model})", file=sys.stderr)
    sys.exit(1 if bad or n == 0 else 0)


if __name__ == "__main__":
    main()
