// 図の箱の中の文字と、箱の縁との余白を描画どおりに測り、窮屈な箱と偏った箱を出す。
// 使い方: node check-figure-boxes.cjs <figures.html> [セレクタ（既定 .box,.card）]
// 基準（幅1400pxの図で決めた値）:
//   上下・左右の余白が 32px 未満                 → 窮屈
//   文字のかたまりが箱の幅の 75% を超える         → 横が詰まって見える
//   上と下（左と右）の余白の差が 12px を超える    → 偏り
// 当たりがあれば終了コード 1。直すときは箱を広げる前に、箱の中の文字を減らす。
const { openPage } = require('./_browser.cjs');

(async () => {
  const file = process.argv[2];
  const sel = process.argv[3] || '.box,.card';
  if (!file) { console.error('使い方: node check-figure-boxes.cjs <figures.html> [セレクタ]'); process.exit(2); }
  const { browser, page } = await openPage(file, { width: 1500, height: 1000 });
  const rows = await page.evaluate((sel) => {
    const out = [];
    document.querySelectorAll(sel).forEach((el) => {
      const b = el.getBoundingClientRect();
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      let t = Infinity, l = Infinity, r = -Infinity, bo = -Infinity, txt = '';
      while (walker.nextNode()) {
        const n = walker.currentNode;
        if (!n.textContent.trim()) continue;
        txt += n.textContent.trim();
        const range = document.createRange();
        range.selectNodeContents(n);
        for (const c of range.getClientRects()) {
          t = Math.min(t, c.top); l = Math.min(l, c.left); r = Math.max(r, c.right); bo = Math.max(bo, c.bottom);
        }
      }
      if (t === Infinity) return;
      const fig = el.closest('[id]');
      out.push({ fig: fig ? fig.id : '', txt: txt.slice(0, 16), top: t - b.top, bottom: b.bottom - bo, left: l - b.left, right: b.right - r, fill: (r - l) / b.width });
    });
    return out;
  }, sel);
  await browser.close();
  let ng = 0;
  for (const x of rows) {
    const p = [];
    if (Math.min(x.top, x.bottom) < 32) p.push(`上下が窮屈（上${x.top.toFixed(0)} 下${x.bottom.toFixed(0)}px）`);
    if (Math.min(x.left, x.right) < 32) p.push(`左右が窮屈（左${x.left.toFixed(0)} 右${x.right.toFixed(0)}px）`);
    if (x.fill > 0.75) p.push(`文字が幅の${(x.fill * 100).toFixed(0)}%を占める`);
    if (Math.abs(x.top - x.bottom) > 12) p.push(`上下の余白が偏る（差${Math.abs(x.top - x.bottom).toFixed(0)}px）`);
    if (Math.abs(x.left - x.right) > 12) p.push(`左右の余白が偏る（差${Math.abs(x.left - x.right).toFixed(0)}px）`);
    if (p.length) { ng++; console.log(`NG ${x.fig} 「${x.txt}」 ${p.join(' / ')}`); }
  }
  console.log(`${rows.length}箱中 ${ng}箱が要調整`);
  process.exit(ng ? 1 : 0);
})();
