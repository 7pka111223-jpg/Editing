/* glass-card {to, from=0, dur=1.6, label='TOTAL LIFTED', unit='KG'}: three.js onyx glass card rotating in from edge-on
   with a JetBrains Mono counter. Everything is a pure function of localT (no animation clock). */
(function () {
  TOB.register('glass-card', (root, p, ctx, layer) => {
    ctx.need(p, ['to'], 'glass-card');
    const out = layer ? layer.out - layer.in : null;
    const from = p.from || 0, dur = p.dur || 1.6, label = String(p.label || 'TOTAL LIFTED').toUpperCase(), unit = p.unit == null ? 'KG' : p.unit;
    const W = ctx.W, H = ctx.H, canvas = ctx.h(root, `position:absolute;left:0;top:0;width:${W}px;height:${H}px`, null, 'canvas');
    canvas.width = W; canvas.height = H;
    let S = null, lastT = 0, lastN = -1;
    const CW = 1100, CH = 690;

    TOB.waitFor((async () => {
      const L = await TOB.three.load(), T = L.T;
      await Promise.all([TOB.three.needFont('700 40px "Inter"', 'Inter'), TOB.three.needFont('700 230px "JetBrains Mono"', 'JetBrains Mono'),
        TOB.three.needFont('400 120px "Bebas Neue"', 'Bebas Neue')]);
      const renderer = TOB.three.renderer(L, canvas, W, H), { scene, camera } = TOB.three.scene(L, renderer, W, H);
      const card = new T.Group(); scene.add(card);
      const cw = 1.9, ch = cw * CH / CW, cd = 0.1;
      const glass = new T.MeshPhysicalMaterial({ color: 0x1a1a1a, metalness: 0, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.12,
        transparent: true, opacity: 0.9 });
      card.add(new T.Mesh(new L.RoundedBoxGeometry(cw, ch, cd, 3, 0.01), glass));
      const tc = document.createElement('canvas'); tc.width = CW; tc.height = CH;
      const tex = new T.CanvasTexture(tc); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8;
      const face = new T.Mesh(new T.PlaneGeometry(cw, ch), new T.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false }));
      face.position.z = cd / 2 + 0.002; card.add(face);
      S = { renderer, scene, camera, card, tc, c: tc.getContext('2d'), tex };
      draw(lastT);
    })());

    function face(n) {
      const c = S.c;
      c.clearRect(0, 0, CW, CH);
      c.strokeStyle = 'rgba(244,244,244,0.35)'; c.lineWidth = 3; c.strokeRect(1.5, 1.5, CW - 3, CH - 3);
      c.fillStyle = 'rgba(244,244,244,0.65)'; c.font = '700 40px "Inter"'; c.letterSpacing = '5px'; c.fillText(label, 70, 110);
      c.letterSpacing = '0px';
      c.fillStyle = '#F4F4F4'; c.font = '700 230px "JetBrains Mono"'; c.fillText(n.toLocaleString('en-US'), 60, 400);
      if (unit) { c.font = '400 120px "Bebas Neue"'; c.fillText(unit, CW - 70 - c.measureText(unit).width, 400); }
      c.fillStyle = '#E10600'; c.fillRect(70, 450, 150, 12);
      c.fillStyle = 'rgba(244,244,244,0.7)'; c.font = '700 34px "JetBrains Mono"'; c.fillText('@tripleonebars', 70, 610);
      S.tex.needsUpdate = true;
    }

    function draw(t) {
      if (!S) return;
      const n = Math.round(from + (p.to - from) * ctx.ease.out(t / dur));
      if (n !== lastN) { lastN = n; face(n); }
      const k = ctx.ease.out(t / 0.9), r = x => x * Math.PI / 180;
      S.card.rotation.set(r(16 * (1 - k) + 5 * k - 3 * TOB.clamp((t - 0.9) / 2.4)), r(-92 * (1 - k) - 4 * k + 13 * ctx.ease.soft((t - 0.9) / 2.4)), 0);
      S.card.position.y = -0.35 * (1 - k);
      S.renderer.render(S.scene, S.camera);
    }
    return t => { lastT = t; draw(t); ctx.enter(canvas, t, 0, out, 30); };
  });
})();

