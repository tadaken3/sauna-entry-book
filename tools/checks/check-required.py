#!/usr/bin/env python3
"""原稿と組版の設定が食い違っていないかを確かめる。

  python3 check-required.py

リポジトリのルートで実行する。1件でも当たれば終了コード 1 を返す。
GitHub Actions はこれが落ちるとゲラを組まない。

見るもの
  1. authoring/contents/ の .md がすべて authoring/vivliostyle.config.js に載っていて、載っている原稿がすべて存在する
  2. 各章の見出しの data-chapter（紙面の「第◯章」）が、vivliostyle.config.js の並び順と合っている
  3. 原稿が参照している画像が実在する（パスは原稿のファイルからの相対。コメントの中は見ない）。
     図解の @svg(chapter03/set-cycle|…) は authoring/images/chapter03/set-cycle.svg を見る

2026-12-04 に、本書の方針の約束（医師への相談の段落・資格と「医師ではない」・コアメッセージの使い場所）を
確かめる3項目を外した。方針を作り直したら、必要なものをここへ戻す。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _review import book_entries  # noqa: E402


def main(argv):
    if argv and argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    errs = []

    # 1. vivliostyle.config.js と contents/ の対応
    entries = book_entries()
    listed = {os.path.basename(f) for f in entries}
    for f in entries:
        if not os.path.exists(f):
            errs.append(f'vivliostyle.config.js に載っている {f} が存在しない')
    for name in sorted(os.listdir('authoring/contents')):
        if name.endswith('.md') and name not in listed:
            errs.append(f'authoring/contents/{name} が vivliostyle.config.js に載っていない（本に入らない）')

    # 2. 章番号と並び順
    n_chap, n_app = 0, 0
    for f in entries:
        if not os.path.exists(f):
            continue
        name = os.path.basename(f)
        m = re.search(r'^#\s.*\{[^}]*data-chapter="([^"]+)"', open(f, encoding='utf-8').read(), re.M)
        if name.startswith('chapter'):
            n_chap += 1
            want = str(n_chap)
        elif name.startswith('appendix'):
            n_app += 1
            want = 'ABCDEFG'[n_app - 1]
        else:
            if m:
                errs.append(f'{f}: 章ではないのに data-chapter="{m.group(1)}" が付いている')
            continue
        if not m:
            errs.append(f'{f}: 章の見出しに data-chapter="{want}" が付いていない')
        elif m.group(1) != want:
            errs.append(f'{f}: data-chapter="{m.group(1)}" だが、並び順では {want}。本文中の「第◯章」の参照も見直す')

    # 3. 画像のパス
    for f in entries:
        if not os.path.exists(f):
            continue
        text = open(f, encoding='utf-8').read()
        masked = re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
        for i, line in enumerate(masked.split('\n'), 1):
            for src in re.findall(r'!\[[^\]]*\]\(([^)\s]+)', line) + re.findall(r'<img[^>]*src="([^"]+)"', line):
                if re.match(r'https?://', src):
                    continue
                if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f), src))):
                    errs.append(f'{f}:{i}: 画像が見つからない（{src}）。原稿のファイルからの相対パスで書く（../images/…）')
            for name in re.findall(r'^@svg\(([\w/-]+)\|', line):
                if not os.path.exists(os.path.join('authoring', 'images', name + '.svg')):
                    errs.append(f'{f}:{i}: 図解が見つからない（authoring/images/{name}.svg）')

    for e in errs:
        print(e)
    print('OK' if not errs else f'{len(errs)}件')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
