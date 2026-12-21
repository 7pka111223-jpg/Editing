/* TripleOneBars reel runtime. Pure JS, no deps. Components register with TOB.register(name, factory);
   system layers (plate, cutout, captions, ...) register with TOB.system(depth, mount) and are mounted at a
   fixed depth, so later tasks add layers without touching the stack. */
(function () {
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const ease = {
    out: x => 1 - Math.pow(1 - clamp(x), 3),
    inOut: x => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; },
    soft: x => { x = clamp(x); return x * x * (3 - 2 * x); },
  };
  const DEPTHS = ['plate', 'behind', 'cutout', 'front', 'captions'];
  const registry = {};
  const systems = [];   // {depth, mount(layerEl, reel, ctx) -> update(t)}
  const waits = [];
  const TOB = { clamp, ease, DEPTHS, registry, tokens: null, W: 1080, H: 1920, reel: null, stage: null, _active: [] };

  TOB.register = (name, factory) => { registry[name] = factory; };
  TOB.system = (depth, mount) => {
    if (DEPTHS.indexOf(depth) < 0) throw new Error('unknown depth ' + depth);
    systems.push({ depth, mount });
  };
  // let a component or system layer hold seek/settle until an async resource (image, video frame) is ready
  TOB.waitFor = p => { waits.push(p); return p; };

  // default enter: fade + rise 50->0 + blur 8->0 over 0.35 s; exit 0.3 s fade + 20 px lift. Returns opacity.
  function enter(el, t, tin, tout, dy0 = 50) {
    const a = ease.out((t - tin) / 0.35);
    const b = tout == null ? 0 : ease.out((t - tout) / 0.3);
    const o = a * (1 - b);
    if (o < 0.003) { el.style.display = 'none'; return 0; }
    el.style.display = '';
    el.style.willChange = 'opacity, transform';
    el.style.opacity = o.toFixed(4);
    el.style.transform = `translateY(${((1 - ease.soft((t - tin) / 0.35)) * dy0 - b * 20).toFixed(2)}px)`;
    const bl = (1 - a) * 8;
    el.style.filter = bl > 0.05 ? `blur(${bl.toFixed(2)}px)` : 'none';
    return o;
  }

  TOB.init = function (reel, tokens) {
    TOB.reel = reel; TOB.tokens = tokens;
    const [W, H] = reel.size || [1080, 1920];
    TOB.W = W; TOB.H = H;
    window.DURATION = reel.duration || 0;
    const stage = document.getElementById('stage');
    stage.style.width = W + 'px'; stage.style.height = H + 'px';
    TOB.stage = stage;
    const font = {
      display: "'Bebas Neue',Impact,sans-serif", ui: "'Inter',system-ui,sans-serif",
      mono: "'JetBrains Mono',ui-monospace,monospace", arabic: "'Cairo',sans-serif",
    };
    const byName = tokens.color || {};
    const palette = Object.values(byName).filter(v => /^#[0-9a-f]{6}$/i.test(v)).map(v => v.toUpperCase());
    // glow(color, px) -> CSS filter string; token colours only (name or hex), anything else throws (ruling R7)
    const glow = (color, px = 18) => {
      const hex = String(byName[color] || color).toUpperCase();
      if (palette.indexOf(hex) < 0) throw new Error("glow colour '" + color + "' is not a TOB token colour");
      return 'drop-shadow(0 0 ' + px + 'px ' + hex + ')';
    };
    // need(props, keys, comp): throw when a required prop is missing
    const need = (props, keys, comp) => keys.forEach(k => {
      if (props[k] == null || props[k] === '') throw new Error(comp + ": missing required prop '" + k + "'");
    });
    // h(parent, css, text, tag): tiny DOM helper
    const h = (parent, css, text, tag) => {
      const e = document.createElement(tag || 'div');
      e.style.cssText = css || '';
      if (text != null) e.textContent = text;
      if (parent) parent.appendChild(e);
      return e;
    };
    // frameUrl(t): plate frame URL for source time t (pip, counter split, ladder thumbs)
    const frameUrl = (t) => {
      const m = reel._media;
      if (!m) throw new Error('plate frames needed: add "plate" or "source" to the reel');
      const i = Math.max(0, Math.min(Math.max(0, (m.plate_frames || 1) - 1), Math.round(t * (reel.fps || 30))));
      return m.plate + '/' + String(i).padStart(5, '0') + '.jpg';
    };
    const img = (parent, css, url) => {
      const e = new Image();
      e.style.cssText = css;
      e.tobSet = u => { if (e._u === u) return; e._u = u; e.src = u; TOB.waitFor(e.decode().catch(() => {})); };
      if (url) e.tobSet(url);
      parent.appendChild(e);
      return e;
    };
    const fam = s => (/[\u0600-\u06FF]/.test(s) ? font.arabic : font.display);
    const safe = { l: 60, t: 210, r: W - 140, b: H - 420 };
    const ctx = { W, H, tokens, ease, enter, font, glow, need, h, frameUrl, img, fam, safe };
    TOB.ctx = ctx;
    const layerEls = {};
    DEPTHS.forEach((d, i) => {
      const el = document.createElement('div');
      el.className = 'depth depth-' + d; el.dataset.depth = d;
      el.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;z-index:${(i + 1) * 100}`;
      stage.appendChild(el); layerEls[d] = el;
    });
    TOB.depthEl = layerEls;
    const items = [];   // {update, in, out, el}
    for (const sys of systems) {
      const up = sys.mount(layerEls[sys.depth], reel, ctx);
      if (up) items.push({ update: up, system: true });
    }
    for (const l of reel.layers || []) {
      const factory = registry[l.component];
      if (!factory) throw new Error(`layer ${l.id}: unknown component '${l.component}'`);
      const depth = l.depth || 'front';
      if (DEPTHS.indexOf(depth) < 0 || depth === 'plate' || depth === 'captions') throw new Error(`layer ${l.id}: illegal depth '${depth}'`);
      const root = document.createElement('div');
      root.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;display:none;will-change:opacity`;
      root.dataset.layer = l.id;
      layerEls[depth].appendChild(root);
      const update = factory(root, l.props || {}, ctx, l);
      items.push({ update, in: l.in, out: l.out, el: root, holds: !!l.holds_screen });
    }
    TOB._items = items;
  };

  window.seek = function (t) {
    for (const it of TOB._items) {
      if (it.system) { it.update(t); continue; }
      const on = t >= it.in && t < it.out;
      if (on) { it.el.style.display = ''; it.update(t - it.in); } else it.el.style.display = 'none';
    }
    TOB.holdsScreen = TOB._items.some(it => it.holds && t >= it.in && t < it.out);
  };
  window.settle = async function () {
    await document.fonts.ready;
    while (waits.length) await waits.shift();
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  };
  window.TOB = TOB;
})();
