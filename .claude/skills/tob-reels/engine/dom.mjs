// node dom.mjs <reel.html> <t> -> JSON {layers:{id:textContent}} for layers visible at t, plus red-bar geometry data-role boxes
import { chromium } from 'playwright';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const [html, t] = process.argv.slice(2);
const CHROME = process.env.TOB_CHROME || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const b = await chromium.launch({ executablePath: CHROME, args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
const errs = [];
p.on('pageerror', e => errs.push(e.message));
await p.goto(pathToFileURL(path.resolve(html)).href, { waitUntil: 'load' });
const out = await p.evaluate(async t => {
  seek(t); await settle();
  const o = { layers: {}, roles: {} };
  document.querySelectorAll('[data-layer]').forEach(e => { if (e.style.display !== 'none') o.layers[e.dataset.layer] = e.textContent; });
  document.querySelectorAll('[data-role]').forEach(e => { const r = e.getBoundingClientRect(); (o.roles[e.dataset.role] = o.roles[e.dataset.role] || []).push({ x: r.x, y: r.y, w: r.width, h: r.height }); });
  return o;
}, +t);
await b.close();
if (errs.length) { console.error('RENDER ERROR: ' + errs[0]); process.exit(1); }
console.log(JSON.stringify(out));
