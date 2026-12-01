#!/usr/bin/env python3
"""原稿から、AI が書いた文に出やすい語と、本書の方針に反する語を探す。

  python3 check-phrases.py [authoring/contents/chapter03.md ...] [--allow 語,語] [--bang 3]

引数を省くと catalog.yml に載っている全原稿を見る。
当たりを「ファイル:行」つきで出し、1件でもあれば終了コード 1 を返す。
当たった文は語だけを差し替えず、その文で言いたいことを決めてから書き直す。
主題として必要な語は --allow で外す（例: --allow 静かに）。

元: minorun-blog-skill の check-phrases.py（Apache-2.0）。
見出しの形（コロン・です・ます）は check-story.py の警告へ移した。
本書向けに、Re:VIEW の記法へ合わせ、book-writing-policy の語（煽り・健康効果の断定・
曖昧な安全表現・免責調）を足し、方針とぶつかる語（構いません・道具など）を外した。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _review import Heading, Para, Item, Block, parse, sentences, files_from  # noqa: E402

# (正規表現, 何が問題か, どう直すか)
# ── AI が書いた文に出やすい語（minorun-blog-skill の references/ai-smell.md より）
SMELL = [
    (r'効[くきい]|効か', '「効く」', '何がどう変わるかを書く。健康の話なら出典を付けるか体験として書く'),
    (r'—|──|―', 'ダッシュ', '後ろが対比・理由・補足のどれかを決め、その関係の言葉でつなぐ'),
    (r'地続き|一撃で|仕込[みむ]|拾ってくれ|刺さ[らりるっ]|たちが悪い', 'こなれた比喩の動詞', '起きたことを普通の動詞で言う'),
    (r'腑に落ち|泣きどころ|方向感|下ごしらえ', '気取った語彙', '納得する・弱点・捉え方・準備'),
    (r'驚くほど|一気に|劇的に|目に見えて', '効果を盛る副詞', '「かなり」か数字にする'),
    (r'(ずっと|ぐっと|格段に)[^。]*やす(い|く)', '「ずっと〜しやすい」', '実際にやったことと起きたことを書く'),
    (r'その前提|この構造|この構図', '指示語＋抽象名詞', '何が変わったのかを書く'),
    (r'正直に言', '態度の宣言', '宣言を取って中身を書く'),
    (r'土台|武器|相棒|近道', '見立ての名詞', '具体的に何をしているかを書く'),
    (r'わけです|嬉しいところ', '段落末の念押し', '前の文へ溶かすか、文ごと消す'),
    (r'ことができ', '「〜することができます」', '「〜できます」'),
    (r'についてご紹介|について解説します', '定型の書き出し', '前置きを取り、本題から入る'),
    (r'を活用', '「活用する」', '「使う」'),
    (r'の正体|こそが|本丸|王道|生命線', '決め台詞の語彙', '行動・具体例・数字で言う'),
    (r'〜[！!。]*$', '文末の波線', '「。」か「！」で終える'),
]
# ── 本書の方針（book-writing-policy）から足した語
POLICY = [
    (r'最強|究極|人生が変わ|絶対に|完全(に)?回復', '煽り表現（方針3）', '施設や体験の条件を淡々と書く'),
    (r'(自律神経|睡眠の質|免疫|代謝|血流|血行|疲労|ストレス|集中力)[^。]{0,12}(整[いうえっ]|上が[りるっ]|改善|回復[しす]|高ま|下が[りるっ]|解消|アップ)',
     '健康効果の断定（方針1）', '出典を脚注で付けるか、「私の場合は」と体験として書く'),
    (r'と言われてい|とされてい', '伝聞でぼかす（方針1）', '出典を脚注で示すか、記述ごと落とす'),
    (r'無理のない範囲で|気をつけましょう|心がけましょう|適度な', '曖昧な安全表現（方針1）', '数値か、行動を切り替える閾値で言い切る'),
    (r'保証するものではありません|はっきり書いておきます|ご了承ください', '免責・宣言調（方針1）', '補足かお願いの口調にする'),
]
EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿⬀-⯿]')


def word_hits(text, allow, raw=''):
    out = []
    text = re.sub(r'『[^』]*』', '『』', text)   # 書名・作品名の引用は検査しない
    for pat, name, fix in SMELL + POLICY:
        m = re.search(pat, text)
        if not m or m.group(0) in allow or any(a in m.group(0) for a in allow):
            continue
        # 出典（脚注）が同じ段落にあれば、効果や伝聞の記述は書いてよい（方針1）
        if '@<fn>' in raw and name.startswith(('健康', '伝聞')):
            continue
        out.append((name, m.group(0), fix))
    return out


def check(path, allow, bang_max):
    out = []
    items = parse(path)
    bangs, prev = 0, None
    cited = False                        # 直前の段落に脚注があれば、続く箇条書きも出典つきとみなす
    for x in items:
        if isinstance(x, Heading):
            if EMOJI.search(x.text):
                out.append(f'{x.line}: 見出しに絵文字: {x.text}')
            for name, w, fix in word_hits(x.text, allow):
                out.append(f'{x.line}: {name}「{w}」→ {fix}')
        elif isinstance(x, Block):
            if x.kind in ('image', 'indepimage') and isinstance(prev, Heading):
                out.append(f'{x.line}: 見出しの直後が画像。図を受ける文を1〜2文置いてから出す')
        elif isinstance(x, Item):
            if re.match(r'@<b>\{[^}]*\}\s*[:：]', x.raw):
                out.append(f'{x.line}: 箇条書きの行頭が太字ラベル。箇条書きごと地の文へ戻す: {x.text[:30]}')
            for name, w, fix in word_hits(x.text, allow, x.raw + ('@<fn>' if cited else '')):
                out.append(f'{x.line}: {name}「{w}」→ {fix}')
        elif isinstance(x, Para):
            cited = '@<fn>' in x.raw
            if x.text.startswith('・'):
                out.append(f'{x.line}: 行頭の中点。箇条書き（ * ）にする: {x.text[:30]}')
            for s in sentences(x.text):
                for name, w, fix in word_hits(s, allow, x.raw):
                    out.append(f'{x.line}: {name}「{w}」→ {fix}')
            bangs += len(re.findall(r'[！!]', x.text))
        if isinstance(x, Heading):
            cited = False
        prev = x
    if bangs > bang_max:
        out.append(f'全体: 本文の「！」が{bangs}か所（1章{bang_max}か所まで。方針3）')
    return out


def main(argv):
    allow, bang_max, files = set(), 3, []
    it = iter(argv)
    for a in it:
        if a == '--allow':
            allow |= set(next(it).split(','))
        elif a == '--bang':
            bang_max = int(next(it))
        elif a in ('-h', '--help'):
            print(__doc__)
            return 0
        else:
            files.append(a)
    total = 0
    for f in files_from(files):
        hits = check(f, allow, bang_max)
        total += len(hits)
        for h in hits:
            print(f'{f}:{h}')
    print('OK' if total == 0 else f'{total}件')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
