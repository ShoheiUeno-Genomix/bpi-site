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

def index(cur=None):
    """目的別の一覧（区ページの上と、各ページの下）"""
    t = table()
    return '<nav class="gi" aria-label="世田谷区ガイドの一覧">' + ''.join(f'<section><h3>{g}</h3><ul>{"".join("<li>" + _a(t, s, cur) + "</li>" for s in l if not (cur == s == "@hub"))}</ul></section>' for g, l in GROUPS) + '</nav>'

def strip(cur):
    """スマホで本文の上に置く、押すと開く一覧"""
    return f'<details class="gs"><summary>世田谷区ガイドのほかのページ<small>全{N()}ページ</small></summary>{index(cur)}</details>'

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

def sitemap_page(articles, cats):
    t = table()
    li = lambda u, n, d, k='': f'<li data-k="{E(k)}"><a href="{u}">{E(n)}</a>{f"<span>{E(d)}</span>" if d else ""}</li>'
    sec = lambda i, h, inner: f'<section class="sm-s" id="{i}"><h2>{h}</h2>{inner}</section>'
    ul = lambda x: f'<ul>{x}</ul>'
    KW = {'sango-care': 'さんごケア 宿泊 日帰り 訪問 クーポン', 'kenshin-josei': '補助 受診票 検査 1か月児健診 産婦健診', 'yobo-sesshu': 'ワクチン 風疹 風しん はしか 麻疹 RSウイルス', 'yakan-kyujitsu': '熱 発熱 救急 小児科 年末年始 #8000 病気',
          'papa-hiroba': '児童館 父親 遊び場 おでかけひろば パパモ', 'sitter-azukari': 'シッター 補助 ファミサポ 保育 見守りカメラ', 'byoji-hoiku': '病気 熱 保育園 病後児', 'satogaeri': '実家 都外 帰省', 'kyodai': '二人目 第二子 上の子 ショートステイ 緊急保育 保育園',
          'futago': 'ふたご 多胎 三つ子 ヘルパー タクシー', 'futako-tamagawa': '桜新町 奥沢 上野毛 玉川 瀬田 尾山台 ニコタマ', 'sangenjaya': '太子堂 下馬 上馬 世田谷 若林 三宿 駒沢', '@hub': '妊娠届 出生届 児童手当 ネウボラ 窓口 給付金 もらえるお金 母子手帳', '@hosp': '産院 産婦人科 無痛分娩 個室 費用 成育 地図'}
    w = ''.join(f'<h3>{g}</h3>' + ul(''.join(li(t[s][1], t[s][0], t[s][2], KW.get(s, '')) for s in l)) for g, l in GROUPS)
    c = ''.join(f'<h3>{n}</h3>' + ul(''.join(li(a['slug'] + '.html', a['h1'], '', a['desc']) for a in articles if a['cat'] == k)) for k, n in cats if any(a['cat'] == k for a in articles))
    return f'''<div class="crumbs"><a href="index.html">トップ</a> ／ サイトマップ</div>
<div class="sm"><h1>サイトマップ</h1><p class="sm-l">BPIのすべてのページを、目的ごとに並べています。言葉を入れると、関係するページだけに絞れます。</p>
<label class="sm-f">ページを探す<input type="search" id="smq" placeholder="例：保育園、発熱、お金" autocomplete="off" enterkeyhint="search"></label><p class="sm-n" id="smn" role="status"></p>
{sec('ward', '世田谷区ガイド', w)}
{sec('tool', '調べる・準備する', ul(''.join(li(u, n, d) for u, n, d in TOOL)))}
{sec('column', '<a href="columns.html">コラム</a>', c)}
{sec('service', 'BPIについて', ul(''.join(li(u, n, d) for u, n, d in SVC)))}
{sec('info', 'ご案内', ul(''.join(li(u, n, d) for u, n, d in INFO)))}
</div>
<script>
(function(){{var q=document.getElementById('smq'),n=document.getElementById('smn'),L=[].slice.call(document.querySelectorAll('.sm-s li'));
function z(s){{return s.normalize('NFKC').toLowerCase().replace(/[\\u30a1-\\u30f6]/g,function(c){{return String.fromCharCode(c.charCodeAt(0)-96)}})}}
L.forEach(function(l){{l._t=z(l.textContent+' '+l.dataset.k)}});
q.addEventListener('input',function(){{var w=z(q.value).split(/\\s+/).filter(Boolean),c=0;
L.forEach(function(l){{var o=w.every(function(x){{return l._t.indexOf(x)>-1}});l.hidden=!o;if(o)c++}});
document.querySelectorAll('.sm-s ul').forEach(function(u){{var o=!!u.querySelector('li:not([hidden])');u.hidden=!o;var h=u.previousElementSibling;if(h&&h.tagName==='H3')h.hidden=!o}});
document.querySelectorAll('.sm-s').forEach(function(s){{s.hidden=!s.querySelector('li:not([hidden])')}});
n.textContent=!w.length?'':c?c+'ページ見つかりました':'見つかりませんでした。別の言葉でお試しください。'}});}})();
</script>'''
