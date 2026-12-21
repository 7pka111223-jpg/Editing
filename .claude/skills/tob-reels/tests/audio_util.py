import re
import subprocess
import time

import numpy as np

DLL_INIT_FAILED = 0xC0000142
SR = 48000


def _run(cmd, **kw):
    for k in range(5):
        r = subprocess.run(cmd, capture_output=True, **kw)
        if r.returncode not in (DLL_INIT_FAILED, DLL_INIT_FAILED - 2**32):
            break
        time.sleep(1 + k)
    return r


def ffmpeg(args):
    r = _run(["ffmpeg", "-y", "-hide_banner", "-v", "error"] + [str(a) for a in args])
    assert r.returncode == 0, r.stderr.decode(errors="replace")


def write_wav(path, x):
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def read_f32(path, ch=1):
    r = _run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"])
    assert r.returncode == 0
    return np.frombuffer(r.stdout, dtype="<f4")


def loudness(path):
    r = _run(["ffmpeg", "-nostats", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
             text=True)
    summary = r.stderr[r.stderr.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary).group(1))
    return i, tp


def tone_amp(x, freq):
    """Amplitude of the `freq` component of x (mono 48 kHz)."""
    n = np.arange(len(x)) / SR
    return 2 * abs(np.mean(x * np.exp(-2j * np.pi * freq * n)))
