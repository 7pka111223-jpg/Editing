/* offer-cta {headline, keyword}: headline, red block `DM "KEYWORD"`, and @tripleonebars. Always prints both. */
(function () {
  TOB.register('offer-cta', (root, p, ctx, layer) => {
    ctx.need(p, ['headline', 'keyword'], 'offer-cta');
    const out = layer ? layer.out - layer.in : null;
    const S = ctx.safe, w = S.r - S.l;
    const box = ctx.h(root, `position:absolute;left:${S.l}px;top:520px;width:${w}px;text-align:center`);
    ctx.h(box, `font-family:${ctx.fam(p.headline)};font-size:116px;line-height:112px;color:#FFFFFF`, p.headline);
    const block = ctx.h(box, 'margin-top:60px;background:#E10600;border-radius:2px;padding:24px 0');
    ctx.h(block, `font-family:${ctx.font.display};font-size:128px;line-height:130px;color:#FFFFFF;white-space:nowrap`, `DM "${p.keyword}"`);
    ctx.h(box, `margin-top:36px;font-family:${ctx.font.mono};font-weight:700;font-size:52px;color:#F4F4F4`, '@tripleonebars');
    return t => { ctx.enter(box, t, 0, out); };
  });
})();