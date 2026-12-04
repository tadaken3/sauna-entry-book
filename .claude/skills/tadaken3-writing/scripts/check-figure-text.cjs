// 図の中の文字が、スマホで表示したときに何pxになるかを測り、小さすぎる文字を出す。
// 使い方: node check-figure-text.cjs <figures.html> [表示幅px（既定 358）] [下限px（既定 12）]
// 表示幅の既定は、スマホのブログで本文の幅いっぱいに画像が縮んだときの幅。
// 図の幅に対する文字の大きさで決まるので、幅1400pxの図なら文字は約47px、幅1000pxなら約34px が下限になる。
// 当たりがあれば終了コード 1。直すときは文字を大きくするか、図の幅を狭めて要素を減らす。
const { openPage } = require('./_browser.cjs');

(async () => {
  const [file, viewArg, minArg] = process.argv.slice(2);
  const VIEW = Number(viewArg || 358);
  const MIN = Number(minArg || 12);
  if (!file) { console.error('使い方: node check-figure-text.cjs <figures.html> [表示幅px] [下限px]'); process.exit(2); }
  const { browser, page } = await openPage(file, { width: 1500, height: 1000 });
  const rows = await page.evaluate(() => {
    const out = [];
    document.querySelectorAll('.figure[id]').forEach((fig) => {
      const figW = fig.getBoundingClientRect().width;
      const walker = document.createTreeWalker(fig, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const n = walker.currentNode;
        const t = n.textContent.trim();
        if (!t) continue;
        const el = n.parentElement;
        let size = parseFloat(getComputedStyle(el).fontSize);
        const svgText = el.closest('text');
        if (svgText) {
          const m = svgText.getScreenCTM();
          if (m) size *= Math.hypot(m.a, m.b);
        }
        out.push({ fig: fig.id, txt: t.slice(0, 16), size, figW });
      }
    });
    return out;
  });
  await browser.close();
  let ng = 0;
  const seen = new Set();
  for (const r of rows) {
    const shown = r.size * VIEW / r.figW;
    const key = `${r.fig}|${r.txt}`;
    if (shown < MIN && !seen.has(key)) {
      seen.add(key);
      ng++;
      console.log(`NG ${r.fig} 「${r.txt}」 ${r.size.toFixed(0)}px → 表示幅${VIEW}pxで ${shown.toFixed(1)}px（図の幅 ${r.figW.toFixed(0)}px）`);
    }
  }
  console.log(`${rows.length}か所中 ${ng}か所が小さすぎる（下限 ${MIN}px）`);
  process.exit(ng ? 1 : 0);
})();
