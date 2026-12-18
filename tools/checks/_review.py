"""原稿（Vivliostyle 用の Markdown・VFM の .md）を、検査スクリプトが扱える単位に分ける共通部品。

minorun-blog-skill（Apache-2.0, Copyright 2026 Minoru Onda）の検査スクリプトを、
本書の原稿の記法に合わせて読めるようにしたもの。

parse(path) は次の要素を、原稿に出てくる順に返す。

  Heading(line, level, text, column) # / ## / ###。コラムの見出しは column=True
  Para(line, end, text, raw, bolds)  地の文の段落。連続する行を1つにつなぐ
                                     text は記法を外した本文、raw は記法を残した文字列
  Item(line, text, raw)              箇条書き（- / 1.）の1項目
  Block(line, kind)                  表（table）・図（image）・コードブロック（list）
  ColumnEnd(line)                    コラムの終わり（</div>）

コメント（<!-- -->）、front matter、脚注の本文（[^id]: …）は返さない。
"""
import re
from collections import namedtuple

Heading = namedtuple('Heading', 'line level text column')
Para = namedtuple('Para', 'line end text raw bolds')
Item = namedtuple('Item', 'line text raw')
Block = namedtuple('Block', 'line kind')
ColumnEnd = namedtuple('ColumnEnd', 'line')

VISUAL = {'image', 'indepimage', 'imgtable', 'table', 'graph'}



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
    return parse_md(path)


# ---------- Markdown（VFM）----------
# Markdown の原稿も、Re:VIEW と同じ要素の並びにして返す。各検査スクリプトが
# raw の中で太字や脚注を見分けられるよう、raw だけは Re:VIEW 風の記法にそろえる
# （**x** → @<b>{x}、[^id] → @<fn>{id}）。

MD_HEAD = re.compile(r'^(#{1,6})\s+(.*?)\s*(\{[^}]*\})?\s*$')
MD_ITEM = re.compile(r'^\s*(?:[-*+]|\d+\.)\s+(.*)$')


def md_raw(s):
    s = re.sub(r'\*\*([^*]+)\*\*', r'@<b>{\1}', s)
    s = re.sub(r'\[\^([^\]]+)\](?!:)', r'@<fn>{\1}', s)
    s = re.sub(r'!?\[([^\]]*)\]\(([^)]*)\)', r'@<href>{\2, \1}', s)
    s = re.sub(r'<(https?://[^>]+)>', r'@<href>{\1}', s)
    s = re.sub(r'<br\s*/?>', '', s)
    return s


def parse_md(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    out, buf, start = [], [], 0
    in_comment = in_front = in_code = False

    def flush(end):
        nonlocal buf
        if buf:
            raw = md_raw(''.join(x.strip() for x in buf))
            out.append(Para(start, end, plain(raw), raw, bold_count(raw)))
            buf = []

    for i, line in enumerate(lines, 1):
        s = line.strip()
        if i == 1 and s == '---':
            in_front = True
            continue
        if in_front:
            in_front = s != '---'
            continue
        if in_comment:
            in_comment = '-->' not in line
            continue
        if s.startswith('<!--'):
            flush(i - 1)
            in_comment = '-->' not in s
            continue
        if s.startswith('```'):
            flush(i - 1)
            in_code = not in_code
            if in_code:
                out.append(Block(i, 'list'))
            continue
        if in_code:
            continue
        if not s:
            flush(i - 1)
            continue
        m = MD_HEAD.match(line)
        if m:
            flush(i - 1)
            out.append(Heading(i, len(m.group(1)), plain(md_raw(m.group(2))).strip(), False))
            continue
        m = re.match(r'<p class="column-title">(.*)</p>', s)
        if m:
            flush(i - 1)
            out.append(Heading(i, 3, plain(md_raw(m.group(1))), True))
            continue
        if s.startswith('<div class="column"'):
            flush(i - 1)
            continue
        if s == '</div>':
            flush(i - 1)
            out.append(ColumnEnd(i))
            continue
        if s.startswith('<figure'):
            flush(i - 1)
            out.append(Block(i, 'table' if 'table' in s else 'image'))
            continue
        if s.startswith(('</figure', '<figcaption', '|')):
            flush(i - 1)
            continue
        if s.startswith('![') or s.startswith('@svg('):
            flush(i - 1)
            out.append(Block(i, 'image'))
            continue
        if re.match(r'^\[\^[^\]]+\]:', s):
            flush(i - 1)                # 脚注の本文は検査しない（Re:VIEW の //footnote と同じ）
            continue
        if s.startswith('<') and not s.startswith(('<http', '<br')):
            flush(i - 1)                # そのほかの HTML ブロック（大扉・奥付など）
            continue
        m = MD_ITEM.match(line)
        if m:
            flush(i - 1)
            raw = md_raw(m.group(1))
            out.append(Item(i, plain(raw), raw))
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


CONFIG = 'authoring/vivliostyle.config.js'
FRAME = ('authoring/contents/titlepage.md', 'authoring/contents/feedback.md', 'authoring/contents/colophon.md', 'authoring/contents/backcover.md')   # 本文ではないので検査しない


def book_entries(config=CONFIG):
    """vivliostyle.config.js の entry に並んだ原稿を、本の順番どおりに返す（大扉・奥付を含む）。"""
    return re.findall(r"""['"](authoring/contents/[^'"]+\.md)['"]""", open(config, encoding='utf-8').read())


def files_from(argv, config=CONFIG):
    """引数が無ければ vivliostyle.config.js に載っている本文の原稿をすべて返す。"""
    if argv:
        return argv
    return [f for f in book_entries(config) if f not in FRAME]
