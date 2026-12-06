"""SFX bus for the Ladies Only reel: Openverse CC0 recordings (sfxlib/openverse), each aligned so its
meaningful event (onset, hit, whoosh peak) lands on the cue time, normalised to a target peak, tails faded.
Writes sfx/sfx.wav (48 kHz stereo) and sfx/cues.json. Separate file so a remix never needs a re-render."""
import subprocess, numpy as np, json, wave
SR = 48000; LEN = 22.016
C1, C2, C3 = 79/30, 295/30, 527/30
# (file, cue time, event offset in file (s), target peak dBFS, keep from (s), keep to (s) or None, fade-out (s), label)
CUES = [
    ('revwhoosh', 0.78, 0.465, -15, 0, None, 0.05, 'reverse whoosh into the zoom landing'),
    ('boom',      0.80, 0.0,   -12, 0, 1.3,  0.4,  'boom on the hook title'),
    ('hit',       1.76, 0.0,   -10, 0, None, 0.1,  'NO CAMERAS stamp slam'),
    ('shutter2',  C1-0.03, 0.226, -12, 0.15, None, 0.1, 'shutter on the flash cut'),
    ('whoosh',    C1,   0.195, -16, 0, None, 0.1,  'whoosh on the flash cut'),
    ('whoosh',    4.48, 0.195, -18, 0, None, 0.1,  'row: NO GUYS'),
    ('whoosh',    5.28, 0.195, -18, 0, None, 0.1,  'row: NO CAMERAS'),
    ('whoosh',    6.40, 0.195, -18, 0, None, 0.1,  'row: NO ONE WATCHING'),
    ('tick',      7.04, 0.006, -16, 0, 0.30, 0.08, 'timer lands (60:00)'),
    ('tick',      8.04, 0.006, -19, 0, 0.30, 0.08, 'timer ticks (59:59)'),
    ('riser',     C2,   1.965, -19, 0.8, None, 0.03, 'riser into transition 2'),
    ('deepwhoosh',C2,   0.49,  -15, 0, None, 0.5,  'deep whoosh on the blur-through'),
    ('hit',       16.30, 0.0,  -14, 0, None, 0.1,  'FEMALE COACH tag'),
    ('swipe',     C3,   0.045, -13, 0, None, 0.05, 'whip pan into the CTA'),
    ('ping',      20.20, 0.046,-15, 0, 0.9,  0.3,  'DM sent'),
]
def load(name):
    b = subprocess.run(['ffmpeg','-v','error','-i',f'sfxlib/openverse/{name}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).astype(np.float64)
bus = np.zeros((int(LEN*SR), 2)); log = []
for name, cue, ev, peak, k0, k1, fo, label in CUES:
    x = load(name); x = x[int(k0*SR): int(k1*SR) if k1 else None].copy()
    n = int(fo*SR)
    if n: x[-n:] *= np.linspace(1, 0, n)[:, None]
    x[:int(0.003*SR)] *= np.linspace(0, 1, int(0.003*SR))[:, None]
    x *= 10**(peak/20) / np.abs(x).max()
    start = int(round((cue - (ev - k0)) * SR))
    a, b = max(0, start), min(len(bus), start + len(x))
    bus[a:b] += x[a-start:b-start]
    log.append(dict(file=name, label=label, cue=round(cue,3), starts_at=round(start/SR,3), peak_dbfs=peak))
bus = np.tanh(1.1*bus)/1.1
with wave.open('sfx/sfx.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(bus,-1,1)*32767).astype('<i2').tobytes())
json.dump(log, open('sfx/cues.json','w'), indent=1)
print('sfx peak dBFS', round(20*np.log10(np.abs(bus).max()),1), len(log), 'cues')
