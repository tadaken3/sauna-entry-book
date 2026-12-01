#!/usr/bin/env python3
"""筋と形の検査。語の検査では拾えない崩れを、警告として出す。

止めるための検査ではないので、終了コードは常に 0。1件ずつ、直すかどうかを決める。
著者の文体（tadaken3-style の短文リズム）と重なる型もあるので、機械的に全部は直さない。

  python3 check-story.py [authoring/contents/chapter03.md ...] [--run 900] [--bold 10] [--section-min 80]

引数を省くと catalog.yml に載っている全原稿を見る。

見るもの
  見出し  : 同じ形（動詞止め・呼びかけ・同じ語尾）が同じ階層で3本続く
            読点でためた短い見出し、コロンで区切った見出し、です・ます調の見出し
            章見出し（=）どうしの形の連続（複数ファイルを渡したとき）
  タメ    : 「◯◯は、△△です。」のように、短い主題を読点で区切って短い述語で落とす文
  太字    : 段落の最後の文が太字（言い直しのまとめなら文ごと消す）
            章の太字が --bold か所を超える（book-writing-policy: 太字は守ってほしい行動にだけ）
  かたまり: 図表・箇条書き・太字なしで、文字が --run 字より長く続く
  薄い節  : 図表も箇条書きも無い節の本文が --section-min 字に満たない

元: minorun-blog-skill の check-story.py（Apache-2.0）。
本書の方針（数値で示す・次の章へ橋を架ける）とぶつかる「数字の多い段落」「次章の予告」の
検査は外し、太字の数と、check-commas / check-density から移した型を足した。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _review import Heading, Para, Item, Block, parse, sentences, files_from  # noqa: E402

VERB_END = re.compile(r'(する|した|できる|なる|れる|せる|[うくぐすつぬぶむる])$')
CALL_END = re.compile(r'(ましょう|しよう|よう|ください|なさい)$')
BOLD_LAST = re.compile(r'@<b>\{[^}]+\}[。！!]?\s*$')


def heading_kind(text):
    t = re.sub(r'[。！!]+$', '', text.strip())
    if t.endswith(('？', '?')):
        return None                      # 疑問形は続いてもよい
    if CALL_END.search(t):
        return '呼びかけ'
    if VERB_END.search(t):
        return '動詞止め'
    return '語尾「' + t[-2:] + '」' if len(t) >= 4 else None


def check(path, o):
    out = []
    items = parse(path)
    prev = {}                            # 見出しレベル → (種類, 連続数, 最初の行)
    run, run_start, bolds = 0, 0, 0
    for k, x in enumerate(items):
        if isinstance(x, Heading):
            run = 0
            if x.column:
                continue
            h = x.text
            if '、' in h and len(h) < 22:
                out.append(f'{x.line}: 見出しに読点（{h}）。読点でためず、節の中身が分かる見出しにする')
            if re.search(r'[:：]', h):
                out.append(f'{x.line}: 見出しにコロン（{h}）')
            if re.search(r'(です|ます|ました|でした)[。！!]?$', h):
                out.append(f'{x.line}: 見出しが「です・ます」（{h}）。言い切り・体言止め・問いの形にする')
            kind = heading_kind(h)
            for deeper in [d for d in prev if d > x.level]:
                del prev[deeper]         # 上の見出しが変わったら、下の階層の連続は切る
            if kind and x.level in prev and prev[x.level][0] == kind:
                prev[x.level] = (kind, prev[x.level][1] + 1, prev[x.level][2])
                if prev[x.level][1] == 3:
                    out.append(f'{prev[x.level][2]}: {"=" * x.level} の見出しが{kind}で3本以上続く（{x.line}行目まで）。形を混ぜる')
            else:
                prev[x.level] = (kind, 1, x.line)
            # 薄い節
            end = next((j for j in range(k + 1, len(items)) if isinstance(items[j], Heading)), len(items))
            nxt = items[end] if end < len(items) else None
            has_child = isinstance(nxt, Heading) and nxt.level > x.level
            body = items[k + 1:end]
            if x.level > 1 and not has_child and not any(isinstance(b, (Block, Item)) for b in body):
                n = sum(len(b.text) for b in body if isinstance(b, Para))
                if n < o['--section-min']:
                    out.append(f'{x.line}: 節が薄い（{n}字・図表なし）: {h}。前後の節へまとめられないか')
            continue
        if isinstance(x, (Block, Item)):
            run = 0
            continue
        if not isinstance(x, Para):
            continue
        bolds += x.bolds
        for s in sentences(x.text):
            parts = s.split('、')
            if len(parts) == 2 and len(parts[0]) <= 8 and len(parts[1]) <= 10 \
                    and re.search(r'(は|も|のが|のは)$', parts[0]):
                out.append(f'{x.line}: タメ（短い主題＋短い述語）: {s}')
        if BOLD_LAST.search(x.raw) and len(x.text) > 60:
            out.append(f'{x.line}: 段落の最後の文が太字（…{x.text[-22:]}）。言い直しのまとめなら文ごと消す')
        if x.bolds:
            run = 0
            continue
        if run == 0:
            run_start = x.line
        run += len(x.text)
        if run > o['--run']:
            out.append(f'{run_start}: 図表・箇条書き・太字なしで約{run}字続く（{x.end}行目まで）')
            run = 0
    if bolds > o['--bold']:
        out.append(f'全体: 太字が{bolds}か所（{o["--bold"]}か所まで）。読者に守ってほしい行動だけに絞れないか')
    return out


def main(argv):
    o, files, it = {'--run': 900, '--bold': 10, '--section-min': 80}, [], iter(argv)
    for a in it:
        if a in o:
            o[a] = int(next(it))
        elif a in ('-h', '--help'):
            print(__doc__)
            return 0
        else:
            files.append(a)
    files = files_from(files)
    total = 0
    titles = []
    for f in files:
        res = check(f, o)
        total += len(res)
        for r in res:
            print(f'⚠ {f}:{r}')
        top = next((x for x in parse(f) if isinstance(x, Heading) and x.level == 1), None)
        if top:
            titles.append((f, top.text))
    if len(titles) >= 3:
        kind, n, first = None, 0, None
        for f, t in titles:
            k = heading_kind(t)
            if k and k == kind:
                n += 1
                if n == 3:
                    print(f'⚠ {first}: 章見出しが{kind}で3本以上続く（{f} まで）。形を混ぜる')
                    total += 1
            else:
                kind, n, first = k, 1, f
    print('OK' if total == 0 else f'⚠ {total}件（警告。1件ずつ直すかを決める）')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
