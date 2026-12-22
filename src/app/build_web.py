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
init2 = re.sub(r"prof:\{name:'上野 翔平'[^}]*\}", "prof:{name:'',age:'',town:this.towns()[0][0],office:'',partner:'',work:'kaisha',hosp:this.hosps()[0].id,edd:new Date(Date.now()+200*864e5).toISOString().slice(0,10)}", init2, count=1)
init2 = init2.replace("ownerData:true", "ownerData:false")
k = init2.index('visits:[')
init2 = init2[:k] + 'visits:[] };'
assert '翔平' not in init2 and 'もも' not in init2 and '恵比寿' not in init2, init2
js = js[:i] + init2 + js[j:]

# Personal details written into fixed texts of the owner's version.
REPL = [
    ('サイズ（ももちゃん：身長155cm）と、', 'サイズ（必要なら身長などを書き足してください）と、'),
    ('担当は翔平さん。', ''),
    ("due:'1/12の健診'", "due:'次の健診で'"),
    ("due:'6/18まで'", "due:'開始の2週間前まで'"),
    ("w:'正期産に入る6/11までに。'", "w:'正期産（37週）に入るまでに取り付けておく。'"),
    ("'入院バッグ（5/21までに）'", "'入院バッグ（35週までに）'"),
    ("'5/21までに入院バッグを玄関に。'", "'35週ごろまでに入院バッグを玄関に。'"),
    ("need:['出産予定日（7/2）'", "need:['出産予定日'"),
    ("n:'駐車場の契約 → 車庫証明 → 納車',where:'経堂・ガリバー世田谷'", "n:'（車を用意する場合）駐車場の契約 → 車庫証明 → 納車',where:'自宅近く'"),
    ("'車庫証明（ガリバーの代行も可）'", "'車庫証明（販売店の代行も可）'"),
    ("aiText:'経堂の月極駐車場を検索して", "aiText:'自宅近くの月極駐車場を検索して"),
]
tpl = tpl.replace('パートナーと同じ画面を見て、一緒に進めます', 'スマホでもパソコンでも、同じ内容を見られます')

# 公開するコードに、持ち主の家族の情報を残さない（全体で同じ置き換えをするので、名前の差し替え処理はそのまま動く）
ANON = [
    ('例：上野 翔平', '例：山田 太郎'), ('例：ももちゃん', '例：はなこさん'),
    ('上野 翔平', '山田 太郎'),
    ('ももちゃん', '〈パートナー〉'), ("'もも'", "'〈パートナー〉'"), ('/ママ|もも/', '/ママ|〈パートナー〉/'),
    ('翔平', '〈本人〉'),
    ('恵比寿ウィメンズクリニック', 'かかりつけの産婦人科'), ('恵比寿で', 'かかりつけ医で'), ('|恵比寿/', '|かかりつけ/'), ('恵比寿の紹介状', '紹介状'),
    ('身長155cm・妊娠前47kg。', '妊娠前の体重を47kgとした計算例です。'),
]
for a, b in REPL:
    assert a in js, a
    js = js.replace(a, b)
for a, b in ANON:
    js = js.replace(a, b); tpl = tpl.replace(a, b)
for w in ['翔平', 'ももちゃん', '恵比寿', '155cm', '上野 ']:
    assert w not in js and w not in tpl, w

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

morph = open(os.path.join(HERE, 'vendor', 'morphdom-umd.min.js'), encoding='utf-8').read()
web = open(os.path.join(HERE, 'web', 'web.js'), encoding='utf-8').read()
auth_js = open(os.path.join(HERE, 'web', 'auth.js'), encoding='utf-8').read()
auth_html = open(os.path.join(HERE, 'web', 'auth.html'), encoding='utf-8').read()
auth_css = open(os.path.join(HERE, 'web', 'auth.css'), encoding='utf-8').read()

bundle = morph + '\n' + web + '\n' + rt + '\n' + js + '\n'
ver = hashlib.sha256((bundle + auth_js + auth_css).encode()).hexdigest()[:10]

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
''' + auth_css

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, 'img'))
# 画面は / で表示されるので、写真は絶対パス（/app/img/）で指定する
page = page.replace('src="img/', 'src="/app/img/')
assert 'src="img/' not in page and 'url(img/' not in page + css and '"img/' not in bundle
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
open(os.path.join(OUT, 'app.css'), 'w', encoding='utf-8').write(css)
open(os.path.join(OUT, 'bpi.js'), 'w', encoding='utf-8').write(bundle)
open(os.path.join(OUT, 'auth.js'), 'w', encoding='utf-8').write(auth_js)
shutil.copy(os.path.join(HERE, 'web', 'qrcode.js'), os.path.join(OUT, 'qrcode.js'))  # MIT, Kazuhiko Arase
for f in sorted(set(re.findall(r'src="(img/[^"]+)"', tpl))):
    shutil.copy(os.path.join(os.path.dirname(SRC), f), os.path.join(OUT, f))
print('built', OUT, 'selects', nsel, 'ver', ver, 'bundle', len(bundle))
