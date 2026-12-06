"""Build the reel page as full / a / b fragments, then wrap them with the t1motion engine."""
import base64, json, subprocess, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; MO = HERE.parent
SKILL = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(HERE)); import captions
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
fr = open(HERE / 'reel.html', encoding='utf-8').read()
fr = (fr.replace('__CAIRO_AR__', b64(MO / 'fonts/package/files/cairo-arabic-900-normal.woff2'))
        .replace('__CAIRO_LAT__', b64(MO / 'fonts/package/files/cairo-latin-900-normal.woff2'))
        .replace('__CAPS__', json.dumps(captions.chunks(), ensure_ascii=False)))
NF, SPLIT = 658, 330
parts = {'reel_full': (0, NF / 30), 'reel_a': (0, SPLIT / 30), 'reel_b': (SPLIT / 30, (NF - SPLIT) / 30)}
(MO / 'clips').mkdir(exist_ok=True)
for name, (off, ln) in parts.items():
    open(MO / 'clips' / f'{name}.html', 'w', encoding='utf-8').write(fr.replace('__OFF__', repr(off)).replace('__LEN__', repr(ln)))
subprocess.run(['python3', str(SKILL / 'engine/build.py'), str(MO / 'dist')] + [str(MO / 'clips' / f'{n}.html') for n in parts], check=True)
