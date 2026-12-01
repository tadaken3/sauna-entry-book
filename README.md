# サウナ駆動開発 ── エンジニアのためのサウナ入門

技術書典22での頒布を目指す、サウナ入門書の原稿リポジトリ。Vivliostyle（CSS 組版）で組んでいます。

## 本書のゴール

**最後のページを閉じた読者が「よし、サウナ行ってみよう。」と思うこと。**

根底にあるメッセージは「サウナに入ると、人生すべてうまくいく。」です。文字どおり何もかも解決するという意味ではありません。ストレスを感じたときに、気軽に日常から離れてリフレッシュできる手段を持っている。それだけで少し前向きになれる、という話です。

本書が伝えたいのは「サウナへの愛 × サウナの楽しみ方 × 安全に楽しむための知識」の3つです。

| 章 | 到達点 |
|---|---|
| 第1章 | サウナに行ってみたくなる |
| 第2章 | つくる生活にサウナを組み込む見取り図を持てる（サウナ駆動開発） |
| 第3章 | 安全に楽しむラインを引ける |
| 第4章 | 身体ひとつで1軒目に行ける |
| 第5章 | サウナイキタイで次の一軒を自分で探せる |
| 第6章 | 1軒目を決められる |
| 第7章 | 通い続けるコストを下げられる |
| 第8章 | 最初に買う1つを決められる |

## 対象読者

- サウナ初心者、これからサウナを趣味にしてみたい方
- 「ととのう」は聞いたことがあるが、実感がない方
- ストレス解消の手段を探している方

## 執筆方針

著者自身のストーリー（宙に浮くような感覚 → ハマる → 体調を崩す → 学ぶ → サウナ・スパ健康アドバイザー取得 → 初心者へ伝える）を本書の背骨としています。

体験談と客観的事実は文中で見分けがつく形に書き分け、根拠を確認できない健康効果は書きません。詳細は `.claude/skills/book-writing-policy/SKILL.md` を参照してください。

## リポジトリ構成

| ファイル / ディレクトリ | 役割 |
|---|---|
| `authoring/` | 原稿（`contents/*.md`）、紙面のスタイル（`theme/book.css`）、画像（`images/`）、組版の設定（`vivliostyle.config.js`） |
| `parts/` | 素材データベース（喋ったトークの文字起こし・台本・ネタ・インタビュー） |
| `planning/` | 構成・執筆指示書・作業計画・レビュー記録・赤入れ還元ログ |
| `tools/` | 原稿の検査ツール・台本づくり |
| `build/` | ゲラ（`npm run build` の出力。git には入れない） |
| `.claude/skills/` | Claude Code用スキル（執筆方針、検査、読みやすさレビュー、文体ガイド） |
| `.devcontainer/` | Codespaces / Dev Containers の設定 |
| `.vscode/` | エディタ設定・推奨拡張・タスク |

## ゲラを組む

Node.js 22 があれば、手元でもCodespacesでも同じコマンドで組めます。

```sh
npm install
npm run build          # build/sauna-entry-book.pdf（電子版・表紙つき）
npm run build:print    # build/sauna-entry-book-print.pdf（印刷用・トンボつき）
npm run preview        # ブラウザで紙面を見ながら書く
npm run check          # 原稿の検査
```

VS Codeのタスク（`Cmd/Ctrl+Shift+P` → **Tasks: Run Task**）からも同じことができます。

## GitHub Codespaces で書く

GitHubのリポジトリページから **Code → Codespaces → Create codespace on main** を選ぶと、Node.js 22 と Chromium の入った環境が開きます。作成時に `npm ci` まで済むので、そのまま `npm run build` で組めます。ローカルのVS Codeでも、Dev Containers拡張を入れて「Reopen in Container」で同じ環境が開きます。

Claude Code CLI と VS Code拡張は、Anthropic公式のDev Container Feature（`ghcr.io/anthropics/devcontainer-features/claude-code`）で自動インストールされます。ターミナルで `claude` と打てば起動し、`.claude/skills/` の執筆スキルもそのまま使えます。Codespaceを作り直すたびにサインインし直したくない場合は、GitHubの **Settings → Codespaces → Secrets** に `CLAUDE_CODE_OAUTH_TOKEN` を登録しておくと、認証済みで起動します。トークンは手元で `claude setup-token` を実行すると取得できます。

## CI

mainと `claude/**` へのpush、およびPRでは、GitHub Actions が原稿を検査し、電子版と印刷用のゲラを組んで、成果物 `book` として30日保管します。

### Claude Code のワークフロー（任意）

`claude.yml`（`@claude` メンションでの起動）と `claude-code-review.yml`（PRの自動レビュー）も用意していますが、動かすには `CLAUDE_CODE_OAUTH_TOKEN` のシークレット登録が必要です。

リポジトリの Settings → Secrets and variables → Actions から追加してください。トークンは Claude Code CLI で `claude setup-token` を実行すると取得できます。

**未設定のあいだ、この2つのワークフローは自動でスキップされます**（CIは失敗しません）。

## 執筆の進め方

1. `planning/outline.md` で構成を決める
2. `authoring/vivliostyle.config.js` の `entry` に章を並べる
3. `authoring/contents/` に本文を書く（`book-writing-policy` スキルを参照）
4. 書き終えたら `manuscript-checks` → `readability-reviewer` → `page-turner-style` の順にスキルを当てる

## 著者

[Ken.T](https://github.com/tadaken3)
