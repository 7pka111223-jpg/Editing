"""Platform helpers (Task 15): media root, ${TOB_MEDIA} expansion, roto interpreter, Chrome resolver, torch device order.
Platform behaviour is simulated through parameters, never by patching the OS."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

SK = Path(__file__).resolve().parents[1]
REPO = SK.parents[2]
ENGINE = SK / "engine"
sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(SK / "scripts"))
sys.path.insert(0, str(REPO / "scripts"))

import tobenv  # noqa: E402
import devices  # noqa: E402


def test_media_default_is_home_video_research(monkeypatch):
    monkeypatch.delenv("TOB_MEDIA", raising=False)
    assert tobenv.media_root() == Path.home() / "video-research" / "tob-reels"
    assert tobenv.media_root({}) == Path.home() / "video-research" / "tob-reels"


def test_media_env_wins():
    assert tobenv.media_root({"TOB_MEDIA": "/x/y"}) == Path("/x/y")


def test_build_and_muscles_share_one_media_root():
    import build
    import muscles_track
    assert build.media_root is tobenv.media_root
    assert muscles_track.media_root is tobenv.media_root


def test_expand_media_prefix_and_tilde():
    env = {"TOB_MEDIA": "/m"}
    assert tobenv.expand_media("${TOB_MEDIA}/a/b.mp4", env) == str(Path("/m") / "a" / "b.mp4")
    assert tobenv.expand_media("${TOB_MEDIA}", env) == str(Path("/m"))
    assert tobenv.expand_media("~/clips/x.mp4", env, home=Path("/h")) == str(Path("/h") / "clips" / "x.mp4")
    assert tobenv.expand_media("rel/x.mp4", env) == "rel/x.mp4"
    assert tobenv.expand_media("C:\\abs\\x.mp4", env) == "C:\\abs\\x.mp4"


def test_expand_media_uses_default_root_when_unset():
    assert tobenv.expand_media("${TOB_MEDIA}/a", {}) == str(Path.home() / "video-research" / "tob-reels" / "a")


def test_load_reel_expands_every_media_field(tmp_path, monkeypatch):
    monkeypatch.setenv("TOB_MEDIA", str(tmp_path / "m"))
    p = tmp_path / "reel.json"
    p.write_text(json.dumps({"source": {"video": "${TOB_MEDIA}/n/v.mp4"}, "music": {"file": "${TOB_MEDIA}/n/m.wav"},
                             "transcript": {"file": "~/t.srt", "kind": "srt"}}), encoding="utf-8")
    r = tobenv.load_reel(p)
    assert r["source"]["video"] == str(tmp_path / "m" / "n" / "v.mp4")
    assert r["music"]["file"] == str(tmp_path / "m" / "n" / "m.wav")
    assert r["transcript"]["file"] == str(Path.home() / "t.srt")


def test_demo_fixtures_are_portable():
    for n in ("tob-demo", "tob-demo-level"):
        txt = (REPO / "projects" / n / "reel.json").read_text(encoding="utf-8")
        assert "C:\\\\Users" not in txt and "p001067m" not in txt
        assert "${TOB_MEDIA}/tob-demo/" in txt


def test_roto_python_platform_aware():
    repo = Path("/r")
    assert tobenv.roto_python(repo, environ={}, os_name="posix") == str(repo / "vendor" / ".venvs" / "roto" / "bin" / "python")
    assert tobenv.roto_python(repo, environ={}, os_name="nt") == str(repo / "vendor" / ".venvs" / "roto" / "Scripts" / "python.exe")
    assert tobenv.roto_python(repo, environ={"TOB_ROTO_PY": "/custom/py"}, os_name="posix") == "/custom/py"


def test_venv_python_platform_aware():
    assert tobenv.venv_python(Path("/v"), "posix") == Path("/v") / "bin" / "python"
    assert tobenv.venv_python(Path("/v"), "nt") == Path("/v") / "Scripts" / "python.exe"


@pytest.mark.parametrize("cuda,mps,req,want", [
    (True, True, "auto", "cuda"), (False, True, "auto", "mps"), (False, False, "auto", "cpu"),
    (True, True, "cpu", "cpu"), (False, True, "mps", "mps"), (True, False, "cuda", "cuda"),
])
def test_pick_device_order(cuda, mps, req, want):
    assert devices.pick_device(req, cuda=cuda, mps=mps) == want


def test_pick_device_rejects_unavailable_explicit():
    with pytest.raises(SystemExit):
        devices.pick_device("mps", cuda=False, mps=False)


def run_node(js):
    r = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, cwd=ENGINE, timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def chrome(env, platform, exists, which=()):
    js = ("import { resolveChrome } from './chrome.mjs';"
          f"const ex = new Set({json.dumps(list(exists))}); const wh = {json.dumps(dict(which))};"
          f"console.log(JSON.stringify(resolveChrome({{ env: {json.dumps(env)}, platform: {json.dumps(platform)},"
          " exists: p => ex.has(p), which: n => wh[n] || null })));")
    return run_node(js)


WIN = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
MAC = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def test_chrome_env_first():
    r = chrome({"TOB_CHROME": "/my/chrome"}, "darwin", [MAC])
    assert r == {"path": "/my/chrome", "source": "TOB_CHROME"}


def test_chrome_platform_defaults():
    assert chrome({}, "win32", [WIN])["path"] == WIN
    assert chrome({}, "darwin", [MAC])["path"] == MAC
    assert chrome({}, "linux", [], {"google-chrome": "/usr/bin/google-chrome"})["path"] == "/usr/bin/google-chrome"
    assert chrome({}, "linux", [], {"chromium": "/usr/bin/chromium"})["path"] == "/usr/bin/chromium"


def test_chrome_falls_back_to_bundled():
    r = chrome({}, "darwin", [])
    assert r["path"] is None and r["source"] == "playwright-bundled"
    assert chrome({}, "linux", [])["source"] == "playwright-bundled"


def test_chrome_windows_never_falls_back_to_bundled():
    r = chrome({}, "win32", [MAC])
    assert r["path"] is None and r["source"] == "missing"
    js = ("import { chromePath } from './chrome.mjs'; try { chromePath(); console.log('{\"ok\":true}'); }"
          " catch (e) { console.log(JSON.stringify({ ok: false, msg: e.message })); }")
    if sys.platform == "win32":
        import os
        if not os.path.exists(WIN):
            out = run_node(js)
            assert out["ok"] is False and "TOB_CHROME" in out["msg"]
