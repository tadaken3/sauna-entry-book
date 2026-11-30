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
  4. contents/ の .re がすべて catalog.yml に載っていて、catalog.yml の原稿がすべて存在する
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _review import Heading, Para, Item, parse, files_from  # noqa: E402

SAFETY_FILE = 'contents/chapter02.re'
CORE = '人生すべてうまくいく'
CORE_FILES = {'preface.re', 'chapter01.re', 'postscript.re'}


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

    # 4. catalog.yml と contents/ の対応
    listed = {os.path.basename(f) for f in files}
    for f in files:
        if not os.path.exists(f):
            errs.append(f'catalog.yml に載っている {f} が存在しない')
    for name in sorted(os.listdir('contents')):
        if name.endswith('.re') and name not in listed:
            errs.append(f'contents/{name} が catalog.yml に載っていない（ビルドに含まれない）')

    for e in errs:
        print(e)
    print('OK' if not errs else f'{len(errs)}件')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
