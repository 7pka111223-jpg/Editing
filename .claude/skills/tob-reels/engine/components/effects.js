/* Matte effects on the cut-out, mounted from reel.effects (ruling R4). tint = luminance-preserving multiply with a
   TOB colour, outline = edge stroke (+ glow) of the cut-out, flash = full-frame white flash on the front layer.
   Colours are token colours only. Everything is a pure function of t (deterministic seeking). */
(function () {
  const COLORS = { red: '#E10600', chalk: '#F4F4F4', white: '#FFFFFF' };
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.substr(i, 2), 16) / 255);
  function colour(name) {
    const hex = COLORS[name || 'red'] || (Object.values(COLORS).indexOf(String(name).toUpperCase()) >= 0 ? String(name).toUpperCase() : null);
    if (!hex) throw new Error(`effect colour '${name}' is not a TOB colour (red, chalk, white)`);
    return { hex, rgb: rgb(hex) };
  }
  const amountAt = (e, t, ramp) => {
    const E = TOB.ease;
    return E.out((t - e.in) / ramp) * (1 - E.out((t - e.out) / ramp));
  };
  const LUM = [0.2126, 0.7152, 0.0722];

  TOB.system('front', (layer, reel, ctx) => {
    const fx = (reel.effects || []);
    if (!fx.length) return null;
    fx.forEach((e) => { if (e.type !== 'flash') colour(e.color || (e.type === 'tint' ? 'red' : 'chalk')); });
    const tints = fx.filter((e) => e.type === 'tint'), outs = fx.filter((e) => e.type === 'outline');
    const flashes = fx.filter((e) => e.type === 'flash');

    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('width', '0'); svg.setAttribute('height', '0'); svg.style.position = 'absolute';
    svg.innerHTML = '<filter id="tobFx" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">' +
      '<feColorMatrix id="tobFxTint" in="SourceGraphic" type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 1 0" result="tinted"/>' +
      '<feMorphology id="tobFxDil" in="SourceAlpha" operator="dilate" radius="0" result="dil"/>' +
      '<feComposite in="dil" in2="SourceAlpha" operator="out" result="ring"/>' +
      '<feFlood id="tobFxCol" flood-color="#F4F4F4" result="col"/>' +
      '<feComposite in="col" in2="ring" operator="in" result="stroke"/>' +
      '<feGaussianBlur id="tobFxGlow" in="stroke" stdDeviation="0" result="glow"/>' +
      '<feMerge><feMergeNode in="glow"/><feMergeNode in="stroke"/><feMergeNode in="tinted"/></feMerge></filter>';
    TOB.stage.appendChild(svg);

    const flash = document.createElement('div');
    flash.style.cssText = `position:absolute;left:0;top:0;width:${ctx.W}px;height:${ctx.H}px;background:#FFFFFF;opacity:0;display:none`;
    layer.appendChild(flash);
    const $ = (id) => document.getElementById(id);

    return (t) => {
      const c = TOB.cutout;
      if (c) {
        let ta = 0, tc = null;
        for (const e of tints) { const a = amountAt(e, t, 0.15); if (a > ta) { ta = a; tc = colour(e.color || 'red').rgb; } }
        let oa = 0, oe = null;
        for (const e of outs) { const a = amountAt(e, t, 0.15); if (a > oa) { oa = a; oe = e; } }
        if (ta < 0.003 && oa < 0.003) c.img.style.filter = 'none';
        else {
          const m = [];
          for (let r = 0; r < 3; r++) {
            const row = LUM.map((l, k) => (tc ? (1 - ta) * (k === r ? 1 : 0) + ta * l * tc[r] : (k === r ? 1 : 0)));
            m.push(row[0], row[1], row[2], 0, 0);
          }
          m.push(0, 0, 0, 1, 0);
          $('tobFxTint').setAttribute('values', m.map((v) => v.toFixed(4)).join(' '));
          if (oe && oa >= 0.003) {
            $('tobFxDil').setAttribute('radius', Math.max(0.01, (oe.width != null ? oe.width : 6) * oa).toFixed(2));
            $('tobFxCol').setAttribute('flood-color', colour(oe.color || 'chalk').hex);
            $('tobFxGlow').setAttribute('stdDeviation', ((oe.glow || 0) * oa).toFixed(2));
          } else {
            $('tobFxDil').setAttribute('radius', '0');
            $('tobFxGlow').setAttribute('stdDeviation', '0');
          }
          c.img.style.filter = 'url(#tobFx)';
        }
      }
      let fo = 0;
      for (const e of flashes) {
        if (t >= e.in && t < e.out) fo = Math.max(fo, 1 - TOB.ease.out((t - e.in) / (e.out - e.in)));
      }
      flash.style.display = fo > 0.003 ? '' : 'none';
      flash.style.opacity = fo.toFixed(4);
    };
  });
})();
