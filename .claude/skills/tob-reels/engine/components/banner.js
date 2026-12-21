/* banner {text, sub?}: full-width Triple Red strip with a Bebas label (e.g. MYTH, FACT, STEP 1). */
(function () {
  TOB.register('banner', (root, p, ctx, layer) => {
    ctx.need(p, ['text'], 'banner');
    const out = layer ? layer.out - layer.in : null;
    const S = ctx.safe, w = S.r - S.l, hgt = p.sub ? 190 : 130;
    const box = ctx.h(root, `position:absolute;left:${S.l}px;top:${p.y != null ? p.y : 300}px;width:${w}px;height:${hgt}px;background:#E10600;border-radius:2px`);
    ctx.h(box, `position:absolute;left:0;top:0;width:${w}px;height:${p.sub ? 120 : 130}px;line-height:${p.sub ? 124 : 134}px;text-align:center;font-family:${ctx.fam(p.text)};font-size:112px;color:#FFFFFF;white-space:nowrap`, p.text);
    if (p.sub) ctx.h(box, `position:absolute;left:0;top:118px;width:${w}px;text-align:center;font-family:${ctx.font.ui};font-weight:700;font-size:30px;letter-spacing:.06em;text-transform:uppercase;color:#FFFFFF`, p.sub);
    return t => { ctx.enter(box, t, 0, out); };
  });
})();