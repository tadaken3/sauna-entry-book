#!/usr/bin/env python3
"""読点の打ち方を、多すぎと少なすぎの両側から測る。

  python3 check-commas.py chapter.md [--run 38] [--min 38] [--max 48]

当たりを行番号つきで出し、1件でもあれば終了コード 1 を返す。
読点を外すこと自体は目的にしない。タメを直すときは、読点を消すより前後の文へ溶かす。

見るもの
  タメ    : 短い見出し（22字未満）の読点と、「◯◯のは、次の3つでした。」のように
            短い主題を読点で区切って短い述語で落とす文
  詰まり  : 「〜ので」「〜けど」のあと10字以上を読点なしで続ける文、
            読点なしで --run 字を超えて続く箇所、読点の無い長い見出し（22字以上）
  打ちすぎ: 1文に読点が3つ以上、記事全体で読点1つあたり --min 字未満
  削りすぎ: 記事全体で読点1つあたり --max 字を超える
英単語は1字に数え、かぎかっこの中は引用として1かたまりで扱う。front matter・コメント・図（@svg）・HTML の行は見ない。
"""
import re
import sys

EN = r'[A-Za-z0-9:\'._-]+( [A-Za-z0-9:\'._-]+)*'


def main(argv):
    o = {'--run': 38, '--min': 38, '--max': 48}
    files, it = [], iter(argv)
    for a in it:
        if a in o:
            o[a] = int(next(it))
        else:
            files.append(a)
    if not files:
        print(__doc__)
        return 0
    hits, n_comma, n_char = [], 0, 0
    body = open(files[0], encoding='utf-8').read()
    body = re.sub(r'\A---\n.*?\n---\n', lambda m: '\n' * m.group(0).count('\n'), body, flags=re.S)
    body = re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), body, flags=re.S)
    in_code = False
    for i, line in enumerate(body.split('\n'), 1):
        if line.lstrip().startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if line.startswith('#'):
            h = re.sub(r'\s*<span class="sub"[^>]*></span>\s*', '', line.lstrip('# '))  # 見出しに添える一言は数えない
            h = re.sub(r'\{[^}]*\}\s*$', '', h)
            h = re.sub(EN, 'A', h).replace(' ', '')
            if '、' in h and len(h) < 22:
                hits.append(f'{i}: タメ（短い見出しの読点）: {line}')
            if '、' not in h and len(h) >= 22:
                hits.append(f'{i}: 詰まり（長い見出しに読点なし・{len(h)}字）: {line}')
            continue
        if not line.strip() or line.startswith(('http', '!', '|', '    ', ':::', '<', '@svg')):
            continue
        masked = re.sub(r'「[^」]*」', lambda m: '「' + '〇' * (len(m.group(0)) - 2) + '」', line)
        for s in re.findall(r'[^。！？]*[。！？]', masked):
            s = s.strip()
            parts = s.split('、')
            n_comma += len(parts) - 1
            n_char += len(s)
            if len(parts) - 1 >= 3:
                hits.append(f'{i}: 打ちすぎ（1文に読点{len(parts) - 1}つ）: {s}')
            if len(parts) == 2 and len(parts[0]) <= 12 and len(parts[1]) <= 10 \
                    and re.search(r'(は|も|のが|のは)$', parts[0]):
                hits.append(f'{i}: タメ（短い主題＋短い述語）: {s}')
            flat = re.sub(r'「〇*」', '「」', s)
            flat = re.sub(EN, 'A', flat).replace(' ', '')
            run = max(len(r) for r in re.split(r'[、「」]', flat))
            if re.search(r'(ので|けど|けれど)[^、。！？」]{10,}', flat):
                hits.append(f'{i}: 詰まり（「ので」「けど」の後に読点なし）: {s}')
            if run > o['--run']:
                hits.append(f'{i}: 詰まり（読点なしで{run}字）: {s}')
    avg = n_char / max(1, n_comma)
    if n_char == 0:
        pass   # 本文がまだ無い原稿（欄だけ用意した「あとがき」など）は、全体の読点を測らない
    elif avg < o['--min']:
        hits.append(f'全体: 打ちすぎ（読点1つあたり{avg:.1f}字。{o["--min"]}字以上にする）')
    elif avg > o['--max']:
        hits.append(f'全体: 削りすぎ（読点1つあたり{avg:.1f}字。{o["--max"]}字以下にする）')
    print('\n'.join(hits) if hits else f'OK（読点1つあたり{avg:.1f}字）')
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
