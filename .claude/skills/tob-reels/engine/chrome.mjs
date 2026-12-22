// One Chrome resolver for render.mjs, dom.mjs and the tests: TOB_CHROME, then the platform default if it exists,
// then Playwright's bundled Chromium (install it with: npx playwright install chromium).
import fs from 'node:fs';
import path from 'node:path';

const DEFAULTS = {
  win32: ['C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'],
  darwin: ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'],
};
const LINUX_NAMES = ['google-chrome', 'chromium'];

function whichOnPath(name, env = process.env) {
  for (const dir of (env.PATH || '').split(path.delimiter)) {
    if (dir && fs.existsSync(path.join(dir, name))) return path.join(dir, name);
  }
  return null;
}

export function resolveChrome({ env = process.env, platform = process.platform, exists = fs.existsSync, which = n => whichOnPath(n, env) } = {}) {
  if (env.TOB_CHROME) return { path: env.TOB_CHROME, source: 'TOB_CHROME' };
  for (const p of DEFAULTS[platform] || []) if (exists(p)) return { path: p, source: 'platform-default' };
  if (platform !== 'win32' && platform !== 'darwin') {
    for (const n of LINUX_NAMES) { const p = which(n); if (p) return { path: p, source: 'PATH' }; }
  }
  return { path: null, source: platform === 'win32' ? 'missing' : 'playwright-bundled' };
}

// For chromium.launch({ executablePath }): undefined makes Playwright use its bundled Chromium (non-Windows only).
// On Windows a missing Chrome is an error: set TOB_CHROME. Logs the choice.
export function chromePath() {
  const r = resolveChrome();
  if (r.source === 'missing') {
    throw new Error('Chrome not found at C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe: install Chrome or set TOB_CHROME to its chrome.exe path.');
  }
  console.error(`chrome: ${r.source}${r.path ? ' ' + r.path : ''}`);
  return r.path || undefined;
}
