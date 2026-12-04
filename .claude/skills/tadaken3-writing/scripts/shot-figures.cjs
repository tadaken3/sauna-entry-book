// HTML の中の図（class="figure" と id を持つ要素）を、1つずつ PNG に撮る。
// 使い方: node shot-figures.cjs <figures.html> <出力フォルダ>
// ファイル名は図の id になる。2倍の解像度で撮る。
const { openPage } = require('./_browser.cjs');

(async () => {
  const [file, out] = process.argv.slice(2);
  if (!file || !out) { console.error('使い方: node shot-figures.cjs <figures.html> <出力フォルダ>'); process.exit(2); }
  const { browser, page } = await openPage(file, { width: 1500, height: 1000, deviceScaleFactor: 2 });
  for (const el of await page.$$('.figure[id]')) {
    const id = await el.evaluate((e) => e.id);
    await el.screenshot({ path: `${out}/${id}.png` });
    console.log(id);
  }
  await browser.close();
})();
