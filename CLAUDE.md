# CLAUDE.md

## このリポジトリ
技術同人誌『サウナ駆動開発 ── エンジニアのためのサウナ入門』（著者 Ken.T、一人称は「ボク」）を書くための執筆環境。原稿は Vivliostyle（CSS 組版）で A5 判の PDF に組む。

いまの段階：2026-12-04 に原稿を白紙に戻し（旧原稿はコミット `56425b5`）、著者のトークと一次資料からネタを貯めている。章立ては未定。本に入っているのは表紙・扉・奥付だけ。

## 置き場所

| パス | 中身 |
|---|---|
| `authoring/contents/` | 原稿（VFM の Markdown、1章1ファイル）。いまは `titlepage.md` と `colophon.md` だけ |
| `authoring/vivliostyle.config.js` | 本に入る原稿と並び順を決める唯一の場所（`entry`）。印刷用は `vivliostyle.print.config.js` |
| `authoring/theme/book.css` | 紙面の見た目（A5、本文 9.6pt・行送り 16pt・1行33字） |
| `authoring/images/` | 表紙（`cover.png`）と章ごとの画像。旧原稿の図と写真も残してある |
| `parts/` | 本の素材（本には入らない）。決まりは `parts/README.md` |
| `parts/ideas/`・`parts/index.md` | ネタ（1件1ファイル）と索引。ID は I-xxx（ネタ）・T-xxx（トーク）・P-xxx（資料） |
| `parts/talks/dumps/` | 著者が喋ったトークの文字起こし。原文のまま |
| `parts/talks/misrecognitions.md` | 音声入力の聞き間違いの表 |
| `parts/to-confirm.md` | 原稿に書く前に確かめる事実の表 |
| `parts/data/`・`interview-brief.md`・`facility-research.md`・`sauna-stock-yutai.md` | 一次資料（サ活の CSV、登壇スライド、インタビュー、施設データ、株主優待の記録） |
| `planning/reviews/` | レビューの記録。指摘を出どころ（著者のセルフレビュー・読者・AI）ごとにファイルを分け、1件ずつ反映か見送りかと理由を残す（`planning/reviews/README.md`） |
| `neta/` | SNS（Threads など）に投稿するためのネタ帳。本の素材ではない（`neta/CLAUDE.md`） |
| `tools/` | 検査とネタ登録のスクリプト（`tools/README.md`）。リポジトリのルートで実行する |
| `.claude/skills/` | `tadaken3-writing`（原稿を書く・直す・検査する）、`idea-register`（ネタを登録する）、`voice-dump`（トークを保存して振り分ける） |
| `.github/workflows/` | `build.yml`（push と PR でゲラを組む）、`claude.yml` |

## 進め方

- 著者が喋ったトークは `voice-dump`、ネタは `idea-register` の手順で扱う。トークを処理したら、確かめたい点を3つまで著者に聞く
- 原稿を書くときは `tadaken3-writing` を読む。章題・構成案を著者と決めてから本文を書く
- レビューの指摘を受けたら、手を付ける前に `planning/reviews/` に全部書き出す。修正案を見せ、著者が「反映して」と言ってから原稿を直す
- 体験として書く文は、`parts/` の一次資料にあるものだけを使う。無い体験や数字は作らず、著者に聞く
- 施設・商品・本・人の名前は、公式の情報で表記を確かめる。確かめられないものは `parts/to-confirm.md` に入れる
- 決まったこと：副題は「エンジニアのためのサウナ入門」のまま。正しい入り方の章は、日本サウナ・スパ協会の「ととのう2.0」を骨組みにし、加藤容崇さんの本2冊で補う

## 組む・検査する

```bash
npm run preview       # 紙面を見ながら書く
npm run build         # 電子版のゲラ build/sauna-entry-book.pdf（表紙つき）
npm run build:print   # 印刷用のゲラ build/sauna-entry-book-print.pdf（トンボ・塗り足しつき）
npm run check         # 原稿と設定の食い違い（check-required.py）と、文章の検査
```

クラウドの環境で Vivliostyle が Chromium を取りに行けないときは、`-- --executable-browser /opt/pw-browsers/chromium-*/chrome-linux64/chrome` を足す。

クラウドの環境の接続先は絞ってある（tadaken3.hatenablog.jp、sauna-ikitai.com、bestsaunahat.com、sauna.or.jp、speakerdeck.com、note.com、sauna-yokozuna.com、king-and-queen.site、tadaken3.github.io）。sauna-ikitai.com は CAPTCHA で自動では読めないので、サ活は `parts/data/` の CSV を使う。

## ネタ記録
作業の区切りで `neta/YYYY-MM-DD.md` に追記し、作業と一緒にコミットすること：
- 依頼した内容（ユーザーの言葉のまま）
- 詰まった点・意外だった点・うまくいったコツ
- SNSで話せそうな一言（失敗談や気づきも歓迎）

`neta/` は Threads などの SNS に投稿するためのネタ帳で、本の素材（`parts/`）とは別もの。詳しくは `neta/CLAUDE.md`。
