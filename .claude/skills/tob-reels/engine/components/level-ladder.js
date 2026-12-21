/* level-ladder {teaser, reveal_at:[s,s,s], highlight, thumbs?}: rows LEGENDS, SPARTANS, WARRIORS top to bottom on a
   steel board. reveal_at[i] is the layer-local enter time of row i. teaser = blurred thumbs, no highlight.
   Otherwise the highlighted row gets a Triple Red bar (+ glow) right after the last row lands.
   thumbs = optional [t,t,t] plate times, one square thumbnail per row. */
(function () {
  const LEVELS = ['LEGENDS', 'SPARTANS', 'WARRIORS'];
  TOB.register('level-ladder', (root, p, ctx, layer) => {
    ctx.need(p, ['teaser', 'reveal_at'], 'level-ladder');
    if (!Array.isArray(p.reveal_at) || p.reveal_at.length !== 3) throw new Error('level-ladder: reveal_at needs 3 times');
    if (!p.teaser && LEVELS.indexOf(p.highlight) < 0) throw new Error('level-ladder: highlight must be exactly WARRIORS, SPARTANS or LEGENDS');
    if (p.thumbs && p.thumbs.length !== 3) throw new Error('level-ladder: thumbs needs 3 plate times');
    const out = layer ? layer.out - layer.in : null;
    const S = ctx.safe, X = S.l + 30, Wd = S.r - S.l - 60, RH = 200, GAP = 24, Y0 = 600;
    const rows = LEVELS.map((name, i) => {
      const row = ctx.h(root, `position:absolute;left:${X}px;top:${Y0 + i * (RH + GAP)}px;width:${Wd}px;height:${RH}px;background:#1A1A1A;border-radius:2px`);
      row.dataset.role = 'row';
      ctx.h(row, `position:absolute;left:0;top:${RH - 2}px;width:${Wd}px;height:2px;background:#F4F4F4;opacity:.18`);
      const hl = ctx.h(row, `position:absolute;left:0;top:0;width:${Wd}px;height:${RH}px;background:#E10600;border-radius:2px;transform-origin:left;transform:scaleX(0);filter:${ctx.glow('red', 14)}`);
      const label = ctx.h(row, `position:absolute;left:44px;top:0;line-height:${RH}px;font-family:${ctx.font.display};font-size:132px;color:#F4F4F4;white-space:nowrap`, name);
      if (p.thumbs) {
        const frame = ctx.h(row, `position:absolute;right:20px;top:20px;width:160px;height:160px;overflow:hidden;border:3px solid #F4F4F4;box-sizing:border-box;border-radius:2px`);
        ctx.img(frame, `position:absolute;left:-20px;top:0;width:200px;height:200px;object-fit:cover;${p.teaser ? 'filter:blur(14px)' : ''}`, ctx.frameUrl(p.thumbs[i]));
      }
      if (p.teaser) label.style.opacity = '.55';
      return { row, hl, label, name };
    });
    const hlAt = Math.max(...p.reveal_at) + 0.2;
    return t => {
      rows.forEach((r, i) => {
        ctx.enter(r.row, t, p.reveal_at[i], out, 30);
        const on = !p.teaser && r.name === p.highlight;
        const k = on ? ctx.ease.out((t - hlAt) / 0.35) : 0;
        r.hl.style.transform = `scaleX(${k.toFixed(4)})`;
        r.hl.style.display = k > 0.003 ? '' : 'none';
        r.label.style.color = on && k > 0.5 ? '#FFFFFF' : '#F4F4F4';
        r.label.style.opacity = p.teaser ? '.55' : (on || !p.highlight ? '1' : String(1 - 0.5 * ctx.ease.out((t - hlAt) / 0.35)));
      });
    };
  });
})();
