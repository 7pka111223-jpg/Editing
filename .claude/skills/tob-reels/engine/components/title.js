/* title {text}: big Bebas title, shrunk to fit the safe width. Use depth "behind" for the depth sandwich (cut-out
   passes in front); "\n" breaks lines. */
(function () {
  TOB.register('title', (root, p, ctx, layer) => {
    ctx.need(p, ['text'], 'title');
    const out = layer ? layer.out - layer.in : null;
    const S = ctx.safe, w = S.r - S.l;
    const box = ctx.h(root, `position:absolute;left:${S.l}px;top:${p.y != null ? p.y : 560}px;width:${w}px;text-align:center;font-family:${ctx.fam(p.text)};color:#FFFFFF;line-height:.92;white-space:pre;font-size:360px`);
    p.text.split('\n').forEach(l => ctx.h(box, '', l, 'div').style.display = 'block');
    const fit = () => {
      size = 360; box.style.fontSize = '360px';
      for (let i = 0; i < 8; i++) {
        const widest = Math.max(...Array.from(box.children).map(c => { const r = document.createRange(); r.selectNodeContents(c); return r.getBoundingClientRect().width; }));
        if (widest <= w) break;
        size = Math.floor(size * w / widest); box.style.fontSize = size + 'px';
      }
    };
    let size = 360;
    TOB.waitFor(document.fonts.load("400 100px 'Bebas Neue'", p.text).then(() => document.fonts.load("900 100px 'Cairo'", p.text)).then(() => {
      const d = root.style.display, bd = box.style.display;
      root.style.display = ''; box.style.display = '';
      fit();
      root.style.display = d; box.style.display = bd;
    }));
    return t => { ctx.enter(box, t, 0, out); };
  });
})();