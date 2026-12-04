# tools/ ― 検査ツール

| パス | 中身 |
|---|---|
| `checks/` | 原稿の検査（`npm run check`）。原稿と組版の設定の食い違いを `check-required.py` が、文章を `tadaken3-writing` スキルの検査が見る |
| `gera/read-redline.py` | 赤を入れたゲラの PDF から書き込みを取り出し、ページ番号と原稿の場所を割り出す。`--review` でレビュー記録に書き足す（pypdf が要る） |
| `ideas/add-idea.py` | ネタを1件登録する（`parts/ideas/` にファイルを作り、`parts/index.md` に1行足す） |
| `talks/make-scripts.py` | 原稿の TODO から、喋る前の台本（`parts/talks/scripts/`）を作る |

どれもリポジトリのルートで実行する。
