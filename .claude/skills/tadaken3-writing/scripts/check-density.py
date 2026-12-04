#!/usr/bin/env python3
"""記事の Markdown の文字の量を、多すぎと少なすぎの両側から測る。

  python3 check-density.py chapter.md [--line 33] [--para-lines 4] [--sentence 90] [--section-min 80] [--avg 80]

行数は、紙面（A5・本文9.6pt）の1行の字数（--line。既定は実測の33字）で数える。
版面や文字の大きさを変えたら --line も合わせる。
当たりを出し、1件でもあれば終了コード 1 を返す。超えたら、段落を割る前に情報を削る。

見るもの
  段落    : 紙面で --para-lines 行（既定は4行＝132字）を超える段落
  文      : --sentence 字を超える文
  薄い節  : 図の無い節の本文が --section-min 字に満たない
            （冒頭の節・「おまけ」・子見出しを持つ節は除く）
  かたまり: 見出し・図・表・コラムの間に段落が3つ以上続く。
            2段落なら行数を変える（3行＋2行など）。同じ行数が並ぶと単調に見える
  平均    : 段落の平均が --avg 字（既定は80字）を超える
見出し・画像・図（@svg）・箇条書き・表・コード・HTML の行・脚注の本文・コメントは数えない。
"""
import re
import sys

SKIP = ('#', '!', 'http', ':::', '|', '```', '-', '>', '<', '@svg', '[^')


def skip(c):
    return c.startswith(SKIP) or bool(re.match(r'\d+[.)] ', c))


def opts(argv):
    o = {'--line': 33, '--para-lines': 4, '--sentence': 90, '--section-min': 80, '--avg': 80}
    files, it = [], iter(argv)
    for a in it:
        if a in o:
            o[a] = int(next(it))
        else:
            files.append(a)
    return o, files


def main(argv):
    o, files = opts(argv)
    if not files:
        print(__doc__)
        return 0
    line, para_max = o['--line'], o['--line'] * o['--para-lines']
    s = re.sub(r'\A---.*?---\n', '', open(files[0], encoding='utf-8').read(), flags=re.S)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'```.*?```', '```', s, flags=re.S)
    chunks = [c.strip() for c in s.split('\n\n') if c.strip()]
    paras = [c.replace('\n', '') for c in chunks if not skip(c)]
    hits = []
    for p in paras:
        if len(p) > para_max:
            hits.append(f'段落 {len(p)}字（{para_max}字まで）: {p[:40]}…')
        for x in re.findall(r'[^。！？]+[。！？]', p):
            if len(x) > o['--sentence']:
                hits.append(f'文 {len(x)}字（{o["--sentence"]}字まで）: {x[:40]}…')
    secs = re.split(r'\n(?=#{1,3} )', s)[1:]
    for k, sec in enumerate(secs):
        ls = sec.split('\n')
        h = ls[0]
        lv = len(h) - len(h.lstrip('#'))
        nxt = secs[k + 1] if k + 1 < len(secs) else ''
        has_child = bool(nxt) and len(nxt) - len(nxt.lstrip('#')) > lv
        if k == 0 or 'おまけ' in h or has_child or any(l.startswith(('!', '<img', '<figure', '@svg')) for l in ls):
            continue
        body = ''.join(l for l in ls[1:] if l.strip() and not l.startswith(('!', 'http', ':::', '|', '```', '<', '@svg', '[^')))
        if len(body) < o['--section-min']:
            hits.append(f'節が薄い {len(body)}字（図なし・{o["--section-min"]}字以上）: {h}')
    blk, blocks = [], []
    for c in chunks:
        if skip(c):
            blocks.append(blk)
            blk = []
        else:
            blk.append(len(c.replace('\n', '')))
    blocks.append(blk)
    for b in blocks:
        rows = [-(-n // line) for n in b]
        if len(b) > 2:
            hits.append(f'かたまりに{len(b)}段落（2段落まで）: 行数 {rows}')
        elif len(b) == 2 and rows[0] == rows[1] and rows[0] >= 2:
            hits.append(f'2段落が同じ{rows[0]}行ずつ（3行＋2行のように変える）: 字数 {b}')
    avg = sum(map(len, paras)) // max(len(paras), 1)
    if avg > o['--avg']:
        hits.append(f'段落の平均 {avg}字（{o["--avg"]}字以下）')
    print('\n'.join(hits) if hits else f'OK（段落の平均 {avg}字）')
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
