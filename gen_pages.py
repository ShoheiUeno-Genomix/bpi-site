# Builds sub pages and the shared header / drawer / footer. Run: python3 gen_pages.py
import re, html

FONTS = '<link rel="preload" href="css/serif.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="css/sans.woff2" as="font" type="font/woff2" crossorigin>'
MENU = [('index.html', 'トップ', 'TOP'), ('index.html#features', 'サービス詳細', 'SERVICE'), ('index.html#ai', 'AIに任せる', 'AI'),
        ('hospitals.html', '医療機関をさがす', 'HOSPITALS'), ('columns.html', 'コラム', 'COLUMN'), ('index.html#start', 'はじめ方', 'START'),
        ('info.html#faq', 'よくある質問', 'FAQ'), ('info.html#contact', 'お問い合わせ', 'CONTACT')]
SUB = [('info.html#company', '運営会社'), ('info.html#privacy', 'プライバシーポリシー'), ('info.html#terms', '利用規約'), ('info.html#medical', '医療に関するご注意')]
APP = 'https://claude.ai/artifact/Xg6tZXiMjMor8o7eTMJEdc'

def drawer():
    nav = ''.join(f'<a href="{h}">{t}<small>{e}</small></a>' for h, t, e in MENU)
    sub = ''.join(f'<a href="{h}">{t}</a>' for h, t in SUB)
    return f'''<div class="drawer" id="drawer" aria-hidden="true"><nav aria-label="メインメニュー">{nav}</nav><a class="drawer-cta" href="{APP}">BirthPrep Intelligence をはじめる</a><div class="drawer-sub">{sub}</div></div>'''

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
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">{FONTS}<link rel="stylesheet" href="css/site.css">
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
COLS = [
    ('prep', '妊娠がわかったら最初の1週間でやること5つ', 'col-still.webp', '12/18', '6分'),
    ('money', '出産でもらえるお金、全部でいくら？ 区と国の給付を一覧に', 'col-board.webp', '12/16', '8分'),
    ('ken', '妊婦健診に付き添うとき、夫が聞いておきたい7つの質問', 'col-hosp.webp', '12/15', '5分'),
    ('work', '育休を上司に切り出すタイミングと、角が立たない伝え方', 'col-night.webp', '12/12', '7分'),
    ('partner', 'つわりの時期、夫が「言われる前に」できること', 'col-after.webp', '12/10', '5分'),
    ('ai', 'ChatGPTとClaudeで、出産の手続きを半分にする方法', 'col-before.webp', '12/08', '9分'),
    ('prep', 'ベビーカーとチャイルドシート、いつ・何を買うか', 'col-street.webp', '12/05', '6分'),
    ('money', '医療費控除は出産でも使える？ 領収書の残し方', 'col-board.webp', '12/03', '6分'),
    ('ken', '無痛分娩を選ぶなら、何週までに何を決めるか', 'col-hold.webp', '12/01', '7分'),
    ('work', '産後パパ育休と育児休業、どう組み合わせる？', 'col-night.webp', '11/28', '8分'),
    ('partner', '出産前に夫婦で決めておきたい10のこと', 'col-after.webp', '11/25', '6分'),
    ('ai', 'PCのAIに役所の申請フォームを入力させるときの注意点', 'col-before.webp', '11/22', '7分'),
]
CATN = dict(CATS)

def col_card(c, i):
    cat, t, img, d, m = c
    return f'''<a class="ccard" href="column.html" data-cat="{cat}"><img src="img/{img}" alt="" width="640" height="360"><span class="ccat">{CATN[cat]}</span><span class="ct">{html.escape(t)}</span><span class="cm">2026.{d} ・ {m}で読める</span></a>'''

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
@media (min-width:700px){.cgrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (min-width:1000px){.cgrid{grid-template-columns:repeat(3,minmax(0,1fr));gap:36px 28px}}
'''

def columns_page():
    tabs = '<button type="button" aria-pressed="true" data-cat="all">すべて</button>' + ''.join(f'<button type="button" aria-pressed="false" data-cat="{k}">{v}</button>' for k, v in CATS)
    cards = ''.join(col_card(c, i) for i, c in enumerate(COLS))
    body = f'''<div class="page-head"><h1>コラム</h1><p>妊娠・出産の「暗黙知」を、仕事の言葉で。</p></div>
<div class="tabs" role="toolbar" aria-label="カテゴリー">{tabs}</div>
<div class="wrap" style="padding:0"><div class="cgrid">{cards}</div></div>
<script>
(function(){{var bs=document.querySelectorAll('.tabs button'),cs=document.querySelectorAll('.ccard');
var q=new URLSearchParams(location.search).get('cat');
function f(c){{bs.forEach(function(b){{b.setAttribute('aria-pressed',b.dataset.cat===c?'true':'false')}});cs.forEach(function(x){{x.hidden=!(c==='all'||x.dataset.cat===c)}})}}
bs.forEach(function(b){{b.addEventListener('click',function(){{f(b.dataset.cat)}})}}); if(q) f(q);}})();
</script>'''
    return sub_page('コラム', '妊娠・出産の準備、お金、健診、育休、AI活用についてのコラム。', body, COL_CSS)

def column_article():
    body = '''<div class="crumbs"><a href="index.html">トップ</a> ／ <a href="columns.html">コラム</a> ／ 準備・段取り</div>
<article class="wrap" style="max-width:720px;padding-top:20px;padding-bottom:72px">
<span style="font-size:12px;font-weight:700;letter-spacing:.08em;color:#7A6235">準備・段取り</span><span class="dummy">ダミー記事</span>
<h1 style="margin:8px 0 0;font-family:var(--serif);font-weight:600;font-size:clamp(23px,6.2vw,34px);line-height:1.55;color:var(--matcha-900)">妊娠がわかったら最初の1週間でやること5つ</h1>
<p style="margin:10px 0 0;font-size:12.5px;color:var(--ink-2)">2026.12.18 ・ 6分で読める</p>
<img src="img/col-still.webp" alt="" style="margin-top:20px;border-radius:8px;aspect-ratio:16/9;object-fit:cover;width:100%">
<p style="margin-top:28px">ここに本文が入ります。記事の本文は、公開前に専門家の確認を受けたうえで掲載します。</p>
<h2 style="font-family:var(--serif);font-size:21px;color:var(--matcha-900);margin-top:40px">1. 見出しが入ります</h2><p>本文が入ります。</p>
<h2 style="font-family:var(--serif);font-size:21px;color:var(--matcha-900);margin-top:32px">2. 見出しが入ります</h2><p>本文が入ります。</p>
<p style="margin-top:40px"><a href="columns.html">← コラム一覧へ</a></p>
</article>'''
    return sub_page('妊娠がわかったら最初の1週間でやること5つ', 'コラム記事', body)

# ---------------- hospitals ----------------
HOSP_CSS = '''
.hs-top{padding:18px 18px 0}
.hs-top h1{margin:0;font-family:var(--serif);font-weight:600;font-size:24px;color:var(--matcha-900)}
.hs-bar{position:sticky;top:51px;z-index:20;background:var(--ivory);padding:12px 18px 10px;border-bottom:1px solid var(--line)}
.sbox{display:flex;align-items:center;gap:10px;height:46px;padding:0 14px;border-radius:10px;background:#fff;border:1px solid var(--line)}
.sbox input{flex:1;border:0;outline:0;font:16px var(--sans);background:transparent;color:var(--ink)}
.pick{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}
.pick button{display:flex;flex-direction:column;align-items:flex-start;gap:0;padding:7px 12px;border:1px solid var(--line);border-radius:10px;background:#fff;text-align:left;cursor:pointer;font-family:var(--sans)}
.pick small{font-size:11px;color:var(--ink-2)}
.pick b{font-size:15px;color:var(--ink);font-weight:700}
.tools{display:flex;align-items:center;justify-content:space-between;padding:12px 18px;font-size:13px;color:var(--ink-2)}
.tools .tbtn{display:inline-flex;align-items:center;gap:6px;padding:7px 12px;border:1px solid var(--line);border-radius:8px;background:#fff;font:500 13px var(--sans);color:var(--ink);cursor:pointer}
.tools select{font:500 13px var(--sans);border:1px solid var(--line);border-radius:8px;padding:7px 10px;background:#fff;color:var(--ink)}
.list{margin:0;padding:0 18px 40px;list-style:none}
.row{display:flex;gap:14px;padding:16px 0;border-top:1px solid var(--line);text-decoration:none;color:var(--ink)}
.row:last-child{border-bottom:1px solid var(--line)}
.ph{flex:0 0 96px;height:96px;border-radius:8px;background:#E3E6E0 center/cover}
.rb{flex:1;min-width:0}
.rn,.ra,.rp,.rs{display:block}
.rn{font-weight:700;font-size:16px;line-height:1.45;color:var(--ink)}
.ra{font-size:12.5px;color:var(--ink-2);margin-top:2px}
.rp{margin-top:6px;font-size:13px;color:var(--ink)}
.rp b{font-size:15px}
.rs{margin-top:4px;font-size:12px;color:var(--ink-2)}
.st{display:inline-flex;align-items:center;gap:6px;margin-top:6px;font-size:12.5px;font-weight:700}
.st::before{content:"";width:8px;height:8px;border-radius:50%;background:currentColor}
.ok{color:#2E6B4F}.soon{color:#9A6512}.wait{color:#8A3B2B}
.note{padding:4px 18px 56px;font-size:11.5px;color:var(--ink-2)}
.sheet-bg{position:fixed;inset:0;z-index:60;background:rgba(14,26,21,.45);display:none}
.sheet{position:fixed;left:0;right:0;bottom:0;z-index:61;max-height:88vh;overflow-y:auto;background:#fff;border-radius:16px 16px 0 0;padding:8px 18px max(18px,env(safe-area-inset-bottom));transform:translateY(100%);visibility:hidden;transition:transform .3s ease,visibility 0s .3s}
body.sheet-open .sheet-bg{display:block}body.sheet-open .sheet{transform:none;visibility:visible;transition:transform .3s ease}body.sheet-open{overflow:hidden}
.grab{width:36px;height:4px;border-radius:2px;background:#D6D3CA;margin:0 auto 10px}
.sh-head{display:flex;align-items:center;justify-content:space-between;padding-bottom:8px;border-bottom:1px solid var(--line)}
.sh-head h2{margin:0;font-size:16px}
.sh-head button{border:0;background:none;font:500 14px var(--sans);color:var(--matcha);cursor:pointer}
.fg{padding:16px 0;border-bottom:1px solid #EEECE6}
.fg h3{margin:0 0 10px;font-size:13px;color:var(--ink-2);font-weight:500}
.opts{display:flex;flex-wrap:wrap;gap:8px}
.opts label{display:inline-flex;align-items:center;gap:6px;padding:8px 12px;border:1px solid var(--line);border-radius:8px;font-size:13.5px;cursor:pointer}
.opts input{accent-color:#2E5547}
.fg select{width:100%;height:44px;border:1px solid var(--line);border-radius:8px;padding:0 12px;font:15px var(--sans);background:#fff}
.rng{width:100%;accent-color:#2E5547}
.rlab{display:flex;justify-content:space-between;font-size:12px;color:var(--ink-2)}
.sheet-foot{position:sticky;bottom:0;padding-top:12px;background:#fff}
.sheet-foot button{width:100%;min-height:50px;border:0;border-radius:10px;background:var(--matcha-900);color:#fff;font:700 15px var(--sans);cursor:pointer}
@media (prefers-reduced-motion:reduce){.sheet{transition:none}}
@media (min-width:900px){.hs-top,.hs-bar>*,.tools,.list,.note{max-width:880px;margin-left:auto;margin-right:auto}.hs-top{padding-top:36px}.hs-bar{padding-left:0;padding-right:0}.sheet{max-width:520px;margin:0 auto;border-radius:16px 16px 0 0}}
'''
HOSPS = [
    ('サンプル総合病院', '世田谷区・経堂駅 徒歩8分', '総合病院・無痛分娩・NICU', '62万', '4.6', '4.2', 8, 'col-hosp.webp'),
    ('サンプル産婦人科クリニック', '世田谷区・三軒茶屋駅 徒歩5分', '無痛分娩・個室・立ち会い', '78万', '4.8', '4.7', 10, 'col-hold.webp'),
    ('サンプル医療センター', '世田谷区・成城学園前駅 バス10分', '総合病院・ハイリスク対応', '58万', '4.3', '3.9', 12, 'col-board.webp'),
    ('サンプルレディースクリニック', '目黒区・自由が丘駅 徒歩6分', '個室・母子同室・食事', '85万', '4.7', '4.8', 16, 'col-still.webp'),
    ('サンプル助産院', '杉並区・荻窪駅 徒歩10分', '自然分娩・少人数', '55万', '4.5', '4.9', 20, 'col-after.webp'),
]
NOW = 11
def hcard(h):
    n, a, kind, fee, sup, hos, wk, img = h
    if wk < NOW: st = f'<span class="st wait">予約締切（{wk}週ごろ）を過ぎています</span>'
    elif wk - NOW <= 2: st = f'<span class="st soon">あと{wk-NOW}週で予約締切（{wk}週ごろ）</span>'
    else: st = f'<span class="st ok">予約できます（締切 {wk}週ごろ）</span>'
    return f'''<li><a class="row" href="hospital.html"><span class="ph" style="background-image:url(img/{img})" role="img" aria-label=""></span><span class="rb"><span class="rn">{n}</span><span class="ra">{a}</span><span class="rp">分娩費用 <b>{fee}円</b>〜</span><span class="rs">{kind}　支援 {sup}・ホスピタリティ {hos}</span>{st}</span></a></li>'''

def opts(items, checked=()):
    return '<div class="opts">' + ''.join(f'<label><input type="checkbox"{" checked" if x in checked else ""}>{x}</label>' for x in items) + '</div>'

def hospitals_page():
    body = f'''<div class="hs-top"><h1>病院をさがす</h1></div>
<div class="hs-bar">
  <label class="sbox"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#33433C" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg><input type="search" placeholder="駅名・病院名" aria-label="駅名・病院名で検索"></label>
  <div class="pick"><button type="button" class="open-sheet"><small>エリア</small><b>世田谷区</b></button><button type="button" class="open-sheet"><small>いまの週数</small><b>妊娠{NOW}週</b></button></div>
</div>
<div class="tools"><button type="button" class="tbtn open-sheet"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 6h16M7 12h10M10 18h4"/></svg>絞り込み</button><span>5件</span><label><span style="position:absolute;left:-9999px">並び替え</span><select><option>予約締切が遅い順</option><option>分娩費用が安い順</option><option>支援の評価順</option><option>ホスピタリティ順</option><option>近い順</option></select></label></div>
<ul class="list">{''.join(hcard(h) for h in HOSPS)}</ul>
<p class="note">掲載している病院・金額・評価はサンプルです。</p>

<div class="sheet-bg" id="sheetBg"></div>
<div class="sheet" role="dialog" aria-modal="true" aria-labelledby="sheetTitle"><div class="grab"></div>
  <div class="sh-head"><button type="button" id="resetF">クリア</button><h2 id="sheetTitle">絞り込み</h2><button type="button" id="closeF">閉じる</button></div>
  <div class="fg"><h3>エリア</h3>{opts(['世田谷区','目黒区','渋谷区','杉並区','大田区','品川区','港区','新宿区'],('世田谷区',))}</div>
  <div class="fg"><h3>いまの週数</h3><select><option>妊娠 8週</option><option selected>妊娠 {NOW}週</option><option>妊娠 14週</option><option>妊娠 20週</option></select><label style="display:flex;gap:8px;margin-top:10px;font-size:13.5px"><input type="checkbox" checked style="accent-color:#2E5547">予約が間に合う病院だけ</label></div>
  <div class="fg"><h3>分娩費用の上限</h3><input class="rng" type="range" min="40" max="120" value="80" aria-label="分娩費用の上限（万円）"><div class="rlab"><span>40万円</span><span id="rv">80万円まで</span><span>120万円</span></div></div>
  <div class="fg"><h3>分娩方法</h3>{opts(['無痛分娩','計画無痛','自然分娩'])}</div>
  <div class="fg"><h3>支援</h3>{opts(['両親学級','産後ケア','授乳指導','24時間電話相談'])}</div>
  <div class="fg"><h3>過ごしやすさ</h3>{opts(['個室','食事が評判','立ち会い','家族の宿泊'])}</div>
  <div class="fg"><h3>医療体制</h3>{opts(['NICU','ハイリスク対応','小児科併設'])}</div>
  <div class="sheet-foot"><button type="button" id="applyF">5件を表示</button></div>
</div>
<script>
(function(){{
 function s(o){{document.body.classList.toggle('sheet-open',o)}}
 document.querySelectorAll('.open-sheet').forEach(function(b){{b.addEventListener('click',function(){{s(true)}})}});
 ['sheetBg','closeF','applyF'].forEach(function(i){{document.getElementById(i).addEventListener('click',function(){{s(false)}})}});
 document.getElementById('resetF').addEventListener('click',function(){{document.querySelectorAll('.sheet input[type=checkbox]').forEach(function(c){{c.checked=false}})}});
 document.addEventListener('keydown',function(e){{if(e.key==='Escape')s(false)}});
 var r=document.querySelector('.rng');r.addEventListener('input',function(){{document.getElementById('rv').textContent=r.value+'万円まで'}});
}})();
</script>'''
    return sub_page('病院をさがす', '分娩費用、エリア、支援、ホスピタリティ、予約の取りやすさで出産する病院を比べる。', body, HOSP_CSS)

DET_CSS = '''
.hero-ph{height:220px;background:linear-gradient(135deg,#D7E1DA,#EEE9DF);display:flex;align-items:center;justify-content:center;color:#6C7B74;font-size:13px}
.dh{padding:20px 20px 6px}
.dh h1{margin:0;font-family:var(--serif);font-weight:600;font-size:24px;line-height:1.45;color:var(--matcha-900)}
.dh p{margin:6px 0 0;font-size:13px;color:var(--ink-2)}
.dtabs{position:sticky;top:57px;z-index:20;display:flex;gap:4px;overflow-x:auto;padding:10px 16px;background:var(--ivory);border-bottom:1px solid var(--line);scrollbar-width:none}
.dtabs::-webkit-scrollbar{display:none}.dtabs a{flex:0 0 auto;padding:8px 12px;border-radius:999px;font-size:13px;text-decoration:none;color:var(--ink)}
.sec{padding:26px 20px 6px;max-width:760px;margin:0 auto}
.sec h2{margin:0 0 14px;font-family:var(--serif);font-weight:600;font-size:19px;color:var(--matcha-900)}
.timeline{position:relative;margin:0;padding:0 0 0 22px;list-style:none}
.timeline::before{content:"";position:absolute;left:6px;top:6px;bottom:6px;width:2px;background:#DCD7CB}
.timeline li{position:relative;padding:0 0 18px}
.timeline li::before{content:"";position:absolute;left:-21px;top:6px;width:12px;height:12px;border-radius:50%;background:#fff;border:2px solid var(--matcha)}
.timeline li.now::before{background:var(--matcha)}
.timeline li.dead::before{background:#B5651D;border-color:#B5651D}
.timeline b{display:block;font-size:14px}.timeline span{font-size:12.5px;color:var(--ink-2)}
.alert{margin:6px 0 14px;padding:12px 14px;border-radius:12px;background:#FBF4E6;font-size:13.5px;color:#6E5528}.alert b{color:#8A4B12}
.scores{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.score{background:#fff;border-radius:12px;padding:14px}.score small{display:block;font-size:12px;color:var(--ink-2)}.score b{font-size:22px;color:var(--matcha-900)}
.bar{height:6px;border-radius:3px;background:#EEEBE3;margin-top:8px;overflow:hidden}.bar i{display:block;height:100%;background:var(--matcha)}
table.fee{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;font-size:14px}
table.fee td{padding:12px 14px;border-bottom:1px solid #EFEDE6}table.fee td:last-child{text-align:right;font-weight:700}
.feat{display:flex;flex-wrap:wrap;gap:8px}.feat span{padding:6px 12px;border-radius:999px;background:#fff;border:1px solid var(--line);font-size:13px}
.actbar{position:sticky;bottom:0;z-index:25;display:flex;gap:10px;padding:12px 16px max(12px,env(safe-area-inset-bottom));background:rgba(245,243,236,.96);border-top:1px solid var(--line)}
.actbar a{flex:1;display:flex;align-items:center;justify-content:center;min-height:50px;border-radius:10px;font:700 14.5px var(--sans);text-decoration:none}
.a1{background:#fff;border:1px solid var(--line);color:var(--ink)}.a2{background:var(--matcha-900);color:#fff}
'''
def hospital_page():
    body = '''<div class="crumbs"><a href="index.html">トップ</a> ／ <a href="hospitals.html">病院をさがす</a> ／ サンプル総合病院</div>
<div class="hero-ph" role="img" aria-label="病院の外観" style="background:url(img/col-hosp.webp) center/cover"></div>
<div class="dh"><h1>サンプル総合病院</h1><p>世田谷区 ・ 経堂駅 徒歩8分 ・ 総合病院</p></div>
<nav class="dtabs" aria-label="ページ内"><a href="#booking">予約の締切</a><a href="#score">評価</a><a href="#fee">費用</a><a href="#support">支援</a><a href="#access">アクセス</a></nav>
<section class="sec" id="booking"><h2>いつまでに予約できるか</h2>
<div class="alert">あなたはいま <b>妊娠11週</b>。この病院の分娩予約は <b>妊娠8週ごろに埋まる</b> 傾向です。空きを電話で確認しましょう。</div>
<ol class="timeline">
<li class="dead"><b>妊娠8週ごろ</b><span>分娩予約の締切目安（例年、無痛分娩枠から先に埋まります）</span></li>
<li class="now"><b>妊娠11週（いま）</b><span>キャンセル待ちの登録が可能</span></li>
<li><b>妊娠12〜20週</b><span>無痛分娩の説明外来・麻酔科の受診</span></li>
<li><b>妊娠34週</b><span>入院の事前手続き・預り金</span></li>
<li><b>妊娠36週〜</b><span>毎週の健診</span></li>
</ol></section>
<section class="sec" id="score"><h2>評価</h2><div class="scores">
<div class="score"><small>支援の手厚さ</small><b>4.6</b><div class="bar"><i style="width:92%"></i></div></div>
<div class="score"><small>ホスピタリティ</small><b>4.2</b><div class="bar"><i style="width:84%"></i></div></div>
<div class="score"><small>予約の取りやすさ</small><b>3.1</b><div class="bar"><i style="width:62%"></i></div></div>
<div class="score"><small>アクセス</small><b>4.4</b><div class="bar"><i style="width:88%"></i></div></div>
</div></section>
<section class="sec" id="fee"><h2>費用の目安</h2><table class="fee">
<tr><td>経腟分娩（大部屋）</td><td>約62万円</td></tr><tr><td>無痛分娩の追加</td><td>＋約15万円</td></tr><tr><td>個室（1日）</td><td>＋約2万円</td></tr><tr><td>出産育児一時金</td><td>−50万円</td></tr><tr><td>自己負担の目安</td><td>約12万円〜</td></tr></table>
<p style="font-size:12px;color:var(--ink-2)">金額は目安です。最新の金額は病院にご確認ください。掲載内容はサンプルです。</p></section>
<section class="sec" id="support"><h2>支援とホスピタリティ</h2><div class="feat"><span>無痛分娩</span><span>NICU</span><span>両親学級</span><span>立ち会い可</span><span>個室</span><span>産後ケア</span><span>24時間電話相談</span></div></section>
<section class="sec" id="access" style="padding-bottom:40px"><h2>アクセス</h2><div class="hero-ph" style="height:180px;border-radius:12px">地図が入ります</div></section>
<div class="actbar"><a class="a1" href="hospitals.html">一覧に戻る</a><a class="a2" href="#">電話で空きを確認</a></div>'''
    return sub_page('サンプル総合病院', '病院の詳細（ダミー）', body, DET_CSS)

def info_page():
    secs = [('faq', 'よくある質問', '<details><summary>無料で使えますか？</summary><p>料金は準備中です。</p></details><details><summary>医療の相談にのってくれますか？</summary><p>BPIは医療の判断を行いません。体調や治療については、必ず医師・助産師にご相談ください。</p></details><details><summary>AIが勝手に申請を送ることはありますか？</summary><p>ありません。送信や予約の確定は、必ずご本人が確認して行います。</p></details>'),
            ('contact', 'お問い合わせ', '<form class="cform" method="post" action="/api/contact"><input type="hidden" name="_next" value="/thanks"><p class="hp" aria-hidden="true"><label>空欄のままにしてください<input name="bot-field" tabindex="-1" autocomplete="off"></label></p><label><span>お名前<em>必須</em></span><input name="お名前" required autocomplete="name"></label><label><span>メールアドレス<em>必須</em></span><input name="メールアドレス" type="email" required autocomplete="email" inputmode="email"></label><label><span>お問い合わせの種類</span><select name="お問い合わせ種別"><option>サービスについて</option><option>取材・提携のご相談</option><option>医療機関の掲載について</option><option>その他</option></select></label><label><span>お問い合わせ内容<em>必須</em></span><textarea name="お問い合わせ内容" rows="6" required></textarea></label><button type="submit">送信する</button><p class="cnote">内容を確認のうえ、担当者からメールでご連絡します。医療に関するご相談にはお答えできません。</p></form>'),
            ('company', '運営会社', '<p>GENOMIX合同会社<br><a href="https://www.genomix.co.jp">www.genomix.co.jp</a></p>'),
            ('privacy', 'プライバシーポリシー', '<p>GENOMIX合同会社（以下「当社」）は、BirthPrep Intelligence（以下「本サービス」）の紹介サイト（https://bpi.genomix.co.jp/）における個人情報の取り扱いについて、次のとおり定めます。</p><h3>1. 取得する情報</h3><ul><li>お問い合わせフォームでご入力いただく情報（お名前、メールアドレス、お問い合わせの種類と内容）</li><li>サイトの閲覧に伴って自動で記録される情報（アクセス日時、閲覧したページ、ブラウザの種類、IPアドレス、Cookie などの識別子）</li></ul><h3>2. 利用目的</h3><ul><li>お問い合わせへの回答と、そのための連絡</li><li>本サービスとサイトの改善、利用状況の分析</li><li>不正な送信やアクセスの防止</li></ul><h3>3. 第三者への提供</h3><p>法令に基づく場合を除き、ご本人の同意なく個人情報を第三者に提供しません。</p><h3>4. 外部サービスの利用</h3><p>サイトの配信とお問い合わせの受付に Cloudflare, Inc. のサービスを、アクセスの分析に Google LLC の Google アナリティクスを利用しています。Google アナリティクスは Cookie を使って利用状況を集計します。集計される情報に、個人を特定するものは含まれません。Google によるデータの取り扱いは<a href="https://policies.google.com/technologies/partner-sites?hl=ja" rel="noopener">Google のポリシー</a>をご覧ください。ブラウザの設定で Cookie を無効にすることもできます。</p><h3>5. 安全管理</h3><p>個人情報の漏えい、滅失、毀損を防ぐため、必要かつ適切な安全管理措置を講じます。</p><h3>6. 開示・訂正・削除のご請求</h3><p>ご本人から、ご自身の個人情報の開示、訂正、利用停止、削除のご請求があった場合は、ご本人であることを確認したうえで、法令に従って速やかに対応します。</p><h3>7. お問い合わせ窓口</h3><p>GENOMIX合同会社　個人情報の取り扱いに関するお問い合わせ<br>メール：info@genomix.co.jp（またはこのページのお問い合わせフォーム）</p><h3>8. 改定</h3><p>本ポリシーは、必要に応じて改定することがあります。改定後の内容は、このページに掲載した時点から効力を持ちます。</p><p class="pp-date">制定日：2026年12月21日</p>'), ('terms', '利用規約', '<p>準備中です。</p>'),
            ('medical', '医療に関するご注意', '<p>BPIは妊娠・出産の準備を段取りするサービスで、医療機関ではありません。診断や治療の判断は行いません。体調に不安があるときは、すぐにかかりつけの医療機関へ連絡してください。</p>')]
    body = '<div class="page-head"><h1>ご案内</h1></div><div class="wrap" style="max-width:760px;padding-bottom:72px">' + ''.join(
        f'<section id="{i}" style="padding:24px 0;border-top:1px solid var(--line);scroll-margin-top:70px"><h2 style="margin:0 0 10px;font-family:var(--serif);font-size:20px;color:var(--matcha-900)">{t}</h2>{c}</section>' for i, t, c in secs) + '</div>'
    css = '.pp h3,#privacy h3{margin:20px 0 6px;font-size:15px;color:var(--matcha-900)}#privacy ul{margin:0;padding-left:1.2em}#privacy p,#privacy li{font-size:14px;color:var(--ink-2)}.pp-date{margin-top:20px}.cform label{display:block;margin:0 0 16px}.cform span{display:block;margin-bottom:6px;font-size:14px;font-weight:700}.cform em{font-style:normal;margin-left:8px;font-size:11px;font-weight:500;color:#fff;background:var(--matcha);padding:1px 6px;border-radius:3px}.cform input,.cform select,.cform textarea{width:100%;padding:12px 14px;font:inherit;font-size:16px;color:var(--ink);background:#fff;border:1px solid #D9D6CC;border-radius:8px}.cform textarea{resize:vertical}.cform button{display:block;width:100%;margin-top:8px;padding:15px;font:inherit;font-weight:700;letter-spacing:.1em;color:#fff;background:var(--matcha-900);border:0;border-radius:999px;cursor:pointer}.cnote{margin:12px 0 0;font-size:12px;color:var(--ink-2)}.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}details{background:#fff;border-radius:10px;padding:14px 16px;margin-bottom:10px}summary{font-weight:700;cursor:pointer}details p{margin:10px 0 0;color:var(--ink-2)}'
    return sub_page('ご案内', 'よくある質問、お問い合わせ、運営会社、各種規約', body, css)

def notfound_page():
    return sub_page('ページが見つかりません', 'お探しのページは見つかりませんでした。BirthPrep Intelligence のトップページから、もう一度お探しください。', '<div class="wrap" style="max-width:640px;padding:80px 20px 96px;text-align:center"><h1 style="font-family:var(--serif);font-size:24px;color:var(--matcha-900)">ページが見つかりません</h1><p>お探しのページは、移動したか削除された可能性があります。</p><p style="margin-top:32px"><a href="/">トップへ戻る</a></p></div>').replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)

def thanks_page():
    return sub_page('送信しました', 'お問い合わせを受け付けました', '<div class="wrap" style="max-width:640px;padding:80px 20px 96px;text-align:center"><h1 style="font-family:var(--serif);font-size:24px;color:var(--matcha-900)">送信しました</h1><p>お問い合わせありがとうございます。内容を確認のうえ、担当者からメールでご連絡します。</p><p style="margin-top:32px"><a href="./">トップへ戻る</a></p></div>').replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)

for name, fn in [('404.html', notfound_page), ('thanks.html', thanks_page), ('columns.html', columns_page), ('column.html', column_article), ('hospitals.html', hospitals_page), ('hospital.html', hospital_page), ('info.html', info_page)]:
    open(name, 'w').write(fn())

# ---------------- index patches ----------------
s = open('index.html').read()
if 'css/site.css' not in s:
    s = s.replace('<style>', '<link rel="stylesheet" href="css/site.css">\n<style>', 1)
s = re.sub(r'<header class="hdr">.*?</header>', f'''<header class="hdr">
  <a href="./" aria-label="BirthPrep Intelligence トップ"><img class="logo-dark" src="img/logo-green.svg" alt="BirthPrep Intelligence" width="186" height="60"><img class="logo-light" src="img/logo-white.svg" alt="" width="186" height="60" style="display:none"></a>
  <div class="hdr-actions">{menu_btn()}</div>
</header>''', s, count=1, flags=re.S)
s = re.sub(r'<div class="drawer" id="drawer".*?</div></div>', drawer(), s, count=1, flags=re.S)
# columns + hospitals sections
col_cards = ''.join(col_card(c, i) for i, c in enumerate(COLS[:8]))
extra = f'''
<section class="hospbanner" id="hospitals">
  <a class="hb" href="hospitals.html">
    <span class="hb-t">病院検索はこちら</span>
    <span class="hb-s">料金・エリア・支援の手厚さ・予約の締切で比べる</span>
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
idx = s.index('<script>')
s = s[:idx] + extra + '\n' + footer() + '\n' + s[idx:]
if 'js/site.js' not in s: s = s.replace('<script>', '<script src="js/site.js"></script>\n<script>', 1)
s = s.replace('\n<script src="js/site.js"></script>\n<script src="js/site.js"></script>', '\n<script src="js/site.js"></script>')
CSS = '''
/* hospitals banner + columns (index) */
.hospbanner{padding:0 14px 40px;background:var(--ivory)}
.hb{position:relative;display:block;max-width:1120px;margin:0 auto;padding:30px 26px 30px;border-radius:20px;text-decoration:none;color:var(--ivory);overflow:hidden;background:linear-gradient(120deg,rgba(23,48,42,.94),rgba(31,61,51,.82)),url(img/col-hosp.webp) center/cover}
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
  .hospbanner{padding:0 40px 80px}.hb{padding:52px 64px}.hb-t{font-size:32px}.hb-t br{display:none}.hb-s{font-size:15px}.hb-go{right:56px;bottom:auto;top:50%;transform:translateY(-50%);width:60px;height:60px}
  .columns{padding:80px 0 140px}
  .crow{gap:28px;padding:48px max(40px,calc((100% - 1040px)/2)) 8px;scroll-padding-inline:max(40px,calc((100% - 1040px)/2))}.crow .ccard{flex:0 0 300px}
  .hdr .menu-btn{width:48px;height:48px}
}
'''
if '/* hospitals banner + columns (index) */' not in s:
    s = s.replace('</style>', CSS + '</style>', 1)
open('index.html', 'w').write(s)
print('done')
