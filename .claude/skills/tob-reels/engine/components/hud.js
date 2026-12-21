/* hud {kind:"timer"|"reps", start, end, x?, y?}: mono counter that runs start->end across the layer.
   timer = mm:ss, reps = REP nn/end. Steel square panel, one red tick. */
(function () {
  TOB.register('hud', (root, p, ctx, layer) => {
    ctx.need(p, ['kind', 'start', 'end'], 'hud');
    if (p.kind !== 'timer' && p.kind !== 'reps') throw new Error("hud: kind must be 'timer' or 'reps'");
    const dur = layer ? layer.out - layer.in : 1, out = layer ? dur : null;
    const box = ctx.h(root, `position:absolute;left:${p.x != null ? p.x : ctx.safe.l}px;top:${p.y != null ? p.y : 230}px;height:112px;width:max-content;white-space:nowrap;background:#1A1A1A;border-radius:2px`);
    const row = ctx.h(box, 'height:112px;padding:0 36px 0 40px;display:flex;align-items:center;gap:20px');
    ctx.h(box, 'position:absolute;left:0;top:0;width:10px;height:112px;background:#E10600');
    const label = ctx.h(row, `font-family:${ctx.font.ui};font-weight:700;font-size:24px;letter-spacing:.06em;color:#F4F4F4`, p.kind === 'timer' ? 'TIME' : 'REP');
    const num = ctx.h(row, `font-family:${ctx.font.mono};font-weight:700;font-size:68px;color:#FFFFFF;min-width:${p.kind === 'timer' ? 190 : 100}px`);
    const two = n => String(n).padStart(2, '0');
    let tail = null;
    if (p.kind === 'reps') tail = ctx.h(row, `font-family:${ctx.font.mono};font-weight:700;font-size:40px;color:#F4F4F4`, '/' + two(p.end));
    return t => {
      const k = TOB.clamp(t / Math.max(0.001, dur));
      const v = p.start + (p.end - p.start) * k;
      if (p.kind === 'timer') { const s = Math.max(0, Math.round(v)); num.textContent = two(Math.floor(s / 60)) + ':' + two(s % 60); }
      else num.textContent = two(Math.floor(v + 1e-6));
      ctx.enter(box, t, 0, out, 30);
    };
  });
})();