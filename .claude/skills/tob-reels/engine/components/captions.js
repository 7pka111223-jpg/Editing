/* Phrase-by-phrase captions, a system layer mounted from work/captions.json (inlined as reel._captions, ruling R4).
   One line per phrase; direction rtl when the first strong token is Arabic. English tokens are Bebas uppercase,
   bidi-isolated so "السكوات 3 SETS" keeps reading order. Default bottom edge y 1450; a layer's caption_y overrides
   it while that layer is active; the result is clamped into [210+h, 1500]. Hidden while a holds_screen layer is on. */
(function () {
  const BOTTOM = 1450, MAX_BOTTOM = 1500, TOP_KEEP = 210, LEFT = 60, RIGHT = 140;

  TOB.system('captions', (layer, reel, ctx) => {
    const caps = reel._captions || [];
    if (!caps.length) return null;
    const layers = reel.layers || [];
    const SAFE_W = ctx.W - LEFT - RIGHT;
    const base = 74;

    TOB.waitFor(Promise.all([document.fonts.load("900 40px 'Cairo'", 'السكوات'), document.fonts.load("400 40px 'Bebas Neue'", 'SETS')]));

    const box = document.createElement('div');
    box.style.cssText = `position:absolute;left:${LEFT}px;width:${SAFE_W}px;top:0;display:none;text-align:center;white-space:nowrap;` +
      `font-family:${ctx.font.arabic};font-weight:900;color:#FFFFFF;line-height:1.3;` +
      `-webkit-text-stroke:6px #0A0A0A;paint-order:stroke fill;text-shadow:0 3px 14px rgba(10,10,10,.55)`;
    layer.appendChild(box);
    const inner = document.createElement('span');
    inner.style.cssText = 'display:inline-block;white-space:nowrap';
    box.appendChild(inner);

    let shown = -1;
    function build(i) {
      const c = caps[i];
      const first = c.tokens.find((k) => k.lang === 'ar' || k.lang === 'en');
      inner.style.direction = first && first.lang === 'ar' ? 'rtl' : 'ltr';
      inner.textContent = '';
      // consecutive English tokens share one isolate, else an RTL line reverses their order ("LEG EXTENSION")
      const toks = [];
      c.tokens.forEach((k, j) => {
        const prev = toks[toks.length - 1];
        if (prev && k.lang === 'en' && prev.lang === 'en' && (prev.j === c.keyword) === (j === c.keyword)) prev.text += ' ' + k.text;
        else toks.push({ text: k.text, lang: k.lang, j });
      });
      toks.forEach((k, n) => {
        const j = k.j;
        if (n) inner.appendChild(document.createTextNode(' '));
        const s = document.createElement('span');
        s.textContent = k.lang === 'en' ? k.text.toUpperCase() : k.text;
        if (k.lang === 'en') {
          s.className = 'en';
          s.style.cssText = `font-family:${ctx.font.display};font-weight:400;text-transform:uppercase;unicode-bidi:isolate;font-size:1.2em;letter-spacing:.02em`;
        } else if (k.lang === 'num') {
          s.className = 'num'; s.style.unicodeBidi = 'isolate';
        } else s.className = 'ar';
        if (c.keyword === j) {
          s.classList.add('kw');
          s.style.cssText += ';background:#E10600;color:#FFFFFF;padding:0 .22em;border-radius:4px;-webkit-text-stroke:0;paint-order:normal;text-shadow:none;display:inline-block;line-height:1.1';
        }
        inner.appendChild(s);
      });
      let size = base;
      box.style.fontSize = size + 'px';
      const w = inner.getBoundingClientRect().width;
      if (w > SAFE_W) { size = Math.floor(size * SAFE_W / w); box.style.fontSize = size + 'px'; }
    }

    return (t) => {
      let i = -1;
      for (let k = 0; k < caps.length; k++) if (t >= caps[k].tin && t < caps[k].tout) { i = k; break; }
      const hold = layers.some((l) => l.holds_screen && t >= l.in && t < l.out);
      if (i < 0 || hold) { box.style.display = 'none'; return; }
      box.style.display = '';
      if (i !== shown) { build(i); shown = i; }
      let bottom = BOTTOM;
      for (const l of layers) {
        if (l.caption_y != null && t >= l.in && t < l.out) bottom = bottom === BOTTOM ? l.caption_y : Math.min(bottom, l.caption_y);
      }
      const h = box.offsetHeight;
      bottom = Math.min(MAX_BOTTOM, Math.max(TOP_KEEP + h, bottom));
      box.style.top = (bottom - h - 4) + 'px';  // 4 px inset keeps the stroke ink inside the bottom edge
      box.style.display = '';
      box.style.opacity = TOB.ease.out((t - caps[i].tin) / 0.12).toFixed(3);
    };
  });
})();
