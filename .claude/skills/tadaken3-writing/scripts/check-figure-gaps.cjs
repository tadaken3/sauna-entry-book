// SVG の図の中で、文字・番号バッジと、矢印や線との隙間を描画どおりに測る。
// 使い方: node check-figure-gaps.cjs <figures.html> [下限px（既定 12）]
// 下限に満たない組を出し、あれば終了コード 1。
// 線は軸に平行な線分（直角の配線）を想定する。番号バッジは <rect class="badge"> で描く。
// 直すときは、指摘された1か所だけでなく当たりを全部直す。
const { openPage } = require('./_browser.cjs');

(async () => {
  const [file, minArg] = process.argv.slice(2);
  const MIN = Number(minArg || 12);
  if (!file) { console.error('使い方: node check-figure-gaps.cjs <figures.html> [下限px]'); process.exit(2); }
  const { browser, page } = await openPage(file, { width: 1500, height: 1000 });
  const res = await page.evaluate((MIN) => {
    const out = [];
    for (const svg of document.querySelectorAll('svg')) {
      const name = svg.id || (svg.closest('[id]') || {}).id || '';
      const toSvg = (el) => svg.getCTM().inverse().multiply(el.getCTM());
      const segs = [];
      for (const path of svg.querySelectorAll('path[stroke], line[stroke]')) {
        if (path.closest('marker') || path.closest('defs')) continue;
        const m = toSvg(path);
        let pts;
        if (path.tagName === 'line') {
          pts = [[+path.getAttribute('x1'), +path.getAttribute('y1')], [+path.getAttribute('x2'), +path.getAttribute('y2')]];
        } else {
          pts = [...path.getAttribute('d').matchAll(/(-?[\d.]+)[ ,](-?[\d.]+)/g)].map((x) => [+x[1], +x[2]]);
        }
        pts = pts.map(([x, y]) => { const q = new DOMPoint(x, y).matrixTransform(m); return [q.x, q.y]; });
        const w = (+path.getAttribute('stroke-width') || 1) / 2;
        for (let i = 0; i + 1 < pts.length; i++) segs.push([pts[i], pts[i + 1], w]);
      }
      const objs = [];
      for (const el of svg.querySelectorAll('text, rect.badge')) {
        if (el.closest('defs')) continue;
        const r = el.getBBox();
        const m = toSvg(el);
        const a = new DOMPoint(r.x, r.y).matrixTransform(m);
        const c = new DOMPoint(r.x + r.width, r.y + r.height).matrixTransform(m);
        objs.push({ badge: el.tagName === 'rect', label: el.tagName === 'rect' ? 'バッジ' : '文字「' + el.textContent + '」', x0: a.x, y0: a.y, x1: c.x, y1: c.y });
      }
      const gapToSeg = (o, [[ax, ay], [bx, by], w]) => {
        const sx0 = Math.min(ax, bx) - w, sx1 = Math.max(ax, bx) + w, sy0 = Math.min(ay, by) - w, sy1 = Math.max(ay, by) + w;
        return Math.hypot(Math.max(0, sx0 - o.x1, o.x0 - sx1), Math.max(0, sy0 - o.y1, o.y0 - sy1));
      };
      const gap = (o, q) => Math.hypot(Math.max(0, q.x0 - o.x1, o.x0 - q.x1), Math.max(0, q.y0 - o.y1, o.y0 - q.y1));
      const inside = (o, q) => o.x0 >= q.x0 - 1 && o.x1 <= q.x1 + 1 && o.y0 >= q.y0 - 1 && o.y1 <= q.y1 + 1;
      for (let i = 0; i < objs.length; i++) {
        for (let j = i + 1; j < objs.length; j++) {
          const o = objs[i], q = objs[j];
          if (inside(o, q) || inside(q, o)) continue;               // バッジの中の数字
          const badge = [o, q].find((z) => z.badge), other = badge === o ? q : o;
          if (badge && other.x0 - badge.x1 >= 0 && other.x0 - badge.x1 < 14
              && Math.abs((other.y0 + other.y1) - (badge.y0 + badge.y1)) < 14) continue;   // バッジとその右の札
          if (Math.abs((o.x0 + o.x1) - (q.x0 + q.x1)) < 4 && gap(o, q) < 8) continue;      // 中心をそろえて積んだ2行
          const d = gap(o, q);
          if (d < MIN) out.push(`${name}: ${o.label} と ${q.label} の隙間 ${d.toFixed(1)}px`);
        }
      }
      for (const o of objs) {
        for (const s of segs) {
          const d = gapToSeg(o, s);
          if (d < MIN) out.push(`${name}: ${o.label} と線 (${s[0].map(Math.round)})→(${s[1].map(Math.round)}) の隙間 ${d.toFixed(1)}px`);
        }
      }
    }
    return out;
  }, MIN);
  await browser.close();
  if (res.length) { console.log(res.join('\n')); process.exit(1); }
  console.log('OK');
})();
