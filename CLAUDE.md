# CLAUDE.md

## このリポジトリ
技術同人誌『サウナ駆動開発 ── エンジニアのためのサウナ入門』（著者 Ken.T）を書くための執筆環境。原稿は Vivliostyle で A5 判の PDF に組む。2026-12-04 に原稿を白紙に戻し、いまはネタを貯めている段階（章立ては未定）。

- `authoring/`：原稿（`contents/*.md`）と組版の設定。本に入る原稿と並び順は `vivliostyle.config.js` の `entry` だけが決める
- `parts/`：本の素材。ネタ（`ideas/`）、喋ったトーク（`talks/dumps/`）、一次資料（`data/` ほか）、索引（`index.md`）、要確認の表（`to-confirm.md`）
- `.claude/skills/`：原稿を書く `tadaken3-writing`、ネタを登録する `idea-register`、トークを処理する `voice-dump`
- 組む・検査する：`npm run build`（電子版）、`npm run build:print`（印刷用）、`npm run check`

体験として書く文は、`parts/` の一次資料にあるものだけを使う。無い体験や数字は作らず、著者に聞く。

## ネタ記録
作業の区切りで `neta/YYYY-MM-DD.md` に追記し、作業と一緒にコミットすること：
- 依頼した内容（ユーザーの言葉のまま）
- 詰まった点・意外だった点・うまくいったコツ
- SNSで話せそうな一言（失敗談や気づきも歓迎）

`neta/` は Threads などの SNS に投稿するためのネタ帳で、本の素材（`parts/`）とは別もの。詳しくは `neta/CLAUDE.md`。
