# Builds sub pages and the shared header / drawer / footer. Run: python3 gen_pages.py
import os
from faq_data import FAQ
import re, html

FONTS = '<link rel="preload" href="css/serif.woff2?v=20261221d" as="font" type="font/woff2" crossorigin><link rel="preload" href="css/sans-400.woff2?v=20261221d" as="font" type="font/woff2" crossorigin>'
MENU = [('index.html', 'トップ', ''), ('index.html#features', 'サービス詳細', ''), ('index.html#ai', 'AIに任せる', ''),
        ('hospitals.html', '世田谷区で出産できる病院', ''), ('junbi.html', '予定日から逆算する準備カレンダー', ''), ('columns.html', 'コラム', ''), ('index.html#start', 'はじめ方', ''),
        ('info.html#faq', 'よくある質問', ''), ('info.html#contact', 'お問い合わせ', '')]
SUB = [('info.html#company', '運営会社'), ('info.html#privacy', 'プライバシーポリシー'), ('info.html#medical', '医療に関するご注意')]
APP = 'https://claude.ai/artifact/Xg6tZXiMjMor8o7eTMJEdc'

def drawer():
    nav = ''.join(f'<a href="{h}">{t}</a>' for h, t, e in MENU)
    sub = ''.join(f'<a href="{h}">{t}</a>' for h, t in SUB)
    return f'''<div class="drawer" id="drawer" aria-hidden="true"><nav aria-label="メインメニュー">{nav}</nav><a class="drawer-cta" href="https://app.bpi.genomix.co.jp/#signup">BirthPrep Intelligence をはじめる</a><div class="drawer-sub">{sub}</div></div>'''

def menu_btn():
    return '<button class="menu-btn" type="button" aria-label="メニューを開く" aria-expanded="false" aria-controls="drawer"><span></span></button>'

def footer():
    nav = ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t, e in MENU)
    sub = ''.join(f'<a href="{h}">{t}</a>' for h, t in SUB)
    return f'''<footer class="ft"><div class="wrap"><div class="ft-inner">
  <div class="ft-brand"><img class="ft-logo" src="img/logo-white.svg" alt="BirthPrep Intelligence" width="186" height="60"><img class="ft-catch" src="img/catch-white.webp" alt="仕事には自信あり。妊娠出産には自信なし。そんなあなたを家族のヒーローにします" width="1429" height="718"><p>AIによる伴走型バース支援サービス</p></div>
  <div><ul class="ft-nav">{nav}</ul><div class="ft-sub">{sub}</div></div>
</div><p class="ft-copy">© 2026 GENOMIX LLC. All rights reserved.</p></div></footer>'''

def sub_page(title, desc, body, extra_css=''):
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}｜BirthPrep Intelligence</title><meta name="description" content="{desc}"><meta name="theme-color" content="#F5F3EC">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" sizes="180x180" href="/icon/apple-touch-icon.png">
<link rel="manifest" href="/icon/manifest.json">
<meta name="apple-mobile-web-app-title" content="BPI">{FONTS}<link rel="stylesheet" href="css/site.css?v=20261221d">
<style>*{{box-sizing:border-box}}html{{-webkit-text-size-adjust:100%}}body{{margin:0;font-family:var(--sans);color:var(--ink);background:var(--ivory);line-height:1.8;-webkit-font-smoothing:antialiased;word-break:auto-phrase;line-break:strict}}img{{display:block;max-width:100%;height:auto}}a{{color:var(--matcha)}}.wrap{{max-width:1120px;margin:0 auto;padding:0 20px}}{extra_css}</style></head>
<body>
<header class="sub-hdr hdr"><a href="index.html" aria-label="トップへ"><img class="logo-dark" src="img/logo-green.svg" alt="BirthPrep Intelligence" width="186" height="60"><img class="logo-light" src="img/logo-white.svg" alt="" width="186" height="60" style="display:none"></a>{menu_btn()}</header>
{drawer()}
<main>{body}</main>
{footer()}
<script src="js/site.js"></script>
</body></html>'''

# ---------------- columns ----------------
CATS = [('prep', '準備・段取り'), ('money', 'お金・手続き'), ('ken', '健診・病院'), ('work', '仕事と育休'), ('partner', 'パートナー'), ('ai', 'AI活用')]
CATN = dict(CATS)
from articles import ARTICLES, R as REFS
ART = {x['slug']: x for x in ARTICLES}
DATE = '2026.12.21'


def col_card(a, i=0):
    return (f'<a class="ccard" href="{a["slug"]}.html" data-cat="{a["cat"]}"><img src="img/{a["img"]}" alt="" width="640" height="360" loading="lazy">'
            f'<span class="ccat">{CATN[a["cat"]]}</span><span class="ct">{html.escape(a["h1"])}</span>'
            f'<span class="cm">{DATE} ・ {a["min"]}分で読める</span></a>')



COL_CSS = '''
.tabs{position:sticky;top:57px;z-index:20;display:flex;gap:8px;overflow-x:auto;padding:12px 20px;background:var(--ivory);scrollbar-width:none;border-bottom:1px solid var(--line)}
.tabs::-webkit-scrollbar{display:none}
.tabs button{flex:0 0 auto;min-height:38px;padding:0 16px;border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--ink);font:500 13.5px var(--sans);cursor:pointer}
.tabs button[aria-pressed=true]{background:var(--matcha-900);border-color:var(--matcha-900);color:#fff}
.cgrid{display:grid;grid-template-columns:minmax(0,1fr);gap:22px;padding:24px 20px 72px}
.ccard{display:block;text-decoration:none;color:var(--ink)}
.ccard img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:8px}
.ccat{display:inline-block;margin-top:12px;font-size:11.5px;font-weight:700;letter-spacing:.08em;color:#7A6235}
.ct{display:block;margin-top:4px;font-family:var(--serif);font-weight:600;font-size:17px;line-height:1.6;color:var(--matcha-900)}
.cm{display:block;margin-top:6px;font-size:12px;color:var(--ink-2)}
.ccard[hidden]{display:none}
.soon-card{cursor:default}.soon-card img{opacity:.78}.soon-card .cm{color:#7A6235;font-weight:700}
@media (min-width:700px){.cgrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (min-width:901px){.tabs{justify-content:center}}
@media (min-width:1000px){.cgrid{grid-template-columns:repeat(3,minmax(0,1fr));gap:36px 28px}}
'''

def columns_page():
    tabs = '<button type="button" aria-pressed="true" data-cat="all">すべて</button>' + ''.join(f'<button type="button" aria-pressed="false" data-cat="{k}">{v}</button>' for k, v in CATS)
    cards = ''.join(col_card(c, i) for i, c in enumerate(ARTICLES))
    body = f'''<div class="page-head"><h1>コラム</h1><p>妊娠・出産の「暗黙知」を、仕事の言葉で。</p></div>
<div class="tabs" role="toolbar" aria-label="カテゴリー">{tabs}</div>
<div class="wrap" style="padding:0"><div class="cgrid">{cards}</div></div>
<script>
(function(){{var bs=document.querySelectorAll('.tabs button'),cs=document.querySelectorAll('.ccard');
var q=new URLSearchParams(location.search).get('cat');
function f(c){{bs.forEach(function(b){{b.setAttribute('aria-pressed',b.dataset.cat===c?'true':'false')}});cs.forEach(function(x){{x.hidden=!(c==='all'||x.dataset.cat===c)}})}}
bs.forEach(function(b){{b.addEventListener('click',function(){{f(b.dataset.cat)}})}}); if(q) f(q);}})();
</script>'''
    return sub_page('コラム', '世田谷区で妊娠・出産を迎える夫のためのコラム。準備、お金と手続き、健診と病院、仕事と育休、パートナー、AI活用。', body, COL_CSS)

ART_CSS = '''
.art{max-width:680px;margin:0 auto;padding:20px 20px 80px}
.art .acat{font-size:12px;font-weight:700;letter-spacing:.08em;color:#7A6235}
.art h1{margin:8px 0 0;font-family:var(--serif);font-weight:600;font-size:clamp(24px,6.4vw,36px);line-height:1.55;color:var(--matcha-900)}
.art .ameta{margin:10px 0 0;font-size:12.5px;color:var(--ink-2)}
.art .ahero{margin-top:22px;border-radius:10px;aspect-ratio:16/9;object-fit:cover;width:100%}
.art p{margin:1.2em 0 0;font-size:16px;line-height:2.05}
.art .lead{margin-top:32px;font-size:16.5px;line-height:2;color:var(--ink);font-weight:500}
.art h2{margin:56px 0 0;padding-top:28px;border-top:1px solid var(--line);font-family:var(--serif);font-weight:600;font-size:22px;line-height:1.6;color:var(--matcha-900)}
.art .last{margin-top:40px;font-family:var(--serif);font-size:20px;line-height:2;text-align:center;color:var(--matcha-900)}
.art .note{margin-top:48px;font-size:12px;line-height:1.8;color:var(--ink-2)}
.art .back{margin-top:40px;text-align:center}
.art .back a{display:inline-flex;align-items:center;min-height:50px;padding:0 30px;border:1px solid var(--matcha);border-radius:4px;color:var(--matcha-900);text-decoration:none;font-weight:700;font-size:14px}
.art h3{margin:40px 0 0;font-family:var(--serif);font-weight:600;font-size:18px;line-height:1.6;color:var(--matcha-900)}
.sum{margin-top:28px;padding:16px 0 18px;border-top:2px solid var(--ink);border-bottom:1px solid var(--ink-2)}
.sum-h{margin:0!important;font-family:var(--serif);font-weight:600;font-size:15px!important;color:var(--ink)}
.sum ul{margin:10px 0 0;padding:0;list-style:none}.sum li{position:relative;margin-top:8px;padding-left:18px;font-size:15px;line-height:1.85}
.sum li::before{content:"";position:absolute;left:2px;top:.78em;width:6px;height:6px;background:var(--matcha-900)}
.fig{margin:36px 0 0;padding:12px 0 0;border-top:2px solid var(--ink)}
.fig-t{margin:0 0 18px!important;font-family:var(--serif);font-weight:600;font-size:15.5px!important;line-height:1.6!important;color:var(--ink)}
.fig figcaption{margin-top:16px;padding-top:10px;border-top:1px solid var(--line);font-size:12.5px;line-height:1.8;color:var(--ink-2)}
.fig-src{margin:4px 0 0!important;font-size:11px!important;line-height:1.6!important;color:#6B716D}
.tree-root{font-family:var(--serif);font-weight:600;font-size:16px;color:var(--ink);padding-bottom:6px;border-bottom:1px solid var(--ink);display:inline-block}
.tree-row{margin:0 0 0 10px;padding:6px 0 0 0;border-left:1px solid var(--ink-2)}
.tree-col{position:relative;padding:10px 0 6px 22px}
.tree-col::before{content:"";position:absolute;left:0;top:23px;width:14px;border-top:1px solid var(--ink-2)}
.tree-f{font-family:var(--serif);font-weight:600;font-size:15.5px;color:var(--matcha-900)}
.tree-col ul{margin:6px 0 0;padding:0;list-style:none}.tree-col li{position:relative;padding-left:14px;font-size:13.5px;line-height:1.85;color:var(--ink-2)}
.tree-col li::before{content:"–";position:absolute;left:0}
.tree-x{padding-left:22px;font-family:var(--serif);font-size:15px;color:#806B3E;line-height:1}
.mx{display:grid;grid-template-columns:20px 1fr 1fr;gap:0}
.mx-top{padding-bottom:6px;text-align:center;font-family:var(--serif);font-size:12.5px;color:var(--ink-2)}
.mx-side{writing-mode:vertical-rl;align-self:center;justify-self:center;font-family:var(--serif);font-size:11.5px;color:var(--ink-2);letter-spacing:.1em}
.mx-c{display:flex;flex-direction:column;gap:3px;min-height:118px;padding:12px 10px;font-size:12.5px;line-height:1.6;color:var(--ink)}
.mx-c b{font-family:var(--serif);font-weight:600;font-size:13.5px;margin-bottom:4px}
.mx-c span::before{content:"– "}
.mx-a{border-right:1px solid var(--ink);border-bottom:1px solid var(--ink);background:#EEF0EC}.mx-a b{color:var(--matcha-900)}
.mx-b{border-bottom:1px solid var(--ink)}
.mx-c3{border-right:1px solid var(--ink);color:var(--ink-2)}
.mx-d{color:#7A807C}.mx-d span{text-decoration:line-through;text-decoration-color:var(--ink-2)}
.gt{font-size:12.5px}
.gt-head{display:grid;grid-template-columns:0 1fr 1fr 1fr;font-family:var(--serif);font-size:11.5px;color:var(--ink-2);text-align:center;padding-bottom:4px;border-bottom:1px solid var(--ink-2)}
.gt-row{display:grid;grid-template-columns:1fr;gap:6px;padding:10px 0;border-top:1px solid #E8E5DD}.gt-row:first-of-type{border-top:0}
.gt-l{color:var(--ink)}
.gt-t{position:relative;height:18px;background:linear-gradient(#D6D2C8,#D6D2C8) 33.33% 0/1px 100% no-repeat,linear-gradient(#D6D2C8,#D6D2C8) 66.66% 0/1px 100% no-repeat}
.gt-t::after{content:"";position:absolute;left:0;right:0;top:50%;border-top:1px solid #E8E5DD}
.gt-b{position:absolute;top:6px;height:6px;background:var(--matcha-900);z-index:1}
.gt-soft{background:#B7BDB8}.gt-gold{background:#806B3E}.gt-line{background:transparent;border-top:2px dotted var(--matcha-900);height:0;top:8px}
.gt-gold::after{content:"";position:absolute;right:0;top:-6px;height:18px;border-right:1.5px solid #806B3E}
.gt-t em{position:absolute;z-index:2;left:61%;top:1px;padding:0 4px;background:var(--ivory);line-height:16px;white-space:nowrap;font-style:normal;font-family:var(--serif);font-size:11.5px;color:#806B3E}

.ra{width:100%;border-collapse:collapse;font-size:13px}
.ra th{padding:4px 4px 8px;font-family:var(--serif);font-weight:600;font-size:14px;color:var(--ink);border-bottom:1px solid var(--ink)}
.ra td{padding:11px 4px;border-bottom:1px solid #E8E5DD;text-align:center;vertical-align:middle;color:var(--ink-2)}
.ra td:first-child{text-align:left;color:var(--ink);width:46%}
.ra b{font-weight:500;font-size:12px;white-space:nowrap}
.ra-m::before{content:"●";display:block;font-size:13px;color:var(--matcha-900);line-height:1.4}
.ra-s::before{content:"○";display:block;font-size:13px;color:var(--matcha-900);line-height:1.4}
.kpi{list-style:none;margin:0;padding:0}
.kpi li{position:relative;padding:12px 0 12px 30px;border-bottom:1px solid #E8E5DD;font-size:14.5px}
.kpi li::before{content:"";position:absolute;left:2px;top:16px;width:14px;height:14px;border:1px solid var(--ink)}
.kpi li:first-child::after{content:"必須";margin-left:10px;font-family:var(--serif);font-size:12px;color:#806B3E}
@media (min-width:600px){
.tree{text-align:center}
.tree-row{display:flex;align-items:flex-start;margin:18px 0 0;padding:0;border-left:0;position:relative}
.tree-row::before{content:"";position:absolute;left:50%;top:-18px;height:18px;border-left:1px solid var(--ink-2)}
.tree-row::after{content:"";position:absolute;top:0;left:16.5%;right:16.5%;border-top:1px solid var(--ink-2)}
.tree-col{flex:1;padding:22px 8px 0;text-align:left}
.tree-col::before{left:50%;top:0;width:0;height:14px;border-top:0;border-left:1px solid var(--ink-2)}
.tree-f{text-align:center;padding-bottom:6px;border-bottom:1px solid var(--line)}
.tree-col ul{padding:0 4px}
.tree-x{align-self:flex-start;padding:24px 2px 0}
.gt-head{display:grid;grid-template-columns:170px 1fr 1fr 1fr;font-family:var(--serif);font-size:12px;color:var(--ink-2);text-align:center;padding-bottom:4px;border-bottom:1px solid var(--ink-2)}
.gt-row{grid-template-columns:170px 1fr;align-items:center;gap:0}
.gt-row:first-of-type{border-top:0}
.gt-l{font-size:12.5px;padding-right:10px}
.mx{grid-template-columns:28px 1fr 1fr}.mx-c{min-height:116px;font-size:13.5px;padding:14px 16px}
.ra{font-size:14px}.ra td:first-child{width:52%}
.ra-m::before,.ra-s::before{display:inline;margin-right:6px}
}
.art a{color:var(--matcha-900);text-underline-offset:3px}
.art ul.kpi{margin-top:18px}
.tb{width:100%;border-collapse:collapse;font-size:13.5px;line-height:1.7}
.tb th{padding:6px 8px 8px 0;font-family:var(--serif);font-weight:600;font-size:13.5px;color:var(--ink);text-align:left;border-bottom:1px solid var(--ink);vertical-align:bottom}
.tb td{padding:10px 8px 10px 0;border-bottom:1px solid #E8E5DD;vertical-align:top;color:var(--ink-2)}
.tb td:first-child{color:var(--ink);font-weight:600;min-width:6.5em}
.tb-num td:last-child{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.tb-sub td{border-top:1px solid var(--ink-2);font-weight:600;color:var(--ink)}
.tb-total td{border-top:2px solid var(--ink);border-bottom:0;font-weight:700;color:var(--matcha-900)}
.bars{display:grid;gap:12px}
.bar{display:grid;grid-template-columns:1fr 44px;grid-template-areas:"l l" "t v";align-items:center;gap:4px 10px;font-size:13px}
.bar-l{grid-area:l;color:var(--ink)}
.bar-t{grid-area:t;position:relative;height:8px;background:#ECE9E1}
.bar-t i{position:absolute;left:0;top:0;bottom:0;background:var(--matcha-900)}
.bar-v{grid-area:v;text-align:right;font-family:var(--serif);font-weight:600;color:var(--ink);font-variant-numeric:tabular-nums}
.bar-opt .bar-t i{background:transparent;border:1px dashed var(--matcha-900)}
.prompt{margin-top:18px;padding:14px 16px;border-left:2px solid var(--matcha-900);background:#EEF0EC}
.prompt p{margin:0!important;font-size:14px!important;line-height:1.9!important}
.prompt .prompt-h{font-family:var(--serif);font-weight:600;color:var(--matcha-900);margin-bottom:6px!important}
.afaq details{border-bottom:1px solid var(--line);padding:4px 0}
.afaq summary{cursor:pointer;padding:14px 28px 14px 0;font-weight:700;font-size:15px;line-height:1.7;list-style:none;position:relative}
.afaq summary::-webkit-details-marker{display:none}
.afaq summary::after{content:"+";position:absolute;right:4px;top:12px;font-family:var(--serif);font-size:20px;color:var(--matcha-900)}
.afaq details[open] summary::after{content:"−"}
.afaq details p{margin:0 0 14px!important;font-size:15px!important}
.arefs ul{margin:16px 0 0;padding-left:1.2em}.arefs li{margin-top:8px;font-size:13.5px;line-height:1.8}
.arel{max-width:1040px;margin:0 auto;padding:8px 20px 80px}
.arel h2{font-family:var(--serif);font-weight:600;font-size:20px;color:var(--matcha-900);text-align:center;margin:0 0 20px}
.arel-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}
.arel .back{text-align:center;margin-top:36px}
.arel .back a{display:inline-flex;align-items:center;min-height:50px;padding:0 30px;border:1px solid var(--matcha);border-radius:4px;color:var(--matcha-900);text-decoration:none;font-weight:700;font-size:14px}
.ccard{display:block;text-decoration:none;color:var(--ink)}
.ccard img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:8px}
.ccat{display:inline-block;margin-top:12px;font-size:11.5px;font-weight:700;letter-spacing:.08em;color:#7A6235}
.ct{display:block;margin-top:4px;font-family:var(--serif);font-weight:600;font-size:17px;line-height:1.6;color:var(--matcha-900)}
.cm{display:block;margin-top:6px;font-size:12px;color:var(--ink-2)}
.ccard[hidden]{display:none}
@media (min-width:700px){.arel-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (min-width:901px){.art{padding-top:28px}.art p{font-size:17px}.art .lead{font-size:21px}.art h2{font-size:25px}}
'''

def article_page(a):
    here = os.path.dirname(os.path.abspath(__file__))
    text = open(os.path.join(here, '..', 'content', a['slug'] + '.html'), encoding='utf-8').read()
    faq = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(x)}</p></details>' for q, x in a['faq'])
    refs = ''.join(f'<li><a href="{REFS[k][1]}" target="_blank" rel="noopener">{html.escape(REFS[k][0])}</a></li>' for k in a['refs'])
    rel = ''.join(col_card(ART[s]) for s in a['rel'])
    cat = CATN[a['cat']]
    body = (f'<div class="crumbs" style="max-width:680px"><a href="index.html">トップ</a> ／ <a href="columns.html">コラム</a> ／ <a href="columns.html?cat={a["cat"]}">{cat}</a></div>\n'
            f'<article class="art">\n<span class="acat">{cat}</span>\n<h1>{html.escape(a["h1"])}</h1>\n'
            f'<p class="ameta"><time datetime="2026-12-21">{DATE}</time> 更新 ・ {a["min"]}分で読める ・ BPI編集部</p>\n'
            f'<img class="ahero" src="img/{a["img"]}" alt="" width="1280" height="720">\n{text}\n'
            f'<section class="afaq"><h2>よくある質問</h2>{faq}</section>\n'
            f'<section class="arefs"><h2>参考にした資料</h2><ul>{refs}</ul>'
            '<p class="note">この記事は2026年12月21日時点の公的な情報をもとに、BPI編集部（GENOMIX合同会社）が作成しました。制度の内容や金額は変わることがあります。手続きの前に必ず各機関の最新の案内を確認してください。医療に関する判断は、医師・助産師にご相談ください。</p></section>\n'
            f'</article>\n<section class="arel"><h2>関連する記事</h2><div class="arel-grid">{rel}</div><p class="back"><a href="columns.html">コラム一覧へ</a></p></section>')
    return sub_page(a['h1'], a['desc'], body, ART_CSS)


def column_redirect():
    return ('<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>移動しました</title><meta name="robots" content="noindex">'
            '<link rel="canonical" href="https://bpi.genomix.co.jp/column-first-week"><meta http-equiv="refresh" content="0; url=column-first-week.html">'
            '</head><body><p><a href="column-first-week.html">記事はこちらに移動しました</a></p></body></html>')

# ---------------- hospitals ----------------
HOSP_CSS = """
.hs-top{max-width:880px;margin:0 auto;padding:28px 20px 8px;text-align:center}
.hs-top h1{margin:0;font-family:var(--serif);font-weight:600;font-size:clamp(23px,6.2vw,34px);line-height:1.55;color:var(--matcha-900)}
.hs-top p{margin:12px auto 0;max-width:640px;font-size:14.5px;line-height:1.9;color:var(--ink-2);text-align:left}
.hs-filter{max-width:880px;margin:20px auto 0;padding:14px 20px;border-top:1px solid var(--line);border-bottom:1px solid var(--line);display:grid;gap:12px}
.hs-fg{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.hs-fg>span{flex:0 0 100%;font-size:12.5px;color:var(--ink-2)}
.hs-fg button{min-height:44px;padding:0 16px;border:1px solid var(--ink-2);border-radius:4px;background:#fff;color:var(--ink);font:500 14px var(--sans);cursor:pointer}
.hs-fg button[aria-pressed=true]{background:var(--matcha-900);border-color:var(--matcha-900);color:#fff}
.hs-fg .chk{display:inline-flex;align-items:center;gap:10px}
.hs-fg .chk::before{content:"";width:16px;height:16px;border:1px solid currentColor;border-radius:2px;flex:none}
.hs-fg .chk[aria-pressed=true]::before{background:#fff;box-shadow:inset 0 0 0 3px var(--matcha-900)}
.hs-count{max-width:880px;margin:14px auto 0;padding:0 20px;font-size:13px;color:var(--ink-2)}
.hl{list-style:none;max-width:880px;margin:6px auto 0;padding:0 20px}
.hl>li{padding:22px 0 24px;border-bottom:1px solid var(--line)}
.hl>li[hidden]{display:none}
.hl h2{margin:0;font-family:var(--serif);font-weight:600;font-size:20px;line-height:1.5;color:var(--matcha-900)}
.hl .kind{margin:4px 0 0;font-size:13px;color:#7A6235;font-weight:700}
.hl .ad{margin:8px 0 0;font-size:14px;line-height:1.75;color:var(--ink)}
.hl .ad span{display:block;color:var(--ink-2);font-size:13.5px}
.hl .facts{display:grid;grid-template-columns:1fr 1fr;margin:14px 0 0;border-top:1px solid var(--line)}
.hl .facts div{padding:9px 10px 9px 0;border-bottom:1px solid var(--line)}
.hl .facts div:nth-child(odd){padding-right:12px;border-right:1px solid var(--line)}
.hl .facts div:nth-child(even){padding-left:12px}
.hl .facts dt{font-size:12px;color:var(--ink-2)}
.hl .facts dd{margin:2px 0 0;font-size:15px;font-weight:700;color:var(--ink)}
.hl .facts dd.no{font-weight:500;color:var(--ink-2)}
.hl .facts dd small{display:block;margin-top:2px;font-size:12px;font-weight:400;color:var(--ink-2);line-height:1.5}
.hl .mets{margin-top:16px;border-top:2px solid var(--matcha-900)}
.hl .met{display:grid;grid-template-columns:28px 1fr;gap:10px;padding:12px 0;border-bottom:1px solid var(--line)}
.hl .ic{width:24px;height:24px;fill:none;stroke:var(--matcha-900);stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;margin-top:2px}
.hl .ml{margin:0;font-size:12.5px;color:var(--ink-2)}
.hl .mv{margin:2px 0 0;font-size:22px;font-weight:700;line-height:1.3;color:var(--ink);font-feature-settings:"palt"}
.hl .mv span{margin-left:2px;font-size:13px;font-weight:700}
.hl .met small,.hl .feat small{display:block;font-size:12px;font-weight:400;color:var(--ink-2);line-height:1.5}
.hl .scale{position:relative;height:10px;margin:8px 0 0;background:#E6E1D6}
.hl .scale .band{position:absolute;top:0;bottom:0;background:#8FA596}
.hl .scale .med{position:absolute;top:-4px;bottom:-4px;width:3px;margin-left:-1px;background:var(--matcha-900)}
.hl .scale .ref{position:absolute;top:-3px;bottom:-3px;width:0;border-left:1px dashed #7A6235}
.hl .ticks{position:relative;height:16px;margin-top:4px;font-size:10.5px;color:var(--ink-2)}
.hl .ticks span{position:absolute;transform:translateX(-50%);white-space:nowrap}
.hl .ticks span:nth-child(1){left:9.1%;transform:translateX(-2px);color:#7A6235}.hl .ticks span:nth-child(2){left:54.5%}.hl .ticks span:nth-child(3){right:0;left:auto;transform:none}
.hl .ticks.t3 span:nth-child(1){left:28.8%;transform:translateX(-50%);color:var(--ink-2)}.hl .ticks.t3 span:nth-child(2){left:57.5%}.hl .ticks.t3 span:nth-child(3){left:86.3%;right:auto;transform:translateX(-50%)}
.hl .days{display:grid;grid-template-columns:repeat(10,1fr);gap:3px;margin-top:8px}
.hl .days i{height:10px;background:#E6E1D6}.hl .days i.on{background:var(--matcha-900)}.hl .days i.mid{background:#8FA596}
.hl .bar{height:10px;margin-top:8px;background:#E6E1D6}.hl .bar span{display:block;height:100%;background:var(--matcha-900)}
.hl .feat{list-style:none;margin:0;padding:0}
.hl .feat li{display:grid;grid-template-columns:28px 8.6em 1fr;gap:0 10px;align-items:start;padding:10px 0;border-bottom:1px solid var(--line)}
.hl .feat .fl{font-size:13px;color:var(--ink-2);padding-top:3px}
.hl .feat .fv{font-size:14.5px;font-weight:700;color:var(--ink);padding-top:2px}
.hl .feat li.off .ic{stroke:#B5AEA0}.hl .feat li.off .fv{font-weight:400;color:var(--ink-2)}
.hl .more{margin-top:12px;border-bottom:1px solid var(--line)}
.hl .more summary{min-height:44px;display:flex;align-items:center;justify-content:space-between;font-size:14px;font-weight:700;color:var(--matcha-900);cursor:pointer;list-style:none}
.hl .more summary::-webkit-details-marker{display:none}
.hl .more summary::after{content:"＋";font-weight:400}
.hl .more[open] summary::after{content:"－"}
.hl .more dl{display:grid;grid-template-columns:9.5em 1fr;margin:0 0 12px;font-size:13.5px;line-height:1.65}
.hl .more dt{padding:7px 8px 7px 0;color:var(--ink-2);border-top:1px solid var(--line)}
.hl .more dd{margin:0;padding:7px 0;border-top:1px solid var(--line);color:var(--ink)}
.hl .acts{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:14px}
.hl .acts a,.hl .acts span{display:flex;align-items:center;justify-content:center;min-height:46px;padding:0 10px;border:1px solid var(--matcha-900);border-radius:4px;font-size:14px;font-weight:700;color:var(--matcha-900);text-decoration:none;text-align:center;line-height:1.4}
.hl .acts a.navi{grid-column:1/-1;background:var(--matcha-900);color:#fff}
.hl .acts span{border-color:var(--line);color:var(--ink-2);font-weight:500;font-size:12.5px}
.hl .acts a::after{content:"↗";margin-left:6px;font-weight:400}
.hl .acts a.tel::after{content:none}
.hs-empty{max-width:880px;margin:20px auto 0;padding:0 20px;font-size:14px;color:var(--ink-2)}
.hs-note{max-width:880px;margin:28px auto 0;padding:0 20px 80px}
.hs-pub{margin-top:8px;padding-bottom:0}.hs-note h3{margin:20px 0 0;font-size:15px;font-weight:700;color:var(--ink)}
.hs-note h2{margin:32px 0 0;font-family:var(--serif);font-weight:600;font-size:18px;color:var(--matcha-900)}
.hs-note p,.hs-note li{font-size:14px;line-height:1.9;color:var(--ink-2)}
.hs-note ul{padding-left:1.2em}
.hs-note a{color:var(--matcha-900)}
@media (min-width:901px){
.hs-top{padding-top:48px}.hs-top p{text-align:center}
.hs-filter{grid-template-columns:1fr;max-width:760px}
.hs-fg{flex-wrap:nowrap}.hs-fg>span{flex:0 0 6em;margin-right:4px}
.hs-count{text-align:center}
.hl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 48px}
}
"""


def hospitals_page():
    from hospitals_data import HOSPITALS, CHECKED, TOKYO_MUTSU_DATE, SANGO_DATE
    items = []
    for h in HOSPITALS:
        kind = 'hospital' if h['kind'].startswith('病院') else 'clinic'
        town = h['addr'].replace('東京都世田谷区', '')
        acc = f'<span>{html.escape(h["access"])}</span>' if h.get('access') else '<span>アクセスは出産なび・公式サイトでご確認ください</span>'
        nicu = h.get('nicu') if kind == 'hospital' else None
        from hospitals_data import DETAIL, TOKYO_MUTSU, SANGO
        x = DETAIL[h['navi']]
        E = html.escape
        def cell(dt, dd, sub=None, no=False):
            s = f'<small>{E(sub)}</small>' if sub else ''
            return f'<div><dt>{dt}</dt><dd{" class=no" if no else ""}>{E(dd)}{s}</dd></div>'
        import math, re as _re
        def ico(p):
            return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'
        I = dict(
            yen='<circle cx="12" cy="12" r="9"/><path d="M8.5 7.5 12 12l3.5-4.5M12 12v5.5M9 12.5h6M9 15.2h6"/>',
            bed='<path d="M3 19V6M3 15h18v4M21 15v-3a3 3 0 0 0-3-3h-8v6"/><circle cx="6.5" cy="11.5" r="1.8"/>',
            baby='<circle cx="12" cy="8" r="3.2"/><path d="M6 20c0-4 2.7-6.5 6-6.5s6 2.5 6 6.5"/>',
            clock='<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
            pair='<circle cx="8" cy="8" r="2.6"/><circle cx="16" cy="8" r="2.6"/><path d="M3.5 19c0-3 2-5 4.5-5s4.5 2 4.5 5M11.5 19c0-3 2-5 4.5-5s4.5 2 4.5 5"/>',
            doc='<path d="M7 3h7l4 4v14H7z"/><path d="M10 13.5l2 2 4-4"/>',
            home='<path d="M4 11 12 4l8 7v9H4z"/><path d="M12 17.2s-3-1.8-3-3.6a1.6 1.6 0 0 1 3-.8 1.6 1.6 0 0 1 3 .8c0 1.8-3 3.6-3 3.6z"/>',
            door='<path d="M6 21V4h10v17M4 21h16"/><circle cx="13" cy="12.5" r=".9"/>')
        def man(s):
            return float(s.replace('万円', ''))
        lo, hi = [man(v) for v in x['cost'][1].split('〜')]
        med = man(x['cost'][0])
        S0, S1 = 40, 150
        pct = lambda v: max(0, min(100, (v - S0) / (S1 - S0) * 100))
        cost_vis = (f'<div class="scale" aria-hidden="true"><span class="band" style="left:{pct(lo):.1f}%;width:{pct(hi)-pct(lo):.1f}%"></span>'
                    f'<span class="med" style="left:{pct(med):.1f}%"></span><span class="ref" style="left:{pct(50):.1f}%"></span></div>'
                    f'<div class="ticks" aria-hidden="true"><span>出産育児一時金50万</span><span>100万</span><span>150万</span></div>')
        nums = [float(n) for n in _re.findall(r'\d+(?:\.\d+)?', x['stay'])]
        d1, d2 = (nums[0], nums[-1])
        day_vis = '<div class="days" aria-hidden="true">' + ''.join(
            f'<i class="{"on" if i <= d1 else "mid" if i <= d2 else ""}"></i>' for i in range(1, 11)) + '</div>'
        bn = [int(n) for n in _re.findall(r'\d+', (h.get('births') or '0').replace(',', ''))]
        bmid = sum(bn) / len(bn) if bn else 0
        bw = math.log10(max(bmid, 10)) / math.log10(3000) * 100
        birth_vis = f'<div class="bar" aria-hidden="true"><span style="width:{bw:.0f}%"></span></div><div class="ticks t3" aria-hidden="true"><span>10件</span><span>100件</span><span>1000件</span></div>'
        def met(icon, label, val, unit, vis, sub=''):
            s = f'<small>{E(sub)}</small>' if sub else ''
            return f'<div class="met">{ico(I[icon])}<div class="mt"><p class="ml">{label}</p><p class="mv">{E(val)}<span>{unit}</span></p>{s}{vis}</div></div>'
        metrics = (met('yen', '出産費用の総額（中央値）', x['cost'][0].replace('万円', ''), '万円', cost_vis, '半数が ' + x['cost'][1] + '・帯がその幅')
                   + met('bed', '入院日数の目安', x['stay'].replace('日', '').replace('前後', ''), '日' + ('前後' if '前後' in x['stay'] else ''), day_vis)
                   + met('baby', '年間の経腟分娩', (h.get('births') or '—').replace('件', ''), '件', birth_vis))
        def feat(icon, label, val, sub='', on=True):
            s = f'<small>{E(sub)}</small>' if sub else ''
            return f'<li class="{"" if on else "off"}">{ico(I[icon])}<span class="fl">{label}</span><span class="fv">{E(val)}{s}</span></li>'
        if x['mutsu'] is None:
            mf = feat('clock', '無痛分娩', '記載なし', on=False)
        else:
            mf = feat('clock', '無痛分娩', '24時間対応' if x['mutsu'][0] else '対応（24時間ではない）', x['mutsu'][1] or '費用は施設のサイトで確認')
        tm = h['navi'] in TOKYO_MUTSU
        sg = h['navi'] in SANGO
        feats = ('<ul class="feat">' + mf
                 + feat('pair', '立ち会い出産', x['tachi'] if x['tachi'] != 'あり' else '可（範囲は施設に確認）')
                 + feat('doc', '都の無痛分娩費用助成', '対象（最大10万円）' if tm else '対象外', '' if tm else '都の一覧に掲載なし', on=tm)
                 + feat('home', '区の産後ケア（宿泊）', '利用できる' if sg else 'この施設ではなし', SANGO.get(h['navi'], ''), on=sg)
                 + feat('door', '個室の差額', x['room'] or '施設に確認', on=bool(x['room']))
                 + '</ul>')
        facts = metrics
        st = x['staff']
        rows = [('産科医師', st[0]), ('小児科医師', st[1]), ('助産師', st[2]),
                ('周産期センター指定', x['center'] or ('指定なし' if kind == 'clinic' else '—')),
                ('産科病床・NICU', f'{h.get("beds") or "—"}・{(nicu or "なし") if kind == "hospital" else "なし"}'),
                ('無痛分娩の進め方', (x.get('mutsu_style') or '—') + ('（JALA掲載あり）' if h['jala'] else '（JALA掲載なし）')),
                ('母子同室', 'あり' if x['boshi'] == '母子同室' else x['boshi']),
                ('里帰り出産の分娩予約', f'妊娠{x["sato"]}まで' if x['sato'] else '施設に確認'),
                ('妊婦健診14回の総額', (x['kenshin'] + '（区の助成を引く前）') if x['kenshin'] else '施設に確認'),
                ('産後2週間健診', x['w2']),
                ('入院費用の支払い', x['pay'] or '施設に確認'),
                ('駐車場', x['parking'])]
        if x.get('inhouse'):
            rows.insert(5, ('院内助産', 'あり'))
        more = '<details class="more"><summary>体制・健診・支払いなどを見る</summary><dl>' + ''.join(f'<dt>{a}</dt><dd>{E(b)}</dd>' for a, b in rows) + '</dl></details>'
        h24 = '1' if (x['mutsu'] and x['mutsu'][0]) else '0'
        web = (f'<a href="{h["web"]}" target="_blank" rel="noopener" aria-label="{html.escape(h["name"])}の公式サイト（新しいタブ）">公式サイト</a>' if h['web']
               else '<span>公式サイトは施設名で検索</span>')
        tel = f'<a class="tel" href="tel:{h["tel"].replace("-", "")}" aria-label="{html.escape(h["name"])}に電話する">電話 {h["tel"]}</a>'
        items.append(f'''<li data-kind="{kind}" data-jala="{'1' if h['jala'] else '0'}" data-h24="{h24}" data-tm="{'1' if h['navi'] in TOKYO_MUTSU else '0'}" data-sg="{'1' if h['navi'] in SANGO else '0'}">
<h2>{html.escape(h['name'])}</h2>
<p class="kind">{html.escape(h['kind'])}</p>
<p class="ad">世田谷区{html.escape(town)}{acc}</p>
<div class="mets">{facts}</div>
{feats}
{more}
<div class="acts"><a class="navi" href="https://birth-navi.mhlw.go.jp/facilities/{h['navi']}" target="_blank" rel="noopener" aria-label="{html.escape(h['name'])}の費用とサービスを出産なびで見る（新しいタブ）">費用・サービスを出産なびで見る</a>{web}{tel}</div>
</li>''')
    body = f'''<div class="crumbs"><a href="index.html">トップ</a> ／ 世田谷区で出産できる医療機関</div>
<div class="hs-top"><h1>世田谷区で出産できる<br>病院・産婦人科の一覧</h1>
<p>世田谷区内で分娩を扱っている医療機関を、厚生労働省「出産なび」の情報をもとに一覧にしました（{CHECKED}確認、{len(HOSPITALS)}施設）。出産費用の総額、無痛分娩の対応、立ち会い出産、入院日数、医師・助産師の人数などを、全施設同じ項目で並べています。</p></div>
<div class="hs-filter" role="group" aria-label="絞り込み">
<div class="hs-fg"><span>施設の種類</span><button type="button" aria-pressed="true" data-k="all">すべて</button><button type="button" aria-pressed="false" data-k="hospital">病院</button><button type="button" aria-pressed="false" data-k="clinic">診療所</button></div>
<div class="hs-fg"><span>無痛分娩</span><button type="button" class="chk" aria-pressed="false" id="f-jala">JALAの一覧に掲載あり</button><button type="button" class="chk" aria-pressed="false" id="f-h24">24時間対応</button><button type="button" class="chk" aria-pressed="false" id="f-tm">都の助成の対象</button></div>
<div class="hs-fg"><span>産後</span><button type="button" class="chk" aria-pressed="false" id="f-sg">区の産後ケア（宿泊）を実施</button></div>
</div>
<p class="hs-count" id="hs-count" aria-live="polite">{len(HOSPITALS)}施設を五十音順に表示しています</p>
<ul class="hl" id="hl">{''.join(items)}</ul>
<p class="hs-empty" id="hs-empty" hidden>条件に合う施設はありません。</p>
<div class="hs-note hs-pub">
<h2>この一覧と合わせて知っておきたい公的な支援</h2>
<h3>東京都の無痛分娩費用助成（最大10万円）</h3>
<p>東京都が公表する対象医療機関で、硬膜外麻酔などによる無痛分娩をした場合に、無痛分娩にかかった費用を最大10万円まで助成する制度です。都内の区市町村で妊娠届を出して母子健康手帳を受け取り、申請日まで都内に住んでいることが条件です。都外で母子健康手帳を受け取った後に転入した場合は対象になりません。個室料や食事代、保険が適用された費用は対象外です。申請は出産日の翌日から1年以内です。</p>
<p>上の一覧の「都の無痛分娩費用助成」は、東京都福祉局の「東京都無痛分娩費用助成事業の対象となる医療機関リスト（{TOKYO_MUTSU_DATE}時点）」に掲載があるかどうかを示しています。リストは随時更新されるため、出産する施設が対象かどうかは東京都福祉局のホームページで最新の一覧を確認してください。</p>
<h3>世田谷区の産後ケア（ショートステイ・デイケア・訪問）</h3>
<p>出産後4か月未満で、心身の不調や育児の不安があり、家族などから十分な支援を受けられない区民が利用できる区の事業です。家族と同居していても、事情により支援を受けられなければ対象になります。区の公式LINEで利用登録と申し込みをします。料金は住民税課税世帯の場合、ショートステイが1泊2日9,000円（以後1日4,500円）、デイケアが1日3,000円、訪問が1回2,000円です（非課税世帯などは減免あり）。</p>
<p>ショートステイ（宿泊）は、区立産後ケアセンター（桜新町）と、上の一覧のうち「区の産後ケア（宿泊）」が「利用できる」となっている施設で利用できます。デイケア（日帰り）は区立産後ケアセンターとママズルーム（下馬）です（{SANGO_DATE}更新の区ホームページによる）。</p>
<p><a href="https://www.city.setagaya.lg.jp/03648/1213.html" target="_blank" rel="noopener">世田谷区「【産後ケア事業】産後のお母さんを応援します」</a></p>
</div>
<div class="hs-note">
<h2>掲載方針</h2>
<p>このページは、世田谷区内で出産を考えている方とそのご家族のために、GENOMIX合同会社が公的機関の公表情報をもとに作成しています。掲載の対象は、厚生労働省「出産なび」で世田谷区内の出産施設として掲載されている病院・診療所です（出張専門の助産師は除いています）。並びは五十音順で、評価や順位を表すものではありません。</p>
<p>当社は、掲載している医療機関から掲載料や紹介料を受け取っていません。特定の医療機関の受診をすすめるものではありません。</p>
<h2>情報の見方</h2>
<ul>
<li>各施設の帯グラフは、全施設で同じ目盛りにそろえています。出産費用は40万〜150万円の目盛りで、濃い縦線が中央値、帯が半数の分娩が収まる幅、点線が出産育児一時金（50万円）の位置です。入院日数は1マス1日（濃い色が最短、薄い色が最長までの幅）、年間の経腟分娩は件数の差が大きいため10倍ごとに等間隔の目盛りにしています。</li>
<li>「出産費用の総額」は、出産なびが2025年10月〜2026年3月の出産育児一時金（直接支払制度）の請求データから算出した値です。保険診療を行った分娩は含みません。入院料・分娩料・室料差額・産科医療補償制度の掛金・お祝い膳などを含む総額で、中央値と、半数の分娩が収まる幅を示しています。出産育児一時金（50万円）を差し引く前の金額です。無痛分娩の費用や個室の利用で金額は大きく変わるため、施設どうしの単純な比較には向きません。</li>
<li>「無痛分娩」「立ち会い出産」「入院日数の目安」「個室の差額」「医師・助産師の人数」「里帰り出産の分娩予約」「妊婦健診14回の総額」などは、出産なびに各施設が登録した内容です（多くは2026年10月更新）。医師・助産師の人数は常勤換算のため小数になることがあります。「里帰り出産の分娩予約」は、里帰り出産を希望する人の予約期限として登録された週数です。</li>
<li>「無痛分娩（JALA掲載）」は、無痛分娩関係学会・団体連絡協議会（JALA）の「無痛分娩 世田谷区 一覧」への掲載の有無です。実施の条件や対応時間は施設によって違います。</li>
<li>「都の無痛分娩費用助成」と「区の産後ケア（宿泊）」は、それぞれ東京都福祉局と世田谷区が公表している情報をもとにしています。助成や区の事業の対象であることは、医療の内容や安全性を保証するものではありません。</li>
<li>「年間の経腟分娩」「産科病床」「NICU」、アクセス、電話番号も、出産なびに掲載された値です。分娩件数は区分で示された直近の実績で、施設によって集計の時点が異なります。件数の多い少ないは医療の質を表すものではありません。NICUは病院のみ表示しています。</li>
<li>一部の施設は、公式サイトのリンクに関する規定に配慮し、公式サイトへのリンクを載せていません。</li>
<li>分娩の受け入れ状況、費用、診療内容は変わることがあります。最新の情報は各医療機関に直接ご確認ください。出産方法や医療機関の選び方は、担当の医師にご相談ください。</li>
</ul>
<h2>出典</h2>
<ul>
<li><a href="https://birth-navi.mhlw.go.jp/" target="_blank" rel="noopener">厚生労働省「出産なび」</a>（世田谷区・出産施設の検索結果と各施設のページ、{CHECKED}確認）</li>
<li><a href="https://www.jalasite.org/area/3_13_13112_0" target="_blank" rel="noopener">無痛分娩関係学会・団体連絡協議会（JALA）「無痛分娩 世田谷区 一覧」</a>（{CHECKED}確認）</li>
<li><a href="https://www.fukushi.metro.tokyo.lg.jp/" target="_blank" rel="noopener">東京都福祉局</a>「東京都無痛分娩費用助成事業の対象となる医療機関リスト（{TOKYO_MUTSU_DATE}時点）」「無痛分娩費用の助成」（福祉局トップページから検索）</li>
<li><a href="https://www.city.setagaya.lg.jp/03648/1213.html" target="_blank" rel="noopener">世田谷区「【産後ケア事業】産後のお母さんを応援します」</a>（{SANGO_DATE}更新）</li>
</ul>
<p>掲載内容の訂正をご希望の医療機関の方は、<a href="info.html#contact">お問い合わせフォーム</a>からご連絡ください。</p>
<p>あわせて読みたい：<a href="column-mutsu-bunben.html">無痛分娩を選ぶなら何週までに何を決めるか</a> ／ <a href="column-birth-money-setagaya.html">出産でもらえるお金の一覧</a></p>
</div>
<script>
(function(){{var kb=document.querySelectorAll('.hs-fg button[data-k]'),jb=document.getElementById('f-jala'),hb=document.getElementById('f-h24'),h=false,tb=document.getElementById('f-tm'),t=false,sb=document.getElementById('f-sg'),s=false,ls=document.querySelectorAll('#hl>li'),c=document.getElementById('hs-count'),e=document.getElementById('hs-empty'),k='all',j=false;
function run(){{var n=0;ls.forEach(function(l){{var ok=(k==='all'||l.dataset.kind===k)&&(!j||l.dataset.jala==='1')&&(!h||l.dataset.h24==='1')&&(!t||l.dataset.tm==='1')&&(!s||l.dataset.sg==='1');l.hidden=!ok;if(ok)n++}});
c.textContent=n+'施設を五十音順に表示しています';e.hidden=n>0}}
kb.forEach(function(b){{b.addEventListener('click',function(){{k=b.dataset.k;kb.forEach(function(x){{x.setAttribute('aria-pressed',x===b?'true':'false')}});run()}})}});
jb.addEventListener('click',function(){{j=!j;jb.setAttribute('aria-pressed',j?'true':'false');run()}});hb.addEventListener('click',function(){{h=!h;hb.setAttribute('aria-pressed',h?'true':'false');run()}});tb.addEventListener('click',function(){{t=!t;tb.setAttribute('aria-pressed',t?'true':'false');run()}});sb.addEventListener('click',function(){{s=!s;sb.setAttribute('aria-pressed',s?'true':'false');run()}});}})();
</script>'''
    return sub_page('世田谷区で出産できる病院・産婦人科の一覧', '世田谷区内で分娩を扱う医療機関の一覧', body, HOSP_CSS)


def hospital_page():
    return ('<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>移動しました</title><meta name="robots" content="noindex">'
            '<link rel="canonical" href="https://bpi.genomix.co.jp/hospitals"><meta http-equiv="refresh" content="0; url=hospitals.html">'
            '</head><body><p><a href="hospitals.html">世田谷区で出産できる病院・産婦人科の一覧へ</a></p></body></html>')


def info_page():
    # 2026-12-21: 生成コードを失ったため、現在の info.html をそのまま使う（編集は info.html を直接）
    return open('info.html', encoding='utf-8').read()

def notfound_page():
    return sub_page('ページが見つかりません', 'お探しのページは見つかりませんでした。BirthPrep Intelligence のトップページから、もう一度お探しください。', '<div class="wrap" style="max-width:640px;padding:80px 20px 96px;text-align:center"><h1 style="font-family:var(--serif);font-size:24px;color:var(--matcha-900)">ページが見つかりません</h1><p>お探しのページは、移動したか削除された可能性があります。</p><p style="margin-top:32px"><a href="/">トップへ戻る</a></p></div>').replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)

def thanks_page():
    return sub_page('送信しました', 'お問い合わせを受け付けました', '<div class="wrap" style="max-width:640px;padding:80px 20px 96px;text-align:center"><h1 style="font-family:var(--serif);font-size:24px;color:var(--matcha-900)">送信しました</h1><p>お問い合わせありがとうございます。内容を確認のうえ、担当者からメールでご連絡します。</p><p style="margin-top:32px"><a href="./">トップへ戻る</a></p></div>').replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)

def legal_app_page():
    from legal_app import LEGAL_CSS, LEGAL_BODY
    return sub_page('ブラウザ版 利用規約・プライバシーポリシー', 'BirthPrep Intelligence ブラウザ版アプリの利用規約とプライバシーポリシー。お預かりする情報、利用目的、安全管理、削除の方法。', LEGAL_BODY, LEGAL_CSS).replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)

from planner import planner_page
open('junbi.html', 'w').write(planner_page(sub_page))
for name, fn in [('legal-app.html', legal_app_page), ('404.html', notfound_page), ('thanks.html', thanks_page), ('columns.html', columns_page), ('column.html', column_redirect), ('hospitals.html', hospitals_page), ('hospital.html', hospital_page), ('info.html', info_page)]:
    open(name, 'w').write(fn())
for a in ARTICLES:
    open(a['slug'] + '.html', 'w').write(article_page(a))

# ---------------- index patches ----------------
s = open('index.html').read()
if 'css/site.css' not in s:
    s = s.replace('<style>', '<link rel="stylesheet" href="css/site.css?v=20261221d">\n<style>', 1)
s = re.sub(r'<header class="hdr">.*?</header>', f'''<header class="hdr">
  <a href="./" aria-label="BirthPrep Intelligence トップ"><img class="logo-dark" src="img/logo-green.svg" alt="BirthPrep Intelligence" width="186" height="60"><img class="logo-light" src="img/logo-white.svg" alt="" width="186" height="60" style="display:none"></a>
  <div class="hdr-actions">{menu_btn()}</div>
</header>''', s, count=1, flags=re.S)
s = re.sub(r'<div class="drawer" id="drawer".*?</div></div>', drawer(), s, count=1, flags=re.S)
# columns + hospitals sections
col_cards = ''.join(col_card(ARTICLES[k]) for k in (0, 2, 4, 6, 8, 10, 3, 7))
extra = f'''
<section class="hospbanner" id="hospitals">
  <a class="hb" href="hospitals.html">
    <span class="hb-t">世田谷区で出産できる病院</span>
    <span class="hb-s">分娩を扱う医療機関の一覧と、公的情報へのリンク</span>
    <span class="hb-go" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>
  </a>
</section>

<section class="columns" id="column">
  <div class="wrap">
    <h2 class="sec-title"><span class="nb">コラム</span></h2>
    <p class="sec-lead">妊娠・出産の「暗黙知」を、仕事の言葉で。</p>
  </div>
  <div class="crow">{col_cards}</div>
  <div class="cmore"><a href="columns.html">コラムをすべて見る</a></div>
</section>
'''
s = re.sub(r'\n<section class="hospbanner".*?</section>\n\n<section class="columns".*?</section>\n', '', s, flags=re.S)
s = re.sub(r'\n<footer class="ft">.*?</footer>', '', s, flags=re.S)
idx = s.index('<script', s.index('<section class="start"'))
s = s[:idx] + extra + '\n' + footer() + '\n' + s[idx:]
if 'js/site.js' not in s: s = s.replace('<script>', '<script src="js/site.js"></script>\n<script>', 1)
s = s.replace('\n<script src="js/site.js"></script>\n<script src="js/site.js"></script>', '\n<script src="js/site.js"></script>')
CSS = '''
/* hospitals banner + columns (index) */
.hospbanner{padding:0 14px 40px;background:var(--ivory)}
.hb{position:relative;display:block;max-width:1120px;margin:0 auto;padding:30px 26px 30px;border-radius:20px;text-decoration:none;color:var(--ivory);overflow:hidden;background:var(--matcha-900)}
.hb-eye{display:block;font-family:var(--serif);font-size:13px;letter-spacing:.28em;color:var(--gold-l)}
.hb-t{display:block;margin-top:8px;font-family:var(--serif);font-weight:600;font-size:23px;line-height:1.5}
.hb-s{display:block;margin-top:8px;font-size:13px;color:#DAD7CD;padding-right:56px}
.hb-go{position:absolute;right:22px;bottom:26px;width:46px;height:46px;border-radius:50%;border:1px solid var(--gold-l);display:flex;align-items:center;justify-content:center;color:var(--ivory)}
.columns{padding:56px 0 96px;background:var(--ivory)}
.crow{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-inline:22px;padding:30px 22px 8px;scrollbar-width:none}
.crow::-webkit-scrollbar{display:none}
.crow .ccard{flex:0 0 76%;max-width:320px;scroll-snap-align:start;text-decoration:none;color:var(--ink)}
.ccard img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:8px}
.ccat{display:inline-block;margin-top:12px;font-size:11.5px;font-weight:700;letter-spacing:.08em;color:#7A6235}
.ct{display:block;margin-top:4px;font-family:var(--serif);font-weight:600;font-size:16px;line-height:1.6;color:var(--matcha-900)}
.cm{display:block;margin-top:6px;font-size:12px;color:var(--ink-2)}
.cmore{margin-top:26px;text-align:center}
.cmore a{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 30px;border:1px solid var(--matcha);border-radius:4px;color:var(--matcha-900);text-decoration:none;font-weight:700;font-size:14px;letter-spacing:.06em}
@media (min-width:901px){
  .hospbanner{padding:0 40px 96px}.hb{display:grid;grid-template-columns:auto auto;justify-content:center;align-items:center;column-gap:48px;width:fit-content;max-width:860px;padding:40px 64px;border-radius:16px;transition:background .2s}.hb:hover{background:var(--matcha)}.hb-t{grid-column:1;margin-top:0;font-size:28px}.hb-t br{display:none}.hb-s{grid-column:1;font-size:14px;padding-right:0}.hb-go{grid-column:2;grid-row:1/3;position:static;transform:none;width:56px;height:56px}
  .columns{padding:80px 0 140px}
  .crow{gap:28px;padding:48px max(40px,calc((100% - 1040px)/2)) 8px;scroll-padding-inline:max(40px,calc((100% - 1040px)/2))}.crow .ccard{flex:0 0 300px}
  .hdr .menu-btn{width:48px;height:48px}
}
'''
if '/* hospitals banner + columns (index) */' in s:
    a = s.index('/* hospitals banner + columns (index) */')
    b = s.index('\n}\n', s.index('.hdr .menu-btn{width:48px;height:48px}', a)) + 3
    s = s[:a] + CSS.strip('\n') + '\n' + s[b:]
else:
    s = s.replace('</style>', CSS + '</style>', 1)
open('index.html', 'w').write(s)
print('done')
