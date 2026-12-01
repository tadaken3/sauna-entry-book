#!/usr/bin/env python3
"""本書が原稿を書き換えても守る約束（CLAUDE.md・book-writing-policy）を確かめる。

  python3 check-required.py

リポジトリのルートで実行する。1件でも欠けていれば終了コード 1 を返す。
ここで止まったら、文を戻す。検査の条件のほうを緩めない。

見るもの
  1. chapter02.re に、持病・服薬・妊娠中の読者へ「医師に相談する」よう促す段落がある
  2. 「サウナ・スパ健康アドバイザー」の資格に触れた段落の近く（同じ節）に、
     著者が医師ではないことを書いた文がある
  3. コアメッセージ「人生すべてうまくいく」は、はじめに・第1章・おわりにでだけ使う
  4. authoring/contents/ の .md がすべて authoring/vivliostyle.config.js に載っていて、載っている原稿がすべて存在する
  5. 各章の見出しの data-chapter（紙面の「第◯章」）が、vivliostyle.config.js の並び順と合っている
  6. 原稿が参照している画像が実在する（パスは原稿のファイルからの相対。コメントの中は見ない）。
     図解の @svg(chapter03/set-cycle|…) は authoring/images/chapter03/set-cycle.svg を見る
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _review import Heading, Para, Item, parse, files_from, book_entries  # noqa: E402

SAFETY_FILE = 'authoring/contents/chapter02.md'
CORE = '人生すべてうまくいく'
CORE_FILES = {'preface.md', 'chapter01.md', 'postscript.md'}


def sections(items):
    """見出しで区切った節ごとに、段落と箇条書きの本文を返す。"""
    cur, out = [], []
    for x in items:
        if isinstance(x, Heading):
            out.append(cur)
            cur = []
        elif isinstance(x, (Para, Item)):
            cur.append(x)
    out.append(cur)
    return out


def main(argv):
    if argv and argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    errs = []
    files = files_from([])

    # 1. 医師への相談
    if not os.path.exists(SAFETY_FILE):
        errs.append(f'{SAFETY_FILE} がない。医師への相談を促す一文の置き場をファイル名で確かめる')
    else:
        ok = any(re.search(r'(医師|お医者さん)', p.text) and '相談' in p.text
                 and re.search(r'持病', p.text) and re.search(r'(薬|服薬)', p.text) and '妊娠' in p.text
                 for p in parse(SAFETY_FILE) if isinstance(p, Para))
        if not ok:
            errs.append(f'{SAFETY_FILE}: 持病・服薬・妊娠中の読者に医師への相談を促す段落が見つからない（CLAUDE.md の必須項目）')

    for f in files:
        if not os.path.exists(f):
            continue
        items = parse(f)
        # 2. 資格と「医師ではない」
        for sec in sections(items):
            text = ''.join(x.text for x in sec)
            hit = next((x for x in sec if 'サウナ・スパ健康アドバイザー' in x.text), None)
            if hit and not re.search(r'医師では(ない|ありません)', text):
                errs.append(f'{f}:{hit.line}: 資格に触れた節に「医師ではない」旨の文がない（book-writing-policy 方針1の補足）')
        # 3. コアメッセージ
        if os.path.basename(f) not in CORE_FILES:
            for x in items:
                if isinstance(x, (Para, Item, Heading)) and CORE in x.text:
                    errs.append(f'{f}:{x.line}: コアメッセージ「{CORE}」は、はじめに・第1章・おわりにでだけ使う')

    # 4. vivliostyle.config.js と contents/ の対応
    entries = book_entries()
    listed = {os.path.basename(f) for f in entries}
    for f in entries:
        if not os.path.exists(f):
            errs.append(f'vivliostyle.config.js に載っている {f} が存在しない')
    for name in sorted(os.listdir('authoring/contents')):
        if name.endswith('.md') and name not in listed:
            errs.append(f'authoring/contents/{name} が vivliostyle.config.js に載っていない（本に入らない）')

    # 5. 章番号と並び順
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

    # 6. 画像のパス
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
