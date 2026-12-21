/* callout {kind:"line"|"arrow"|"x"|"ring", points:[[x,y],...]}: freeze-frame annotations drawn on over 0.5 s.
   line/arrow need 2+ points (chalk); x/ring mark points[0] (Triple Red, glow). Points are absolute px inside the safe area. */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const mk = (parent, tag, attrs) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };
  TOB.register('callout', (root, p, ctx, layer) => {
    ctx.need(p, ['kind', 'points'], 'callout');
    const kinds = { line: 2, arrow: 2, x: 1, ring: 1 };
    if (!(p.kind in kinds)) throw new Error("callout: kind must be line, arrow, x or ring");
    if (!Array.isArray(p.points) || p.points.length < kinds[p.kind]) throw new Error(`callout ${p.kind}: needs ${kinds[p.kind]}+ points`);
    const S = ctx.safe, R = 80;
    p.points.forEach(([x, y]) => {
      const m = p.kind === 'ring' ? R + 8 : p.kind === 'x' ? 70 : 20;
      if (x - m < S.l || x + m > S.r || y - m < S.t || y + m > S.b) throw new Error('callout point is outside the safe area');
    });
    const out = layer ? layer.out - layer.in : null;
    const svg = mk(root, 'svg', { width: ctx.W, height: ctx.H, viewBox: `0 0 ${ctx.W} ${ctx.H}` });
    svg.style.cssText = 'position:absolute;left:0;top:0';
    const red = p.kind === 'x' || p.kind === 'ring';
    const col = red ? '#E10600' : '#F4F4F4';
    const g = mk(svg, 'g', {});
    g.style.filter = red ? ctx.glow('red', 14) : 'none';
    const strokes = [];
    const stroke = el => { el.setAttribute('pathLength', 100); el.setAttribute('stroke-dasharray', 100); strokes.push(el); };
    const base = { fill: 'none', stroke: col, 'stroke-width': red ? 14 : 8, 'stroke-linecap': 'butt', 'stroke-linejoin': 'miter' };
    let head = null;
    const P = p.points;
    if (p.kind === 'line' || p.kind === 'arrow') {
      stroke(mk(g, 'polyline', Object.assign({ points: P.map(q => q.join(',')).join(' ') }, base)));
      P.forEach(q => mk(g, 'rect', { x: q[0] - 9, y: q[1] - 9, width: 18, height: 18, fill: col }));
      if (p.kind === 'arrow') {
        const a = P[P.length - 2], b = P[P.length - 1], ang = Math.atan2(b[1] - a[1], b[0] - a[0]), L = 46, s = 0.5;
        const pt = d => [b[0] - L * Math.cos(ang + d), b[1] - L * Math.sin(ang + d)].map(v => v.toFixed(1)).join(',');
        head = mk(g, 'polygon', { points: `${b[0]},${b[1]} ${pt(s)} ${pt(-s)}`, fill: col });
      }
    } else if (p.kind === 'x') {
      const [x, y] = P[0], r = 50;
      stroke(mk(g, 'path', Object.assign({ d: `M${x - r} ${y - r} L${x + r} ${y + r}` }, base)));
      stroke(mk(g, 'path', Object.assign({ d: `M${x + r} ${y - r} L${x - r} ${y + r}` }, base)));
    } else {
      stroke(mk(g, 'circle', Object.assign({ cx: P[0][0], cy: P[0][1], r: R, transform: `rotate(-90 ${P[0][0]} ${P[0][1]})` }, base)));
    }
    return t => {
      const k = ctx.ease.out(t / 0.5), fade = out == null ? 1 : 1 - ctx.ease.out((t - out) / 0.3);
      strokes.forEach((s, i) => s.setAttribute('stroke-dashoffset', (100 * (1 - TOB.clamp(k * strokes.length - i))).toFixed(2)));
      if (head) head.style.opacity = k > 0.95 ? '1' : '0';
      svg.style.opacity = fade.toFixed(3);
    };
  });
})();
