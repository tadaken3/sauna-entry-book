#!/usr/bin/env python3
"""話の筋の検査。語や文末の検査では拾えない「筋の崩れ」を警告として出す。

止めるための検査ではないので、終了コードは常に 0。警告が無ければ OK とだけ出す。
1件ずつ、直すかどうかを決める。

  python3 check-story.py chapter01.md [chapter02.md ...] [--run 900] [--nums 3]

見るもの
  1. 同じ形の見出しが3本続く（動詞止め・呼びかけ・同じ語尾）。複数ファイルを渡すと最初の見出しどうしも見る
  2. 1つの段落に数字が --nums 個以上ある（日付・章や図の番号は数えない）
  3. 段落の最後の文が太字
  4. 図・表・強調なしで、文字が --run 字より長く続く
  5. 次の章・節の予告
  6. 読点の入った見出し
"""
import re
import sys

VERB_END = re.compile(r'(する|した|できる|なる|れる|せる|[うくぐすつぬぶむる])$')
CALL_END = re.compile(r'(ましょう|しよう|よう|ください|なさい)$')
NUM = re.compile(r'[0-9０-９][0-9０-９,，.．]*(?:万|億|千)?')
SKIP_NUM = [
    re.compile(r'\d{4}[-/年]\d{1,2}(?:[-/月]\d{1,2}日?)?'),          # 日付
    re.compile(r'\d{1,2}[/月]\d{1,2}日?(?:（.）)?'),
    re.compile(r'\d{1,2}[:：]\d{2}'),                                 # 時刻
    re.compile(r'(?:第|図|表|p\.?|P\.?|ステップ|手順|案|その)\s*\d+(?:[.．]\d+)?(?:章|節|部|回|版|刷)?'),
    re.compile(r'\d+(?:章|節|ページ目|番目|つ目|刷|版)'),
    re.compile(r'[A-Za-z][A-Za-z0-9.\-]*\d[A-Za-z0-9.\-]*'),         # 製品名・型番
    re.compile(r'[A-Za-z]+ \d+(?:\.\d+)?'),
]
PREVIEW = re.compile(r'(次の章|次章|次の節|次節|続く章)(では|で|から)')
BOLD_LAST = re.compile(r'(\*\*[^*]+\*\*|<(b|strong)>[^<]+</(b|strong)>)[。！!]?\s*$')


def heading_kind(text):
    t = re.sub(r'\s*<span class="sub"[^>]*></span>\s*', '', text)  # 見出しに添える一言は見ない
    t = re.sub(r'\{[^}]*\}\s*$', '', t).strip()
    t = re.sub(r'^(第\s*\d+\s*章|序章|終章|\d+[.．])\s*', '', t).strip()
    t = re.sub(r'[。！!]+$', '', t)
    if t.endswith(('？', '?')):
        return None                      # 疑問形は続いてもよい
    if CALL_END.search(t):
        return '呼びかけ'
    if VERB_END.search(t):
        return '動詞止め'
    return '語尾「' + t[-2:] + '」' if len(t) >= 4 else None


def count_nums(par):
    s = par
    for pat in SKIP_NUM:
        s = pat.sub(' ', s)
    return len(NUM.findall(s))


def check(path, run_limit, num_limit):
    out = []
    try:
        text = open(path, encoding='utf-8').read()
        lines = re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S).split('\n')
    except OSError as e:
        return [f'読めません: {e}']
    in_code = False
    par, par_start = [], 0
    run, run_start = 0, 1
    prev = {}                            # 見出しレベル → (種類, 連続数, 最初の行)

    def flush(i):
        nonlocal par, run, run_start
        if not par:
            return
        text = ''.join(par)
        plain = re.sub(r'<[^>]+>|\*\*|\[\^[^\]]+\]', '', text)
        n = count_nums(plain)
        if n >= num_limit:
            out.append(f'{par_start}: 数字が{n}個ある段落（{plain[:24]}…）。裏付けに要る1つを残し、比べる数字は表か図へ')
        if BOLD_LAST.search(text.strip()) and len(plain) > 60:
            out.append(f'{par_start}: 段落の最後の文が太字（…{plain[-22:]}）。言い直しのまとめなら文ごと消す')
        if PREVIEW.search(plain):
            out.append(f'{par_start}: 次の章・節の予告（{PREVIEW.search(plain).group(0)}）。要らなければ消す')
        if '**' in text or re.search(r'<(b|strong|mark)\b', text):
            run, run_start = 0, i + 1    # 強調のある段落で区切る
        else:
            if run == 0:
                run_start = par_start
            run += len(plain)
            if run > run_limit:
                out.append(f'{run_start}: 図・表・強調なしで約{run}字続く（{i}行目まで）。途中に図か強調を1つ挟む')
                run, run_start = 0, i + 1
        par = []

    for i, raw in enumerate(lines, 1):
        line = raw.rstrip()
        if line.lstrip().startswith('```'):
            flush(i)
            in_code = not in_code
            run = 0
            continue
        if in_code:
            continue
        m = re.match(r'^(#{1,4})\s+(.+)$', line)
        if m:
            flush(i)
            lv, kind = len(m.group(1)), heading_kind(m.group(2))
            if '、' in re.sub(r'\{[^}]*\}\s*$', '', re.sub(r'\s*<span class="sub"[^>]*></span>\s*', '', m.group(2))):
                out.append(f'{i}: 見出しに読点（{m.group(2)}）。読点を外し、節の中身が分かる見出しにする')
            for deeper in [k for k in prev if k > lv]:
                del prev[deeper]         # 上の見出しが変わったら、下の階層の連続は切る
            if kind and lv in prev and prev[lv][0] == kind:
                prev[lv] = (kind, prev[lv][1] + 1, prev[lv][2])
                if prev[lv][1] == 3:
                    out.append(f'{prev[lv][2]}: {"#" * lv} の見出しが{kind}で3本以上続く（{i}行目まで）。形を混ぜ、読者の困りごとか体験の言葉にする')
            else:
                prev[lv] = (kind, 1, i)
            continue
        visual = (line.startswith(('![', '@svg')) or re.match(r'^\s*<(figure|img|table|svg|div class="column")\b', line)
                  or line.startswith('|') or line.startswith('>') or line.startswith(':::'))
        if visual:
            flush(i)
            run = 0
            continue
        if not line.strip() or re.match(r'^\s*([-*+]|\d+[.)])\s', line) or line.lstrip().startswith(('<', '[^')):
            flush(i)
            continue
        if not par:
            par_start = i
        par.append(line.strip())
    flush(len(lines))
    return out


def main(argv):
    run_limit, num_limit, files = 900, 3, []
    it = iter(argv)
    for a in it:
        if a == '--run':
            run_limit = int(next(it))
        elif a == '--nums':
            num_limit = int(next(it))
        else:
            files.append(a)
    if not files:
        print(__doc__)
        return 0
    total = 0
    for f in files:
        res = check(f, run_limit, num_limit)
        total += len(res)
        for r in res:
            print(f'⚠ {f}:{r}')
    # 複数のファイルを渡したときは、各ファイルの最初の H1 を並べて同じ形の連続を見る
    titles = []
    for f in files:
        try:
            m = re.search(r'^#\s+(.+)$', open(f, encoding='utf-8').read(), re.M)
        except OSError:
            m = None
        if m:
            titles.append((f, m.group(1)))
    if len(titles) >= 3:
        kind, n, first = None, 0, None
        for f, t in titles:
            k = heading_kind(t)
            if k and k == kind:
                n += 1
                if n == 3:
                    print(f'⚠ {first}: 最初の見出しが{kind}で3本以上続く（{f} まで）。形を混ぜ、読者の困りごとか体験の言葉にする')
                    total += 1
            else:
                kind, n, first = k, 1, f
    print('OK' if total == 0 else f'⚠ {total}件（警告。1件ずつ直すかを決める）')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
