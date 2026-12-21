/* pip {src_t_in, src_t_out, x, y, size}: square picture-in-picture of the plate. Source time runs src_t_in ->
   src_t_out across the layer. Must sit inside the safe area; chalk border, no rounding. */
(function () {
  TOB.register('pip', (root, p, ctx, layer) => {
    ctx.need(p, ['src_t_in', 'src_t_out', 'x', 'y', 'size'], 'pip');
    const S = ctx.safe;
    if (p.x < S.l || p.y < S.t || p.x + p.size > S.r || p.y + p.size > S.b) throw new Error('pip must sit inside the safe area');
    const dur = layer ? layer.out - layer.in : 1, out = layer ? dur : null;
    const box = ctx.h(root, `position:absolute;left:${p.x}px;top:${p.y}px;width:${p.size}px;height:${p.size}px;border:4px solid #F4F4F4;box-sizing:border-box;overflow:hidden;background:#1A1A1A`);
    const im = ctx.img(box, `position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover`, ctx.frameUrl(p.src_t_in));
    return t => {
      im.tobSet(ctx.frameUrl(p.src_t_in + (p.src_t_out - p.src_t_in) * TOB.clamp(t / Math.max(0.001, dur))));
      ctx.enter(box, t, 0, out, 30);
    };
  });
})();
