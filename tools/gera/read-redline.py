#!/usr/bin/env python3
"""赤を入れたゲラの PDF から書き込みを取り出し、紙面のページ番号と原稿の場所を割り出す。

  python3 tools/gera/read-redline.py <赤入れ済みのPDF> [--review planning/reviews/self-01.md]

iPhone の「ファイル」アプリのマークアップなどで、PDF に直接入れた書き込みを読む。

  ハイライト・下線・取り消し線  → 線を引いた文字列と、添えたコメント
  付箋・テキストボックス        → 書いたコメントと、その横（同じ高さ）の行
  手書き（ペン）・図形          → 近くの行と、書き込みの周りを切り出した画像
                                  （手書きの文字は画像を見て読む。build/redline/ に保存する）

書き込みごとに、紙面に刷られたページ番号（p.23）と、原稿のファイル・行・節を割り出す。
--review を付けると、レビュー記録のファイルに「未対応」の項目として書き足す
（ファイルが無ければ作る）。原稿は書き換えない。
"""
import argparse
import os
import re
import subprocess
import sys
from html import unescape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'checks'))
from _review import Heading, Para, Item, parse, book_entries  # noqa: E402

try:
    from pypdf import PdfReader
except ImportError:
    sys.exit('pypdf が要る: pip install pypdf')

MARKUP = {'/Highlight': 'ハイライト', '/Underline': '下線', '/StrikeOut': '取り消し線', '/Squiggly': '波線'}
NOTE = {'/Text': '付箋', '/FreeText': 'テキストボックス'}
DRAW = {'/Ink': '手書き', '/Square': '四角', '/Circle': '丸', '/Line': '線', '/Polygon': '多角形', '/PolyLine': '折れ線'}
SKIP = {'/Link', '/Popup', '/Widget'}


# ---------- 紙面の文字の位置 ----------

def page_chars(pdf, n):
    """ページ n（1始まり）の文字を、(文字, x0, top, x1, bottom) の並びで返す。
    pdftotext は和文を行単位のかたまりで返すので、かたまりの幅を字数で等分する（ベタ組みなので十分正確）。"""
    out = subprocess.run(['pdftotext', '-bbox', '-f', str(n), '-l', str(n), pdf, '-'],
                         capture_output=True, text=True).stdout
    chars = []
    for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', out):
        x0, top, x1, bottom = map(float, m.groups()[:4])
        word = unescape(m.group(5))
        w = (x1 - x0) / max(len(word), 1)
        for i, c in enumerate(word):
            chars.append((c, x0 + w * i, top, x0 + w * (i + 1), bottom))
    return chars


def lines_of(chars):
    """文字を行にまとめる。[(top, bottom, x0, x1, 文字列)]"""
    rows = []
    for c in sorted(chars, key=lambda c: (round(c[2]), c[1])):
        if rows and abs(rows[-1][0] - c[2]) < 3:
            r = rows[-1]
            rows[-1] = (r[0], max(r[1], c[4]), min(r[2], c[1]), max(r[3], c[3]), r[4] + c[0])
        else:
            rows.append((c[2], c[4], c[1], c[3], c[0]))
    return rows


def folio(chars, height):
    """紙面の下に刷られたページ番号を読む。"""
    nums = [c for c in lines_of(chars) if c[0] > height * 0.9 and re.fullmatch(r'\d+', c[4])]
    return int(nums[-1][4]) if nums else None


# ---------- 書き込みの読み取り ----------

def to_top(y, page_top):
    return page_top - y


def quads(annot, page_top):
    q = [float(v) for v in annot.get('/QuadPoints', [])]
    boxes = []
    for i in range(0, len(q) - 7, 8):
        xs, ys = q[i:i + 8:2], q[i + 1:i + 8:2]
        boxes.append((min(xs), to_top(max(ys), page_top), max(xs), to_top(min(ys), page_top)))
    return boxes


def rect(annot, page_top):
    x0, y0, x1, y1 = [float(v) for v in annot['/Rect']]
    return (min(x0, x1), to_top(max(y0, y1), page_top), max(x0, x1), to_top(min(y0, y1), page_top))


def text_in(boxes, chars):
    picked = [c for c in chars
              if any(b[0] - 1 <= (c[1] + c[3]) / 2 <= b[2] + 1 and b[1] - 2 <= (c[2] + c[4]) / 2 <= b[3] + 2 for b in boxes)]
    return ''.join(c[0] for c in sorted(picked, key=lambda c: (round(c[2]), c[1])))


def near_lines(box, rows):
    """書き込みが指している行。
    行と高さが半分以上重なればその行。細い書き込み（下線のように引いた線）は、すぐ上の行。
    どれにも当たらなければ（余白の付箋など）、高さがいちばん近い行。"""
    def overlap(r):
        return max(0.0, min(box[3], r[1]) - max(box[1], r[0]))
    hit = [r for r in rows if overlap(r) >= (r[1] - r[0]) * 0.5]
    if hit:
        return hit
    if box[3] - box[1] < 8:
        above = [r for r in rows if r[1] <= box[1] + 4]
        if above:
            return [max(above, key=lambda r: r[1])]
    if rows:
        mid = (box[1] + box[3]) / 2
        return [min(rows, key=lambda r: abs((r[0] + r[1]) / 2 - mid))]
    return []


def crop(pdf, n, box, out, page_w):
    """書き込みの周り（左右は版面いっぱい、上下は少し広め）を画像に切り出す。"""
    dpi = 150
    k = dpi / 72
    top = max(box[1] - 24, 0)
    bottom = box[3] + 24
    x0, x1 = 0, page_w
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['pdftoppm', '-png', '-singlefile', '-r', str(dpi), '-f', str(n), '-l', str(n),
                    '-x', str(int(x0 * k)), '-y', str(int(top * k)),
                    '-W', str(int((x1 - x0) * k)), '-H', str(int((bottom - top) * k)),
                    pdf, out[:-4]], check=True, capture_output=True)
    return out


# ---------- 原稿の場所 ----------

def norm(s):
    s = re.sub(r'\*\d+', '', s)                      # 脚注の番号（*1）
    return re.sub(r'[\s　]', '', s)


class Manuscript:
    def __init__(self):
        self.blocks = []                             # (ファイル, 行, 節, 正規化した本文)
        for f in book_entries(os.path.join(ROOT, 'authoring', 'vivliostyle.config.js')):
            path = os.path.join(ROOT, f)
            if not os.path.exists(path):
                continue
            sec = ''
            for x in parse(path):
                if isinstance(x, Heading):
                    sec = x.text
                    self.blocks.append((f, x.line, sec, norm(x.text)))
                elif isinstance(x, (Para, Item)):
                    self.blocks.append((f, x.line, sec, norm(x.text)))

    def find(self, text):
        t = norm(text)
        if len(t) < 2:
            return None
        for size in (len(t), 24, 16, 10, 6):        # 長い一致から順に探す。行をまたいだ文字列は途中から合わせる
            if size > len(t):
                continue
            for start in range(0, len(t) - size + 1, max(1, size // 2)):
                frag = t[start:start + size]
                hits = [b for b in self.blocks if frag in b[3]]
                if len(hits) == 1:
                    return hits[0]
        return None


# ---------- 本体 ----------

def read(pdf):
    reader = PdfReader(pdf)
    ms = Manuscript()
    stem = os.path.splitext(os.path.basename(pdf))[0]
    items = []
    for i, page in enumerate(reader.pages, 1):
        annots = page.get('/Annots')
        if not annots:
            continue
        mb = [float(v) for v in page.mediabox]
        page_top, page_w = mb[3], mb[2] - mb[0]
        chars = page_chars(pdf, i)
        rows = lines_of(chars)
        no = folio(chars, page_top - mb[1]) or i
        k = 0
        for ref in annots:
            a = ref.get_object()
            sub = a.get('/Subtype')
            if sub in SKIP or sub not in {**MARKUP, **NOTE, **DRAW}:
                continue
            k += 1
            comment = str(a.get('/Contents', '') or '').strip()
            box = rect(a, page_top)
            item = {'page': no, 'pdf_page': i, 'kind': {**MARKUP, **NOTE, **DRAW}[sub], 'comment': comment,
                    'target': '', 'context': '', 'image': None}
            if sub in MARKUP:
                boxes = quads(a, page_top) or [box]
                item['target'] = text_in(boxes, chars)
                item['context'] = ''.join(r[4] for b in boxes for r in near_lines(b, rows))
            else:
                item['context'] = ''.join(r[4] for r in near_lines(box, rows))
                if sub in DRAW:
                    item['image'] = crop(pdf, i, box, os.path.join(ROOT, 'build', 'redline', stem, f'p{no:03d}-{k}.png'), page_w)
            hit = ms.find(item['target'] or item['context'])
            item['where'] = hit
            items.append(item)
    return items


def describe(it):
    loc = f"p.{it['page']}"
    if it['where']:
        f, line, sec, _ = it['where']
        src = f"{os.path.basename(f)}:{line}（{sec}）" if sec else f"{os.path.basename(f)}:{line}"
    else:
        src = '原稿の場所は見つからず（ゲラが古いか、図表・脚注の中）'
    out = [f"### {loc} {it['kind']}", f"- 場所: {loc} / {src}"]
    if it['target']:
        out.append(f"- 対象: 「{it['target']}」")
    if it['context'] and it['context'] != it['target']:
        out.append(f"- 周りの行: 「{it['context'][:80]}」")
    out.append(f"- 書き込み: {it['comment'] or '（コメントなし）'}")
    if it['image']:
        out.append(f"- 画像: {os.path.relpath(it['image'], ROOT)}（手書きの中身は画像を見て読む）")
    return out


def append_review(path, items, pdf):
    path = os.path.join(ROOT, path) if not os.path.isabs(path) else path
    exists = os.path.exists(path)
    text = open(path, encoding='utf-8').read() if exists else ''
    used = [int(n) for n in re.findall(r'^### R-(\d+)', text, re.M)]
    n = max(used, default=0)
    lines = [] if exists else [f'# レビュー記録：{os.path.splitext(os.path.basename(path))[0]}', '',
                               '状態は「未対応 / 反映 / 見送り / 保留」。見送り・保留には理由を書く。', '']
    lines.append(f'## {os.path.basename(pdf)} から取り出した書き込み（{len(items)}件）')
    lines.append('')
    for it in items:
        n += 1
        body = describe(it)
        body[0] = body[0].replace('### ', f'### R-{n:03d} ', 1)
        lines += body + ['- 状態: 未対応', '- 理由:', '- 反映:', '']
    with open(path, 'a' if exists else 'w', encoding='utf-8') as f:
        f.write(('\n' if exists and not text.endswith('\n\n') else '') + '\n'.join(lines))
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pdf')
    ap.add_argument('--review', help='書き足すレビュー記録のファイル（例: planning/reviews/self-01.md）')
    a = ap.parse_args()
    items = read(a.pdf)
    if not items:
        print('書き込みは見つかりませんでした。マークアップを保存してから PDF を送ってください。')
        return 0
    for it in items:
        print('\n'.join(describe(it)))
        print()
    pages = {it['page'] for it in items}
    print(f'{len(items)}件（{len(pages)}ページ）')
    if a.review:
        print(f'レビュー記録に書き足しました: {os.path.relpath(append_review(a.review, items, a.pdf), ROOT)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
