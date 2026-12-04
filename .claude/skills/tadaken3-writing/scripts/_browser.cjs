// 図の検査と撮影で使う、ヘッドレス Chrome の起動。
// puppeteer-core は `npm i -g puppeteer-core` で入れ、NODE_PATH="$(npm root -g)" を付けて実行する。
// Chrome の場所が既定と違うときは CHROME_PATH で指定する。
const fs = require('fs');

function loadPuppeteer() {
  for (const name of ['puppeteer-core', 'puppeteer']) {
    try { return require(name); } catch (e) { /* 次を試す */ }
  }
  console.error('puppeteer-core が見つかりません。npm i -g puppeteer-core のあと、NODE_PATH="$(npm root -g)" を付けて実行してください。');
  process.exit(2);
}

function chromePath() {
  const candidates = [
    process.env.CHROME_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
  ].filter(Boolean);
  const found = candidates.find((p) => fs.existsSync(p));
  if (!found) {
    console.error('Chrome が見つかりません。CHROME_PATH で実行ファイルの場所を指定してください。');
    process.exit(2);
  }
  return found;
}

async function openPage(file, viewport) {
  const browser = await loadPuppeteer().launch({
    executablePath: chromePath(),
    headless: 'new',
    args: ['--no-sandbox', '--allow-file-access-from-files'],
  });
  const page = await browser.newPage();
  await page.setViewport(viewport);
  await page.goto('file://' + require('path').resolve(file), { waitUntil: 'networkidle0' });
  await page.evaluate(() => document.fonts.ready);
  return { browser, page };
}

module.exports = { openPage };
