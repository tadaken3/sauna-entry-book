#!/usr/bin/env python3
"""ネタを1件登録する。ファイルを作り、parts/index.md の表に1行足す。

  python3 tools/ideas/add-idea.py --title "朝サウナの帰りに見た景色" --kind 体験 \
      --source "2026-12-05 の音声ダンプ" --body body.md [--where "chapter06.md「この本は朝サウナから始まった」"]

  --title   ネタの短い題（ファイル名と索引に使う）
  --kind    体験 / 気づき / 実例 / 読者の悩み / 数字 / そのほか
  --source  どこで拾ったか（喋ったトーク、SNS、会話、読んだ本など）
  --body    「内容」と「本のどこで使えそうか」を書いた Markdown のファイル（- で標準入力）
  --where   使えそうな場所の候補（索引の備考に入る。反映先は採用したときに書く）
  --date    日付（省略すると今日）

ID は I-001 から順に振る。登録した時点の状態は「候補」。
"""
import argparse
import datetime
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IDEAS = os.path.join(ROOT, 'parts', 'ideas')
INDEX = os.path.join(ROOT, 'parts', 'index.md')
KINDS = ('体験', '気づき', '実例', '読者の悩み', '数字', 'そのほか')


def next_id():
    used = [int(m) for m in re.findall(r'\bI-(\d{3})\b', open(INDEX, encoding='utf-8').read())]
    used += [int(m.group(1)) for f in os.listdir(IDEAS) if (m := re.match(r'I-(\d{3})-', f))]
    return f'I-{max(used, default=0) + 1:03d}'


def slug(title):
    s = re.sub(r'[\\/:*?"<>|\s「」『』（）()、。！？!?]+', '-', title).strip('-')
    return s[:30] or 'idea'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--title', required=True)
    ap.add_argument('--kind', required=True, choices=KINDS)
    ap.add_argument('--source', required=True)
    ap.add_argument('--body', required=True)
    ap.add_argument('--where', default='')
    ap.add_argument('--date', default=datetime.date.today().isoformat())
    a = ap.parse_args()

    body = sys.stdin.read() if a.body == '-' else open(a.body, encoding='utf-8').read()
    nid = next_id()
    name = f'{nid}-{slug(a.title)}.md'
    path = os.path.join(IDEAS, name)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f'# {nid} {a.title}\n\n'
                f'- ID: {nid}\n- 種別: {a.kind}\n- 出所: {a.source}\n- 日付: {a.date}\n'
                f'- 状態: 候補\n- 反映先: （採用したら書く）\n\n{body.strip()}\n')

    cell = lambda s: s.replace('|', '｜').replace('\n', ' ')
    row = (f'| {nid} | {a.kind} | [{cell(a.title)}](ideas/{name}) | {a.date} | 候補 | — | '
           f'{cell("使えそうな場所: " + a.where) if a.where else ""} |')
    text = open(INDEX, encoding='utf-8').read().rstrip('\n')
    open(INDEX, 'w', encoding='utf-8').write(text + '\n' + row + '\n')
    print(f'登録しました: parts/ideas/{name}')
    print(f'索引に追加: {row}')


if __name__ == '__main__':
    main()
