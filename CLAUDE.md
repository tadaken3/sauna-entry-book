# CLAUDE.md

技術同人誌『サウナ駆動開発 ── エンジニアのためのサウナ入門』の原稿リポジトリ。Vivliostyle（CSS 組版）で組む。技術書典22での頒布を目標とする（技術書典21から延期）。A5判・60〜80ページ想定。

本書のゴール「最後のページを閉じた読者が『よし、サウナ行ってみよう。』と思う」

根底にあるメッセージは「サウナに入ると、人生すべてうまくいく。」。ただしこれは著者の実感を表した言葉であり、健康効果の主張ではない。扱い方は `book-writing-policy` スキルの「コアメッセージの扱い」を必ず参照する。

著者インタビューの内容は `notes/interview-brief.md` にある。原稿を書くときの一次資料。ここに無い体験・数値を勝手に足さない。

## ディレクトリ構成

| パス | 役割 |
|---|---|
| `contents/` | 原稿本体（`.md` ファイル。Vivliostyle の Markdown 記法 VFM）。 |
| `vivliostyle.config.js` | 章立ての唯一のソース（後述）と、書名・判型などの設定。 |
| `vivliostyle.print.config.js` | 印刷用の設定。上の設定から表紙を外し、トンボと塗り足しを付ける。 |
| `theme/book.css` | 紙面のスタイル（判型・書体・柱・ノンブル・章扉・コラム・脚注・目次）。 |
| `notes/` | 章立てアイデア・執筆メモ。本には入らない。 |
| `notes/interview-brief.md` | 著者インタビュー（第1回・第2回）。体験談の一次資料。ここに無い体験を創作しない。 |
| `notes/writer-guide.md` | 著者からの執筆指示書。トーン・各章に盛り込む内容・要ファクトチェック項目。 |
| `notes/facility-research.md` | サ活から抽出した施設データ。第5章・第6章の一次資料。 |
| `notes/work-plan.md` | 作業計画。 |
| `.claude/skills/` | 執筆・レビュー用スキル。`manuscript-checks/scripts/` に原稿の機械検査がある。 |
| `images/` | 原稿で参照する画像（置き方は `images/README.md`）。 |
| `.devcontainer/` | Codespaces / Dev Containers の設定（Node.js 22 と Chromium）。 |
| `.vscode/` | エディタ設定・推奨拡張・タスク（`Tasks: Run Task` から実行）。 |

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
| 図 | `![キャプション](images/chapterNN/ファイル名)` |
| コラム | `<div class="column">` の中に `<p class="column-title">見出し</p>` と本文 |
| 著者向けのメモ・TODO | `<!-- … -->`（紙面には出ない） |

## 章を追加・削除するとき

`vivliostyle.config.js` の `entry` が章立ての唯一のソース。`contents/` に `.md` を作っただけでは本に入らない。必ず `entry` に並べる。

章の番号は、各章の見出しの `data-chapter` が持つ（紙面の「第3章」になる）。並び順を変えたら、`data-chapter` と本文中の「第◯章」の参照も合わせて直す。食い違いは `check-required.py` が止める。

構成そのものを変えるときは、先に `notes/outline.md` を更新してから `vivliostyle.config.js` と `contents/` を追従させる。

## 原稿を書く・レビューするとき

執筆タスクの段階に応じてスキルを使い分ける。基準はスキル側に集約してあるので、ここで重複させない。

- **執筆前・執筆中** → `book-writing-policy` スキル（文体・安全記述の扱い・具体性・トーン）
- **下書き後（0）** → `manuscript-checks` スキル（機械検査。`bash .claude/skills/manuscript-checks/scripts/check-all.sh contents/chapterXX.md`）
- **下書き後（1）** → `readability-reviewer` スキル（読点・助詞・図表・構成のレビュー。つまずきの除去）
- **下書き後（2）** → `page-turner-style` スキル（続きが読みたくなるか。読者を次の行へ運ぶ力）

下書き後は `manuscript-checks` → `readability-reviewer` → `page-turner-style` の順に当てる。測れるものを機械で先に片付け、摩擦を取ってから推進力を足す。逆順だと、引きを作った箇所を読みやすさの修正で潰す。

原稿を書き換えたら、コミットの前に `check-all.sh` を流す。`check-required.py`（医師への相談の段落など本書の約束）が落ちたら、文を戻す。検査の条件は緩めない。

著者から受けた指摘は、型として `manuscript-checks` の `references/ai-smell.md` と検査スクリプトへ書き足す（手順は同スキルの「検査を育てる」）。

方針が衝突したときは `book-writing-policy` が常に優先する。

## 健康・安全に関する記述の扱い

本書は医学書ではない。サウナの健康効果を断定して書かない（「自律神経が整います」「睡眠の質が上がります」は書かない）。一方で、危険を避けるための行動は曖昧にせず言い切る（「飲酒後は入らない」）。

持病・服薬・妊娠中の読者に対する「医師に相談する」の一文は、`contents/chapter02.md`（安全にサウナを楽しむために）に必ず残す。原稿を書き換えるときに消さない。章番号は構成変更で動くので、参照はファイル名で持つ。これは免責ではなく、読者への行動の指示として書く。

体験談と客観的事実は文中で見分けがつく形に書き分ける。出典を確認できない健康効果は書かない。逆に、出典を示せるものは書いてよい。著者の「サウナ・スパ健康アドバイザー」の資格は経緯として書いてよいが、医学的助言の権威付けには使わない。

詳細な基準は `book-writing-policy` スキルの「方針1」を参照。

## スタイルのカスタマイズ

紙面の見た目は `theme/book.css` だけで決まる。版面（`@page` の余白）、本文の文字の大きさと行送りを変えると、1行の字数が変わる。そのときは `check-density.py` の `--line`（いまは実測の33字）も合わせる。

変えたら `npm run build` でゲラを組み、紙面で確かめてからコミットする。

## 入稿まわり（未確定）

印刷所は未定。決まったら、その印刷所の条件に合わせて次を確かめる。入稿先が決まるまでは足さない。

- ページ数を4の倍数にそろえる（足りない分は白ページを足す）
- ねこのしっぽ・日光企画のように隠しノンブルが必要なら、`theme/book.css` の `@page` のノド側の余白に小さく刷る
- 1色刷りなら、画像をグレースケールに変換するか
- フォントの埋め込み（`pdffonts` で Type 3 が無いことを確かめる）
