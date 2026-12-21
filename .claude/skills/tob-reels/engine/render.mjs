// node render.mjs <reel.html> <out.(mp4|mov|png)> [--fps 30] [--sub 1|4] [--alpha] [--from s] [--to s] [--still t]
// Frame-by-frame Playwright renderer (derived from projects/ladies-only/motion/render_hq.js).
// Exits non-zero on any page error / component throw or if the frame count is not round((to-from)*fps).
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const argv = process.argv.slice(2);
const pos = argv.filter((a, i) => !a.startsWith('--') && !(i > 0 && /^--(fps|sub|from|to|still)$/.test(argv[i - 1])));
const opt = n => { const i = argv.indexOf('--' + n); return i < 0 ? null : argv[i + 1]; };
const [html, out] = pos;
if (!html || !out) { console.error('usage: render.mjs <reel.html> <out> [--fps 30] [--sub 1|4] [--alpha] [--from s] [--to s] [--still t]'); process.exit(2); }
const FPS = +(opt('fps') || 30), K = Math.max(1, +(opt('sub') || 1)), ALPHA = argv.includes('--alpha');
const STILL = opt('still');
const CHROME = process.env.TOB_CHROME || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const DLL_FAIL = [0xC0000142, 0xC0000142 - 2 ** 32];

function fail(msg) { console.error('RENDER ERROR: ' + msg); process.exit(1); }

async function startFF(args) {
  for (let k = 0; k < 5; k++) {
    const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'ignore', 'pipe'] });
    ff.stderr.on('data', d => process.stderr.write(d));
    ff.stdin.on('error', () => {});
    const closed = new Promise(r => ff.on('close', c => r(c)));
    const early = await Promise.race([closed, new Promise(r => setTimeout(() => r('ok'), 400))]);
    if (early === 'ok') return { ff, closed };
    if (!DLL_FAIL.includes(early)) return { ff, closed, dead: early };
    await new Promise(r => setTimeout(r, 1000 * (k + 1)));
  }
  fail('ffmpeg failed to start (0xC0000142) after retries');
}

const errs = [];
const b = await chromium.launch({ executablePath: CHROME, args: ['--force-color-profile=srgb', '--font-render-hinting=none', '--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
p.on('pageerror', e => errs.push(e.message));
p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
await p.goto(pathToFileURL(path.resolve(html)).href + (ALPHA ? '?alpha' : ''), { waitUntil: 'load' });
if (ALPHA) await p.evaluate(() => document.documentElement.classList.add('alpha'));
const check = async () => { if (errs.length) { await b.close(); fail(errs[0]); } };
await check();
const info = await p.evaluate(async () => { await document.fonts.ready; return { T: window.DURATION, W: TOB.W, H: TOB.H }; });
await p.setViewportSize({ width: info.W, height: info.H });
const shot = () => p.screenshot({ type: 'png', omitBackground: ALPHA });
const at = async t => { await p.evaluate(async t => { seek(t); await settle(); }, t); await check(); };

if (STILL != null) {
  await at(+STILL);
  const buf = await shot();
  (await import('node:fs')).writeFileSync(out, buf);
  await b.close(); console.log('still', out); process.exit(0);
}

const from = +(opt('from') || 0), to = +(opt('to') || info.T);
const N = Math.round((to - from) * FPS), sub = 1 / (FPS * 2 * K);
const w = Array(K).fill(1).join(' ');
const cm = 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int';
const mix = K > 1 ? `tmix=frames=${K}:weights='${w}',select='eq(mod(n\\,${K})\\,${K - 1})',` : '';
const vf = ALPHA
  ? `format=rgba,${mix}setpts=N/${FPS}/TB,format=yuva444p10le`
  : `format=gbrap,${mix}setpts=N/${FPS}/TB,${cm},format=yuv420p`;
const enc = ALPHA
  ? ['-c:v', 'prores_ks', '-profile:v', '4', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0']
  : ['-c:v', 'libx264', '-qp', '0', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'];
const { ff, closed, dead } = await startFF(['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS * K), '-c:v', 'png', '-i', '-', '-vf', vf, '-r', String(FPS), ...enc, out]);
if (dead != null) fail('ffmpeg exited early with code ' + dead);
let written = 0;
for (let f = 0; f < N; f++) {
  for (let k = 0; k < K; k++) {
    await at(Math.max(0, from + f / FPS + (k - (K - 1) / 2) * sub));
    const buf = await shot();
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  written++;
}
ff.stdin.end();
const code = await closed;
await b.close();
if (code !== 0) fail('ffmpeg exit code ' + code);
if (written !== N) fail(`frame count ${written} != ${N}`);
const pr = await new Promise(res => {
  const q = spawn('ffprobe', ['-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out]);
  let s = ''; q.stdout.on('data', d => s += d); q.on('close', () => res(s.trim())); q.on('error', () => res(''));
});
if (+pr !== N) fail(`output has ${pr || 'unknown'} frames, expected ${N}`);
console.log('rendered', out, written, 'frames');
