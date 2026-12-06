# 本の原稿に書くとき

『サウナ駆動開発』の原稿に固有の記法と紙面の決まりです。原稿は Vivliostyle（CSS 組版）で A5 判に組みます。紙面の見た目は `authoring/theme/book.css` だけで決まります。

## 原稿の置き場と章立て

- 原稿は `authoring/contents/*.md`（Vivliostyle の Markdown 記法 VFM）に、1章1ファイルで書く。
- 本に入る原稿と並び順は、`authoring/vivliostyle.config.js` の `entry` だけが決める。`.md` を置いただけでは本に入らない。章を足したら `entry` に並べる。
- 章の番号は、章の見出しの `data-chapter` が持つ。並び順を変えたら、`data-chapter` と本文中の「第◯章」も合わせて直す。
- 扉（`titlepage.md`）と奥付（`colophon.md`）は本文ではないので、文章の検査にかけない。

## 記法

| 書きたいもの | 書き方 |
|---|---|
| 章の見出し | `# 見出し {data-chapter="3"}`（付録は `"A"`。はじめに・おわりにには付けない） |
| 節・項 | `##` / `###`（節番号「3.1」は CSS が振る） |
| 強調 | `**…**`（全角の約物は太字の外に出す） |
| 脚注 | 本文に `[^id]`、章末に `[^id]: 本文`（紙面ではページの下に入る） |
| 表 | `<figure class="table" id="…">` の中に `<figcaption>表題</figcaption>` と Markdown の表 |
| 写真 | `![キャプション](../images/chapterNN/ファイル名)`（原稿のファイルからの相対パス） |
| 図解（SVG） | `@svg(chapterNN/ファイル名|キャプション)` を1行で（`.svg` は書かない）。前後を空行で区切る |
| 節の見出しに添える一言 | `## 見出し <span class="sub" data-t="一言"></span>`（見出しの下に小さい灰色の字で入り、目次にも節の名前の下に出る。柱には出ない） |
| コラム | `<div class="column">` の中に `<p class="column-title">見出し</p>` と本文 |
| 著者向けのメモ・TODO | `<!-- … -->`（紙面には出ない。検査も読まない） |

図番号（図3.1）と表番号は CSS が章ごとに振るので、原稿には書かない。本文から図を指すときは「次の図」「上の表」と書く。

## 紙面

- 判型は A5、本文は 9.6pt、行送り 16pt。1行は33字で、`scripts/check-density.py` の既定もこの値にしてある。
- 段落は紙面で4行（132字）までを目安にする。4行の段落が3つ続くと、ページが文字で埋まって見える。
- 本は60〜80ページの想定。1章あたりの分量は、章立てを決めるときに著者と決める。
- 1語でも直したら、その段落の行数をゲラで見直す。3字足しただけで1行増え、ページの区切りが動くことがある。
- 書体を替えるとページの区切りが動く。入稿が近づいたら替えない。

## ゲラを組む

```bash
npm run preview       # ブラウザで紙面を見ながら書く
npm run build         # 電子版のゲラ: build/sauna-entry-book.pdf（表紙つき）
npm run build:print   # 印刷用のゲラ: build/sauna-entry-book-print.pdf（トンボと塗り足しつき）
```

組むのに20秒ほどかかる。クラウドの環境で Vivliostyle が Chromium を取りに行けないときは、`npm run build -- --executable-browser /opt/pw-browsers/chromium-*/chrome-linux64/chrome` のように既存の Chromium を指定する。

書いたら、ゲラの PDF を開いて紙面で確かめる。段落の長さ、図の位置、ページの頭に見出しだけが残っていないか、を見る。
