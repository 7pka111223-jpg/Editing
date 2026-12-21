/* Footage plate, camera and cut-out. System layers mounted from reel.source / plate / camera (ruling R4).
   Frames: <_media.plate>/%05d.jpg (0-based, frame i = reel time i/fps), <_media.cut>/%05d.png (RGBA, only listed
   in _media.cut_frames). TOB.cameraAt(t) -> {s,tx,ty,bx,by} is shared by the plate and the cut-out, so the
   cut-out always sits exactly on the person in the plate. TOB.cutout = {img, wrap} lets effects.js style it. */
(function () {
  const pad = (i) => String(i).padStart(5, '0');
  const defaultDur = { cut: 0, smooth: 0.5, whip: 0.25 };

  function cameraAt(t) {
    const reel = TOB.reel, W = TOB.W, H = TOB.H, E = TOB.ease;
    const kfs = (reel.camera || []).slice().sort((a, b) => a.t - b.t);
    let st = { s: 1, cx: 0.5, cy: 0.5 }, bx = 0, by = 0;
    for (const k of kfs) {
      if (k.t > t) break;
      const to = { s: k.scale != null ? k.scale : st.s, cx: k.cx != null ? k.cx : st.cx, cy: k.cy != null ? k.cy : st.cy };
      const move = k.move || 'smooth';
      const dur = k.dur != null ? k.dur : defaultDur[move];
      const p = dur > 0 && move !== 'cut' ? (t - k.t) / dur : 1;
      if (p >= 1) { st = to; bx = by = 0; continue; }
      const e = E.inOut(p);
      const from = st;
      st = { s: from.s + (to.s - from.s) * e, cx: from.cx + (to.cx - from.cx) * e, cy: from.cy + (to.cy - from.cy) * e };
      if (move === 'whip') {
        const amt = 60 * Math.sin(Math.PI * Math.min(1, Math.max(0, p)));
        const horiz = Math.abs(to.cx - from.cx) * W >= Math.abs(to.cy - from.cy) * H;
        bx = horiz ? amt : 0; by = horiz ? 0 : amt;
      }
      break;
    }
    const s = st.s;
    const lo = (v) => (s > 1 ? Math.min(1 - 0.5 / s, Math.max(0.5 / s, v)) : 0.5);
    const cx = lo(st.cx), cy = lo(st.cy);
    return { s, tx: W / 2 - cx * W * s, ty: H / 2 - cy * H * s, bx, by };
  }
  TOB.cameraAt = cameraAt;

  function whipFilter() {
    if (document.getElementById('tobWhip')) return;
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('width', '0'); svg.setAttribute('height', '0'); svg.style.position = 'absolute';
    svg.innerHTML = '<filter id="tobWhip" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB"><feGaussianBlur id="tobWhipBlur" stdDeviation="0 0"/></filter>';
    TOB.stage.appendChild(svg);
  }

  function frameImg(wrap, W, H) {
    const img = new Image();
    img.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;display:none`;
    img.decoding = 'sync';
    wrap.appendChild(img);
    return img;
  }
  function show(img, url) {
    if (url == null) { img.style.display = 'none'; return; }
    if (img._url !== url) {
      img._url = url;
      img.src = url;
      TOB.waitFor(img.decode().catch(() => {}));
    }
    img.style.display = '';
  }
  function place(wrap, cam) {
    wrap.style.transform = `translate(${cam.tx.toFixed(2)}px,${cam.ty.toFixed(2)}px) scale(${cam.s.toFixed(5)})`;
    wrap.style.filter = cam.bx || cam.by ? 'url(#tobWhip)' : 'none';
  }
  function mkWrap(layer, W, H) {
    const wrap = document.createElement('div');
    wrap.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;transform-origin:0 0`;
    layer.appendChild(wrap);
    return wrap;
  }
  const idx = (t, fps) => Math.round(t * fps + 1e-6);

  TOB.system('plate', (layer, reel, ctx) => {
    if (!reel._media) return null;
    const m = reel._media, fps = reel.fps || 30;
    whipFilter();
    const wrap = mkWrap(layer, ctx.W, ctx.H), img = frameImg(wrap, ctx.W, ctx.H);
    return (t) => {
      const cam = cameraAt(t);
      place(wrap, cam);
      const f = idx(t, fps);
      show(img, m.plate_frames > 0 ? `${m.plate}/${pad(Math.min(f, m.plate_frames - 1))}.jpg` : null);
      const b = document.getElementById('tobWhipBlur');
      if (b) b.setAttribute('stdDeviation', `${cam.bx.toFixed(2)} ${cam.by.toFixed(2)}`);
    };
  });

  TOB.system('cutout', (layer, reel, ctx) => {
    const m = reel._media;
    if (!m || !(m.cut_frames || []).length) return null;
    const have = new Set(m.cut_frames), fps = reel.fps || 30;
    const wrap = mkWrap(layer, ctx.W, ctx.H), img = frameImg(wrap, ctx.W, ctx.H);
    TOB.cutout = { img, wrap };
    // cut-out sits between 'behind' and 'front' graphics: the system layer shares the depth container
    return (t) => {
      place(wrap, cameraAt(t));
      const f = idx(t, fps);
      show(img, have.has(f) ? `${m.cut}/${pad(f)}.png` : null);
    };
  });
})();
