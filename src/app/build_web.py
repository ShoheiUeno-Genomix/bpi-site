#!/usr/bin/env python3
"""Build the browser (member login) version of BPI into the site repo: docs/app/.

Same design mock (Main.dc.html) and runtime as the phone app, with these differences:
- starts empty for every new member (no owner data, no sample health records)
- saves to the BPI server (/api/app/...) per account, encrypted there; nothing kept in the browser
- scripts are external files (CSP: script-src 'self')
"""
import os, re, shutil, json, hashlib

SRC = '/home/claude/nest/project/Main.dc.html'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/tmp/bpi-pub/docs/app'

s = open(SRC, encoding='utf-8').read()
helmet = s[s.index('<helmet>') + 8:s.index('</helmet>')]
tpl = s[s.index('<x-dc>') + 6:s.index('</x-dc>')]
tpl = tpl[tpl.index('</helmet>') + 9:]
js = max(re.findall(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S), key=len)

# ---- layout (same as phone build) ----
root_old = 'width:390px;height:844px;position:relative;overflow:hidden;'
assert root_old in tpl
tpl = tpl.replace('<div style="' + root_old, '<div class="rt" style="' + root_old, 1)
assert 'class="rt"' in tpl
tpl = tpl.replace(root_old, 'width:100%;max-width:520px;margin:0 auto;height:100dvh;position:relative;overflow:hidden;', 1)
tpl = tpl.replace('<header style="height:60px;flex:none;', '<header style="height:calc(60px + env(safe-area-inset-top));padding-top:env(safe-area-inset-top)!important;box-sizing:border-box;flex:none;', 1)
nav_old = '<nav style="flex:none;height:72px;'
assert nav_old in tpl
tpl = tpl.replace(nav_old, '<nav style="flex:none;height:calc(72px + env(safe-area-inset-bottom));padding-bottom:env(safe-area-inset-bottom)!important;box-sizing:border-box;', 1)
tpl, nsel = re.subn(r'<select([^>]*)>\s*<sc-for list="\{\{([^}]*)\}\}"[^>]*>.*?</sc-for>\s*</select>', r'<select\1 data-opts="{{\2}}"></select>', tpl, flags=re.S)

# Event attributes in the template become x-on* so the browser never sees inline handlers (CSP).
tpl, non = re.subn(r'\son([A-Za-z]+)="', r' x-on\1="', tpl)

# ---- every member starts empty ----
i = js.index('this.state = {')
j = js.index('] };', i) + 4
init = js[i:j]
init2 = init
init2 = re.sub(r"done:\{[^}]*\},", "done:{},", init2, count=1)
init2 = re.sub(r"weights:\[[^\]]*\],", "weights:[],", init2, count=1)
init2 = init2.replace("inputW:44.0", "inputW:50.0")
init2 = init2.replace("meals:this.sampleMeals(),", "meals:[],")
init2 = re.sub(r"prof:\{name:'[^}]*\}", "prof:{name:'',age:'',town:this.towns()[0][0],office:'',partner:'',work:'kaisha',hosp:'other',edd:new Date(Date.now()+200*864e5).toISOString().slice(0,10)}", init2, count=1)
init2 = init2.replace("ownerData:true", "ownerData:false")
k = init2.index('visits:[')
init2 = init2[:k] + 'visits:[] };'
assert "name:''" in init2
js = js[:i] + init2 + js[j:]

# Personal details written into fixed texts of the owner's version.
from private_repl import REPL, ANON, FORBID, scrub  # 個人情報を含むため、公開リポジトリには置かない
tpl = tpl.replace('パートナーと同じ画面を見て、一緒に進めます', 'スマホでもパソコンでも、同じ内容を見られます')

# 公開するコードに、持ち主の家族の情報を残さない（全体で同じ置き換えをするので、名前の差し替え処理はそのまま動く）
import re as _re
_n0 = len(tpl)
tpl = _re.sub(r'スマホへの通知：毎晩20時ごろ.*?とき届きます）。', '予定日と締切が近づくと、このお知らせに表示されます。', tpl, flags=_re.S)
assert len(tpl) < _n0  # ブラウザ版にスマホ通知はない
tpl = tpl.replace('例：成育 / 経堂→成城学園前', '例：産婦人科 / 三軒茶屋→渋谷')
for a, b in REPL:
    assert a in js, a
    js = js.replace(a, b)
for a, b in ANON:
    js = js.replace(a, b); tpl = tpl.replace(a, b)
js, tpl = scrub(js, tpl)
for w in FORBID:
    for x in (js, tpl):
        y = re.sub(r'base64,[A-Za-z0-9+/=]+|https?://[^\s\'"]+', '', x)
        m = re.search(r'(?<![\d/])' + re.escape(w) + r'(?!\d)', y)
        assert not m, (w, y[max(0, m.start() - 80):m.end() + 60])

# 2026-12-19〜 マイナポータルの電子申請が停止中。復旧したら False にして作り直す（サイト側は src/web/gen_pages.py の MYNA_STOP と ward_*.py の NOTICE）
MYNA_STOP = True
if MYNA_STOP:
    for x in ('遅れるとさかのぼって受け取れない月が出る。', '赤ちゃんの医療費の自己負担を助成。', '出産の日から1年以内に、郵送・窓口・電子申請で申請。'):
        assert js.count(x) == 1, (x, js.count(x))
        js = js.replace(x, x + '（マイナポータルの電子申請は停止中：2026年12月23日時点。急ぐときは窓口か郵送で）')

# もらえるお金：サイト（世田谷区ページ）と同じ数え方にそろえる。無痛分娩の助成は受ける人だけなので合計に入れない。
# 赤ちゃんファースト＋の対象は2027年3月31日までに生まれた子ども。それより後の都のギフトは未発表なので、合計に入れない。
def one(x, a, b):
    assert x.count(a) == 1, (x.count(a), a)
    return x.replace(a, b)
tpl = one(tpl, '世田谷区と東京都でもらえるお金（見込み）', '国・東京都・世田谷区からもらえるお金（見込み）')
tpl = one(tpl, '約26万円</span>', '約{{mnTotal}}万円</span>')
tpl = one(tpl, '申請しないともらえません。出産育児一時金50万円は病院で精算します。', '{{mnKind}}。申請しないともらえません。無痛分娩をする場合は、都の助成（最大10万円）が加わります。出産育児一時金50万円は病院で精算します。')
tpl = one(tpl, '区・現金</span></span><span class="num" style="font-size:15px;font-weight:600;white-space:nowrap">5万＋5万', '国の給付・区へ申請・現金</span></span><span class="num" style="font-size:15px;font-weight:600;white-space:nowrap">5万＋5万')
tpl = one(tpl, '>未発表</span>', '>{{mnBaby}}</span>')
js = one(js, "isHome:s.tab==='home',", "mnTotal:P.edd&&P.edd>'2027-03-31'?16:29,mnKind:P.edd&&P.edd>'2027-03-31'?'現金15万円とギフト1万円分':'現金15万円とギフトなど14万円分',mnBaby:P.edd&&P.edd>'2027-03-31'?'2027年4月以降は未発表':'10万＋3万円分',isHome:s.tab==='home',")
js = one(js, "||'P').slice(0,2),avM", "||'P').slice(0,1),avM")

# 紹介料のID（サイトと同じ aff.py を読む）。IDが入ると、買い物リストのリンクに付き、Amazonの所定の表示も出る。
import sys
sys.path.insert(0, '/home/claude/bpi-site/web')
import aff
if aff.AMAZON_TAG:
    js = one(js, "const az=k=>'https://www.amazon.co.jp/s?k='+encodeURIComponent(k);", f"const az=k=>'https://www.amazon.co.jp/s?k='+encodeURIComponent(k)+'&tag={aff.AMAZON_TAG}';")
    tpl = one(tpl, '>PR</span></div>', '>広告</span></div><div style="font-size:12px;color:#3A3A3C">Amazonのアソシエイトとして、GENOMIX合同会社は適格販売により収入を得ています。</div>')
if aff.RAKUTEN_ID:
    js = one(js, "const rk=k=>'https://search.rakuten.co.jp/search/mall/'+encodeURIComponent(k)+'/';", f"const rk=k=>'https://hb.afl.rakuten.co.jp/hgc/{aff.RAKUTEN_ID}/?pc='+encodeURIComponent('https://search.rakuten.co.jp/search/mall/'+encodeURIComponent(k)+'/');")

# ---- runtime: server storage, nothing in localStorage ----
rt = open(os.path.join(HERE, 'runtime.js'), encoding='utf-8').read()
rt = rt.replace("const KEY = 'dayzero:v1';", "const KEY = null; // ブラウザ版はこの端末に保存しない")
rt = rt.replace("localStorage.setItem(KEY, JSON.stringify({ v: 2, atMap, data }));", "void data;")
rt = rt.replace("const raw = localStorage.getItem(KEY) || localStorage.getItem('fullterm:v1');", "const raw = null;")
rt = rt.replace("'保存できませんでした（この端末には残っています）'", "'保存できませんでした。通信を確認してください'")
rt = rt.replace("toast('保存先に接続できません（この端末に保存中）', 2600)", "toast('保存先に接続できません。通信を確認してください', 2600)")
old_on = """      if (name.length > 2 && name.indexOf('on') === 0 && m) {
        const fn = lookup(scope, m[1]);
        if (typeof fn === 'function') (el._h || (el._h = {}))[name.slice(2)] = fn;
        continue;
      }"""
assert old_on in rt
rt = rt.replace(old_on, """      if (name.indexOf('x-on') === 0 || (name.length > 2 && name.indexOf('on') === 0)) {
        const fn = m ? lookup(scope, m[1]) : null;
        if (typeof fn === 'function') (el._h || (el._h = {}))[name.slice(name.indexOf('x-on') === 0 ? 4 : 2)] = fn;
        continue; // インラインのイベント属性は付けない（CSP）
      }""")
old_catch = "catch (e) { ok = false; dirty.add(k); console.warn('save failed', k, e); }"
assert old_catch in rt
rt = rt.replace(old_catch, "catch (e) { ok = false; if (/同意/.test(e && e.message || '')) { why = e.message; } else { dirty.add(k); } console.warn('save failed', k, e); }")
old_toast = "toast(ok ? '保存しました' : '保存できませんでした。通信を確認してください', ok ? 1200 : 2600);"
assert old_toast in rt, 'toast'
rt = rt.replace(old_toast, "toast(ok ? '保存しました' : (why || '保存できませんでした。通信を確認してください'), ok ? 1200 : (why ? 5000 : 2600)); why = '';")
rt = rt.replace("let ok = true;", "let ok = true, why = '';", 1)
rt = rt.replace("if (hadData && !st.onboarded) o.onboarded = true;", "// ブラウザ版：はじめの設定が終わるまで毎回表示する")
rt = rt.replace("comp = new Component({});", "comp = new Component({}); window.__bpi = comp;")
assert 'localStorage.setItem' not in rt and 'localStorage.getItem' not in rt

import ward_app
js = ward_app.script(js, MYNA_STOP); tpl, js = ward_app.money(tpl, js); tpl = ward_app.template(tpl)
import ios_web
tpl = ios_web.template(tpl); js = ios_web.script(js); rt = ios_web.runtime(rt)

morph = open(os.path.join(HERE, 'vendor', 'morphdom-umd.min.js'), encoding='utf-8').read()
web = open(os.path.join(HERE, 'web', 'web.js'), encoding='utf-8').read() + '\n' + open(os.path.join(HERE, 'web', 'nav.js'), encoding='utf-8').read()
auth_js = open(os.path.join(HERE, 'web', 'auth.js'), encoding='utf-8').read()
auth_html = open(os.path.join(HERE, 'web', 'auth.html'), encoding='utf-8').read()
auth_css = open(os.path.join(HERE, 'web', 'auth.css'), encoding='utf-8').read()

bundle = morph + '\n' + web + '\n' + rt + '\n' + js + '\n'
ver = hashlib.sha256((bundle + auth_js + auth_css + tpl + ios_web.CSS).encode()).hexdigest()[:10]

# The mock's helmet: drop inline <style> into the page's style file so CSP needs no inline script.
styles = '\n'.join(re.findall(r'<style>(.*?)</style>', helmet, re.S))
links = '\n'.join(re.findall(r'<link[^>]*>', helmet))

page = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#FFFFFF">
<meta name="robots" content="noindex,nofollow">
<meta name="referrer" content="no-referrer">
<title>BirthPrep Intelligence</title>
<link rel="icon" href="/app/icon/icon-192.png" type="image/png">
<link rel="apple-touch-icon" sizes="180x180" href="/app/icon/apple-touch-icon.png">
<link rel="manifest" href="/app/icon/manifest.json">
<meta name="apple-mobile-web-app-title" content="BPI">
{links}
<link rel="stylesheet" href="/app/app.css?v={ver}">
</head>
<body>
{auth_html}
<div id="appwrap" hidden>
<div id="app"><div id="boot"><span class="boot-logo">BPI</span></div></div>
<div id="sync" role="status" aria-live="polite"></div>
<template id="tpl">{tpl}</template>
</div>
<script src="/app/bpi.js?v={ver}"></script>
<script src="/app/qrcode.js?v={ver}"></script>
<script src="/app/auth.js?v={ver}"></script>
</body>
</html>
'''
css = styles + '''
html,body{height:100%;background:#F3F4EF}
#boot{display:flex;height:100dvh;align-items:center;justify-content:center}
.boot-logo{font-family:Georgia,serif;font-weight:600;font-size:22px;color:#2E5547;letter-spacing:.02em}
#sync{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(84px + env(safe-area-inset-bottom));background:#26301B;color:#fff;font-size:12px;padding:6px 12px;border-radius:14px;opacity:0;transition:opacity .3s;pointer-events:none;z-index:50;font-family:'Noto Sans JP',sans-serif}
#sync.on{opacity:.92}
/* パソコン：メニューを左に置き、読む幅を広げる */
@media (min-width:1000px){
.rt{max-width:940px!important;display:grid!important;grid-template-columns:210px minmax(0,1fr);grid-template-rows:auto minmax(0,1fr)}
.rt>header{grid-column:1/-1}
.rt>main{grid-column:2;grid-row:2;padding:16px 28px 60px!important}
.rt>nav{grid-column:1;grid-row:2;height:auto!important;align-self:start;display:flex!important;flex-direction:column;gap:4px;padding:18px 12px!important;border-top:0!important;background:transparent!important}
.rt>nav>button{flex-direction:row!important;justify-content:flex-start!important;gap:12px!important;height:48px;padding:0 14px!important;font-size:15px!important;border-radius:12px}
.rt>nav>button:hover{background:#E6E8DF}
.rt>nav>button>span{width:26px!important;height:26px!important;margin:0 -2px!important;box-shadow:none!important}
.rt>nav>button>span svg{width:15px;height:15px}
.rt>nav>button:nth-child(3){order:-1}.rt>nav>button:first-child{order:-2}
#sync{bottom:28px}
.rt .ov{position:fixed!important;align-items:center!important;justify-content:center}
.rt .ov>div{width:100%;max-width:620px!important;max-height:86dvh!important;border-radius:20px!important}
.rt img[src*="hero.jpg"]{object-fit:contain!important}
.rt section:has(>img[src*="hero.jpg"]){background:#F5F6F0!important}
}
''' + auth_css + ios_web.CSS

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, 'img'))
# 画面は / で表示されるので、写真は絶対パス（/app/img/）で指定する
page = re.sub(r'src="img/([^"]+)"', lambda m: f'src="/app/img/{m.group(1)}?v={ver}"', page)
assert 'src="img/' not in page and 'url(img/' not in page + css and '"img/' not in bundle
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
open(os.path.join(OUT, 'app.css'), 'w', encoding='utf-8').write(css)
open(os.path.join(OUT, 'bpi.js'), 'w', encoding='utf-8').write(bundle)
open(os.path.join(OUT, 'auth.js'), 'w', encoding='utf-8').write(auth_js)
shutil.copy(os.path.join(HERE, 'web', 'qrcode.js'), os.path.join(OUT, 'qrcode.js'))  # MIT, Kazuhiko Arase
for f in sorted(set(re.findall(r'src="(img/[^"]+)"', tpl))):
    ios_web.image(os.path.join(os.path.dirname(SRC), f), os.path.join(OUT, f))
os.system('python3 /tmp/bpi-pub/src/icon/make_icons.py')  # ホーム画面用アイコン
print('built', OUT, 'selects', nsel, 'ver', ver, 'bundle', len(bundle))
