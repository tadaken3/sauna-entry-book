# images/

原稿から参照する画像を置く。

## ファイルの置き方

章ごとにディレクトリを分け、原稿からは**原稿のファイルからの相対パス**（`../images/…`）で参照する。
`images/…` と書くと `authoring/contents/images/…` を探しに行き、紙面には欠けた画像のアイコンが出る。

```
authoring/images/chapter03/set-cycle.png   ← ![1セットの流れ](../images/chapter03/set-cycle.png)
authoring/images/chapter08/moku.jpg
```

ディレクトリ名は原稿のファイル名から `.md` を除いたもの。`chapter03.md` なら `chapter03`。
図番号（図3.1 など）は `authoring/theme/book.css` が章ごとに自動で振るので、原稿には書かない。

## 表紙

表紙は章の画像とは扱いが違う。`authoring/images/cover.png`（章ディレクトリなし、直下）に置き、
`authoring/vivliostyle.config.js` の `cover` から参照する。

- 電子版のゲラ（`npm run build`）には、先頭のページとして入る
- 印刷用のゲラ（`npm run build:print`）には入らない。表紙は本文とは別のデータで入稿するため（`vivliostyle.print.config.js`）

2026-12-18 に著者が作り直した版に差し替えた（Canvaで作成、1410×2000px。左上は「SAUNA DRIVEN DEVELOPMENT」、帯は「サウナは脳のガベージコレクションだ」）。
裏表紙は `authoring/images/back-cover.png`（同じ日に著者が作成、1410×2000px）。電子版のゲラの最後のページに入る（`authoring/contents/backcover.md`）。印刷用のゲラには入らない。
入稿用には解像度が足りない（A5 を 350dpi・塗り足し3mm で作ると 2122×2976px）ので、入稿のときは Canva から印刷用に書き出す。
差し替えるときはファイルを置き換えて、
拡張子が変わるなら `authoring/vivliostyle.config.js` の `cover.src` も合わせる。

入稿用データを作るときの解像度に注意する。仮版の1410×2000pxはA5判の原寸で約240dpiで、
電子版には十分だが印刷の目安（350dpi）には届かない。A5判で350dpiなら約2039×2894px必要。

## 図解（SVG）

図解は SVG で描き、`authoring/images/<章>/<名前>.svg` に置く。原稿には次の1行だけを書く（前後を空行で区切る）。

```
@svg(chapter03/set-cycle|1セットの流れ)
```

`![…](….svg)` で読み込まないこと。画像として読むと、SVG の中の文字が本の書体で刷られず、システムの書体（Type 3）が入る。
`@svg(…)` はビルドのときに SVG を本文へ直接埋め込むので、文字は本文と同じ Noto Sans JP で刷られる（`authoring/vivliostyle.config.js`）。

描くときの決まり。

- 1色刷りでも読めるよう、黒の線と灰色の塗りだけで描く
- `font-family` は書かない（CSS が本の書体を当てる）。文字の大きさは viewBox の幅 660 に対して 17〜26
- 矢じりは三角形のパスで描く。`<marker>` や `url(#…)` のグラデーションは、紙面で表示されない
- 図の中の数字と言葉は、本文と同じものだけを使う。本文の表と同じ数字を図に重ねて載せない

## 形式

写真は JPEG（`.jpg`）、図解・スクリーンショットは PNG（`.png`）にする。
Vivliostyle は SVG もそのまま組めるので、文字で書く図は SVG でもよい。
写真をPNGにするとファイルが無駄に大きくなるので、そこだけJPEGにする。

## 解像度

TODO: 印刷所が決まったら、その指定に合わせて確定する。

一般的な同人誌の入稿では、原寸で350dpiが目安。A5判（148×210mm）の版面幅に対して全幅で使う画像なら、およそ1500px以上あれば足りる計算になる。

画面のスクリーンショットは、Retinaディスプレイなら等倍でも十分な密度がある。縮小はしない。

## 撮影・掲載のルール

- **浴室内・脱衣所での撮影は、どの施設でも禁止**。例外はない
- 施設の外観・館内の共用部・食事は、施設のルールを確認したうえで撮る
- サービスの画面キャプチャは、掲載可否を運営に確認する
- グッズは私物を自分で撮る。メーカーの商品画像を転載しない

## 記法

```
//image[set-cycle][1セットの流れ]{
図が表示できない環境向けの代替テキストをここに書く
//}
```

本文から参照するときは `@<img>{set-cycle}`。`//image` と `@<img>` でつづりが違う。

**ファイルを置く前に `//image` を書くとビルドが落ちる**。画像を用意してから記法を書くこと。原稿には `#@#` コメントで挿入位置と記法を用意してある。

## QR コード

`authoring/images/colophon/profile-qr.svg` は、著者のプロフィールページ https://tadaken3.github.io/apps/ の QR コード（2026-12-06 作成）。URL を変えるときは作り直す。`authoring/images/chapter07/the-sauna-qr.svg` は、App Store の『THE SAUNA』のページ https://apps.apple.com/jp/app/id6840727844 の QR コード（2026-12-18 作成。同じ作り方で、URL と保存先を替える）。

```bash
pip install segno
python3 -c "import segno; segno.make('https://tadaken3.github.io/apps/', error='m').save('authoring/images/colophon/profile-qr.svg', scale=1, border=2, xmldecl=False, nl=False)"
```
