// 章立ての唯一のソース。contents/ に .md を置いただけでは本に入らない。
// 章の順番を変えたら、各章の見出しの data-chapter と本文中の「第◯章」も合わせて直す
// （tools/checks/check-required.py が食い違いを止める）。
const fs = require('fs');
const path = require('path');
const { fromHtml } = require('hast-util-from-html');

// 図（SVG）を原稿に埋め込む。原稿には次の1行だけを書く（段落として、前後を空行で区切る）。
//   @svg(chapter03/set-cycle|1セットの流れ)
// （{…|…} は VFM のルビ、[[…]] は VFM が消してしまうので、この形にしている）
// authoring/images/chapter03/set-cycle.svg を読み、キャプションつきの図にする。
// <img> で読むと SVG の中の文字が本の書体で刷られない（システムの書体が Type 3 で入る）ので、
// ビルドのときに HTML へ直接埋め込む。
const svgFigure = {
  test: /^@svg\(([\w\/-]+)\|([^)]+)\)$/,
  match: ([, name, caption], h) => {
    const file = path.join(__dirname, 'images', `${name}.svg`);
    const svg = fromHtml(fs.readFileSync(file, 'utf8'), { fragment: true, space: 'svg' })
      .children.find((n) => n.type === 'element');
    return h('figure.diagram', { id: path.basename(name) }, [svg, h('figcaption', caption)]);
  },
};

module.exports = {
  title: 'サウナ駆動開発',
  author: 'Ken.T',
  language: 'ja',
  size: 'A5',
  // npm run build はリポジトリのルートで動くので、パスはすべてルートから書く。
  theme: 'authoring/theme/book.css',
  output: 'build/sauna-entry-book.pdf',
  workspaceDir: '.vivliostyle',
  vfm: { footnote: 'gcpm', hardLineBreaks: false, replace: [svgFigure] },
  cover: { src: 'authoring/images/cover.png', name: 'サウナ駆動開発 表紙' },
  toc: { title: '目次', sectionDepth: 2 },
  entry: [
    { rel: 'cover' },
    'authoring/contents/titlepage.md',
    'authoring/contents/preface.md',
    'authoring/contents/about.md',       // この本について（想定する読者・ゴール・特徴・免責事項。2026-12-07）
    { rel: 'contents' },
    'authoring/contents/chapter01.md',
    'authoring/contents/chapter02.md',   // 第2章 サウナは我慢大会ではない（2026-12-05 採用）
    'authoring/contents/chapter03.md',
    'authoring/contents/chapter04.md',   // 第4章 サウナ駆動開発という開発スタイル（2026-12-06 下書き）
    'authoring/contents/chapter05.md',   // 第5章 ホームサウナを決める（2026-12-06 下書き）
    'authoring/contents/chapter06.md',   // 第6章 わざわざ行く一軒（2026-12-06 下書き）
    'authoring/contents/chapter07.md',   // 第7章 17年越しの「いつか」（2026-12-09 下書き。章題は著者が決めた）
    'authoring/contents/conclusion.md',  // おわりに（2026-12-12 下書き。あとがきは置かないことにした）
    'authoring/contents/feedback.md',    // 感想のお願い（#サウナ駆動開発）。奥付の前
    'authoring/contents/colophon.md',
    'authoring/contents/backcover.md',   // 裏表紙（電子版だけ。印刷用は vivliostyle.print.config.js で外す。2026-12-18）
  ],
};
