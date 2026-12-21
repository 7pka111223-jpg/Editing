/* name-card {name, role}: steel square panel, red left bar, Bebas name, Inter role. Lower-left, above the caption band. */
(function () {
  TOB.register('name-card', (root, p, ctx, layer) => {
    ctx.need(p, ['name', 'role'], 'name-card');
    const out = layer ? layer.out - layer.in : null;
    const box = ctx.h(root, `position:absolute;left:${ctx.safe.l}px;top:1020px;width:640px;height:170px;background:#1A1A1A;border-radius:2px`);
    ctx.h(box, 'position:absolute;left:0;top:0;width:12px;height:170px;background:#E10600');
    ctx.h(box, `position:absolute;left:44px;top:14px;font-family:${ctx.fam(p.name)};font-size:96px;line-height:110px;color:#FFFFFF;white-space:nowrap`, p.name);
    ctx.h(box, `position:absolute;left:46px;top:116px;font-family:${ctx.font.ui};font-weight:700;font-size:30px;letter-spacing:.06em;text-transform:uppercase;color:#F4F4F4`, p.role);
    return t => { ctx.enter(box, t, 0, out); };
  });
})();
