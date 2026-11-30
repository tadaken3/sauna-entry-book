"""Re:VIEW 原稿（.re）を、検査スクリプトが扱える単位に分ける共通部品。

minorun-blog-skill（Apache-2.0, Copyright 2026 Minoru Onda）の検査スクリプトは
Markdown を前提にしている。本書は Re:VIEW なので、その差をここで吸収する。

parse(path) は次の要素を、原稿に出てくる順に返す。

  Heading(line, level, text)      = / == / ===。コラムの開始も level 付きで返す
  Para(line, end, text, raw, bolds)
                                  地の文の段落。連続する行を1つにつなぐ
                                  text はインライン命令を外した本文、raw は元の文字列
  Item(line, text, raw)           箇条書き（ * / 1. / : ）の1項目
  Block(line, kind)               //table・//image・//list などのブロック命令
                                  （kind が image / table / indepimage / imgtable なら図表）
  ColumnEnd(line)                 ===[/column]

#@# のコメント行、//footnote、ブロックの中身は返さない。
"""
import re
from collections import namedtuple

Heading = namedtuple('Heading', 'line level text column')
Para = namedtuple('Para', 'line end text raw bolds')
Item = namedtuple('Item', 'line text raw')
Block = namedtuple('Block', 'line kind')
ColumnEnd = namedtuple('ColumnEnd', 'line')

VISUAL = {'image', 'indepimage', 'imgtable', 'table', 'graph'}

HEAD = re.compile(r'^(=+)(\[[^\]]*\])?(\{[^}]*\})?\s*(.*)$')
BLOCK = re.compile(r'^//([a-z]+)(.*)$')
ITEM = re.compile(r'^\s+(\*+|\d+\.|:)\s+(.*)$')


def plain(s):
    """インライン命令を外し、読者が紙面で読む文字列にする。脚注の参照は消す。"""
    s = re.sub(r'@<fn>\{[^}]*\}', '', s)
    s = re.sub(r'@<href>\{([^,}]*),\s*([^}]*)\}', r'\2', s)
    s = re.sub(r'@<href>\{([^}]*)\}', r'\1', s)
    s = re.sub(r'@<(kw|ruby)>\{([^,}]*)(,[^}]*)?\}', r'\2', s)
    s = re.sub(r'@<(chap|chapref|title|img|table|list|hd)>\{[^}]*\}', '第N章', s)
    s = re.sub(r'@<br>\{\}', '', s)
    for _ in range(3):  # 入れ子の @<b>{@<i>{..}} にも届くように数回
        s = re.sub(r'@<[a-z]+>\{([^{}]*)\}', r'\1', s)
    return s


def bold_count(s):
    return len(re.findall(r'@<(b|strong|em)>\{', s))


def parse(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    out, buf, start = [], [], 0
    in_block = None

    def flush(end):
        nonlocal buf
        if buf:
            raw = ''.join(x.strip() for x in buf)
            out.append(Para(start, end, plain(raw), raw, bold_count(raw)))
            buf = []

    for i, line in enumerate(lines, 1):
        if in_block:
            if line.startswith('//}'):
                in_block = None
            continue
        if line.startswith('#@'):
            continue                    # コメント（#@# / #@warn）は段落を切らずに読み飛ばす
        if not line.strip():
            flush(i - 1)
            continue
        m = HEAD.match(line)
        if m and line.startswith('='):
            flush(i - 1)
            opt = m.group(2) or ''
            if opt.startswith('[/'):
                out.append(ColumnEnd(i))
            else:
                out.append(Heading(i, len(m.group(1)), plain(m.group(4)).strip(),
                                   opt == '[column]'))
            continue
        m = BLOCK.match(line)
        if m:
            flush(i - 1)
            kind = m.group(1)
            if line.rstrip().endswith('{'):
                in_block = kind
            if kind != 'footnote':
                out.append(Block(i, kind))
            continue
        m = ITEM.match(line)
        if m:
            flush(i - 1)
            out.append(Item(i, plain(m.group(2)), m.group(2)))
            continue
        if not buf:
            start = i
        buf.append(line)
    flush(len(lines))
    return out


def sentences(text):
    """「。！？」で文に切る。かぎかっこの中の句点では切らない。"""
    out, cur, depth = [], '', 0
    for ch in text:
        cur += ch
        if ch in '「『（(':
            depth += 1
        elif ch in '」』）)':
            depth = max(0, depth - 1)
        elif ch in '。！？!?' and depth == 0:
            out.append(cur.strip())
            cur = ''
    if cur.strip():
        out.append(cur.strip())
    return out


def files_from(argv, catalog='catalog.yml', contentdir='contents'):
    """引数が無ければ catalog.yml に載っている原稿をすべて返す。"""
    if argv:
        return argv
    import os
    names = re.findall(r'^\s*-\s*(\S+\.re)\s*$', open(catalog, encoding='utf-8').read(), re.M)
    return [os.path.join(contentdir, n) for n in names]
