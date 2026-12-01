# CLAUDE.md

技術同人誌『サウナ駆動開発 ── エンジニアのためのサウナ入門』のRe:VIEW原稿リポジトリ。技術書典22での頒布を目標とする（技術書典21から延期）。A5判・60〜80ページ想定。

本書のゴール「最後のページを閉じた読者が『よし、サウナ行ってみよう。』と思う」

根底にあるメッセージは「サウナに入ると、人生すべてうまくいく。」。ただしこれは著者の実感を表した言葉であり、健康効果の主張ではない。扱い方は `book-writing-policy` スキルの「コアメッセージの扱い」を必ず参照する。

著者インタビューの内容は `notes/interview-brief.md` にある。原稿を書くときの一次資料。ここに無い体験・数値を勝手に足さない。

## Vivliostyle へ移行中（2026年12月〜）

組版を Re:VIEW から Vivliostyle（CSS 組版）へ移している。見比べが終わるまでは両方が並んでいる。

- **原稿の正は `contents/*.md`**（Markdown・VFM）。`contents/*.re` は見比べ用に残しているだけなので、もう書き換えない。
- 章立ての唯一のソースは `vivliostyle.config.js` の `entry`。章の見出しには `{data-chapter="3"}` のように章番号を持たせる（紙面の「第3章」になる）。並び順との食い違いは `check-required.py` が止める。
- 紙面は `theme/book.css`。書体は npm の `@fontsource` の Noto Serif JP / Noto Sans JP（TrueType 形式で埋め込まれるもの）を使う。
- ゲラは `npm install` のあと `npx vivliostyle build` で `build/sauna-entry-book.pdf` に組む（約20秒）。トンボつきの印刷用は `npm run build:print`。クラウドの環境では `--executable-browser` で既存の Chromium を指定する。
- 下の「ディレクトリ構成」「ビルド」「スタイルのカスタマイズ」の Re:VIEW の記述は、切り替えが終わったら書き直す。

## ディレクトリ構成

| パス | 役割 |
|---|---|
| `contents/` | 原稿本体（`.re` ファイル）。`config.yml` の `contentdir` で指定。 |
| `notes/` | 章立てアイデア・執筆メモ。ビルドには含まれない。 |
| `notes/interview-brief.md` | 著者インタビュー（第1回・第2回）。体験談の一次資料。ここに無い体験を創作しない。 |
| `notes/writer-guide.md` | 著者からの執筆指示書。トーン・各章に盛り込む内容・要ファクトチェック項目。 |
| `notes/facility-research.md` | サ活から抽出した施設データ。第5章・第6章の一次資料。 |
| `.claude/skills/` | 執筆・レビュー用スキル。`manuscript-checks/scripts/` に原稿の機械検査がある。 |
| `images/` | 原稿で参照する画像。 |
| `catalog.yml` | 章立ての唯一のソース（後述）。 |
| `config.yml` / `style.css` | Re:VIEWの設定。 |
| `sty/` | LaTeXスタイル一式。upstream純正は触らず、カスタマイズは `review-custom.sty` に追記する。 |
| `review-docs/` | Re:VIEW公式ドキュメント（参考資料）。記法で迷ったら `format.ja.md` を見る。 |
| `lib/` | Rakeタスク。 |
| `.devcontainer/` | Codespaces / Dev Containers の設定。ベースイメージはビルド用と同じ `vvakame/review:5.9`。 |
| `.vscode/` | エディタ設定・推奨拡張・ビルドタスク（`Tasks: Run Task` から実行）。 |

## ビルド

GitHub Codespaces（または VS Code の Dev Containers）で開いている場合は、コンテナ自体が `vvakame/review:5.9` なので `docker run` は不要。`review-pdfmaker config.yml` をそのまま実行する。

手元の環境で直接作業している場合は、PDFは `vvakame/review:5.9` Dockerイメージで実行する（ローカルには `uplatex` がないため失敗する）。生成物はリポジトリルートに出力され、`.gitignore` 済み。

```sh
docker run --rm -v "$(pwd):/work" -w /work vvakame/review:5.9 review-pdfmaker config.yml
docker run --rm -v "$(pwd):/work" -w /work vvakame/review:5.9 review-epubmaker config.yml
```

EPUBと記法チェックだけならDockerなしでも動く。原稿を書いている途中の確認はこちらで足りる。

```sh
bundle install
bundle exec review-epubmaker config.yml        # EPUBを生成
bundle exec review-compile --target=latex chapter03.re   # 記法エラーの確認（引数は contents/ を含めないファイル名）
```

Gemfileの `review` のバージョンは、ビルドに使うDockerイメージと揃えてある。イメージを上げるときは Gemfile・`.devcontainer/devcontainer.json`・`.github/workflows/build.yml` の3つを同時に上げる。

## 章を追加・削除するとき

`catalog.yml` が章立ての唯一のソース。`contents/` 配下に `.re` ファイルを作っただけではビルドに含まれない。必ず `catalog.yml` の `PREDEF` / `CHAPS` / `APPENDIX` / `POSTDEF` のいずれかに登録する（パスは `contents/` を含めずファイル名のみ）。

構成そのものを変えるときは、先に `notes/outline.md` を更新してから `catalog.yml` と `contents/` を追従させる。

## 原稿を書く・レビューするとき

執筆タスクの段階に応じてスキルを使い分ける。基準はスキル側に集約してあるので、ここで重複させない。

- **執筆前・執筆中** → `book-writing-policy` スキル（文体・安全記述の扱い・具体性・トーン）
- **下書き後（0）** → `manuscript-checks` スキル（機械検査。`bash .claude/skills/manuscript-checks/scripts/check-all.sh contents/chapterXX.re`）
- **下書き後（1）** → `readability-reviewer` スキル（読点・助詞・図表・構成のレビュー。つまずきの除去）
- **下書き後（2）** → `page-turner-style` スキル（続きが読みたくなるか。読者を次の行へ運ぶ力）

下書き後は `manuscript-checks` → `readability-reviewer` → `page-turner-style` の順に当てる。測れるものを機械で先に片付け、摩擦を取ってから推進力を足す。逆順だと、引きを作った箇所を読みやすさの修正で潰す。

原稿を書き換えたら、コミットの前に `check-all.sh` を流す。`check-required.py`（医師への相談の段落など本書の約束）が落ちたら、文を戻す。検査の条件は緩めない。

著者から受けた指摘は、型として `manuscript-checks` の `references/ai-smell.md` と検査スクリプトへ書き足す（手順は同スキルの「検査を育てる」）。

方針が衝突したときは `book-writing-policy` が常に優先する。

## 健康・安全に関する記述の扱い

本書は医学書ではない。サウナの健康効果を断定して書かない（「自律神経が整います」「睡眠の質が上がります」は書かない）。一方で、危険を避けるための行動は曖昧にせず言い切る（「飲酒後は入らない」）。

持病・服薬・妊娠中の読者に対する「医師に相談する」の一文は、`contents/chapter02.re`（安全にサウナを楽しむために）に必ず残す。原稿を書き換えるときに消さない。章番号は構成変更で動くので、参照はファイル名で持つ。これは免責ではなく、読者への行動の指示として書く。

体験談と客観的事実は文中で見分けがつく形に書き分ける。出典を確認できない健康効果は書かない。逆に、出典を示せるものは書いてよい。著者の「サウナ・スパ健康アドバイザー」の資格は経緯として書いてよいが、医学的助言の権威付けには使わない。

詳細な基準は `book-writing-policy` スキルの「方針1」を参照。

## スタイルのカスタマイズ

`sty/` 配下のうち、Re:VIEW upstream由来のファイル（`review-jsbook.cls`、`review-base.sty`、`review-style.sty`、`gentombow.sty` など）は触らない。これらを直接編集すると、upstream更新時のマージコストが上がるうえ、版面が壊れて入稿できないPDFになるリスクがある。

カスタマイズが必要な場合は `sty/review-custom.sty` に追記する。これは upstream が公式に用意している拡張口で、`sty/reviewmacro.sty` から自動的に読み込まれる。フォント・色・余白・見出し装飾など、追記ベースで足せるものは原則ここで対応する。

## 入稿まわり（未確定）

印刷所は未定。ねこのしっぽ・日光企画のように隠しノンブルが必要な印刷所を使う場合は、`config.yml` の `texdocumentclass` に `hiddenfolio=shippo` などを追加する（詳細は `sty/README.md`）。入稿先が決まるまでは追加しない。
