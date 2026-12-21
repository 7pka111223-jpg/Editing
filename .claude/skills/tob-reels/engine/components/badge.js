/* badge {text}: extruded medal in graphite metal with chalk Bebas Neue lettering and a Triple Red rim. text is "#1" or a
   level name (WARRIORS / SPARTANS / LEGENDS). Lettering is real extruded Bebas Neue (TTF converted at load time). */
(function () {
  TOB.register('badge', (root, p, ctx, layer) => {
    ctx.need(p, ['text'], 'badge');
    const out = layer ? layer.out - layer.in : null, text = String(p.text).toUpperCase();
    const W = ctx.W, H = ctx.H, canvas = ctx.h(root, `position:absolute;left:0;top:0;width:${W}px;height:${H}px`, null, 'canvas');
    canvas.width = W; canvas.height = H;
    let S = null, lastT = 0;

    TOB.waitFor((async () => {
      const L = await TOB.three.load(), T = L.T;
      const font = TOB.three.bebasFont(L);
      const renderer = TOB.three.renderer(L, canvas, W, H), { scene, camera } = TOB.three.scene(L, renderer, W, H);
      const group = new T.Group(); scene.add(group);
      const bw = 1.85, bh = 1.85, sq = (w, h, r) => {
        const s = new T.Shape(); s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.lineTo(w / 2, -h / 2 + r); s.lineTo(w / 2, h / 2 - r);
        s.lineTo(w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2); s.lineTo(-w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.closePath(); return s;
      };
      const rim = new T.Mesh(new T.ExtrudeGeometry(sq(bw, bh, 0.1), { depth: 0.16, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2 }),
        new T.MeshLambertMaterial({ color: 0x8C0400, emissive: 0x8C0400, envMapIntensity: 0 }));
      rim.position.z = -0.08; group.add(rim);
      const plate = new T.Mesh(new T.ExtrudeGeometry(sq(bw - 0.2, bh - 0.2, 0.05), { depth: 0.1, bevelEnabled: false }),
        new T.MeshStandardMaterial({ color: 0x262626, metalness: 0.8, roughness: 0.5 }));
      plate.position.z = 0.06; group.add(plate);
      const geo = new L.TextGeometry(text, { font, size: 1, depth: 0.16, curveSegments: 6, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 2 });
      geo.computeBoundingBox();
      const bb = geo.boundingBox, tw = bb.max.x - bb.min.x, th = bb.max.y - bb.min.y;
      const k = Math.min(1.4 / tw, 0.95 / th);
      const letters = new T.Mesh(geo, new T.MeshStandardMaterial({ color: 0xF4F4F4, metalness: 0.9, roughness: 0.3 }));
      letters.scale.set(k, k, 1);
      letters.position.set(-(bb.min.x + tw / 2) * k, -(bb.min.y + th / 2) * k, 0.18);
      group.add(letters);
      S = { renderer, scene, camera, group };
      draw(lastT);
    })());

    function draw(t) {
      if (!S) return;
      const k = ctx.ease.out(t / 1.1), r = x => x * Math.PI / 180;
      S.group.rotation.set(r(-6 * Math.sin(t * 1.4)), r(-150 * (1 - k) + 10 * Math.sin(t * 1.1) * k), 0);
      S.group.scale.setScalar(0.85 + 0.15 * k);
      S.renderer.render(S.scene, S.camera);
    }
    return t => { lastT = t; draw(t); ctx.enter(canvas, t, 0, out, 30); };
  });
})();
