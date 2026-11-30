#!/usr/bin/env bash
# 原稿の検査をまとめて流す。リポジトリのルートで実行する。
#   bash .claude/skills/manuscript-checks/scripts/check-all.sh                 # catalog.yml の全原稿
#   bash .claude/skills/manuscript-checks/scripts/check-all.sh contents/chapter03.re
# check-story.py は警告だけなので、終了コードには入れない。
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
dir="$(dirname "$0")"
status=0
for c in required phrases density commas; do
  echo "== check-$c"
  if [ "$c" = required ]; then
    python3 "$dir/check-$c.py" || status=1
  else
    python3 "$dir/check-$c.py" "$@" || status=1
  fi
done
echo "== check-story（警告）"
python3 "$dir/check-story.py" "$@"
exit $status
