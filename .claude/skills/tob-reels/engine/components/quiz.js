/* quiz {question, answer, correct, reveal_at}: steel question card with an answer chip. reveal_at is layer-local.
   Before it the chip shows "?"; after it shows the answer with a mark drawn as SVG (white tick on Triple Red when
   correct, chalk cross on graphite when wrong). The cut-out feedback (wrong = red tint, correct = chalk outline) is
   not emitted at runtime: build.py expands each quiz layer into a reel.effects entry at in + reveal_at (R3). */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  TOB.register('quiz', (root, p, ctx, layer) => {
    ctx.need(p, ['question', 'answer', 'correct', 'reveal_at'], 'quiz');
    const out = layer ? layer.out - layer.in : null;
    const S = ctx.safe, w = S.r - S.l;
    const box = ctx.h(root, `position:absolute;left:${S.l}px;top:300px;width:${w}px;background:#1A1A1A;border-radius:2px`);
    const inner = ctx.h(box, 'padding:40px 48px 48px');
    ctx.h(inner, `font-family:${ctx.font.ui};font-weight:700;font-size:28px;letter-spacing:.06em;color:#E10600`, 'QUIZ');
    ctx.h(inner, `margin-top:14px;font-family:${ctx.fam(p.question)};font-size:92px;line-height:96px;color:#FFFFFF`, p.question);
    const chip = ctx.h(inner, `margin-top:36px;height:140px;position:relative;border-radius:2px;background:#262626;overflow:hidden`);
    const txt = ctx.h(chip, `position:absolute;left:36px;top:0;line-height:140px;font-family:${ctx.fam(p.answer)};font-size:104px;color:#F4F4F4;white-space:nowrap`, '?');
    const mark = document.createElementNS(NS, 'svg');
    mark.setAttribute('viewBox', '0 0 140 140');
    mark.style.cssText = 'position:absolute;right:0;top:0;width:140px;height:140px;display:none';
    const bg = document.createElementNS(NS, 'rect');
    bg.setAttribute('width', 140); bg.setAttribute('height', 140);
    bg.setAttribute('fill', p.correct ? '#E10600' : '#0A0A0A');
    const path = document.createElementNS(NS, 'path');
    path.setAttribute('d', p.correct ? 'M34 72 L60 98 L108 42' : 'M40 40 L100 100 M100 40 L40 100');
    path.setAttribute('fill', 'none'); path.setAttribute('stroke', p.correct ? '#FFFFFF' : '#F4F4F4');
    path.setAttribute('stroke-width', 14); path.setAttribute('stroke-linecap', 'butt');
    path.setAttribute('pathLength', 100); path.setAttribute('stroke-dasharray', 100);
    mark.appendChild(bg); mark.appendChild(path); chip.appendChild(mark);
    return t => {
      const k = ctx.ease.out((t - p.reveal_at) / 0.35);
      const shown = t >= p.reveal_at;
      txt.textContent = shown ? p.answer : '?';
      txt.style.color = shown && p.correct ? '#FFFFFF' : '#F4F4F4';
      mark.style.display = shown ? '' : 'none';
      path.setAttribute('stroke-dashoffset', (100 * (1 - ctx.ease.out((t - p.reveal_at - 0.1) / 0.3))).toFixed(2));
      mark.style.opacity = k.toFixed(3);
      ctx.enter(box, t, 0, out);
    };
  });
})();
