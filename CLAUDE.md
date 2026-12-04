# CLAUDE.md

技術同人誌『サウナ駆動開発 ── エンジニアのためのサウナ入門』の原稿リポジトリ。Vivliostyle（CSS 組版）で組む。技術書典22での頒布を目標とする（技術書典21から延期）。A5判・60〜80ページ想定。

本書のゴール「最後のページを閉じた読者が『よし、サウナ行ってみよう。』と思う」

根底にあるメッセージは「サウナに入ると、人生すべてうまくいく。」。ただしこれは著者の実感を表した言葉であり、健康効果の主張ではない。扱い方は `book-writing-policy` スキルの「コアメッセージの扱い」を必ず参照する。

著者インタビューの内容は `parts/interview-brief.md` に、著者が喋ったトークの文字起こしは `parts/talks/dumps/` にある。どちらも原稿を書くときの一次資料。ここに無い体験・数値を勝手に足さない。

## ディレクトリ構成

『人間品質で作る 商業書籍AI爆速出版術』（みのるん）の商業書籍リポジトリにならい、役目ごとに5つに分けている。

| パス | 役割 |
|---|---|
| `authoring/` | **原稿**。本を組むのに要るものはすべてここ |
| `authoring/contents/` | 原稿本体（`.md` ファイル。Vivliostyle の Markdown 記法 VFM） |
| `authoring/vivliostyle.config.js` | 章立ての唯一のソース（後述）と、書名・判型などの設定 |
| `authoring/vivliostyle.print.config.js` | 印刷用の設定。上の設定から表紙を外し、トンボと塗り足しを付ける |
| `authoring/theme/book.css` | 紙面のスタイル（判型・書体・柱・ノンブル・章扉・コラム・脚注・目次） |
| `authoring/images/` | 原稿で参照する画像（置き方は `authoring/images/README.md`） |
| `parts/` | **素材データベース**。本には入らない。使い方は `parts/README.md` |
| `parts/talks/scripts/` | 喋る前の台本（章ごとの問い）。原稿の TODO から `tools/talks/make-scripts.py` で作る |
| `parts/talks/dumps/` | 喋ったトークの文字起こし。**原文のまま**1本1ファイル。1文字も変えない |
| `parts/ideas/` | ネタ（1件1ファイル）。「ネタ登録して」で `idea-register` スキルが登録する |
| `parts/index.md` | 素材の索引（状態・反映先） |
| `parts/interview-brief.md` | 著者インタビュー（第1回・第2回）。体験談の一次資料。ここに無い体験を創作しない |
| `parts/facility-research.md` | サ活から抽出した施設データ。第6章（施設）・第2章（サウナ駆動開発）の一次資料 |
| `planning/` | **企画とレビュー記録**。構成（`outline.md`）、執筆指示書（`writer-guide.md`）、作業計画（`work-plan.md`）、レビュー（`reviews/`）、赤入れ還元ログ（`redline-log.md`） |
| `tools/` | **検査ツール**。原稿の検査（`tools/checks/`）、赤入れの取り出し（`tools/gera/`）、台本づくり（`tools/talks/`）、ネタの登録（`tools/ideas/`） |
| `build/` | **ゲラ**。`npm run build` の出力。git には入れない |
| `.claude/skills/` | 執筆・レビュー用スキル |
| `.devcontainer/` / `.vscode/` | Codespaces の設定（Node.js 22 と Chromium）、エディタ設定とタスク |

## ビルド（ゲラを組む）

```sh
npm install                 # 初回だけ
npm run build               # 電子版: build/sauna-entry-book.pdf（表紙つき）
npm run build:print         # 印刷用: build/sauna-entry-book-print.pdf（表紙なし・トンボと塗り足しつき）
npm run preview             # ブラウザで紙面を見ながら書く
npm run check               # 原稿の検査（manuscript-checks）
```

組むのに20秒ほどかかる。生成物は `build/` に出て、`.gitignore` 済み。

クラウドの Claude Code の環境では、Vivliostyle が自分で Chromium を取りに行けないことがある。そのときは既存の Chromium を指定する（`npm run build -- --executable-browser /opt/pw-browsers/chromium-*/chrome-linux64/chrome`）。

`@vivliostyle/cli` と書体（`@fontsource/noto-serif-jp` / `noto-sans-jp`）のバージョンは `package.json` で固定している。**書体を替えるとページの区切りが動く**ので、入稿が近づいたら替えない。システムの Noto CJK（.otf/.ttc）は使わない。Chromium が Type 3 形式で埋め込み、印刷所に嫌われる。`@fontsource` の版は CID TrueType で埋め込まれる。

main と `claude/**` への push では、GitHub Actions が検査を流して両方のゲラを組み、成果物 `book` として30日保管する。`check-required.py` が落ちたときだけビルドを止める。

## 原稿の記法

基本は Markdown。本書で使う決まりは次のとおり。

| 書きたいもの | 書き方 |
|---|---|
| 章の見出し | `# 見出し {data-chapter="3"}`（付録は `"A"`。はじめに・おわりにには付けない） |
| 節・項 | `##` / `###`（節番号「3.1」は CSS が振る） |
| 強調 | `**…**`（全角の約物は太字の外に出す） |
| 脚注 | 本文に `[^id]`、章末に `[^id]: 本文`（紙面ではページの下に入る） |
| 表 | `<figure class="table" id="…">` の中に `<figcaption>表題</figcaption>` と Markdown の表 |
| 写真 | `![キャプション](../images/chapterNN/ファイル名)`（原稿のファイルからの相対パス） |
| 図解（SVG） | `@svg(chapterNN/ファイル名|キャプション)` を1行で（`.svg` は書かない）。ビルドのときに SVG を本文へ埋め込むので、図の文字も本の書体で刷られる |
| コラム | `<div class="column">` の中に `<p class="column-title">見出し</p>` と本文 |
| 著者向けのメモ・TODO | `<!-- … -->`（紙面には出ない） |

## 章を追加・削除するとき

`authoring/vivliostyle.config.js` の `entry` が章立ての唯一のソース。`authoring/contents/` に `.md` を作っただけでは本に入らない。必ず `entry` に並べる。

章の番号は、各章の見出しの `data-chapter` が持つ（紙面の「第3章」になる）。並び順を変えたら、`data-chapter` と本文中の「第◯章」の参照も合わせて直す。食い違いは `check-required.py` が止める。

構成そのものを変えるときは、先に `planning/outline.md` を更新してから `authoring/vivliostyle.config.js` と `authoring/contents/` を追従させる。

## 喋ったトークを本文にするとき

1. 著者が喋る前に、`python3 tools/talks/make-scripts.py` で台本（`parts/talks/scripts/`）を作り直しておく
2. 文字起こしを受け取ったら、まず `parts/talks/dumps/YYYY-MM-DD-<対象>-<連番>.md` に**原文のまま**保存する（要約しない。誤変換も直さない）
3. 話題ごとに分け、行き先（その章／ほかの章／目次の改訂案／要確認／ネタ）を決めて `parts/index.md` に登録する
4. 章に反映するときは、修正案を先に見せ、著者が「反映して」と言ってから原稿を書き換える（`planning/reviews/README.md` の二段階）
5. 誤変換は本文にするときに文脈で直す。人名・施設名・製品名は公式の表記を確かめてから書く

## ゲラを読んで赤を入れるとき

著者はゲラの PDF をスマホで読み、PDF に直接赤を入れる（iPhone の「ファイル」アプリのマークアップなど）。ゲラを渡すのも、赤の入った PDF を受け取るのも `gera-review` スキルの手順で進める。

- 渡すゲラは電子版。名前に日付とコミットを入れ、いつのゲラかが分かるようにする
- 赤の場所は、紙面に刷られたページ番号（p.23）で伝え合う。紙面の番号と PDF のページ数は一致している
- 受け取った PDF は `tools/gera/read-redline.py` で書き込みを取り出し、`planning/reviews/` に記録してから修正案を見せる。手書きは切り出した画像を見て読む

## 原稿を書く・レビューするとき

> **2026-12-04：執筆方針スキル `book-writing-policy` は破棄し、作り直し中。** 旧版はコミット `56425b5` の `.claude/skills/book-writing-policy/SKILL.md` にある。新しい方針ができるまで、このファイルやほかのスキル・検査ツールにある `book-writing-policy` への参照は指す先が無い。そのあいだも、このファイルの「健康・安全に関する記述の扱い」は守る。

執筆タスクの段階に応じてスキルを使い分ける。基準はスキル側に集約してあるので、ここで重複させない。

- **執筆前・執筆中** → `book-writing-policy` スキル（文体・安全記述の扱い・具体性・トーン）
- **下書き後（0）** → `manuscript-checks` スキル（機械検査。`bash tools/checks/check-all.sh authoring/contents/chapterXX.md`）
- **下書き後（1）** → `readability-reviewer` スキル（読点・助詞・図表・構成のレビュー。つまずきの除去）
- **下書き後（2）** → `page-turner-style` スキル（続きが読みたくなるか。読者を次の行へ運ぶ力）

下書き後は `manuscript-checks` → `readability-reviewer` → `page-turner-style` の順に当てる。測れるものを機械で先に片付け、摩擦を取ってから推進力を足す。逆順だと、引きを作った箇所を読みやすさの修正で潰す。

原稿を書き換えたら、コミットの前に `check-all.sh` を流す。`check-required.py`（医師への相談の段落など本書の約束）が落ちたら、文を戻す。検査の条件は緩めない。

著者から受けた指摘は、型として `manuscript-checks` の `references/ai-smell.md` と検査スクリプトへ書き足す（手順は同スキルの「検査を育てる」）。

方針が衝突したときは `book-writing-policy` が常に優先する。

## 健康・安全に関する記述の扱い

本書は医学書ではない。サウナの健康効果を断定して書かない（「自律神経が整います」「睡眠の質が上がります」は書かない）。一方で、危険を避けるための行動は曖昧にせず言い切る（「飲酒後は入らない」）。

持病・服薬・妊娠中の読者に対する「医師に相談する」の一文は、`authoring/contents/chapter02.md`（安全にサウナを楽しむために）に必ず残す。原稿を書き換えるときに消さない。章番号は構成変更で動くので、参照はファイル名で持つ。これは免責ではなく、読者への行動の指示として書く。

体験談と客観的事実は文中で見分けがつく形に書き分ける。出典を確認できない健康効果は書かない。逆に、出典を示せるものは書いてよい。著者の「サウナ・スパ健康アドバイザー」の資格は経緯として書いてよいが、医学的助言の権威付けには使わない。

詳細な基準は `book-writing-policy` スキルの「方針1」を参照。

## スタイルのカスタマイズ

紙面の見た目は `authoring/theme/book.css` だけで決まる。版面（`@page` の余白）、本文の文字の大きさと行送りを変えると、1行の字数が変わる。そのときは `check-density.py` の `--line`（いまは実測の33字）も合わせる。

変えたら `npm run build` でゲラを組み、紙面で確かめてからコミットする。

## 入稿まわり（未確定）

印刷所は未定。決まったら、その印刷所の条件に合わせて次を確かめる。入稿先が決まるまでは足さない。

- ページ数を4の倍数にそろえる（足りない分は白ページを足す）
- ねこのしっぽ・日光企画のように隠しノンブルが必要なら、`authoring/theme/book.css` の `@page` のノド側の余白に小さく刷る
- 1色刷りなら、画像をグレースケールに変換するか
- フォントの埋め込み（`pdffonts` で Type 3 が無いことを確かめる）
