# Builds sub pages and the shared header / drawer / footer. Run: python3 gen_pages.py
import os
from faq_data import FAQ
import re, html

FONTS = '<link rel="preload" href="css/serif.woff2?v=20261224b" as="font" type="font/woff2" crossorigin><link rel="preload" href="css/sans-400.woff2?v=20261224b" as="font" type="font/woff2" crossorigin>'
import navdata
MENU = [('index.html', 'トップ', ''), ('tokyo/setagaya.html', '世田谷区ガイド', ''), ('hospitals.html', '病院検索（世田谷区）', ''),
        ('junbi.html', '準備カレンダー', ''), ('junbihin.html', '出産準備品リスト', ''), ('columns.html', 'コラム', ''),
        ('index.html#features', 'サービス詳細', ''), ('index.html#ai', 'AIに任せる', ''), ('index.html#start', 'はじめ方', ''),
        ('info.html#faq', 'よくある質問', ''), ('info.html#contact', 'お問い合わせ', ''), ('sitemap.html', 'サイトマップ', '')]
SUB = [('info.html#company', '運営会社'), ('info.html#privacy', 'プライバシーポリシー'), ('info.html#medical', '医療に関するご注意')]
APP = 'https://claude.ai/artifact/Xg6tZXiMjMor8o7eTMJEdc'

def drawer():
    nav = ''.join(navdata.drawer_group() if t == '世田谷区ガイド' else f'<a href="{h}">{t}</a>' for h, t, e in MENU)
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

def sub_page(title, desc, body, extra_css='', cur=None, up=None):
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}｜BirthPrep Intelligence</title><meta name="description" content="{desc}"><meta name="theme-color" content="#F5F3EC">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" sizes="180x180" href="/icon/apple-touch-icon.png">
<link rel="manifest" href="/icon/manifest.json">
<meta name="apple-mobile-web-app-title" content="BPI">{FONTS}<link rel="stylesheet" href="css/site.css?v=20261224b">
<style>*{{box-sizing:border-box}}html{{-webkit-text-size-adjust:100%}}body{{margin:0;font-family:var(--sans);color:var(--ink);background:var(--ivory);line-height:1.8;-webkit-font-smoothing:antialiased;word-break:auto-phrase;line-break:strict}}img{{display:block;max-width:100%;height:auto}}a{{color:var(--matcha)}}.wrap{{max-width:1120px;margin:0 auto;padding:0 20px}}{extra_css}</style></head>
<body>
<header class="sub-hdr hdr"><a href="index.html" aria-label="トップへ"><img class="logo-dark" src="img/logo-green.svg" alt="BirthPrep Intelligence" width="186" height="60"><img class="logo-light" src="img/logo-white.svg" alt="" width="186" height="60" style="display:none"></a><nav class="hn" aria-label="主なページ"><a href="tokyo/setagaya.html">世田谷区ガイド</a><a href="hospitals.html">病院検索</a><a href="junbi.html">準備カレンダー</a><a href="columns.html">コラム</a><a href="sitemap.html">サイトマップ</a></nav>{menu_btn()}</header>
{drawer()}
<main>{body}</main>
{footer()}
{navdata.bar(cur, up)}
<script src="js/site.js"></script><script src="js/guide.js?v=20261224b" defer></script>
</body></html>'''

# ---------------- columns ----------------
CATS = [('prep', '準備・段取り'), ('money', 'お金・手続き'), ('ken', '健診・病院'), ('work', '仕事と育休'), ('partner', 'パートナー'), ('ai', 'AI活用')]
CATN = dict(CATS)
from articles import ARTICLES, R as REFS
ART = {x['slug']: x for x in ARTICLES}
DATE = '2026.12.22'


def col_card(a, i=0):
    return (f'<a class="ccard" href="{a["slug"]}.html" data-cat="{a["cat"]}"><img src="img/{a["img"]}?v=2" alt="" width="640" height="360" loading="lazy">'
            f'<span class="ccat">{CATN[a["cat"]]}</span><span class="ct">{html.escape(a["h1"])}</span>'
            f'<span class="cm">{DATE} ・ {a["min"]}分で読める</span></a>')



COL_CSS = '''
.tabs{position:sticky;top:57px;z-index:20;display:flex;gap:8px;overflow-x:auto;padding:12px 20px;background:var(--ivory);scrollbar-width:none;border-bottom:1px solid var(--line)}
.tabs::-webkit-scrollbar{display:none}
.tabs button{flex:0 0 auto;min-height:38px;padding:0 16px;border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--ink);font:500 13.5px var(--sans);cursor:pointer}
.tabs button[aria-pressed=true]{background:var(--matcha-900);border-color:var(--matcha-900);color:#fff}
.cgrid{display:grid;grid-template-columns:minmax(0,1fr);gap:22px;padding:24px 20px 72px}
.ccard{display:block;text-decoration:none;color:var(--ink)}
.ccard{display:flex;flex-direction:column;overflow:hidden;background:#fff;border:1px solid #D3DACF;border-radius:8px;transition:border-color .2s}.ccard:hover{border-color:var(--matcha-900)}.ccard:hover .ct{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.ccard img{width:100%;aspect-ratio:16/9;object-fit:cover;border-bottom:1px solid #D3DACF}
.ccat{display:block;margin:14px 16px 0;font-size:11.5px;font-weight:700;letter-spacing:.08em;color:#7A6235}
.ct{text-wrap:pretty;display:block;margin:4px 16px 0;font-family:var(--serif);font-weight:600;font-size:17px;line-height:1.6;color:var(--matcha-900)}
.cm{display:block;margin:auto 16px 0;padding:10px 0 16px;font-size:12px;color:var(--ink-2)}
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
.art .key{font-weight:700;color:var(--ink)}
.art h2{scroll-margin-top:72px}
.ovl{list-style:none;margin:0;padding:0}
.ovl li{position:relative;display:grid;grid-template-columns:40px 1fr;gap:0 14px;padding:12px 0 14px}
.ovl li+li{border-top:1px solid #E1DED4}
.ovl li+li::before{content:"";position:absolute;left:14px;top:-7px;width:12px;height:12px;border-right:1.5px solid var(--matcha-900);border-bottom:1.5px solid var(--matcha-900);transform:rotate(45deg);background:var(--ivory);clip-path:polygon(100% 0,100% 100%,0 100%)}
.ovl.flat li+li::before{content:none}
.ovl svg{grid-row:1/3;width:40px;height:40px;fill:none;stroke:var(--matcha-900);stroke-width:1.2;stroke-linecap:round;stroke-linejoin:round}
.ovl b{font-family:var(--serif);font-weight:600;font-size:16px;line-height:1.6;color:var(--matcha-900)}
.ovl span{font-size:13.5px;line-height:1.75;color:var(--ink)}
.toc{margin:32px 0 0;padding:16px 18px 18px;background:#ECEEE8}
.toc p{margin:0;font-family:var(--serif);font-weight:600;font-size:15px;line-height:1.6;color:var(--ink)}
.toc ol{margin:6px 0 0;padding:0;list-style:none}
.toc a{display:block;padding:7px 0;font-size:14.5px;line-height:1.65;text-decoration:none;border-bottom:1px solid #D9DCD3}.toc li:last-child a{border-bottom:0;padding-bottom:0}
.toc a:hover{text-decoration:underline}
.nx{margin:56px 0 0}.art .nx a{color:#fff;display:block;padding:18px 44px 18px 18px;position:relative;background:var(--matcha-900);color:#fff;text-decoration:none;border-radius:6px}
.art .nx a::after{content:"→";position:absolute;right:16px;top:50%;transform:translateY(-50%);font-size:18px}
.nx b{display:block;font-family:var(--serif);font-weight:600;font-size:17px;line-height:1.6}.nx span{display:block;margin-top:4px;font-size:13px;line-height:1.75;color:#DDE6DE}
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
.kpi.plain li::before{left:4px;top:21px;width:6px;height:6px;border:0;background:var(--matcha-900)}.kpi.plain li{padding-left:20px}
.kpi:not(.plain):not(.nomust) li:first-child::after{content:"必須";margin-left:10px;font-family:var(--serif);font-size:12px;color:#806B3E}
@media (min-width:600px){
.ovl{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.ovl li{display:block;padding:2px 14px 4px;text-align:center}.ovl li+li{border-top:0;border-left:1px solid #D9D6CC}
.ovl li+li::before{left:-7px;top:24px;transform:rotate(-45deg)}
.ovl svg{width:52px;height:52px;margin:0 auto 6px}.ovl b{display:block;font-size:15.5px}.ovl span{display:block;margin-top:4px;font-size:13px;text-align:left}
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
.wl{max-width:720px;margin:48px auto 0;padding-top:20px;border-top:1px solid var(--line)}.wl p{margin:0;display:flex;flex-wrap:wrap;justify-content:center;gap:6px 22px;font-size:14.5px;line-height:2.1}.wl a{color:var(--matcha-900)}
.arel .back{text-align:center;margin-top:36px}
.arel .back a{display:inline-flex;align-items:center;min-height:50px;padding:0 30px;border:1px solid var(--matcha);border-radius:4px;color:var(--matcha-900);text-decoration:none;font-weight:700;font-size:14px}
.ccard{display:block;text-decoration:none;color:var(--ink)}
.ccard{display:flex;flex-direction:column;overflow:hidden;background:#fff;border:1px solid #D3DACF;border-radius:8px;transition:border-color .2s}.ccard:hover{border-color:var(--matcha-900)}.ccard:hover .ct{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.ccard img{width:100%;aspect-ratio:16/9;object-fit:cover;border-bottom:1px solid #D3DACF}
.ccat{display:block;margin:14px 16px 0;font-size:11.5px;font-weight:700;letter-spacing:.08em;color:#7A6235}
.ct{text-wrap:pretty;display:block;margin:4px 16px 0;font-family:var(--serif);font-weight:600;font-size:17px;line-height:1.6;color:var(--matcha-900)}
.cm{display:block;margin:auto 16px 0;padding:10px 0 16px;font-size:12px;color:var(--ink-2)}
.ccard[hidden]{display:none}
@media (min-width:700px){.arel-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (min-width:901px){.art{padding-top:28px}.art p{font-size:17px}.art .lead{font-size:21px}.art h2{font-size:25px}}
'''

def overview(slug):
    from column_overview import I, O
    t, steps, cap = O[slug]
    li = ''.join(f'<li><svg viewBox="0 0 24 24" aria-hidden="true">{I[k]}</svg><b>{html.escape(h)}</b><span>{html.escape(x)}</span></li>' for k, h, x in steps)
    return f'<figure class="fig ov"><p class="fig-t">{html.escape(t)}</p><ol class="ovl{' flat' if slug in ('column-birth-money-setagaya', 'column-papa-ikukyu') else ''}">{li}</ol><figcaption>{html.escape(cap)}</figcaption></figure>'


def enrich(text, slug):
    """本文に、1枚の図・目次・見出しの行き先を足し、各見出しの最初の一文（答え）を太字にする"""
    import re
    n = [0]; toc = []
    def h2(m):
        n[0] += 1; toc.append((n[0], re.sub('<[^>]+>', '', m[1]))); return f'<h2 id="s{n[0]}">{m[1]}</h2>'
    text = re.sub(r'<h2>(.*?)</h2>', h2, text)
    def key(m):
        body = m[3]; k = re.match(r'(?:[^。<]|<a [^>]*>[^<]*</a>)+。', body)
        if not k or len(k[0]) > 90 or re.search('次の|このとおり', k[0]): return m[0]
        return m[1] + m[2] + '<p><strong class="key">' + k[0] + '</strong>' + body[k.end():] + '</p>'
    text = re.sub(r'(<h[23][^>]*>.*?</h[23]>)(\s*)<p>(.*?)</p>', key, text, flags=re.S)
    def kpi(m):  # 「必須」の印は今週の目標だけ。症状や禁止事項の一覧はチェック欄にしない
        head = re.sub('<[^>]+>', '', re.findall(r'<h2[^>]*>(.*?)</h2>', text[:m.start()])[-1])
        return m[0] if '目標' in head else m[0].replace('class="kpi"', 'class="kpi plain"' if re.search('受診|いけない', head) else 'class="kpi nomust"')
    text = re.sub(r'<ul class="kpi">', kpi, text)
    nav = '<nav class="toc" aria-label="目次"><p>目次</p><ol>' + ''.join(f'<li><a href="#s{i}">{t}</a></li>' for i, t in toc) + '<li><a href="#faq">よくある質問</a></li></ol></nav>'
    return re.sub(r'(<p class="lead">.*?</p>)', lambda m: m[1] + '\n' + overview(slug) + '\n' + nav, text, count=1, flags=re.S)


NEXT = {'ken': ('hospitals.html', '世田谷区の産婦人科を、地図と特徴で見比べる', '無痛分娩の24時間対応、全室個室、産後ケア入院など、10の項目を同じ基準でまとめています。'),
        'any': ('junbi.html', '予定日を入れて、締切を日付で見る', '妊娠届、病院の予約、育休の申出、出生届、児童手当まで。世田谷区の制度に合わせて並べます。')}


# 2026-12-19〜 マイナポータルの電子申請が停止中。復旧したら MYNA_STOP = False にして作り直す（アプリは src/app/build_web.py の MYNA_STOP）
MYNA_STOP = True
MYNA_SLUGS = {'column-ninshin-todoke-otto': '妊娠届のオンライン提出はできません。急ぐ場合は窓口で届け出てください。', 'column-otto-dairi-setagaya': 'マイナポータルからの児童手当・医療証・出産費助成の申請はできません。急ぐ場合は窓口か郵送で出してください。',
              'column-first-week': '妊娠届のオンライン提出はできません。急ぐ場合は窓口で届け出てください。', 'column-birth-money-setagaya': 'マイナポータルからの児童手当・出産費助成の申請はできません。急ぐ場合は窓口か郵送で出してください。',
              'column-ai-form-agent': 'マイナポータルを使う申請は、いまは窓口か郵送で出してください。', 'column-ai-paperwork': 'マイナポータルを使う申請は、いまは窓口か郵送で出してください。'}
MYNA_CSS = '.wd-no{margin:24px 0 0;padding:14px 16px;border-left:3px solid #806B3E;background:#F1ECDF}.art .wd-no p{margin:0;font-size:14px;line-height:1.85}'


def myna(slug):
    if not (MYNA_STOP and slug in MYNA_SLUGS): return ''
    return f'<aside class="wd-no" aria-label="お知らせ"><p><strong>マイナポータルの電子申請が止まっています（2026年12月23日時点）。</strong>{MYNA_SLUGS[slug]}<a href="https://myna.go.jp/html/info/index.html" target="_blank" rel="noopener">復旧の状況（マイナポータル）</a></p></aside>'


def article_page(a):
    here = os.path.dirname(os.path.abspath(__file__))
    text = open(os.path.join(here, '..', 'content', a['slug'] + '.html'), encoding='utf-8').read()
    text = enrich(text, a['slug'])
    faq = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(x)}</p></details>' for q, x in a['faq'])
    refs = ''.join(f'<li><a href="{REFS[k][1]}" target="_blank" rel="noopener">{html.escape(REFS[k][0])}</a></li>' for k in a['refs'])
    rel = ''.join(col_card(ART[s]) for s in a['rel'])
    cat = CATN[a['cat']]
    nh, nt, nd = NEXT['ken' if a['cat'] == 'ken' or a['slug'] == 'column-first-week' else 'any']
    nx = f'<aside class="nx"><a href="{nh}"><b>{nt}</b><span>{nd}</span></a></aside>'
    body = (f'<div class="crumbs" style="max-width:680px"><a href="index.html">トップ</a> ／ <a href="columns.html">コラム</a> ／ <a href="columns.html?cat={a["cat"]}">{cat}</a></div>\n'
            f'<article class="art">\n<span class="acat">{cat}</span>\n<h1>{html.escape(a["h1"])}</h1>\n'
            f'<p class="ameta"><time datetime="{DATE.replace('.', '-')}">{DATE}</time> 更新 ・ {a["min"]}分で読める ・ BPI編集部</p>\n'
            f'<img class="ahero" src="img/{a["img"]}?v=2" alt="{html.escape(a["alt"])}" width="1280" height="720" fetchpriority="high">\n{myna(a["slug"])}{text}\n'
            f'{nx}\n<section class="afaq"><h2 id="faq">よくある質問</h2>{faq}</section>\n'
            f'<section class="arefs"><h2>参考にした資料</h2><ul>{refs}</ul>'
            '<p class="note">この記事は2026年12月22日時点の公的な情報をもとに、BPI編集部（GENOMIX合同会社）が作成しました。制度の内容や金額は変わることがあります。手続きの前に必ず各機関の最新の案内を確認してください。医療に関する判断は、医師・助産師にご相談ください。</p></section>\n'
            f'</article>\n<section class="arel"><h2>関連する記事</h2><div class="arel-grid">{rel}</div><div class="wl"><h2>世田谷区にお住まいの方へ</h2>{navdata.OPEN}</div><p class="back" style="margin-top:14px"><a href="columns.html">コラム一覧へ</a></p></section>')
    return sub_page(a['h1'], a['desc'], body, ART_CSS + (MYNA_CSS if myna(a['slug']) else ''), up='columns.html')


def column_redirect():
    return ('<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>移動しました</title><meta name="robots" content="noindex">'
            '<link rel="canonical" href="https://bpi.genomix.co.jp/column-first-week"><meta http-equiv="refresh" content="0; url=column-first-week.html">'
            '</head><body><p><a href="column-first-week.html">記事はこちらに移動しました</a></p></body></html>')

# ---------------- hospitals ----------------
def hospitals_page():
    from hospitals_data import CHECKED, TOKYO_MUTSU_DATE, SANGO_DATE
    from hospitals_extra import SITE_CHECKED
    import hosp_map, hosp_page
    hosp_map.build()
    notes = f'''<div class="hs-note hs-pub">
<h2>この一覧と合わせて知っておきたい公的な支援</h2>
<h3>東京都の無痛分娩費用助成（最大10万円）</h3>
<p>東京都が公表する対象医療機関で、硬膜外麻酔などによる無痛分娩をした場合に、無痛分娩にかかった費用を最大10万円まで助成する制度です。都内の区市町村で妊娠届を出して母子健康手帳を受け取り、申請日まで都内に住んでいることが条件です。都外で母子健康手帳を受け取った後に転入した場合は対象になりません。個室料や食事代、保険が適用された費用は対象外です。申請は出産日の翌日から1年以内です。</p>
<p>各施設の「都の無痛分娩費用助成」は、東京都福祉局の「東京都無痛分娩費用助成事業の対象となる医療機関リスト（{TOKYO_MUTSU_DATE}時点）」に掲載があるかどうかを示しています。リストは随時更新されるため、出産する施設が対象かどうかは東京都福祉局のホームページで最新の一覧を確認してください。</p>
<h3>世田谷区の産後ケア（ショートステイ・デイケア・訪問）</h3>
<p>出産後4か月未満で、心身の不調や育児の不安があり、家族などから十分な支援を受けられない区民が利用できる区の事業です。家族と同居していても、事情により支援を受けられなければ対象になります。区の公式LINEで利用登録と申し込みをします。料金は住民税課税世帯の場合、ショートステイが1泊2日9,000円（以後1日4,500円）、デイケアが1日3,000円、訪問が1回2,000円です（非課税世帯などは減免あり）。</p>
<p>ショートステイ（宿泊）は、区立産後ケアセンター（桜新町）と、各施設の情報で「区の産後ケア（宿泊）」が「利用できる」となっている施設で利用できます。デイケア（日帰り）は区立産後ケアセンターとママズルーム（下馬）です（{SANGO_DATE}更新の区ホームページによる）。</p>
<p><a href="https://www.city.setagaya.lg.jp/03648/1213.html" target="_blank" rel="noopener">世田谷区「【産後ケア事業】産後のお母さんを応援します」</a></p>
</div>
<div class="hs-note">
<h2>掲載方針</h2>
<p>このページは、世田谷区内で出産を考えている方とそのご家族のために、GENOMIX合同会社が公的機関の公表情報をもとに作成しています。掲載の対象は、厚生労働省「出産なび」で世田谷区内の出産施設として掲載されている病院・診療所です（出張専門の助産師は除いています）。並びは五十音順で、評価や順位を表すものではありません。</p>
<p>当社は、掲載している医療機関から掲載料や紹介料を受け取っていません。特定の医療機関の受診をすすめるものではありません。</p>
<h2>情報の見方</h2>
<ul>
<li>各施設の帯グラフは、全施設で同じ目盛りにそろえています。出産費用は40万〜150万円の目盛りで、濃い縦線が中央値、帯が半数の分娩が収まる幅、点線が出産育児一時金（50万円）の位置です。年間の経腟分娩は件数の差が大きいため10倍ごとに等間隔の目盛りにしています。</li>
<li>「出産費用の総額」は、出産なびが2025年10月〜2026年3月の出産育児一時金（直接支払制度）の請求データから算出した値です。保険診療を行った分娩は含みません。入院料・分娩料・室料差額・産科医療補償制度の掛金・お祝い膳などを含む総額で、中央値と、半数の分娩が収まる幅を示しています。出産育児一時金（50万円）を差し引く前の金額です。無痛分娩の費用や個室の利用で金額は大きく変わるため、施設どうしの単純な比較には向きません。</li>
<li>「無痛分娩」「立ち会い出産」「個室の差額」「医師・助産師の人数」「里帰り出産の分娩予約」「妊婦健診14回の総額」などは、出産なびに各施設が登録した内容です（多くは2026年10月更新）。医師・助産師の人数は常勤換算のため小数になることがあります。「里帰り出産の分娩予約」は、里帰り出産を希望する人の予約期限として登録された週数です。</li>
<li>「特徴」の10項目と、各施設の紹介文は、公式サイトの記載（{SITE_CHECKED}確認）と出産なびの登録内容をもとに、当社が同じ基準でまとめたものです。医療機関から依頼や原稿の提供は受けていません。色がついていない項目は、記載を確認できなかったもので、対応していないという意味ではありません。対象の部屋、時間帯、費用などの条件は施設に確認してください。「産後ケア入院」には、その施設で出産した方に限るものを含みます。</li>
<li>各施設の絵は、特徴をもとに描いたイメージイラストです。実際の建物・部屋・食事を写したものではありません。</li>
<li>地図の「車で約◯分」は、選んだ町の中心（または現在地）から施設までの直線距離を1.35倍し、時速18kmで走った場合の計算です。渋滞、信号、一方通行は含みません。</li>
<li>「JALAの無痛分娩施設一覧」は、無痛分娩関係学会・団体連絡協議会（JALA）の「無痛分娩 世田谷区 一覧」への掲載の有無です。実施の条件や対応時間は施設によって違います。</li>
<li>「都の無痛分娩費用助成」と「区の産後ケア（宿泊）」は、それぞれ東京都福祉局と世田谷区が公表している情報をもとにしています。助成や区の事業の対象であることは、医療の内容や安全性を保証するものではありません。</li>
<li>「年間の経腟分娩」「産科病床」「NICU」、アクセス、電話番号も、出産なびに掲載された値です。分娩件数は区分で示された直近の実績で、施設によって集計の時点が異なります。件数の多い少ないは医療の質を表すものではありません。NICUは病院のみ表示しています。</li>
<li>一部の施設は、公式サイトのリンクに関する規定に配慮し、公式サイトへのリンクを載せていません。</li>
<li>分娩の受け入れ状況、費用、診療内容は変わることがあります。最新の情報は各医療機関に直接ご確認ください。出産方法や医療機関の選び方は、担当の医師にご相談ください。</li>
</ul>
<h2>出典</h2>
<ul>
<li>各医療機関の公式サイト（{SITE_CHECKED}確認）</li>
<li>地図：<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">国土地理院「地理院タイル」</a>、区の境界：国土交通省「国土数値情報（行政区域データ）」を加工、町の位置：<a href="https://geolonia.github.io/japanese-addresses/" target="_blank" rel="noopener">Geolonia 住所データ</a>（CC BY 4.0）を加工</li>
<li><a href="https://birth-navi.mhlw.go.jp/" target="_blank" rel="noopener">厚生労働省「出産なび」</a>（世田谷区・出産施設の検索結果と各施設のページ、{CHECKED}確認）</li>
<li><a href="https://www.jalasite.org/area/3_13_13112_0" target="_blank" rel="noopener">無痛分娩関係学会・団体連絡協議会（JALA）「無痛分娩 世田谷区 一覧」</a>（{CHECKED}確認）</li>
<li><a href="https://www.fukushi.metro.tokyo.lg.jp/" target="_blank" rel="noopener">東京都福祉局</a>「東京都無痛分娩費用助成事業の対象となる医療機関リスト（{TOKYO_MUTSU_DATE}時点）」「無痛分娩費用の助成」（福祉局トップページから検索）</li>
<li><a href="https://www.city.setagaya.lg.jp/03648/1213.html" target="_blank" rel="noopener">世田谷区「【産後ケア事業】産後のお母さんを応援します」</a>（{SANGO_DATE}更新）</li>
</ul>
<p>掲載内容の訂正をご希望の医療機関の方は、<a href="info.html#contact">お問い合わせフォーム</a>からご連絡ください。</p>
<h2>あわせて読みたい</h2>
<p><a href="column-mutsu-bunben.html">無痛分娩を選ぶなら何週までに何を決めるか</a></p>
<h2>世田谷区ガイドの一覧</h2>
{navdata.OPEN}
</div>
'''
    return hosp_page.page(lambda *a: sub_page(*a, cur='@hosp'), notes)


def hospital_page():
    return ('<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>移動しました</title><meta name="robots" content="noindex">'
            '<link rel="canonical" href="https://bpi.genomix.co.jp/hospitals"><meta http-equiv="refresh" content="0; url=hospitals.html">'
            '</head><body><p><a href="hospitals.html">世田谷区で出産できる病院・産婦人科の一覧へ</a></p></body></html>')


INFO_CSS = r'''.pp h3,#privacy h3{margin:20px 0 6px;font-size:15px;color:var(--matcha-900)}#privacy ul{margin:0;padding-left:1.2em}#privacy p,#privacy li{font-size:14px;color:var(--ink-2)}.pp-date{margin-top:20px}.cform label{display:block;margin:0 0 16px}.cform span{display:block;margin-bottom:6px;font-size:14px;font-weight:700}.cform em{font-style:normal;margin-left:8px;font-size:11px;font-weight:500;color:#fff;background:var(--matcha);padding:1px 6px;border-radius:3px}.cform input,.cform select,.cform textarea{width:100%;padding:12px 14px;font:inherit;font-size:16px;color:var(--ink);background:#fff;border:1px solid #D9D6CC;border-radius:8px}.cform textarea{resize:vertical}.cform button{display:block;width:100%;margin-top:8px;padding:15px;font:inherit;font-weight:700;letter-spacing:.1em;color:#fff;background:var(--matcha-900);border:0;border-radius:999px;cursor:pointer}.cnote{margin:12px 0 0;font-size:12px;color:var(--ink-2)}.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}details{background:#fff;border-radius:10px;padding:14px 16px;margin-bottom:10px}summary{font-weight:700;cursor:pointer}details p{margin:10px 0 0;color:var(--ink-2)}'''

def info_page():
    from info_body import BODY
    faq = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in FAQ)
    return sub_page('よくある質問・お問い合わせ・運営会社', 'BirthPrep Intelligence のよくある質問、お問い合わせフォーム、運営会社、プライバシーポリシー', BODY.replace('@@FAQ@@', faq), INFO_CSS)

def notfound_page():
    return sub_page('ページが見つかりません', 'お探しのページは見つかりませんでした。BirthPrep Intelligence のトップページから、もう一度お探しください。', '<div class="wrap" style="max-width:640px;padding:80px 20px 96px;text-align:center"><h1 style="font-family:var(--serif);font-size:24px;color:var(--matcha-900)">ページが見つかりません</h1><p>お探しのページは、移動したか削除された可能性があります。</p><p style="margin-top:32px"><a href="/">トップへ戻る</a></p></div>').replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)

def thanks_page():
    return sub_page('送信しました', 'お問い合わせを受け付けました', '<div class="wrap" style="max-width:640px;padding:80px 20px 96px;text-align:center"><h1 style="font-family:var(--serif);font-size:24px;color:var(--matcha-900)">送信しました</h1><p>お問い合わせありがとうございます。内容を確認のうえ、担当者からメールでご連絡します。</p><p style="margin-top:32px"><a href="./">トップへ戻る</a></p></div>').replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)

def legal_app_page():
    from legal_app import LEGAL_CSS, LEGAL_BODY
    return sub_page('ブラウザ版 利用規約・プライバシーポリシー', 'BirthPrep Intelligence ブラウザ版アプリの利用規約とプライバシーポリシー。お預かりする情報、利用目的、安全管理、削除の方法。', LEGAL_BODY, LEGAL_CSS).replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)

# 区ごとのページ（docs/tokyo/<区>）。区を足すときは ward_<区>.py を作り、WARDS に加える
import importlib, ward_page
WARDS = ['ward_setagaya']
os.makedirs('tokyo', exist_ok=True)
for w in WARDS:
    W = importlib.import_module(w)
    open(f'tokyo/{W.SLUG}.html', 'w', encoding='utf-8').write(sub_page(f'{W.NAME}の妊娠・出産ガイド', '', ward_page.body(W), ART_CSS + ward_page.CSS, '@hub'))
    os.makedirs(f'tokyo/{W.SLUG}', exist_ok=True)
    for p in importlib.import_module(w + '_sub').PAGES:
        open(f'tokyo/{W.SLUG}/{p["slug"]}.html', 'w', encoding='utf-8').write(sub_page(re.sub('<.*?>', ' ', p['h1']), '', ward_page.sub(W, p), ART_CSS + ward_page.CSS, p['slug']))

from planner import planner_page
import junbihin
open('junbihin.html', 'w', encoding='utf-8').write(sub_page('出産準備品リスト', '', junbihin.body(), ART_CSS + junbihin.CSS))
open('junbi.html', 'w').write(planner_page(sub_page))
for name, fn in [('legal-app.html', legal_app_page), ('sitemap.html', lambda: sub_page('サイトマップ', '', navdata.sitemap_page(ARTICLES, CATS))), ('404.html', notfound_page), ('thanks.html', thanks_page), ('columns.html', columns_page), ('column.html', column_redirect), ('hospitals.html', hospitals_page), ('hospital.html', hospital_page), ('info.html', info_page)]:
    open(name, 'w').write(fn())
for a in ARTICLES:
    open(a['slug'] + '.html', 'w').write(article_page(a))
navdata.build_search(ARTICLES)

# ---------------- index patches ----------------
s = open('index.html').read()
if 'css/site.css' not in s:
    s = s.replace('<style>', '<link rel="stylesheet" href="css/site.css?v=20261224b">\n<style>', 1)
s = re.sub(r'<header class="hdr">.*?</header>', f'''<header class="hdr">
  <a href="./" aria-label="BirthPrep Intelligence トップ"><img class="logo-dark" src="img/logo-green.svg" alt="BirthPrep Intelligence" width="186" height="60"><img class="logo-light" src="img/logo-white.svg" alt="" width="186" height="60" style="display:none"></a>
  <div class="hdr-actions">{menu_btn()}</div>
</header>''', s, count=1, flags=re.S)
s = re.sub(r'<div class="drawer" id="drawer".*?</div></div>', drawer(), s, count=1, flags=re.S)
# columns + hospitals sections
col_cards = ''.join(col_card(ARTICLES[k]) for k in (0, 2, 4, 6, 8, 10, 3, 7))
extra = f'''
<section class="hospbanner" id="hospitals">
  <a class="hb" href="tokyo/setagaya.html" style="margin-bottom:14px">
    <span class="hb-t">世田谷区の妊娠・出産の手続き</span>
    <span class="hb-s">予定日と町名を入れると、締切と担当の窓口が出ます</span>
    <span class="hb-go" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>
  </a>
  <a class="hb" href="hospitals.html">
    <span class="hb-t">世田谷区で出産できる病院</span>
    <span class="hb-s">11施設を、地図と10の特徴で見比べられます</span>
    <span class="hb-go" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>
  </a>
  <div class="hx"><h2>検索マップ</h2><p class="hx-l">知りたいことを、言葉や時期から探せます。</p>{navdata.finder()}<p><a href="sitemap.html">サイトマップですべてのページを見る</a></p></div>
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
s = re.sub(r'<nav class="bb".*?</dialog>\n<dialog.*?</dialog>\n', '', s, flags=re.S)
idx = s.index('<script', s.index('<section class="start"'))
s = s[:idx] + extra + '\n' + footer() + '\n' + navdata.bar().replace('<nav class="bb"', '<nav class="bb" data-top') + '\n' + s[idx:]
s = s.replace('\n<script src="js/guide.js?v=20261224b" defer></script>', '')
if 'js/site.js' not in s: s = s.replace('<script>', '<script src="js/site.js"></script>\n<script>', 1)
s = s.replace('\n<script src="js/site.js"></script>\n<script src="js/site.js"></script>', '\n<script src="js/site.js"></script>')
s = s.replace('<script src="js/site.js"></script>', '<script src="js/site.js"></script>\n<script src="js/guide.js?v=20261224b" defer></script>', 1)
CSS = '''
/* hospitals banner + columns (index) */
.hospbanner{padding:0 14px 40px;background:var(--ivory)}
.hb{position:relative;display:block;max-width:1120px;margin:0 auto;padding:30px 26px 30px;border-radius:20px;text-decoration:none;color:var(--ivory);overflow:hidden;background:var(--matcha-900)}
.hb-eye{display:block;font-family:var(--serif);font-size:13px;letter-spacing:.28em;color:var(--gold-l)}
.hb-t{display:block;margin-top:8px;font-family:var(--serif);font-weight:600;font-size:23px;line-height:1.5}
.hb-s{display:block;margin-top:8px;font-size:13px;color:#DAD7CD;padding-right:56px}
.hb-go{position:absolute;right:22px;bottom:26px;width:46px;height:46px;border-radius:50%;border:1px solid var(--gold-l);display:flex;align-items:center;justify-content:center;color:var(--ivory)}
.hx{max-width:760px;margin:44px auto 0;padding:0 8px}.hx h2{margin:0;font-family:var(--serif);font-weight:600;font-size:21px;line-height:1.6;color:var(--matcha-900)}.hx>p{margin:18px 0 0;font-size:14.5px}.hx>p a{color:var(--matcha-900);font-weight:700;text-underline-offset:4px}
.columns{padding:56px 0 96px;background:var(--ivory)}
.crow{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-inline:22px;padding:30px 22px 8px;scrollbar-width:none}
.crow::-webkit-scrollbar{display:none}
.crow .ccard{flex:0 0 76%;max-width:320px;scroll-snap-align:start;text-decoration:none;color:var(--ink)}
.ccard{display:flex;flex-direction:column;overflow:hidden;background:#fff;border:1px solid #D3DACF;border-radius:8px;transition:border-color .2s}.ccard:hover{border-color:var(--matcha-900)}.ccard:hover .ct{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.ccard img{width:100%;aspect-ratio:16/9;object-fit:cover;border-bottom:1px solid #D3DACF}
.ccat{display:block;margin:14px 16px 0;font-size:11.5px;font-weight:700;letter-spacing:.08em;color:#7A6235}
.ct{text-wrap:pretty;display:block;margin:4px 16px 0;font-family:var(--serif);font-weight:600;font-size:16px;line-height:1.6;color:var(--matcha-900)}
.cm{display:block;margin:auto 16px 0;padding:10px 0 16px;font-size:12px;color:var(--ink-2)}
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


# 公開前の安全確認：空や極端に短いページがあれば止める（2026-12-21〜23 に info.html が空のまま公開された事故の再発防止）
import glob
for f in glob.glob('*.html'):
    n = os.path.getsize(f)
    if f not in ('column.html', 'hospital.html') and n < 3000:
        raise SystemExit(f'NG: {f} が短すぎます（{n}バイト）')
