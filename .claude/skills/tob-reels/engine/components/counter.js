/* counter, two modes.
   odometer {from, to, unit, mono:true, dur}: digit columns roll from `from` to `to` over dur seconds (ease out); a
   higher digit only rolls while the digit below carries. mono=false uses Bebas instead of JetBrains Mono.
   split {before_t, after_t, labels?}: two plate frames side by side (before | after) with a label strip each. */
(function () {
  TOB.register('counter', (root, p, ctx, layer) => {
    const out = layer ? layer.out - layer.in : null;
    const S = ctx.safe, w = S.r - S.l;
    if (p.before_t != null || p.after_t != null) {
      ctx.need(p, ['before_t', 'after_t'], 'counter');
      const labels = p.labels || ['BEFORE', 'AFTER'];
      const pw = (w - 16) / 2, ph = Math.round(pw * 16 / 9);
      const box = ctx.h(root, `position:absolute;left:${S.l}px;top:380px;width:${w}px;height:${ph + 90}px`);
      [[p.before_t, labels[0], 0], [p.after_t, labels[1], 1]].forEach(([tt, lab, i]) => {
        const col = ctx.h(box, `position:absolute;left:${i * (pw + 16)}px;top:0;width:${pw}px;height:${ph + 90}px;background:#1A1A1A;border-radius:2px;overflow:hidden`);
        ctx.img(col, `position:absolute;left:0;top:0;width:${pw}px;height:${ph}px;object-fit:cover`, ctx.frameUrl(tt));
        ctx.h(col, `position:absolute;left:0;top:${ph}px;width:${pw}px;height:90px;line-height:90px;text-align:center;font-family:${ctx.font.display};font-size:68px;color:${i ? '#FFFFFF' : '#F4F4F4'};${i ? 'background:#E10600' : ''}`, lab);
      });
      return t => { ctx.enter(box, t, 0, out); };
    }
    ctx.need(p, ['from', 'to', 'dur'], 'counter');
    const mono = p.mono !== false, fs = 240, cw = mono ? 148 : 120, lh = 250;
    const n = String(Math.max(Math.abs(p.from), Math.abs(p.to))).length;
    const box = ctx.h(root, `position:absolute;left:${S.l}px;top:700px;width:${w}px;text-align:center`);
    const row = ctx.h(box, 'display:inline-flex;align-items:flex-end;gap:0');
    const cols = [];
    for (let i = 0; i < n; i++) {
      const win = ctx.h(row, `width:${cw}px;height:${lh}px;overflow:hidden;position:relative`);
      const strip = ctx.h(win, 'position:absolute;left:0;top:0;width:100%');
      for (let d = 0; d <= 10; d++) ctx.h(strip, `height:${lh}px;line-height:${lh}px;text-align:center;font-family:${mono ? ctx.font.mono : ctx.font.display};font-weight:700;font-size:${fs}px;color:#FFFFFF`, String(d % 10));
      cols.push(strip);
    }
    if (p.unit) ctx.h(row, `margin-left:24px;margin-bottom:28px;font-family:${ctx.font.display};font-size:110px;line-height:120px;color:#F4F4F4`, p.unit);
    ctx.h(box, 'width:200px;height:10px;background:#E10600;margin:24px auto 0');
    return t => {
      const k = ctx.ease.out(t / Math.max(0.001, p.dur));
      const v = Math.max(0, p.from + (p.to - p.from) * k);
      for (let i = 0; i < n; i++) {
        const place = n - 1 - i, x = v / Math.pow(10, place);
        let pos = Math.floor(x) % 10;
        if (place === 0) pos += x - Math.floor(x);
        else { const lower = (v / Math.pow(10, place - 1)) % 10; pos += TOB.clamp((lower - 9) / 1); }
        cols[i].style.transform = `translateY(${(-pos * lh).toFixed(1)}px)`;
      }
      ctx.enter(box, t, 0, out);
    };
  });
})();
