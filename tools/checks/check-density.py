#!/usr/bin/env python3
"""原稿の文字の量を、多すぎと少なすぎの両側から測る。

  python3 check-density.py [authoring/contents/chapter03.md ...] [--line 33] [--para-lines 4]
                           [--sentence 60] [--block 7] [--block-chars 600] [--avg 60]

引数を省くと catalog.yml に載っている全原稿を見る。
行数は A5 判の紙面の1行の字数（--line。既定は33字。theme/book.css の版面の実測）で数える。
当たりを出し、1件でもあれば終了コード 1 を返す。超えたら、段落を割る前に情報を削る。

見るもの
  段落    : --para-lines 行（既定は4行＝132字）を超える段落
  文      : --sentence 字を超える文（book-writing-policy「一文は短く」）
  かたまり: 見出し・図表・箇条書きの間に、地の文の段落が --block 個を超えて続き、
            かつ合計が --block-chars 字（既定は600字。A5 で半ページほど）を超える。1文の段落を重ねる
            短文のリズム（tadaken3-style）は、字数が少なければ当てない
  平均    : 章の段落の平均が --avg 字を超える
#@# のコメント・脚注・ブロックの中身は数えない。

元: minorun-blog-skill の check-density.py（Apache-2.0）。
スマホ1行25字・2段落までという Web 記事の基準を、A5 の書籍の基準に置き換えた。
薄い節の検査は、書籍では短い節が正当なこともあるので check-story.py の警告へ移した。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _review import Para, Block, parse, sentences, files_from  # noqa: E402

DEFAULT = {'--line': 33, '--para-lines': 4, '--sentence': 60, '--block': 7, '--block-chars': 600, '--avg': 60}


def check(path, o):
    items = parse(path)
    hits = []
    para_max = o['--line'] * o['--para-lines']
    paras = [x for x in items if isinstance(x, Para)]
    for p in paras:
        if len(p.text) > para_max:
            hits.append(f'{p.line}: 段落 {len(p.text)}字（{para_max}字＝{o["--para-lines"]}行まで）: {p.text[:30]}…')
        for s in sentences(p.text):
            if len(s) > o['--sentence']:
                hits.append(f'{p.line}: 文 {len(s)}字（{o["--sentence"]}字まで）: {s[:30]}…')
    # 地の文のかたまり
    run, run_start, run_chars = 0, 0, 0
    for x in items + [Block(0, 'end')]:
        if isinstance(x, Para):
            if run == 0:
                run_start, run_chars = x.line, 0
            run += 1
            run_chars += len(x.text)
        else:
            if run > o['--block'] and run_chars > o['--block-chars']:
                hits.append(f'{run_start}: 地の文が{run}段落・{run_chars}字続く（{o["--block"]}段落・{o["--block-chars"]}字まで）。図表・箇条書き・見出しを挟むか、削る')
            run = 0
    avg = sum(len(p.text) for p in paras) // max(len(paras), 1)
    if avg > o['--avg']:
        hits.append(f'全体: 段落の平均 {avg}字（{o["--avg"]}字以下）')
    return hits, avg


def main(argv):
    o, files, it = dict(DEFAULT), [], iter(argv)
    for a in it:
        if a in o:
            o[a] = int(next(it))
        elif a in ('-h', '--help'):
            print(__doc__)
            return 0
        else:
            files.append(a)
    total = 0
    for f in files_from(files):
        hits, avg = check(f, o)
        total += len(hits)
        for h in hits:
            print(f'{f}:{h}')
        if not hits:
            print(f'{f}: OK（段落の平均 {avg}字）')
    print('OK' if total == 0 else f'{total}件')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
