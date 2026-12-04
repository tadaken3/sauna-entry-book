#!/usr/bin/env bash
# 原稿の検査をまとめて流す。リポジトリのルートで実行する。
#   bash tools/checks/check-all.sh                                   # 本に入る原稿すべて
#   bash tools/checks/check-all.sh authoring/contents/chapter01.md   # 指定した原稿だけ
# 文章の検査は tadaken3-writing スキルの scripts/ にある。check-story は警告だけなので、終了コードには入れない。
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
dir="$(dirname "$0")"
skill=.claude/skills/tadaken3-writing/scripts
if [ $# -gt 0 ]; then
  files=("$@")
else
  mapfile -t files < <(python3 -c "import sys; sys.path.insert(0, '$dir'); from _review import files_from; print('\n'.join(files_from([])))" | sed '/^$/d')
fi
status=0
echo "== check-required"
python3 "$dir/check-required.py" || status=1
if [ ${#files[@]} -eq 0 ]; then
  echo "（本文の原稿がまだ無い）"
  exit $status
fi
for f in "${files[@]}"; do
  for c in phrases density commas; do
    echo "== check-$c $f"
    python3 "$skill/check-$c.py" "$f" || status=1
  done
done
echo "== check-story（警告）"
python3 "$skill/check-story.py" "${files[@]}"
exit $status
