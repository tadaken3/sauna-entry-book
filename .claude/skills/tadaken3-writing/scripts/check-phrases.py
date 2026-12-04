#!/usr/bin/env python3
"""記事の Markdown から、AI が書いた文に出やすい語と形を探す。

  python3 check-phrases.py chapter.md [--allow 語,語] [--bang 4] [--emoji 0] [--bold 1]

数は1ファイル（1章）ごとに数える。

当たりを行番号つきで出し、1件でもあれば終了コード 1 を返す。
当たった文は語だけを差し替えず、その文で言いたいことを決めてから書き直す。
記事の主題として必要な語は --allow で外す（例: --allow 土台,道具）。
コードブロック・URL・画像の行・コメント（<!-- -->）は語の検査から外す。front matter の title も見ない。
"""
import re
import sys

# (正規表現, 何が問題か, どう直すか)
WORDS = [
    (r'効[くきい]|効か', '「効く」', '何がどう変わるかを書く。機能の説明は「適用される」「動作する」'),
    (r'—|──|―', 'ダッシュ', '後ろが対比・理由・補足のどれかを決め、その関係の言葉でつなぐ'),
    (r'届かない|地続き|一撃で|仕込[みむ]|拾ってくれ|刺さ[らりるっ]|たちが悪い', 'こなれた比喩の動詞', '起きたことを普通の動詞で言う'),
    (r'腑に落ち|泣きどころ|方向感|下ごしらえ', '気取った語彙', '納得する・弱点・捉え方・準備'),
    (r'驚くほど|一気に|劇的に|目に見えて', '効果を盛る副詞', '「かなり」か数字にする'),
    (r'(ずっと|ぐっと|格段に)[^。]*やす(い|く)', '「ずっと〜しやすい」', '実際にやった操作と起きたことを書く'),
    (r'だけで[^。]*(でき|書け|済|足り)|おくだけ', '「〜だけで」の請け合い', '手順をそのまま書く'),
    (r'構いません|構わない', '許可の言い回し', '「〜でもOK」「〜で大丈夫です」か言い切る'),
    (r'道具', '「道具」', 'アプリ・スクリプト・スキルのように種類で呼ぶ'),
    (r'静かに|黙って|ひっそり', '擬人化の副詞', '何が起きないのかを書く（エラーを出さずに止まる）'),
    (r'その前提|この構造|この構図', '指示語＋抽象名詞', '何が変わったのかを書く'),
    (r'正直に言', '態度の宣言', '宣言を取って中身を書く'),
    (r'土台|武器|相棒|味方|近道', '見立ての名詞', '具体的に何をしているかを書く'),
    (r'学び|気づき', '動詞を名詞にした語', '「学んだこと」「気づいたこと」と動詞の文に戻す'),
    (r'わけです|嬉しいところ|もう増えません', '段落末の念押し', '前の文へ溶かすか、文ごと消す'),
    (r'することができ', '「〜することができます」', '「〜できます」'),
    (r'についてご紹介|について解説します', '定型の書き出し', '前置きを取り、本題から入る'),
    (r'を活用', '「活用する」', '「使う」'),
    (r'の正体|こそが|本丸|王道|生命線', '決め台詞の語彙', '行動・具体例・数字で言う'),
    (r'〜[！!。]*$', '文末の波線', '「。」か「！」で終える'),
]
EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿⬀-⯿]')


def main(argv):
    allow, bang_max, emoji_max, bold_max, files = set(), 4, 0, 1, []
    it = iter(argv)
    for a in it:
        if a == '--allow':
            allow |= set(next(it).split(','))
        elif a == '--bang':
            bang_max = int(next(it))
        elif a == '--emoji':
            emoji_max = int(next(it))
        elif a == '--bold':
            bold_max = int(next(it))
        else:
            files.append(a)
    if not files:
        print(__doc__)
        return 0
    total = 0
    for f in files:
        hits = check(open(f, encoding='utf-8').read(), allow, bang_max, emoji_max, bold_max)
        total += len(hits)
        for h in hits:
            print(f'{f}:{h}')
    print('OK' if total == 0 else f'{total}件')
    return 1 if total else 0


def check(text, allow, bang_max, emoji_max, bold_max=1):
    out = []
    # front matter は行数を保って空にする
    text = re.sub(r'\A---\n.*?\n---\n', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
    text = re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
    lines = text.split('\n')
    in_code = in_note = False
    bangs = emojis = bolds = 0
    prev_kind, prev_line = None, 0      # 直前の中身のある行の種類（card / note_end / heading / text）
    for i, raw in enumerate(lines, 1):
        line = raw.rstrip()
        s = line.strip()
        if s.startswith('```'):
            if not in_code and s[3:].strip().lower() == 'mermaid':
                out.append(f'{i}: Mermaid の図。配置を自分で決めた画像にする')
            in_code = not in_code
            prev_kind = 'code'
            continue
        if in_code or not s:
            continue
        is_heading = bool(re.match(r'#{1,6} ', s))
        is_card = bool(re.match(r'https?://\S+$', s))
        is_image = s.startswith(('![', '<img', '<figure', '@svg'))
        # 形の検査
        if is_heading:
            h = re.sub(r'\s*\{[^}]*\}\s*$', '', s.lstrip('# '))
            if EMOJI.search(h):
                out.append(f'{i}: 見出しに絵文字: {s}')
            if re.search(r'[:：]', h):
                out.append(f'{i}: 見出しにコロン: {s}')
            if re.search(r'(です|ます|ました|でした)[。！!]?$', h):
                out.append(f'{i}: 見出しが「です・ます」: {s}')
            if re.fullmatch(r'(まとめ|最後に|この章のまとめ)', h):
                out.append(f'{i}: 型どおりの見出し「{h}」。章の締めは、読者が次にすることか次の章への橋にする')
        if is_image and prev_kind == 'heading':
            out.append(f'{i}: 見出しの直後が画像。図を受ける文を1〜2文置いてから出す')
        if is_card and prev_kind == 'card':
            out.append(f'{i}: リンクカードが2枚続く。説明を分け、それぞれの直後に1枚ずつ置く')
        if s.startswith(':::') and len(s) > 3:
            if prev_kind == 'note_end':
                out.append(f'{i}: ノートが2つ続く。軽い補足は地の文へ戻す')
            in_note = True
        if re.match(r'[-*] (\*\*|<b>)', s):
            out.append(f'{i}: 箇条書きの行頭が太字ラベル。箇条書きごと地の文へ戻す: {s[:30]}')
        if re.match(r'・', s) or '<br>・' in s:
            out.append(f'{i}: 行頭の中点。リストの記号にする: {s[:30]}')
        if s.startswith('<details'):
            out.append(f'{i}: 折りたたみ。長いコードを載せる手順書以外では使わない')
        # 語の検査（URL・画像・見出し以外も対象。コードは対象外）
        if not is_card and not is_image:
            body = re.sub(r'`[^`]*`|https?://\S+', '', s)
            for pat, name, fix in WORDS:
                m = re.search(pat, body)
                if m and m.group(0) not in allow and not any(a in m.group(0) for a in allow):
                    out.append(f'{i}: {name}「{m.group(0)}」→ {fix}')
            if not is_heading:
                bangs += len(re.findall(r'[！!]', body))
                bolds += len(re.findall(r'\*\*[^*]+\*\*', body))
                emojis += len(EMOJI.findall(body))
                if len(re.findall(r'`[^`]+`', s)) >= 2:
                    out.append(f'{i}: 1段落にインラインコードが2つ以上。日本語で言うか、1つに絞る')
        # 次の行のために種類を覚える
        if s == ':::':
            in_note, prev_kind = False, 'note_end'
        elif is_heading:
            prev_kind = 'heading'
        elif is_card:
            prev_kind = 'card'
        else:
            prev_kind = 'text'
        prev_line = i
    if bangs > bang_max:
        out.append(f'全体: 本文の「！」が{bangs}か所（{bang_max}か所まで。山場だけに置く）')
    if emojis > emoji_max:
        out.append(f'全体: 絵文字が{emojis}個（{emoji_max}個まで。紙の本では書体に無い絵文字が欠ける）')
    if bolds > bold_max:
        out.append(f'全体: 本文の太字が{bolds}か所（{bold_max}か所まで。読み飛ばされると事故になる所だけ）')
    return out


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
