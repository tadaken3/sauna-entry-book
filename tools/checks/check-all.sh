#!/usr/bin/env bash
# 原稿の検査をまとめて流す。リポジトリのルートで実行する。
#   bash tools/checks/check-all.sh
# 2026-12-04 に文体と語の検査（manuscript-checks）を破棄した。作り直すまでは check-required.py だけを流す。
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
dir="$(dirname "$0")"
echo "== check-required"
python3 "$dir/check-required.py"
