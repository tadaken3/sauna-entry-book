// 印刷所へ入稿する本文用の設定。vivliostyle.config.js をもとに、表紙と裏表紙を外してトンボと塗り足しを付ける。
// 表紙は本文とは別のデータとして入稿する（印刷所の決まり）。npm run build:print で組む。
const base = require('./vivliostyle.config.js');

module.exports = {
  ...base,
  entry: base.entry
    .filter((entry) => entry.rel !== 'cover' && entry !== 'authoring/contents/backcover.md')
    .map((entry) => entry.rel === 'contents' ? { ...entry, pageBreakBefore: 'right' } : entry),
  theme: [base.theme, 'authoring/theme/print.css'],   // 1色刷りなので、差し色を灰色に替える
  cover: undefined,
  output: 'build/sauna-entry-book-print.pdf',
};
