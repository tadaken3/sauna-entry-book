#!/usr/bin/env python3
"""読点の打ち方を、多すぎと少なすぎの両側から測る。

  python3 check-commas.py [authoring/contents/chapter03.md ...] [--per 1] [--run 38] [--min 25] [--max 50]

引数を省くと catalog.yml に載っている全原稿を見る。
当たりを「ファイル:行」つきで出し、1件でもあれば終了コード 1 を返す。
読点を外すこと自体は目的にしない。直すときは、文を割るか、語順を組み替える。

見るもの
  打ちすぎ: 1文に読点が --per 個を超える（readability-reviewer「一文につき読点は最大ひとつ」）
            章全体で読点1つあたり --min 字未満
  詰まり  : 「〜ので」「〜けど」のあと10字以上を読点なしで続ける文、
            読点なしで --run 字を超えて続く箇所
  削りすぎ: 章全体で読点1つあたり --max 字を超える
英単語は1字に数え、かぎかっこの中は引用として1かたまりで扱う。

元: minorun-blog-skill の check-commas.py（Apache-2.0）。
1文あたりの上限を本書の readability-reviewer に合わせ、全体の比率を本書の文の短さに合わせた。
「タメ」（短い主題を読点で区切って短く落とす文・読点のある見出し）は、著者の短文リズムと
重なるので、止めずに check-story.py の警告へ移した。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _review import Heading, Para, parse, sentences, files_from  # noqa: E402

EN = r'[A-Za-z0-9:\'._-]+( [A-Za-z0-9:\'._-]+)*'


def check(path, o):
    hits, n_comma, n_char = [], 0, 0
    for x in parse(path):
        if isinstance(x, Heading):
            continue
        if not isinstance(x, Para):
            continue
        masked = re.sub(r'「[^」]*」', lambda m: '「' + '〇' * (len(m.group(0)) - 2) + '」', x.text)
        for s, orig in zip(sentences(masked), sentences(x.text)):
            parts = s.split('、')
            n_comma += len(parts) - 1
            n_char += len(s)
            if len(parts) - 1 > o['--per']:
                hits.append(f'{x.line}: 打ちすぎ（1文に読点{len(parts) - 1}つ）: {orig}')
            flat = re.sub(r'「〇*」', '「」', s)
            flat = re.sub(EN, 'A', flat).replace(' ', '')
            run = max(len(r) for r in re.split(r'[、「」]', flat))
            if re.search(r'(ので|けど|けれど)[^、。！？」]{10,}', flat):
                hits.append(f'{x.line}: 詰まり（「ので」「けど」の後に読点なし）: {orig}')
            if run > o['--run']:
                hits.append(f'{x.line}: 詰まり（読点なしで{run}字）: {orig}')
    avg = n_char / max(1, n_comma)
    if n_comma and avg < o['--min']:
        hits.append(f'全体: 打ちすぎ（読点1つあたり{avg:.1f}字。{o["--min"]}字以上にする）')
    elif n_comma and avg > o['--max']:
        hits.append(f'全体: 削りすぎ（読点1つあたり{avg:.1f}字。{o["--max"]}字以下にする）')
    return hits, avg


def main(argv):
    o = {'--per': 1, '--run': 38, '--min': 25, '--max': 50}
    files, it = [], iter(argv)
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
        print(f'{f}: 読点1つあたり{avg:.1f}字')
    print('OK' if total == 0 else f'{total}件')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
