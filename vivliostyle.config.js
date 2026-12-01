// 章立ての唯一のソース。contents/ に .md を置いただけでは本に入らない。
// 章の順番を変えたら、各章の見出しの data-chapter と本文中の「第◯章」も合わせて直す
// （manuscript-checks の check-required.py が食い違いを止める）。
module.exports = {
  title: 'サウナ駆動開発',
  author: 'Ken.T',
  language: 'ja',
  size: 'A5',
  theme: 'theme/book.css',
  output: 'build/sauna-entry-book.pdf',
  workspaceDir: '.vivliostyle',
  vfm: { footnote: 'gcpm', hardLineBreaks: false },
  cover: { src: 'images/cover.png', name: 'サウナ駆動開発 表紙' },
  toc: { title: '目次', sectionDepth: 2 },
  entry: [
    { rel: 'cover', pageBreakBefore: undefined },
    'contents/titlepage.md',
    'contents/preface.md',
    { rel: 'contents', pageBreakBefore: 'right' },
    'contents/chapter01.md',
    'contents/chapter02.md',
    'contents/chapter03.md',
    'contents/chapter04.md',
    'contents/chapter05.md',
    'contents/chapter06.md',
    'contents/chapter07.md',
    'contents/chapter08.md',
    'contents/appendix-checklist.md',
    'contents/appendix-books.md',
    'contents/postscript.md',
    'contents/colophon.md',
  ],
};
