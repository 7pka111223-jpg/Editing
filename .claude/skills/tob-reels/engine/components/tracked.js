/* tracked {track, child:{component, props}}: pins any registered component to a plane tracked by
   scripts/track_plane.py. The child is built into a 1080x1920 box in keyframe plate coordinates and the frame's
   homography H (keyframe -> frame, plate pixels) is applied as CSS matrix3d, so text stays shaped by Chromium
   (Arabic). The box sits in the same camera wrapper transform as the plate (TOB.cameraAt), so the label follows the
   wall through punch-ins. Hidden when the frame's ok=false (or there is no track data for that frame). Track data
   is inlined by build.py as reel._tracks[id] = {frames:[{i,H,ok}]}. */
(function () {
  // 3x3 row-major H -> CSS matrix3d (column-major 4x4, z passthrough), normalised by H[8]
  TOB.matrix3d = (H) => {
    const s = H[8] || 1, h = H.map(v => v / s);
    const m = [h[0], h[3], 0, h[6], h[1], h[4], 0, h[7], 0, 0, 1, 0, h[2], h[5], 0, h[8]];
    return 'matrix3d(' + m.map(v => +v.toFixed(9)).join(',') + ')';
  };

  TOB.register('tracked', (root, p, ctx, layer) => {
    ctx.need(p, ['track', 'child'], 'tracked');
    ctx.need(p.child, ['component'], 'tracked.child');
    const tr = (TOB.reel._tracks || {})[p.track];
    if (!tr) throw new Error("tracked: no track data for '" + p.track + "' (run scripts/track_plane.py)");
    const factory = TOB.registry[p.child.component];
    if (!factory) throw new Error("tracked: unknown child component '" + p.child.component + "'");
    const fps = TOB.reel.fps || 30, W = ctx.W, H = ctx.H;
    const byFrame = new Map();
    tr.frames.forEach(f => byFrame.set(f.i, f));
    const wrap = ctx.h(root, `position:absolute;left:0;top:0;width:${W}px;height:${H}px;transform-origin:0 0`);
    wrap.dataset.trackedWrap = p.track;
    const plane = ctx.h(wrap, `position:absolute;left:0;top:0;width:${W}px;height:${H}px;transform-origin:0 0`);
    plane.dataset.trackedPlane = p.track;
    const box = ctx.h(plane, `position:absolute;left:0;top:0;width:${W}px;height:${H}px`);
    const update = factory(box, p.child.props || {}, ctx, layer);
    return (t) => {
      const abs = (layer ? layer.in : 0) + t;
      const f = byFrame.get(Math.round(abs * fps + 1e-6));
      if (!f || !f.ok) { wrap.style.display = 'none'; return; }
      wrap.style.display = '';
      const cam = TOB.cameraAt(abs);
      wrap.style.transform = `translate(${cam.tx.toFixed(2)}px,${cam.ty.toFixed(2)}px) scale(${cam.s.toFixed(5)})`;
      wrap.style.filter = cam.bx || cam.by ? 'url(#tobWhip)' : 'none';
      plane.style.transform = TOB.matrix3d(f.H);
      update(t);
    };
  });
})();
