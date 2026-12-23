# サイト全体の案内（どのページがどこにあるか）を1か所にまとめる。区ページの一覧、左の一覧、次に読む、メニュー、サイトマップはすべてここから作る
import html, importlib
E = html.escape
HUB = 'tokyo/setagaya.html'
# (まとまり, [slug か ファイル名])。ページを足したら必ずここに入れる（入れ忘れると公開が止まる）
GROUPS = [
 ('妊娠中に', ['@hub', '@hosp', 'kenshin-josei', 'yobo-sesshu', 'satogaeri']),
 ('生まれたら', ['sango-care', 'yakan-kyujitsu', 'papa-hiroba']),
 ('子どもを預ける', ['sitter-azukari', 'byoji-hoiku']),
 ('2人目・双子', ['kyodai', 'futago']),
 ('住んでいる街', ['futako-tamagawa', 'sangenjaya']),
]
NEXT = {  # 次に読むページ
 'sango-care': ['yakan-kyujitsu', 'papa-hiroba', 'kyodai'], 'kenshin-josei': ['yobo-sesshu', 'satogaeri', '@hosp'],
 'yobo-sesshu': ['kenshin-josei', 'satogaeri', '@hosp'], 'yakan-kyujitsu': ['byoji-hoiku', 'sango-care', 'papa-hiroba'],
 'papa-hiroba': ['sango-care', 'futako-tamagawa', 'sangenjaya'], 'sitter-azukari': ['byoji-hoiku', 'kyodai', 'sango-care'],
 'byoji-hoiku': ['sitter-azukari', 'yakan-kyujitsu', 'kyodai'], 'satogaeri': ['kenshin-josei', 'yobo-sesshu', 'sango-care'],
 'kyodai': ['sitter-azukari', 'sango-care', 'byoji-hoiku'], 'futago': ['sango-care', 'sitter-azukari', 'kenshin-josei'],
 'futako-tamagawa': ['@hosp', 'papa-hiroba', 'sango-care'], 'sangenjaya': ['@hosp', 'papa-hiroba', 'byoji-hoiku'],
}
def table():
    P = importlib.import_module('ward_setagaya_sub').PAGES
    t = {p['slug']: (p['nav'], f'tokyo/setagaya/{p["slug"]}.html', p['card']) for p in P}
    t['@hub'] = ('手続きと期限', HUB, '手続きの全体の流れ、担当の窓口、受け取れるお金')
    t['@hosp'] = ('出産できる病院', 'hospitals.html', '区内11施設を、地図と特徴で見比べる')
    used = [s for _, l in GROUPS for s in l]
    assert sorted(used) == sorted(t), ('案内に入っていないページがあります', set(t) ^ set(used))
    assert all(k in NEXT for k in t if k[0] != '@'), '「次に読む」がないページがあります'
    return t
N = lambda: len(table())

def _a(t, s, cur, desc=False, cls=''):
    n, u, c = t[s]
    return f'<a href="{u}"{" aria-current=page" if s == cur else ""}{cls}>{E(n)}{f"<span>{E(c)}</span>" if desc else ""}</a>'

from column_overview import I as _I
ICON = dict(_I, pin='<path d="M12 21s-6.5-6.2-6.5-11a6.5 6.5 0 0 1 13 0c0 4.8-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
  shot='<path d="m14.5 3.5 6 6M17.5 6.5 9 15l-4 .5.5-4L14 3M5.5 15 3 20.5M9.5 9l3 3"/>', temp='<path d="M10 14V5.5a2 2 0 0 1 4 0V14a4 4 0 1 1-4 0zM12 9v7"/>', map='<path d="m3.5 6 5.5-2 6 2 5.5-2v14L15 20l-6-2-5.5 2zM9 4v14M15 6v14"/>',
  back='<path d="M19 12H5M11 6l-6 6 6 6"/>',
  list='<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>')
ic = lambda k: f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'
GI = {'妊娠中に': ('heart', '妊娠中'), '生まれたら': ('baby', '生まれたら'), '子どもを預ける': ('bag', '預ける・復職'), '2人目・双子': ('pair', '2人目・双子'), '住んでいる街': ('pin', '街から探す')}
# 検索マップの1行：アイコンと、読む人の「知りたいこと」
ASK = {'@hub': ('doc', 'いつ、どこに、何を出す？'), '@hosp': ('hosp', 'どこで産む？　11施設を比べる'), 'kenshin-josei': ('yen', '健診はいくらまで助成される？'), 'yobo-sesshu': ('shot', '夫婦で受けておく予防接種は？'), 'satogaeri': ('home', '実家で産むときの手続きは？'),
       'sango-care': ('bed', '退院後、妻が休める場所は？'), 'yakan-kyujitsu': ('phone', '夜や休日に、具合が悪くなったら？'), 'papa-hiroba': ('pair', '休みの日、赤ちゃんとどこへ行く？'),
       'sitter-azukari': ('clock', '数時間だけ預けたいときは？'), 'byoji-hoiku': ('temp', '熱で保育園に行けない日は？'), 'kyodai': ('home', '入院中、上の子は誰がみる？'), 'futago': ('baby', '双子なら、何が使える？'),
       'futako-tamagawa': ('pin', '玉川地域の病院・窓口・ひろば'), 'sangenjaya': ('pin', '世田谷地域の病院・窓口・ひろば')}
CHIPS = ['もらえるお金', '発熱', '保育園', '児童手当', '無痛分娩', '産後ケア']

def finder(tabs=True, cur=None):
    """検索マップ。言葉で探す欄と、時期・家庭・街から選ぶ地図。動きは js/guide.js"""
    t = table()
    chips = ''.join(f'<button type="button">{c}</button>' for c in CHIPS)
    h = f'''<div class="qm"><form class="qm-f" role="search" action="sitemap.html"><label><span>言葉で探す</span><span class="qm-i">{ic('search')}<input type="search" name="q" placeholder="例：発熱、児童手当、保育園" autocomplete="off" enterkeyhint="search"></span></label></form>
<div class="qm-c" aria-label="よくある言葉">{chips}</div><div class="qm-r" aria-live="polite" hidden></div>'''
    if tabs:
        on = next((g for g, l in GROUPS if cur in l), GROUPS[0][0])
        tile = lambda g: f'<button type="button" data-g="{g}" aria-pressed="{"true" if g == on else "false"}">{ic(GI[g][0])}<b>{GI[g][1]}</b></button>'
        gs = [g for g, _ in GROUPS]
        row = lambda s: f'<li><a href="{t[s][1]}"{" aria-current=page" if s == cur else ""}>{ic(ASK[s][0])}<span><b>{E(t[s][0])}</b><i>{E(ASK[s][1])}</i></span></a></li>'
        h += f'''<div class="qm-m"><p class="qm-h">時期から選ぶ</p><div class="qm-t t3">{''.join(tile(g) for g in gs[:3])}</div>
<p class="qm-h">家族や街から選ぶ</p><div class="qm-t t2">{''.join(tile(g) for g in gs[3:])}</div>
{''.join(f'<section data-g="{g}"{"" if g == on else " data-off"}><h3>{GI[g][1]}<small>{len(l)}ページ</small></h3><ul>{"".join(row(s) for s in l)}</ul></section>' for g, l in GROUPS)}</div>'''
    return h + '</div>'

def where(cur):
    """いまどこを読んでいるか（まとまりの名前つき）"""
    t = table(); g = next(g for g, l in GROUPS if cur in l)
    return f'<div class="crumbs"><a href="index.html">トップ</a> ／ <a href="{HUB}">世田谷区ガイド</a> ／ {GI[g][1]} ／ <b>{E(t[cur][0])}</b></div>'

OPEN = f'<p class="qo"><a href="sitemap.html" data-open="map">{ic("map")}<span><b>検索マップを開く</b><i>言葉や時期から、ほかのページを探せます</i></span></a></p>'

def bar(cur=None, up=None):
    """スマホの下に固定するボタンと、開いて使う検索マップ。「戻る」はサイト内の前の画面へ。検索などから直接来た人は up（1つ上のページ）へ"""
    up = up or (HUB if cur and cur != '@hub' else 'index.html')
    return f'''<nav class="bb" aria-label="ページを移動する"><a href="{up}" data-back>{ic('back')}<span>戻る</span></a><a href="{HUB}">{ic('home')}<span>区のガイド</span></a><a href="sitemap.html" data-open="map">{ic('map')}<span>検索マップ</span></a><button type="button" data-open="toc" hidden>{ic('list')}<span>目次</span></button></nav>
<dialog class="qd" id="qd-map" aria-labelledby="qd-mt"><div class="qd-h"><h2 id="qd-mt">検索マップ</h2><button type="button" data-close>閉じる</button></div>{finder(True, cur)}<p class="qd-a"><a href="sitemap.html">すべてのページの一覧を見る</a></p></dialog>
<dialog class="qd" id="qd-toc" aria-labelledby="qd-tt"><div class="qd-h"><h2 id="qd-tt">このページの目次</h2><button type="button" data-close>閉じる</button></div><ol class="qd-t"></ol></dialog>'''

def side(cur):
    """パソコンで左に置く一覧"""
    t = table()
    return '<aside class="gl-s"><nav aria-label="世田谷区ガイド"><p>世田谷区ガイド</p>' + ''.join(f'<b>{g}</b>{"".join(_a(t, s, cur) for s in l)}' for g, l in GROUPS) + '<a class="all" href="sitemap.html">サイトマップ</a></nav></aside>'

def nxt(slug):
    t = table()
    return '<nav class="gn" aria-label="次に読むページ">' + ''.join(_a(t, s, None, True) for s in NEXT[slug]) + '</nav>'

def drawer_group():
    t = table()
    return f'<details class="dg"><summary>世田谷区ガイド<small>{N()}ページ</small></summary>' + ''.join(f'<p>{g}</p>{"".join(_a(t, s, None) for s in l)}' for g, l in GROUPS) + '</details>'

SVC = [('index.html', 'トップ', 'BPIの紹介'), ('index.html#features', 'サービス詳細', 'できることの一覧'), ('index.html#ai', 'AIに任せる', 'AIが手伝う6つのこと'), ('index.html#start', 'はじめ方', '登録から使い始めるまで'),
       ('https://app.bpi.genomix.co.jp/', 'ログイン・新規登録', '会員用のブラウザアプリ')]
TOOL = [('junbi.html', '準備カレンダー', '出産予定日を入れると、やることの時期が日付でわかる'), ('junbihin.html', '出産準備品リスト', '夫が買う物、2人で決める物、買わなくていい物')]
INFO = [('info.html#faq', 'よくある質問', ''), ('info.html#contact', 'お問い合わせ', ''), ('info.html#company', '運営会社', ''), ('info.html#privacy', 'プライバシーポリシー', ''), ('info.html#medical', '医療に関するご注意', '')]

KW = {'sango-care': 'さんごケア 宿泊 日帰り 訪問 クーポン', 'kenshin-josei': '補助 受診票 検査 1か月児健診 産婦健診', 'yobo-sesshu': 'ワクチン 風疹 風しん はしか 麻疹 RSウイルス', 'yakan-kyujitsu': '熱 発熱 救急 小児科 年末年始 #8000 病気',
      'papa-hiroba': '児童館 父親 遊び場 おでかけひろば パパモ', 'sitter-azukari': 'シッター 補助 ファミサポ 保育 見守りカメラ', 'byoji-hoiku': '病気 熱 発熱 保育園 病後児', 'satogaeri': '実家 都外 帰省', 'kyodai': '二人目 第二子 上の子 ショートステイ 緊急保育 保育園',
      'futago': 'ふたご 多胎 三つ子 ヘルパー タクシー', 'futako-tamagawa': '桜新町 奥沢 上野毛 玉川 瀬田 尾山台 ニコタマ', 'sangenjaya': '太子堂 下馬 上馬 世田谷 若林 三宿 駒沢', '@hub': '妊娠届 出生届 児童手当 ネウボラ 窓口 給付金 もらえるお金 母子手帳', '@hosp': '産院 産婦人科 無痛分娩 個室 費用 成育 地図'}

def sitemap_page(articles, cats):
    t = table()
    li = lambda u, n, d, k='': f'<li data-k="{E(k)}"><a href="{u}">{E(n)}</a>{f"<span>{E(d)}</span>" if d else ""}</li>'
    sec = lambda i, h, inner: f'<section class="sm-s" id="{i}"><h2>{h}</h2>{inner}</section>'
    ul = lambda x: f'<ul>{x}</ul>'
    w = ''.join(f'<h3>{g}</h3>' + ul(''.join(li(t[s][1], t[s][0], t[s][2], KW.get(s, '')) for s in l)) for g, l in GROUPS)
    c = ''.join(f'<h3>{n}</h3>' + ul(''.join(li(a['slug'] + '.html', a['h1'], '', a['desc']) for a in articles if a['cat'] == k)) for k, n in cats if any(a['cat'] == k for a in articles))
    return f'''<div class="crumbs"><a href="index.html">トップ</a> ／ サイトマップ</div>
<div class="sm"><h1>サイトマップ</h1><p class="sm-l">BPIのすべてのページを、目的ごとに並べています。言葉を入れると、本文の中まで探します。</p>
{finder(False)}
{sec('ward', '世田谷区ガイド', w)}
{sec('tool', '調べる・準備する', ul(''.join(li(u, n, d) for u, n, d in TOOL)))}
{sec('column', '<a href="columns.html">コラム</a>', c)}
{sec('service', 'BPIについて', ul(''.join(li(u, n, d) for u, n, d in SVC)))}
{sec('info', 'ご案内', ul(''.join(li(u, n, d) for u, n, d in INFO)))}
</div>'''

def build_search(articles):
    """できあがったページから、検索用のデータ js/search.json を作る（見出しごとに本文まで）"""
    import json, re
    t = table(); out = []
    path = lambda f: '/' + re.sub(r'(index)?\.html$', '', f)
    clean = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
    def add(f, title, group, desc, kw=''):
        b = open(f, encoding='utf-8').read(); m = re.search(r'<main>(.*?)</main>', b, re.S); b = m[1] if m else b
        b = re.sub(r'<(script|style|svg|dialog|aside|nav)\b.*?</\1>|<div class="qm">.*?</form>|<section class="arefs">.*?</section>', ' ', b, flags=re.S)
        p = re.split(r'<h2[^>]*\bid="([^"]+)"[^>]*>(.*?)</h2>', b, flags=re.S); sec = []
        for i in range(1, len(p), 3):
            if p[i] in ('next', 'src', 'guide'): continue
            sec.append([p[i], clean(p[i+1]), clean(p[i+2])[:1500]])
        out.append(dict(u=path(f), t=title, g=group, d=desc, k=kw, s=sec))
    for g, l in GROUPS:
        for s in l: add(t[s][1], t[s][0], GI[g][1], ASK[s][1], KW.get(s, '') + ' ' + t[s][2])
    from hospitals_data import HOSPITALS
    h = next(x for x in out if x['u'] == '/hospitals'); h['s'] = [[f"h{x['navi']}", x['name'], x['addr'].replace('東京都世田谷区', '') + ' ' + (x['access'] or '')] for x in HOSPITALS] + h['s']
    for f, n, d in TOOL: add(f, n, '準備の道具', d, 'おむつ 肌着 哺乳瓶 ミルク 抱っこひも 入院バッグ 持ち物 買い物' if 'hin' in f else '日程 スケジュール 締切 予定日 いつまで')
    for a in articles: add(a['slug'] + '.html', a['h1'], 'コラム', '')
    add('info.html', 'よくある質問・お問い合わせ', 'ご案内', '運営会社、プライバシーポリシー')
    json.dump(out, open('js/search.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('search', len(out), sum(len(x['s']) for x in out))
