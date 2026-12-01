#!/usr/bin/env python3
"""原稿の <!-- TODO … --> から、章ごとの「喋る前の台本」を作る。

  python3 tools/talks/make-scripts.py

authoring/vivliostyle.config.js に並んだ原稿を順に読み、TODO を節ごとに拾って
parts/talks/scripts/<原稿のファイル名>.md に書き出す。TODO が無い原稿のファイルは作らない。

台本は毎回まるごと作り直す。手で書き足したい問いは「自分で足した問い」の節に書く。
そこだけは作り直しても残す。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'checks'))
from _review import book_entries, FRAME  # noqa: E402

OUT = os.path.join(ROOT, 'parts', 'talks', 'scripts')
KEEP = '## 自分で足した問い'

COMMON = """## どの章でも喋ってほしいこと

本の中で「この人が書いた」と感じてもらえるのは、AI には作れない部分です。整理せずに、思い出した順で大丈夫です。

- この章の話題で、いちばん最近あった「実際の出来事」は？（いつ・どこで・誰と）
- 失敗した話、ヒヤッとした話はある？
- 覚えている数字は？（温度・分数・回数・金額・何年前か）
- そのとき、どう感じた？ いま振り返ってどう思う？
"""


def todos(path):
    """(節の見出し, TODO の本文) を原稿の順に返す。"""
    text = open(os.path.join(ROOT, path), encoding='utf-8').read()
    out, heading = [], '（章のはじめ）'
    for m in re.finditer(r'^(#{1,3})\s+(.*?)\s*(\{[^}]*\})?\s*$|<!--(.*?)-->', text, re.M | re.S):
        if m.group(1):
            heading = m.group(2)
        elif m.group(4) and 'TODO' in m.group(4):
            rows = [r.strip() for r in m.group(4).strip().split('\n') if r.strip()]
            rows[0] = re.sub(r'^TODO[:：]\s*', '', rows[0])
            out.append((heading, rows))
    return out


def chapter_title(path):
    m = re.search(r'^#\s+(.*?)\s*(\{[^}]*\})?\s*$', open(os.path.join(ROOT, path), encoding='utf-8').read(), re.M)
    return m.group(1) if m else os.path.basename(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    made = []
    for path in book_entries(os.path.join(ROOT, 'authoring', 'vivliostyle.config.js')):
        if path in FRAME:
            continue
        items = todos(path)
        name = os.path.basename(path)
        dst = os.path.join(OUT, name)
        kept = ''
        if os.path.exists(dst):
            old = open(dst, encoding='utf-8').read()
            if KEEP in old:
                kept = old[old.index(KEEP):]
        if not items and not kept:
            continue
        lines = [f'# 台本：{chapter_title(path)}（`{name}`）', '',
                 '<!-- tools/talks/make-scripts.py が原稿の TODO から作る。手で書き足すのは「自分で足した問い」の節だけ。 -->', '',
                 COMMON, '## この章で埋めたいところ', '']
        last = None
        for heading, rows in items:
            if heading != last:
                if last is not None:
                    lines.append('')
                lines += [f'### {heading}', '']
                last = heading
            # 1行目を問いにし、続く行は字下げして添える（TODO の中の箇条書きはそのまま入れ子にする）
            lines.append(f'- {rows[0]}')
            for r in rows[1:]:
                lines.append(f'    {r}' if r.startswith(('-', '・')) else f'  {r}')
        lines.append('')
        lines.append(kept or f'{KEEP}\n\n（ここに書いた問いは、作り直しても消えない）\n')
        open(dst, 'w', encoding='utf-8').write('\n'.join(lines))
        made.append(f'{name}（{len(items)}問）')
    print('作った台本:', '、'.join(made) if made else 'なし')


if __name__ == '__main__':
    main()
