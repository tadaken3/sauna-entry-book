#!/usr/bin/env python3
"""Re:VIEW の原稿（.re）を Vivliostyle 用の Markdown（VFM）へ一度だけ変換する。

  python3 tools/re2md.py contents/chapter03.re [...]   # 同じ場所に .md を書く

Vivliostyle への移行のための使い捨てのスクリプト。移行が終わったら消す。
変換の対応は次のとおり。
  = / == / ===             → # / ## / ###（章には {data-chapter="N"} を付ける）
  ===[column] 見出し        → <div class="column"> と見出し（### .column-title）
  @<b>{…} / @<fn>{id}       → **…** / [^id]
  @<href>{url, 文字}        → [文字](url)
  //footnote[id][…]         → [^id]: …
  //table[id][表題]{…//}    → <figure class="table" id="id"> と Markdown の表
  //image[id][表題]{…//}    → ![表題](images/<章>/id.拡張子)
  #@# コメント              → <!-- コメント -->（連続する行は1つにまとめる）
   * / 1.                   → - / 1.
"""
import glob
import os
import re
import sys

ORDER = {'chapter%02d.re' % i: str(i) for i in range(1, 10)}
ORDER.update({'appendix-checklist.re': 'A', 'appendix-books.re': 'B'})


def inline(s):
    s = re.sub(r'@<href>\{([^,}]*),\s*([^}]*)\}', lambda m: f'[{m.group(2)}]({m.group(1).strip()})', s)
    s = re.sub(r'@<href>\{([^}]*)\}', lambda m: f'<{m.group(1).strip()}>', s)
    s = re.sub(r'@<fn>\{([^}]*)\}', r'[^\1]', s)
    s = re.sub(r'@<b>\{([^}]*)\}', lambda m: f'**{m.group(1)}**', s)
    # 太字の閉じが全角の約物の直後だと強調にならないので、約物を外へ出す
    s = re.sub(r'\*\*([^*]*?)([。、」）])\*\*', r'**\1**\2', s)
    return s


def find_image(chap, name):
    hits = glob.glob(f'images/{chap}/{name}.*')
    return hits[0] if hits else f'images/{chap}/{name}.png'


def convert(path):
    base = os.path.basename(path)
    chap = base[:-3]
    lines = open(path, encoding='utf-8').read().split('\n')
    out, comment, i = [], [], 0
    footnotes = []

    def flush_comment():
        if comment:
            body = '\n'.join(comment)
            out.append(f'<!-- {body} -->' if len(comment) == 1 else f'<!--\n{body}\n-->')
            comment.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith('#@'):
            text = re.sub(r'^#@#?\s?', '', line).replace('--', '－－')
            comment.append(text)
            i += 1
            continue
        flush_comment()
        m = re.match(r'^(=+)(\[([^\]]*)\])?\s*(.*)$', line)
        if m and line.startswith('='):
            level, opt, title = len(m.group(1)), m.group(3), inline(m.group(4))
            if opt == 'column':
                out += ['<div class="column">', '', f'<p class="column-title">{title}</p>']
            elif opt == '/column':
                out.append('</div>')
            elif level == 1 and base in ORDER:
                out.append(f'# {title} {{data-chapter="{ORDER[base]}"}}')
            else:
                out.append('#' * level + ' ' + title)
            i += 1
            continue
        m = re.match(r'^//footnote\[([^\]]+)\]\[(.*)\]\s*$', line)
        if m:
            footnotes.append(f'[^{m.group(1)}]: {inline(m.group(2))}')
            i += 1
            continue
        m = re.match(r'^//table\[([^\]]*)\]\[([^\]]*)\]\{', line)
        if m:
            rows, i = [], i + 1
            while not lines[i].startswith('//}'):
                if not re.match(r'^-{5,}', lines[i]):
                    rows.append([inline(c.strip()).replace('|', '｜') for c in lines[i].split('\t')])
                i += 1
            i += 1
            out += [f'<figure class="table" id="{m.group(1)}">',
                    f'<figcaption>{inline(m.group(2))}</figcaption>', '']
            out.append('| ' + ' | '.join(rows[0]) + ' |')
            out.append('|' + '---|' * len(rows[0]))
            out += ['| ' + ' | '.join(r) + ' |' for r in rows[1:]]
            out += ['', '</figure>']
            continue
        m = re.match(r'^//image\[([^\]]*)\]\[([^\]]*)\]', line)
        if m:
            desc = []
            if line.rstrip().endswith('{'):
                i += 1
                while not lines[i].startswith('//}'):
                    desc.append(lines[i].strip())
                    i += 1
            out.append(f'![{inline(m.group(2))}]({find_image(chap, m.group(1))})')
            if desc:
                out.append(f'<!-- 図の説明: {" ".join(desc)} -->')
            i += 1
            continue
        m = re.match(r'^\s+\*\s+(.*)$', line)
        if m:
            out.append('- ' + inline(m.group(1)))
            i += 1
            continue
        m = re.match(r'^\s+(\d+)\.\s+(.*)$', line)
        if m:
            out.append(f'{m.group(1)}. ' + inline(m.group(2)))
            i += 1
            continue
        out.append(inline(line))
        i += 1
    flush_comment()
    text = '\n'.join(out).rstrip() + '\n'
    if footnotes:
        text += '\n' + '\n\n'.join(footnotes) + '\n'
    text = re.sub(r'\n{3,}', '\n\n', text)
    dst = path[:-3] + '.md'
    open(dst, 'w', encoding='utf-8').write(text)
    return dst


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(convert(p))
