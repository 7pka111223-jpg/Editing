import os
import subprocess
import sys
import time
import pytest

sys.path.insert(0, os.path.dirname(__file__))
DLL_INIT_FAILED = 0xC0000142


def ff(args):
    cmd = ["ffmpeg", "-y", "-v", "error"] + [str(a) for a in args]
    for k in range(5):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode not in (DLL_INIT_FAILED, DLL_INIT_FAILED - 2**32):
            break
        time.sleep(1 + k)
    assert r.returncode == 0, r.stderr
    return r


VID = "-c:v libx264 -preset ultrafast -crf 23 -pix_fmt yuv420p".split()
AUD = "-c:a aac -ar 48000 -b:a 96k".split()


@pytest.fixture
def synthetic_clip(tmp_path):
    out = tmp_path / "synthetic.mp4"
    ff(["-f", "lavfi", "-i", "color=c=0x1A1A1A:s=1080x1920:r=30:d=3",
        "-f", "lavfi", "-i", "color=c=0xE10600:s=200x200:r=30:d=3,format=rgba,geq=lum='lum(X,Y)':a='if(lt(hypot(X-100,Y-100),100),255,0)'",
        "-f", "lavfi", "-i", "sine=f=220:d=3:r=48000",
        "-filter_complex", "[0][1]overlay=x='100+t*300':y='800+t*100':format=auto[v]",
        "-map", "[v]", "-map", "2:a", "-t", "3", *VID, *AUD, out])
    return out


@pytest.fixture
def vfr_clip(tmp_path):
    segs = []
    for i, rate in enumerate([30, 10, 24]):
        s = tmp_path / f"seg{i}.mp4"
        ff(["-f", "lavfi", "-i", f"testsrc2=s=1080x1920:r={rate}:d=1", *VID, "-r", rate, "-an", s])
        segs.append(s)
    lst = tmp_path / "list.txt"
    lst.write_text("".join(f"file '{s.as_posix()}'\n" for s in segs))
    vid = tmp_path / "vfr_v.mp4"
    ff(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
    out = tmp_path / "vfr.mp4"
    ff(["-i", vid, "-f", "lavfi", "-i", "sine=f=330:d=3:r=48000", "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", *AUD, "-shortest", "-fps_mode", "passthrough", out])
    return out


@pytest.fixture
def media_root(tmp_path, monkeypatch):
    r = tmp_path / "media"
    r.mkdir()
    monkeypatch.setenv("TOB_MEDIA", str(r))
    return r
