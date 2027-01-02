# サイト全体の案内（どのページがどこにあるか）。区ごとの並びは wards.py。ページの名前は「区/ページ」（例：minato/sango-care）
import html, importlib
from wards import WARDS, GI, CHIPS, of
E = html.escape
ALL = 'tokyo.html'  # 区から選ぶ
hub = lambda w: f'tokyo/{w.slug}.html'
def table(w):
    P = importlib.import_module(f'ward_{w.slug}_sub').PAGES
    t = {p['slug']: (p['nav'], f'tokyo/{w.slug}/{p["slug"]}.html', p['card']) for p in P}
    t['@hub'] = ('手続きと期限', hub(w), '手続きの全体の流れ、担当の窓口、受け取れるお金')
    t['@hosp'] = ('出産できる病院', w.hosp, (f'聖路加と近くの区の{w.n}施設を、地図と特徴で見比べる' if getattr(w, 'near', None) else f'区内{w.n}施設を、地図と特徴で見比べる'))
    t.update(getattr(w, 'EXTRA', {}))  # コラムなど、区のフォルダの外にあるページ
    used = [s for _, l in w.GROUPS for s in l]
    assert sorted(used) == sorted(t), ('案内に入っていないページがあります', w.name, set(t) ^ set(used))
    assert all(k in w.NEXT for k in t if k[0] != '@' and k not in getattr(w, 'EXTRA', {})), ('「次に読む」がないページがあります', w.name)
    return t
key = lambda cur: cur.split('/')[1] if cur and '/' in cur else None

def _a(t, s, cur, desc=False):
    n, u, c = t[s]
    return f'<a href="{u}"{" aria-current=page" if s == cur else ""}>{E(n)}{f"<span>{E(c)}</span>" if desc else ""}</a>'

from column_overview import I as _I
ICON = dict(_I, pin='<path d="M12 21s-6.5-6.2-6.5-11a6.5 6.5 0 0 1 13 0c0 4.8-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
  shot='<path d="m14.5 3.5 6 6M17.5 6.5 9 15l-4 .5.5-4L14 3M5.5 15 3 20.5M9.5 9l3 3"/>', temp='<path d="M10 14V5.5a2 2 0 0 1 4 0V14a4 4 0 1 1-4 0zM12 9v7"/>', map='<path d="m3.5 6 5.5-2 6 2 5.5-2v14L15 20l-6-2-5.5 2zM9 4v14M15 6v14"/>',
  back='<path d="M19 12H5M11 6l-6 6 6 6"/>',
  list='<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>')
ic = lambda k: f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'

def ward_menu(w, cur=None):
    """検索マップのうち、時期・家庭・街から選ぶ部分（区ごと）"""
    t = table(w)
    on = next((g for g, l in w.GROUPS if cur in l), w.GROUPS[0][0])
    tile = lambda g: f'<button type="button" data-g="{g}" aria-pressed="{"true" if g == on else "false"}">{ic(GI[g][0])}<b>{GI[g][1]}</b></button>'
    gs = [g for g, _ in w.GROUPS]
    row = lambda s: f'<li><a href="{t[s][1]}"{" aria-current=page" if s == cur else ""}>{ic(w.ASK[s][0])}<span><b>{E(t[s][0])}</b><i>{E(w.ASK[s][1])}</i></span></a></li>'
    return f'''<p class="qm-h">時期から選ぶ</p><div class="qm-t t3">{''.join(tile(g) for g in gs[:3])}</div>
<p class="qm-h">家族や街から選ぶ</p><div class="qm-t t2">{''.join(tile(g) for g in gs[3:])}</div>
{''.join(f'<section data-g="{g}"{"" if g == on else " data-off"}><h3>{GI[g][1]}<small>{w.name}・{len(l)}ページ</small></h3><ul>{"".join(row(s) for s in l)}</ul></section>' for g, l in w.GROUPS)}'''

def finder(tabs=True, cur=None):
    """検索マップ。区を選び、言葉で探すか、時期・家庭・街から選ぶ。動きは js/guide.js。ほかの区の一覧は js/nav-<区>.txt から読む"""
    w = of(cur) or WARDS[0]
    chips = ''.join(f'<button type="button">{c}</button>' for c in CHIPS)
    opts = ''.join(f'<option value="{x.slug}"{" selected" if x is w else ""}>{x.name}</option>' for x in WARDS)
    h = f'''<div class="qm"{"" if of(cur) else " data-free"}><label class="qm-w"><span>お住まいの区</span><span class="qm-s">{ic('pin')}<select autocomplete="off">{opts}</select></span></label>
<form class="qm-f" role="search" action="sitemap.html"><label><span>言葉で探す</span><span class="qm-i">{ic('search')}<input type="search" name="q" placeholder="例：発熱、児童手当、保育園" autocomplete="off" enterkeyhint="search"></span></label></form>
<div class="qm-c" aria-label="よくある言葉">{chips}</div><div class="qm-r" aria-live="polite" hidden></div>'''
    if tabs: h += f'<div class="qm-m">{ward_menu(w, key(cur))}</div>'
    return h + '</div>'

def where(cur):
    """いまどこを読んでいるか（まとまりの名前つき）"""
    w = of(cur); k = key(cur); t = table(w); g = next(g for g, l in w.GROUPS if k in l)
    return f'<div class="crumbs"><a href="index.html">トップ</a> ／ <a href="{ALL}">区から選ぶ</a> ／ <a href="{hub(w)}">{w.name}ガイド</a> ／ {GI[g][1]} ／ <b>{E(t[k][0])}</b></div>'

OPEN = f'<p class="qo"><a href="sitemap.html" data-open="map">{ic("map")}<span><b>検索マップを開く</b><i>言葉や時期から、ほかのページを探せます</i></span></a></p>'

def bar(cur=None, up=None):
    """スマホの下に固定するボタンと、開いて使う検索マップ。「戻る」はサイト内の前の画面へ。検索などから直接来た人は up（1つ上のページ）へ"""
    w = of(cur)
    up = up or (hub(w) if w and key(cur) != '@hub' else 'index.html')
    home = f'<a href="{hub(w)}">{ic("home")}<span>{w.name}</span></a>' if w else f'<a href="{ALL}" data-home>{ic("home")}<span>区を選ぶ</span></a>'
    return f'''<nav class="bb" aria-label="ページを移動する"><a href="{up}" data-back>{ic('back')}<span>戻る</span></a>{home}<a href="sitemap.html" data-open="map">{ic('map')}<span>検索マップ</span></a><button type="button" data-open="toc" hidden>{ic('list')}<span>目次</span></button></nav>
<dialog class="qd" id="qd-map" aria-labelledby="qd-mt"><div class="qd-h"><h2 id="qd-mt">検索マップ</h2><button type="button" data-close>閉じる</button></div>{finder(True, cur)}<p class="qd-a"><a href="sitemap.html">すべてのページの一覧を見る</a></p></dialog>
<dialog class="qd" id="qd-toc" aria-labelledby="qd-tt"><div class="qd-h"><h2 id="qd-tt">このページの目次</h2><button type="button" data-close>閉じる</button></div><ol class="qd-t"></ol></dialog>'''

def side(cur):
    """パソコンで左に置く一覧。いま見ている区だけを出す"""
    w = of(cur); t = table(w)
    return f'<aside class="gl-s"><nav aria-label="{w.name}ガイド"><p>{w.name}ガイド<a href="{ALL}">区を変える</a></p>' + ''.join(f'<b>{g}</b>{"".join(_a(t, s, key(cur)) for s in l)}' for g, l in w.GROUPS) + '<a class="all" href="sitemap.html">サイトマップ</a></nav></aside>'

def nxt(cur):
    w = of(cur); t = table(w)
    return '<nav class="gn" aria-label="次に読むページ">' + ''.join(_a(t, s, None, True) for s in w.NEXT[key(cur)]) + '</nav>'

def drawer_group(cur=None, most=6):
    """メニューの「区から選ぶ」。区が増えたら、見ている区を先頭に most 件まで出し、残りは一覧のページへ"""
    here = of(cur); ws = sorted(WARDS, key=lambda w: w is not here)[:most]
    def one(w):
        t = table(w); n = len(t) - 2
        rest = ''.join(f'<p>{g}</p>' + ''.join(_a(t, s, None) for s in l if s[0] != '@') for g, l in w.GROUPS)
        return f'<div class="dw-r"><b>{w.name}</b><a href="{hub(w)}">手続き</a><a href="{w.hosp}">病院検索</a><details class="dg"><summary>{w.name}のほかの{n}ページ</summary>{rest}</details></div>'
    return '<div class="dw"><p>区から選ぶ</p>' + ''.join(one(w) for w in ws) + f'<a class="dw-a" href="{ALL}">{"すべての区を見る" if len(WARDS) > most else "区の一覧と、制度の違いを見る"}</a></div>'

def head_links(cur=None):
    """パソコンの上のメニュー"""
    w = of(cur)
    l = [(hub(w), w.name + 'ガイド'), (w.hosp, w.name + 'の病院'), (ALL, '区を変える')] if w else [(ALL, '区から選ぶ'), (ALL + '#hospital', '病院検索')]
    return ''.join(f'<a href="{u}">{n}</a>' for u, n in l + [('junbi.html', '準備カレンダー'), ('columns.html', 'コラム'), ('sitemap.html', 'サイトマップ')])

def ward_cards(cls=''):
    """区ごとのバナー（トップと「区から選ぶ」）。手続きと病院検索の2つの入口を持つ"""
    ar = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
    return f'<div class="wc {cls}">' + ''.join(f'''<section class="wc-c" id="w-{w.slug}"><img src="{w.img}" alt="{w.alt}" width="1280" height="720" loading="lazy"><h3>{w.name}</h3><p>{E(w.catch)}</p>
<a href="{hub(w)}">{ic('doc')}<span><b>手続きと期限を調べる</b><i>予定日と町名から、締切と窓口がわかる</i></span>{ar}</a>
<a class="b" href="{w.hosp}">{ic('hosp')}<span><b>{w.name}の病院を探す</b><i>{'聖路加と近くの' if getattr(w, 'near', None) else '出産できる'}{w.n - 1 if getattr(w, 'near', None) else w.n}施設を、地図と特徴で比べる</i></span>{ar}</a></section>''' for w in WARDS) + '</div>'

SVC = [('index.html', 'トップ', 'BPIの紹介'), ('index.html#features', 'サービス詳細', 'できることの一覧'), ('index.html#ai', 'AIに任せる', 'AIが手伝う6つのこと'), ('index.html#start', 'はじめ方', '登録から使い始めるまで'),
       ('https://app.bpi.genomix.co.jp/', 'ログイン・新規登録', '会員用のブラウザアプリ')]
TOOL = [('junbi.html', '準備カレンダー', '出産予定日を入れると、やることの時期が日付でわかる'), ('junbihin.html', '出産準備品リスト', '夫が買う物、2人で決める物、買わなくていい物'),
        ('tabemono.html', '妊娠中の食べもの図鑑', '食べられる物と、火を通す物、量を決める物を絵で確認'), ('minna.html', 'みんなの声', '今日の気分や、つわりで食べられた物をワンタップで投票'), ('henji.html', '妻からの一言、なんて返す？', '8つの場面に答える会話ゲーム')]
INFO = [('info.html#faq', 'よくある質問', ''), ('info.html#contact', 'お問い合わせ', ''), ('info.html#company', '運営会社', ''), ('info.html#privacy', 'プライバシーポリシー', ''), ('info.html#medical', '医療に関するご注意', '')]


def sitemap_page(articles, cats):
    li = lambda u, n, d, k='': f'<li data-k="{E(k)}"><a href="{u}">{E(n)}</a>{f"<span>{E(d)}</span>" if d else ""}</li>'
    sec = lambda i, h, inner: f'<section class="sm-s" id="{i}"><h2>{h}</h2>{inner}</section>'
    ul = lambda x: f'<ul>{x}</ul>'
    def ward(w):
        t = table(w)
        return ''.join(f'<h3>{g}</h3>' + ul(''.join(li(t[s][1], t[s][0], t[s][2], w.KW.get(s, '')) for s in l)) for g, l in w.GROUPS)
    c = ''.join(f'<h3>{n}</h3>' + ul(''.join(li(a['slug'] + '.html', a['h1'], '', a['desc']) for a in articles if a['cat'] == k)) for k, n in cats if any(a['cat'] == k for a in articles))
    jump = ''.join(f'<a href="#{w.slug}">{w.name}</a>' for w in WARDS) + '<a href="#tool">準備の道具</a><a href="#column">コラム</a><a href="#service">BPIについて</a>'
    return f'''<div class="crumbs"><a href="index.html">トップ</a> ／ サイトマップ</div>
<div class="sm"><h1>サイトマップ</h1><p class="sm-l">BPIのすべてのページを、区と目的ごとに並べています。言葉を入れると、本文の中まで探します。</p>
{finder(False)}
<nav class="sm-j" aria-label="このページの中の移動">{jump}</nav>
{''.join(sec(w.slug, f'<a href="{hub(w)}">{w.name}ガイド</a>', ward(w)) for w in WARDS)}
{sec('tool', '調べる・準備する', ul(li(ALL, '区から選ぶ', '区ごとの入口と、制度の違い') + ''.join(li(u, n, d) for u, n, d in TOOL)))}
{sec('column', '<a href="columns.html">コラム</a>', c)}
{sec('service', 'BPIについて', ul(''.join(li(u, n, d) for u, n, d in SVC)))}
{sec('info', 'ご案内', ul(''.join(li(u, n, d) for u, n, d in INFO)))}
</div>'''

def build_search(articles):
    """できあがったページから、検索用のデータ js/search.json を作る（見出しごとに本文まで）。区のページには w（区）をつける。あわせて区ごとの一覧 js/nav-<区>.txt も作る"""
    import json, re, hosp_sets
    out = []
    path = lambda f: '/' + re.sub(r'(index)?\.html$', '', f)
    clean = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
    def add(f, title, group, desc, kw='', w=None):
        b = open(f, encoding='utf-8').read(); m = re.search(r'<main>(.*?)</main>', b, re.S); b = m[1] if m else b
        b = re.sub(r'<(script|style|svg|dialog|aside|nav|select)\b.*?</\1>|<div class="qm"[^>]*>.*?</form>|<section class="arefs">.*?</section>', ' ', b, flags=re.S)
        p = re.split(r'<h2[^>]*\bid="([^"]+)"[^>]*>(.*?)</h2>', b, flags=re.S); sec = []
        for i in range(1, len(p), 3):
            if p[i] in ('next', 'src', 'guide'): continue
            sec.append([p[i], clean(p[i+1]), clean(p[i+2])[:1500]])
        out.append(dict(u=path(f), t=title, g=(w.name + '・' if w else '') + group, d=desc, k=kw, s=sec, **({'w': w.slug} if w else {})))
    for w in WARDS:
        t = table(w)
        for g, l in w.GROUPS:
            for s in l: add(t[s][1], t[s][0], GI[g][1], w.ASK[s][1], w.KW.get(s, '') + ' ' + t[s][2], w)
        h = next(x for x in out if x['u'] == path(w.hosp))
        h['s'] = [[f"h{x['navi']}", x['name'], x['addr'].replace('東京都', '').replace(w.name, '') + ' ' + (x['access'] or '')] for x in hosp_sets.get(w.slug).HOSPITALS] + h['s']
        open(f'js/nav-{w.slug}.txt', 'w', encoding='utf-8').write(re.sub(r'href="([^"]+?)\.html"', r'href="/\1"', ward_menu(w)))
    for f, n, d in TOOL: add(f, n, '準備の道具', d, {'junbihin.html': 'おむつ 肌着 哺乳瓶 ミルク 抱っこひも 入院バッグ 持ち物 買い物', 'junbi.html': '日程 スケジュール 締切 予定日 いつまで', 'tabemono.html': '食事 食べ物 寿司 刺身 コーヒー カフェイン チーズ 生ハム 卵 まぐろ 水銀 リステリア お酒 葉酸 うなぎ レバー', 'minna.html': '口コミ 体験 アンケート SNS 気分 つわり', 'henji.html': '声かけ かける言葉 会話 夫婦 ゲーム'}[f])
    CK = {'column-ninshin-todoke-otto': '世田谷区 母子手帳 母子健康手帳 妊娠届 ネウボラ 委任状', 'column-otto-dairi-setagaya': '世田谷区 出生届 児童手当 医療証 産後の手続き 土曜 夜間', 'column-ryoshin-gakkyu': '世田谷区 両親学級 パパママ教室 父親学級',
          'column-hokatsu-setagaya': '世田谷区 保活 保育園 入園 申し込み', 'column-birth-money-setagaya': '世田谷区 もらえるお金 給付金 助成金 妊産婦医療費助成 入院'}
    for a in [x for x in articles if x['slug'] + '.html' not in {v[1] for v in WARDS[0].EXTRA.values()}]: add(a['slug'] + '.html', a['h1'], 'コラム', '', CK.get(a['slug'], ''), WARDS[0] if a['slug'] in CK and a['slug'] != 'column-birth-money-setagaya' else None)
    add('info.html', 'よくある質問・お問い合わせ', 'ご案内', '運営会社、プライバシーポリシー')
    json.dump(out, open('js/search.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('search', len(out), sum(len(x['s']) for x in out))
