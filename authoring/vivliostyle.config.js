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
    // 2026-12-04 に原稿を白紙に戻した。章立ては Issue #34 の claude-chat 案で書き始めている。
    { rel: 'contents', pageBreakBefore: 'right' },
    'authoring/contents/chapter01.md',   // 第1章 ただ暑いだけの部屋だと思っていた（章題は仮）
    'authoring/contents/colophon.md',
  ],
};
