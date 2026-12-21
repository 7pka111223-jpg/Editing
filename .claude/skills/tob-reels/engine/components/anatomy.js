/* anatomy {muscle, assist?:[], view:'front'|'back', turn_at?:s|null, label_lang:'en'|'ar'|'both', side?:'left'|'right'}
   TOB body diagram: graphite body, chalk outline, target in Triple Red + glow, assists chalk @0.35, label card below.
   SVGs and muscles.json are inlined by build.py (reel._anatomy, reel._muscles). turn_at (s, layer-relative) swaps
   the view with a 0.5 s horizontal squeeze. Box 400x800 on the left (x 60) or right (x 540) of the safe area. */
(function () {
  const CW = 480, BW = 400, BH = 800, TOP = 300;
  TOB.register('anatomy', (root, p, ctx, layer) => {
    ctx.need(p, ['muscle', 'view'], 'anatomy');
    const A = TOB.reel._anatomy, M = TOB.reel._muscles;
    if (!A || !M) throw new Error('anatomy: figure assets missing (build the reel with build.py)');
    const info = M.find(m => m.id === p.muscle);
    if (!info) throw new Error("anatomy: unknown muscle '" + p.muscle + "'");
    const assist = p.assist || [];
    assist.forEach(a => { if (!M.some(m => m.id === a)) throw new Error("anatomy: unknown assist muscle '" + a + "'"); });
    if (!A[p.view]) throw new Error("anatomy: view must be 'front' or 'back'");
    const x0 = p.side === 'right' ? ctx.safe.r - BW : ctx.safe.l;
    const out = layer ? layer.out - layer.in : null;
    const wrap = ctx.h(root, `position:absolute;left:${x0}px;top:${TOP}px;width:${BW}px;height:${BH + 260}px`);
    const stage = ctx.h(wrap, `position:absolute;left:0;top:0;width:${BW}px;height:${BH}px`);
    const views = {};
    const mk = v => {
      const box = ctx.h(stage, `position:absolute;left:0;top:0;width:${BW}px;height:${BH}px`);
      box.innerHTML = A[v];
      const svg = box.querySelector('svg');
      svg.setAttribute('width', BW); svg.setAttribute('height', BH);
      svg.style.cssText = 'display:block;overflow:visible';
      svg.querySelectorAll('path').forEach(e => e.setAttribute('vector-effect', 'non-scaling-stroke'));
      const lit = (id, fill, op) => { const e = svg.querySelector('#m-' + id); if (e) { e.setAttribute('fill', fill); e.setAttribute('fill-opacity', op); } return e; };
      // order: base shapes, target glow, assists, target. Assist = chalk at 0.35 pre-blended onto graphite (#6E6E6E, opaque), so the red glow never mixes with a translucent layer and stays on-palette
      const g = svg.querySelector('g');
      const t = lit(p.muscle, '#E10600', 1);
      if (t) t.setAttribute('stroke', '#E10600');
      if (t) { const gl = t.cloneNode(); gl.removeAttribute('id'); gl.style.filter = ctx.glow('red', 10); g.appendChild(gl); }
      assist.forEach(a => { const e = lit(a, '#6E6E6E', 1); if (e) g.appendChild(e); });
      if (t) g.appendChild(t);
      views[v] = box;
    };
    mk('front'); mk('back');
    const lang = p.label_lang || 'en';
    const card = ctx.h(wrap, `position:absolute;left:${p.side === 'right' ? BW - CW : 0}px;top:${BH + 40}px;width:${CW}px;background:#1A1A1A;border-radius:2px;padding:14px 24px 16px 44px;box-sizing:border-box`);
    ctx.h(card, 'position:absolute;left:0;top:0;width:12px;height:100%;background:#E10600');
    if (lang !== 'ar') ctx.h(card, `font-family:${ctx.font.display};font-size:72px;line-height:80px;color:#FFFFFF;white-space:nowrap`, info.en);
    if (lang !== 'en') ctx.h(card, `font-family:${ctx.font.arabic};font-weight:900;font-size:${lang === 'both' ? 34 : 48}px;line-height:${lang === 'both' ? 50 : 62}px;color:${lang === 'both' ? '#F4F4F4' : '#FFFFFF'};direction:rtl;text-align:right;white-space:${lang === 'both' ? 'nowrap' : 'normal'}`, info.ar);
    const other = p.view === 'front' ? 'back' : 'front';
    const D = 0.5;
    return t => {
      const o = ctx.enter(wrap, t, 0, out);
      let v = p.view, sx = 1;
      if (p.turn_at != null) {
        const k = (t - (p.turn_at - D / 2)) / D;
        if (k >= 1) v = other;
        else if (k > 0) { const e = ctx.ease.inOut(k); v = e < 0.5 ? p.view : other; sx = Math.abs(1 - 2 * e); }
      }
      views.front.style.display = v === 'front' ? '' : 'none';
      views.back.style.display = v === 'back' ? '' : 'none';
      stage.style.transform = `scaleX(${Math.max(sx, 0.001).toFixed(4)})`;
    };
  });
})();
