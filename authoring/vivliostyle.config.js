// 章立ての唯一のソース。contents/ に .md を置いただけでは本に入らない。
// 章の順番を変えたら、各章の見出しの data-chapter と本文中の「第◯章」も合わせて直す
// （tools/checks/check-required.py が食い違いを止める）。
module.exports = {
  title: 'サウナ駆動開発',
  author: 'Ken.T',
  language: 'ja',
  size: 'A5',
  // npm run build はリポジトリのルートで動くので、パスはすべてルートから書く。
  theme: 'authoring/theme/book.css',
  output: 'build/sauna-entry-book.pdf',
  workspaceDir: '.vivliostyle',
  vfm: { footnote: 'gcpm', hardLineBreaks: false },
  cover: { src: 'authoring/images/cover.png', name: 'サウナ駆動開発 表紙' },
  toc: { title: '目次', sectionDepth: 2 },
  entry: [
    { rel: 'cover' },
    'authoring/contents/titlepage.md',
    'authoring/contents/preface.md',
    { rel: 'contents', pageBreakBefore: 'right' },
    'authoring/contents/chapter01.md',
    'authoring/contents/chapter02.md',
    'authoring/contents/chapter03.md',
    'authoring/contents/chapter04.md',
    'authoring/contents/chapter05.md',
    'authoring/contents/chapter06.md',
    'authoring/contents/chapter07.md',
    'authoring/contents/chapter08.md',
    'authoring/contents/appendix-checklist.md',
    'authoring/contents/appendix-books.md',
    'authoring/contents/postscript.md',
    'authoring/contents/colophon.md',
  ],
};
