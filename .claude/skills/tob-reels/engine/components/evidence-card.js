/* evidence-card {claim_index}: reads reel.claims[i]; prints the claim and "author, year, journal" joined by middle dots. */
(function () {
  TOB.register('evidence-card', (root, p, ctx, layer) => {
    ctx.need(p, ['claim_index'], 'evidence-card');
    const c = (TOB.reel.claims || [])[p.claim_index];
    if (!c || !c.author || c.year == null || !c.journal) throw new Error(`claim needs author, year, journal (claims[${p.claim_index}])`);
    const out = layer ? layer.out - layer.in : null;
    const S = ctx.safe, w = S.r - S.l;
    const box = ctx.h(root, `position:absolute;left:${S.l}px;top:820px;width:${w}px;background:#1A1A1A;border-radius:2px`);
    ctx.h(box, 'position:absolute;left:0;top:0;width:12px;height:100%;background:#E10600');
    const inner = ctx.h(box, 'padding:44px 48px 44px 64px');
    ctx.h(inner, `font-family:${ctx.font.ui};font-weight:700;font-size:28px;letter-spacing:.06em;text-transform:uppercase;color:#E10600`, 'EVIDENCE');
    if (c.text) ctx.h(inner, `margin-top:18px;font-family:${ctx.fam(c.text)};font-size:78px;line-height:84px;color:#FFFFFF`, c.text);
    ctx.h(inner, `margin-top:26px;font-family:${ctx.font.mono};font-weight:700;font-size:30px;line-height:42px;color:#F4F4F4`, [c.author, c.year, c.journal].join(' \u00b7 '));
    return t => { ctx.enter(box, t, 0, out); };
  });
})();
