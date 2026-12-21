/* On-body muscle highlight. System layer mounted from reel._body_muscles (build.py, ruling R4/R6): polygons tracked
   by scripts/muscles_track.py in plate pixels, drawn in Triple Red at 55 % multiply plus a soft red glow, masked
   by the matching matte/%05d.png (CSS mask-image) so nothing lands on the background. It lives in the same
   camera wrapper transform as the plate and cut-out (TOB.cameraAt), so it stays on the body through camera moves.
   Multiply is done on a canvas: the plate frame is multiplied by red, then clipped to the feathered polygons. */
(function () {
  const pad = (i) => String(i).padStart(5, '0');
  const idx = (t, fps) => Math.round(t * fps + 1e-6);

  TOB.system('cutout', (layer, reel, ctx) => {
    const beats = reel._body_muscles, m = reel._media;
    if (!beats || !beats.length || !m) return null;
    const W = ctx.W, H = ctx.H, fps = reel.fps || 30, E = TOB.ease;
    const red = ctx.tokens.color.red;
    const have = new Set(m.matte_frames || []);
    const byBeat = beats.map(b => { const mp = new Map(); b.frames.forEach(f => mp.set(f.i, f)); return mp; });

    const wrap = document.createElement('div');
    wrap.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;transform-origin:0 0;z-index:10`;
    layer.appendChild(wrap);
    const mk = () => {
      const c = document.createElement('canvas');
      c.width = W; c.height = H;
      c.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;` +
        'mask-mode:luminance;-webkit-mask-mode:luminance;mask-size:100% 100%;-webkit-mask-size:100% 100%;mask-repeat:no-repeat;-webkit-mask-repeat:no-repeat';
      wrap.appendChild(c);
      return c;
    };
    const glowCv = mk(), tintCv = mk();
    const multCv = document.createElement('canvas');
    multCv.width = W; multCv.height = H;
    const plate = new Image(), matte = new Image();
    let state = null, drawn = null;

    const ring = (c, pts) => {
      c.beginPath();
      pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
      c.closePath();
      c.fill();
    };
    const rings = (frame, side) => {
      const p = frame.polys || {};
      return (side === 'left' ? [p.L] : side === 'right' ? [p.R] : [p.L, p.R]).filter(Boolean);
    };

    function draw() {
      const s = state;
      if (!s || plate._ready !== plate._url || matte._ready !== matte._url) return;
      const key = s.pf + '|' + s.bi + '|' + s.f.i;
      if (drawn === key) return;
      drawn = key;
      const mc = multCv.getContext('2d');
      mc.globalCompositeOperation = 'source-over';
      mc.drawImage(plate, 0, 0, W, H);
      mc.globalCompositeOperation = 'multiply';
      mc.fillStyle = red;
      mc.fillRect(0, 0, W, H);
      const rs = rings(s.f, s.side);
      const t = tintCv.getContext('2d');
      t.clearRect(0, 0, W, H);
      t.globalCompositeOperation = 'source-over';
      t.filter = 'blur(4px)';
      t.fillStyle = '#FFFFFF';
      t.globalAlpha = 0.55;
      rs.forEach(r => ring(t, r));
      t.filter = 'none';
      t.globalAlpha = 1;
      t.globalCompositeOperation = 'source-in';
      t.drawImage(multCv, 0, 0);
      t.globalCompositeOperation = 'source-over';
      const g = glowCv.getContext('2d');
      g.clearRect(0, 0, W, H);
      g.filter = 'blur(26px)';
      g.fillStyle = red;
      g.globalAlpha = 0.45;
      rs.forEach(r => ring(g, r));
      g.filter = 'none';
      g.globalAlpha = 1;
      const mask = `url("${matte._url}")`;
      [tintCv, glowCv].forEach(c => { c.style.maskImage = mask; c.style.webkitMaskImage = mask; });
    }
    function load(img, url) {
      if (img._url === url) return;
      img._url = url;
      img.src = url;
      TOB.waitFor(img.decode().catch(() => {}).then(() => { img._ready = url; draw(); }));
    }

    return (t) => {
      const cam = TOB.cameraAt(t);
      wrap.style.transform = `translate(${cam.tx.toFixed(2)}px,${cam.ty.toFixed(2)}px) scale(${cam.s.toFixed(5)})`;
      wrap.style.filter = cam.bx || cam.by ? 'url(#tobWhip)' : 'none';
      const fi = idx(t, fps);
      let bi = -1;
      for (let i = 0; i < beats.length; i++) if (t >= beats[i].in && t < beats[i].out) { bi = i; break; }
      const f = bi >= 0 ? byBeat[bi].get(fi) : null;
      if (!f || !f.ok || !have.has(fi)) { state = null; wrap.style.display = 'none'; return; }
      wrap.style.display = '';
      const b = beats[bi];
      const a = E.out((t - b.in) / 0.25) * (1 - E.out((t - b.out + 0.2) / 0.2));
      wrap.style.opacity = Math.max(0, Math.min(1, a)).toFixed(3);
      const pf = Math.min(fi, m.plate_frames - 1);
      state = { f, bi, pf, side: b.side };
      load(plate, `${m.plate}/${pad(pf)}.jpg`);
      load(matte, `${m.matte}/${pad(fi)}.png`);
      draw();
    };
  });
})();
