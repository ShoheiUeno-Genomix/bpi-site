"""ブラウザ版だけの見た目と操作（2026-12-27）。サイトの区ページと同じ色・角丸・余白にそろえる。
保存する項目・認証・通信の仕組みは変えない（runtime.js の KEEP に新しいキーは足していない）。"""
import re, colorsys

def one(x, a, b):
    assert x.count(a) == 1, (x.count(a), a[:90])
    return x.replace(a, b)

# 色：黄緑寄りの緑 → サイトの緑
COL = [('background:#26301B', 'background:#2E5547'), ('#26301B', '#1F3D33'), ('#4F6A2E', '#2E5547'), ('#3A4A24', '#24463A'),
       ('#5E7A3A', '#4A7565'), ('#6E8650', '#5F8878'), ('#8C9A70', '#7FA193'), ('#8A9178', '#8B9A93'), ('#A8C07A', '#A3C2B5'), ('#A9B78A', '#A3BBB0'), ('#C3CDA5', '#BFD0C8'),
       ('#D3DCBB', '#CFDED7'), ('#DEE5CC', '#DCE8E2'), ('#DDE3CF', '#DCE5E0'), ('#E7EBDD', '#E6EEEA'), ('#EEF2E4', '#EAF1ED'), ('#F5F7F0', '#F4F8F6'),
       ('#E4E4DF', '#E6E8E4'), ('#F2F2EF', '#F3F4F1'), ('rgba(24,30,16,.42)', 'rgba(20,28,24,.38)'), ('rgba(38,48,27', 'rgba(31,61,51')]
def recolor(x):
    for a, b in COL: x = x.replace(a, b)
    return x

SV = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
CHEV = '<span class="cv" aria-hidden="true">›</span>'

def template(t):
    # --- 上の帯：検索・お知らせ・設定の3つだけにして、押しやすい大きさに ---
    i = t.index('<button x-onClick="{{goSet}}" aria-label="設定"'); j = t.index('</button>', i) + 9
    t = t[:i] + '<button class="h-b" x-onClick="{{goSet}}" aria-label="設定とアカウント">' + SV % '<circle cx="12" cy="8.5" r="3.6"/><path d="M4.8 20c.9-3.6 3.8-5.6 7.2-5.6s6.3 2 7.2 5.6"/>' + '</button>' + t[j:]
    t = one(t, '<button aria-label="お知らせ" x-onClick="{{ntOpenFn}}" style="position:relative;width:36px;height:36px;border-radius:18px;display:flex;align-items:center;justify-content:center">',
            '<button class="h-b h-search" x-onClick="{{srch.open}}" aria-label="さがす">' + SV % '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>' + '<span class="h-st">手続き・買い物をさがす</span></button>\n<button class="h-b" aria-label="お知らせ" x-onClick="{{ntOpenFn}}">')

    # --- 各画面の題名：絵を右に小さく置き、一覧がすぐ見えるようにする ---
    pat = r'<h1 style="font-size:28px;margin:4px 4px 12px">(買い物|手続き|AIデスク)</h1>\s*<div style="position:relative;border-radius:20px;overflow:hidden;[^"]*"><img src="([^"]+)"[^>]*></div>'
    t, n = re.subn(pat, r'<div class="hd"><h1>\1</h1><img src="\2" alt=""></div>', t); assert n == 3, n
    t, n = re.subn(r'<h1 style="font-size:28px;margin:4px 4px 12px">健診</h1>\s*<sc-if value="\{\{kBanner\}\}"[^>]*><div [^>]*><img src="([^"]+)"[^>]*></div>\s*</sc-if>', r'<div class="hd"><h1>健診</h1><img src="\1" alt=""></div>', t); assert n == 1
    i = t.index('value="{{isBody}}"'); j = t.index('<div style="position:relative', i); k = t.index('</div>', j) + 6
    src = re.search(r'src="([^"]+)"', t[j:k]).group(1)
    t = t[:j] + '<button class="bk" x-onClick="{{goHome}}">‹ ホーム</button><div class="hd"><h1>{{partnerName}}の記録</h1><img src="%s" alt=""></div>' % src + t[k:]
    i = t.index('value="{{isGuide}}"'); j = t.index('>', i) + 1
    t = t[:j] + '<button class="bk" x-onClick="{{goHome}}">‹ ホーム</button>' + t[j:]
    t = t.replace('<button x-onClick="{{goHome}}" style="font-size:13px;font-weight:700;color:#4F6A2E;padding:4px 0">‹ ホーム</button>', '<button class="bk" x-onClick="{{goHome}}">‹ ホーム</button>')

    # --- ホーム：パソコンでは2列（スマホの順番はそのまま） ---
    h = t.index('<sc-if value="{{isHome}}"')
    a = t.index('<sc-if value="{{decDone}}"', h)
    b = t.index('<section style="position:relative;border-radius:22px;overflow:hidden;background:#FFFFFF;height:200px', a)
    c = t.index('<h2 style="font-size:20px;margin:28px 4px 10px">準備</h2>', b)
    d = t.index('<h2 style="font-size:20px;margin:28px 4px 10px">{{partnerName}}の記録</h2>', c)
    e = t.index('<sc-if value="{{isPrep}}"', d); e = t.rindex('</sc-if>', d, e)
    links = '<h2 style="font-size:20px;margin:28px 4px 10px">くわしく調べる</h2><div class="rows lk"><sc-for list="{{srch.links}}" as="l"><a href="{{l.u}}" target="_blank" rel="noopener"><span>{{l.t}}</span><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 16L16.5 7.5M9 7h8v8"/></svg><span class="vh">（新しいタブで開きます）</span></a></sc-for></div>'
    A, B, C, D = t[a:b], t[b:c], t[c:d], t[d:e] + links
    t = t[:a] + f'<div class="hm"><div class="hml"><div class="o1">{A}</div><div class="o3">{C}</div></div><div class="hmr"><div class="o2">{B}</div><div class="o4">{D}</div></div></div>' + t[e:]

    t = t.replace('<button x-onClick="{{goRoad}}" style="font-size:13px;font-weight:700;color:#4F6A2E">', '<button x-onClick="{{goRoad}}" style="min-height:44px;margin:-12px 0;padding:0 4px;font-size:15px;font-weight:600;color:#4F6A2E">')
    # --- 手続き：進み具合と絞り込み ---
    t = one(t, '<sc-for list="{{procGroups}}" as="g" hint-placeholder-count="2">',
        '<div class="pg"><div class="pg-t"><span>完了</span><b class="num">{{pf.d}}</b><span class="num"> / {{pf.t}}件</span></div><div class="pg-b"><i style="width:{{pf.pc}}%"></i></div></div>'
        '<div class="scroll fc" role="group" aria-label="手続きの絞り込み"><sc-for list="{{pf.chips}}" as="f"><button aria-pressed="{{f.on}}" x-onClick="{{f.pick}}">{{f.l}}<span class="num">{{f.n}}</span></button></sc-for></div>'
        '<sc-if value="{{pf.empty}}"><p class="em">この条件の手続きは、すべて終わりました。</p></sc-if>\n<sc-for list="{{procGroups}}" as="g" hint-placeholder-count="2">')
    # 期限を名前の下に移し、行全体を押せるようにする
    t = one(t, '<span style="display:block;font-size:13px;color:#3A3A3C">担当 {{it.who}}</span>\n</span>\n</button>\n<span style="{{it.dueStyle}}">{{it.due}}</span>',
        '<span class="sb"><b class="{{it.dueCls}}">{{it.due}}</b><span>{{it.who}}</span></span>\n</span>\n' + CHEV + '</button>')

    # --- 詳細の画面：閉じるボタンを付ける ---
    t, n = re.subn(r'(<button aria-label="閉じる" x-onClick="(\{\{\w+\}\})" style="position:absolute;inset:0"></button>\s*<div class="[^"]*sh") style="([^"]*)">\s*<div style="width:40px;height:4px;[^"]*"></div>',
        r'\1 role="dialog" aria-modal="true" tabindex="-1" style="\3"><div class="gb"><i></i><button class="gx" aria-label="閉じる" x-onClick="\2"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>', t); assert n == 6, n
    t = t.replace('aria-label="閉じる" x-onClick="{{', 'aria-label="閉じる" tabindex="-1" x-onClick="{{').replace('class="gx" aria-label="閉じる" tabindex="-1"', 'class="gx" aria-label="閉じる"')

    # --- さがす ---
    s = '''<sc-if value="{{srch.on}}">
<div class="ov so" style="position:absolute;inset:0;background:rgba(24,30,16,.42);display:flex;align-items:flex-end;z-index:9">
<button aria-label="閉じる" tabindex="-1" x-onClick="{{srch.close}}" style="position:absolute;inset:0"></button>
<div class="scroll sh sr" role="dialog" aria-modal="true" aria-label="さがす" tabindex="-1">
<div class="sr-h"><label class="sr-i"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg><input id="sr-q" type="search" enterkeyhint="search" autocomplete="off" placeholder="例：母子手帳、育休" aria-label="手続き・買い物・ガイドをさがす" x-onInput="{{srch.type}}"></label><button class="sr-x" x-onClick="{{srch.close}}">閉じる</button></div>
<sc-if value="{{srch.none}}"><p class="em">見つかりませんでした。短い言葉（例：給付金、健診）で試してください。</p></sc-if>
<sc-for list="{{srch.groups}}" as="g"><h2>{{g.t}}</h2><div class="rows"><sc-for list="{{g.l}}" as="r"><button x-onClick="{{r.go}}"><span class="sr-n">{{r.n}}<sc-if value="{{r.s}}"><small>{{r.s}}</small></sc-if></span><sc-if value="{{r.done}}"><em>完了</em></sc-if>''' + CHEV + '''</button></sc-for></div></sc-for>
</div></div></sc-if>
'''
    i = t.index('<sc-if value="{{sheetOpen}}"')
    t = t[:i] + s + t[i:]

    # --- 設定：アカウントの入口 ---
    i = t.index('value="{{isSet}}"'); i = t.index('</p>', i) + 4
    t = t[:i] + '<button class="acr" x-onClick="{{srch.acct}}"><span>アカウント<small>パスワード・2段階認証・ログアウト</small></span>' + CHEV + '</button>' + t[i:]

    t = t.replace('<nav style="', '<nav aria-label="メニュー" style="', 1)
    t = one(t, '<button x-onClick="{{goAi}}" aria-label="AIデスク" style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;font-size:11px;font-weight:600;color:{{aiNavColor}}"><span style="width:48px;height:48px;margin-top:-16px;border-radius:24px;background:linear-gradient(135deg,#4F6A2E,#26301B 65%);color:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 4px 12px rgba(38,48,27,.3)">',
            '<button x-onClick="{{goAi}}" aria-label="AIデスク" style="{{navAi}}"><span style="display:block;height:22px">')
    for k in ('Home', 'Prep', 'Proc', 'Ken'):
        t = one(t, '<button x-onClick="{{go%s}}" style="{{nav%s}}">' % (k, k), '<button x-onClick="{{go%s}}" style="{{nav%s}}">' % (k, k))
    t = t.replace('<span class="num" style="color:#3A3A3C"> · 期限 {{q.due}}</span>', '<span class="num" style="color:#3A3A3C"> · {{q.due}}</span>')
    t = t.replace('font-size:12px', 'font-size:13px').replace('min-width:16px;height:16px;border-radius:8px;background:#C0392B;color:#fff;font-size:13px', 'min-width:16px;height:16px;border-radius:8px;background:#C0392B;color:#fff;font-size:11px')
    # 切り替えの角丸をそろえる
    t = t.replace('background:#E4E4DF;border-radius:10px;padding:2px', 'background:#E4E4DF;border-radius:14px;padding:3px')
    return recolor(t)

BASE = 'https://bpi.genomix.co.jp'
LINKS = {'setagaya': [('世田谷区のガイド（制度・窓口）', '/tokyo/setagaya'), ('病院を地図でさがす', '/hospitals'), ('産後ケアの施設', '/tokyo/setagaya/sango-care'), ('一時預かり・シッター', '/tokyo/setagaya/sitter-azukari'), ('夜間・休日の診療', '/tokyo/setagaya/yakan-kyujitsu'), ('コラム', '/columns')],
         'minato': [('港区のガイド（制度・窓口）', '/tokyo/minato'), ('病院を地図でさがす', '/tokyo/minato/hospitals'), ('出産費用の助成（最大31万円）', '/tokyo/minato/shussan-josei'), ('産後ケアの施設', '/tokyo/minato/sango-care'), ('一時預かり・シッター', '/tokyo/minato/sitter-azukari'), ('夜間・休日の診療', '/tokyo/minato/yakan-kyujitsu'), ('コラム', '/columns')],
         'chuo': [('中央区のガイド（制度・窓口）', '/tokyo/chuo'), ('聖路加と近くの病院をさがす', '/tokyo/chuo/hospitals'), ('タクシー券と江戸バス', '/tokyo/chuo/taxi-bus'), ('誕生祝品（5万円分）', '/tokyo/chuo/shussan-okane'), ('産後ケアの施設', '/tokyo/chuo/sango-care'), ('一時預かり・シッター', '/tokyo/chuo/sitter-azukari'), ('夜間・休日の診療', '/tokyo/chuo/yakan-kyujitsu'), ('コラム', '/columns')]}

def script(js):
    js = one(js, '7月出産なのでダブルガーゼや綿100%。', '素材はダブルガーゼや綿100%。')
    js = one(js, "roadLanes:rLanes.map(([l,c],li)=>({l,style:'display:inline-block", "roadLanes:rLanes.map(([l,c],li)=>({l,style:'position:relative;z-index:6;display:inline-block")
    js = one(js, "style:'height:32px;padding:0 14px;border-radius:16px;font-size:13px;font-weight:500;'+(s.filter===k", "style:'height:44px;padding:0 18px;border-radius:22px;font-size:15px;font-weight:600;'+(s.filter===k")
    js = one(js, "const segStyle=on=>'border-radius:8px;padding:7px 4px;text-align:center;font-size:13px", "const segStyle=on=>'border-radius:11px;min-height:40px;padding:7px 4px;text-align:center;font-size:14px")
    js = one(js, "style:'border-radius:9px;padding:8px 4px;text-align:center;font-size:13px", "style:'border-radius:11px;padding:8px 4px;text-align:center;font-size:14px")
    js = js.replace("' · 期限 '", "' · '")
    js = one(js, "'+(s.tab===k?'color:#4F6A2E':'color:#3A3A3C;font-weight:500');", "'+(s.tab===k?'color:#4F6A2E;background:rgba(46,85,71,.10)':'color:#3A3A3C;font-weight:500');")
    js = one(js, "navKen:nav('ken'),", "navKen:nav('ken'),navAi:nav('ai'),")
    js = one(js, "const procItems=procs.map(p=>({...mkItem({...p,t:''}),", "const procItems=procs.map(p=>({...mkItem({...p,t:''}),dueCls:s.done[p.id]?'dn':'du',")
    old = "const procGroups=group(procItems,'g')"
    js = one(js, old, """const pMe=LOC.me||'自分',pPt=LOC.pt||'パートナー',pT={all:()=>true,todo:x=>!x.done,me:x=>!x.done&&(x.who===LOC.me||x.who==='ふたり'),pt:x=>!x.done&&(x.who===LOC.pt||x.who==='ふたり')},pF=pT[s.procF]?s.procF:'all';
    const pDone=procItems.filter(x=>x.done).length,pf={d:pDone,t:procItems.length,pc:Math.round(pDone/procItems.length*100),empty:!procItems.some(pT[pF]),chips:[['all','すべて'],['todo','未完了'],['me',pMe+'がやる'],['pt',pPt+'がやる']].map(([k,l])=>({l,n:procItems.filter(pT[k]).length,on:pF===k?'true':'false',pick:()=>set({procF:k})}))};
    const procGroups=group(procItems.filter(pT[pF]),'g')""")
    links = '({' + ','.join(k + ':[' + ','.join("{t:'%s',u:'%s'}" % (a, BASE + b) for a, b in v) + ']' for k, v in LINKS.items()) + '})[WD]'
    srch = """pf,srch:(()=>{const nz=x=>String(x||'').normalize('NFKC').toLowerCase().replace(/[ァ-ヶ]/g,c=>String.fromCharCode(c.charCodeAt(0)-96)).replace(/[\\s・（）()「」]/g,'');
        const AL={'だっこ':'抱っこ','ぼしてちょう':'母子手帳','いくきゅう':'育休','さんきゅう':'産休','けんしん':'健診','じんつう':'陣痛','むつう':'無痛'},q0=nz(s.searchQ),q=AL[q0]||q0,off={searchOpen:null,searchQ:''};
        const o={on:!!s.searchOpen,links:%s,open:()=>{set({searchOpen:true,searchQ:''});Promise.resolve().then(()=>{const e=document.getElementById('sr-q');if(e)e.focus();});},close:()=>set(off),type:e=>set({searchQ:e.target.value}),acct:()=>{const b=document.getElementById('acct-open');if(b)b.click();},groups:[],none:false};
        if(!o.on)return o;
        const SC=[['今日やること・予定','home',{},'ほーむ 今日 予定日 週数'],['買い物リスト','prep',{phase:'preg'},'準備品 購入'],['入院バッグ','prep',{phase:'bag'},'入院 持ち物 陣痛'],['産後に買うもの','prep',{phase:'stock'},'出産後 おむつ'],['申請・手続き','proc',{},'届出 給付金 お金 助成'],['もらえるお金','proc',{},'給付金 助成 一時金 児童手当'],['AIデスク','ai',{},'依頼文 claude chatgpt'],['健診メモ','ken',{kView:'rec'},'エコー 受診 記録'],['検査のスケジュール','ken',{kView:'test'},'血液 貧血 nipt'],['健診で聞くこと','ken',{kView:'ask'},'質問'],['医療費の記録','ken',{kView:'money'},'領収書 医療費控除 確定申告'],['体重の記録','body',{bodyView:'w'},'体調'],['食事の記録','body',{bodyView:'f'},'カロリー ごはん'],['全体ロードマップ','road',{},'予定 スケジュール 時期'],['育児ガイド','guide',{},'沐浴 授乳 ミルク げっぷ 抱っこ'],['設定（予定日・病院・区と町名）','set',{},'名前 アカウント パスワード ログアウト']];
        const go=(t,x)=>()=>set({...off,tab:t,...x}),sc=SC.map(([n,t,x,k])=>({n,k,go:go(t,x)}));
        if(!q){o.groups=[{t:'画面から選ぶ',l:sc}];return o;}
        const hit=(n,k)=>{const a=nz(n);return a.indexOf(q)>=0?2:nz(k).indexOf(q)>=0?1:0;};
        const pick=l=>l.map(x=>({x,p:hit(x.n,x.k)})).filter(y=>y.p).sort((a,b)=>b.p-a.p).map(y=>y.x);
        const pr=pick(procs.map(p=>({n:p.n,k:[p.w,p.where,p.need].join(' '),s:p.due+' · '+p.who,done:!!s.done[p.id],go:()=>set({...off,tab:'proc',sheet:{kind:'proc',id:p.id}})})));
        const it=pick(items.map(p=>({n:p.n,k:[p.g,p.w].join(' '),s:p.g,done:!!s.done[p.id],go:()=>set({...off,tab:'prep',phase:p.ph,sheet:{kind:'item',id:p.id}})})));
        const gd=pick(guides.map(g=>({n:g.title,k:[g.kicker].concat((g.steps||[]).map(x=>x.t)).join(' '),s:g.kicker,go:go('guide',{})})));
        o.groups=[['手続き',pr],['買い物',it],['育児ガイド',gd],['画面',pick(sc)]].filter(g=>g[1].length).map(([t,l])=>({t:t+'（'+l.length+'件）',l:l.slice(0,20)}));
        o.none=!o.groups.length;return o;})(),""" % links
    js = one(js, "isHome:s.tab==='home',", srch + "isHome:s.tab==='home',")
    js = js.replace('font-size:12px', 'font-size:13px')
    return recolor(js)

def runtime(rt):
    rt = one(rt, "    this.state = Object.assign({}, this.state, next);\n    FT.schedule();", "    const prev = this.state;\n    this.state = Object.assign({}, prev, next);\n    FT.schedule();\n    if (window.BPI_NAV) window.BPI_NAV(this, prev, this.state, next);")
    return one(rt, "for (const t of ['click', 'change']) root", "for (const t of ['click', 'change', 'input']) root")

def image(src, dst):
    """線画の黄緑をサイトの緑に寄せる（形は変えない）。"""
    from PIL import Image
    import numpy as np
    im = Image.open(src).convert('RGB'); a = np.asarray(im).astype('float32') / 255
    mx, mn = a.max(2), a.min(2); sat = (mx - mn) / np.maximum(mx, 1e-3)
    w = np.clip((sat - .12) / .25, 0, 1)[..., None]                      # 色のある所だけ
    lum = (a @ np.array([.299, .587, .114], 'float32'))[..., None]
    base = np.array([0x2E, 0x55, 0x47], 'float32') / 255; bl = float(base @ np.array([.299, .587, .114]))
    tgt = np.where(lum < bl, base * (lum / bl), base + (1 - base) * ((lum - bl) / (1 - bl)))
    out = a * (1 - w) + tgt * w
    k = np.clip((lum - .88) / .07, 0, 1) * (1 - w); out = out * (1 - k) + k   # 地のクリーム色は白に
    Image.fromarray((np.clip(out, 0, 1) * 255).astype('uint8')).save(dst, quality=88, optimize=True, progressive=True)

CSS = '''
/* ===== 2026-12-27 サイトと同じ型：白い角丸のカード・浮かぶメニュー・44px以上の押す所 ===== */
html,body{background:#F3F4F1}
.rt{background:#F3F4F1!important;color:#1D1D1F;font-family:-apple-system,BlinkMacSystemFont,'Hiragino Sans','Noto Sans JP',Inter,sans-serif!important}
.rt h1{letter-spacing:.005em;font-weight:700}.rt h2{letter-spacing:.01em}
.rt button:focus-visible,.rt a:focus-visible,.rt summary:focus-visible,.rt select:focus-visible,#undo button:focus-visible{outline:3px solid #7FA193;outline-offset:2px;border-radius:12px}
.rt .sh:focus{outline:none}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.cv{font-size:20px;color:#7A807C;flex:none}
#acct-open{opacity:0!important;pointer-events:none!important;width:1px!important;height:1px!important;overflow:hidden}
.rt>header{padding:0 12px 0 20px!important}
.rt>header>div:last-child{gap:2px!important}
.h-b{position:relative;width:44px;height:44px;border-radius:22px;display:flex!important;align-items:center;justify-content:center;color:#1F3D33!important}
.h-st{display:none}
.rt>main{padding:8px 16px calc(112px + env(safe-area-inset-bottom))!important;scroll-padding-bottom:110px;overscroll-behavior:contain}
.hd{display:flex;align-items:center;justify-content:space-between;gap:16px;margin:4px 0 16px 4px}
.hd h1{font-size:30px;margin:0;line-height:1.25}
.hd img{width:128px;height:76px;object-fit:cover;object-position:center 40%;border-radius:20px;flex:none;background:#fff}
.bk{min-height:44px;font-size:15px!important;font-weight:600!important;color:#2E5547!important;padding:0 12px 0 4px!important}
.hm{display:flex;flex-direction:column}.hml,.hmr{display:contents}.o1{order:1}.o2{order:2}.o3{order:3}.o4{order:4}.o1,.o2,.o3,.o4{min-width:0}
.rows>*+*,.rows>sc-for>*+*{border-top-color:#EBEDEA}
.rt button[aria-label="完了にする"],.rt button[aria-label="用意した"]{position:relative}
.rt button[aria-label="完了にする"]::before,.rt button[aria-label="用意した"]::before{content:"";position:absolute;inset:-12px -8px -12px -14px}
.sb{display:flex;flex-wrap:wrap;gap:2px 10px;margin-top:3px;font-size:14px;line-height:1.5;color:#465049}
.sb b{font-weight:600}.sb .du{color:#6B5729}.sb .dn{font-weight:400}
.lk{background:#fff;border-radius:20px;padding:0 18px}
.lk a{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:54px;font-size:16px;color:#1D1D1F}.lk svg{color:#2E5547;flex:none}
.pg{margin:22px 4px 0}.pg-t{display:flex;align-items:baseline;gap:4px;font-size:15px;color:#465049}.pg-t b{font-size:22px;color:#1D1D1F;margin-left:4px}
.pg-b{height:8px;border-radius:4px;background:#E1E5E1;margin-top:8px;overflow:hidden}.pg-b i{display:block;height:100%;border-radius:4px;background:#2E5547;transition:width .3s}
.fc{display:flex;gap:8px;overflow-x:auto;margin:16px -16px 0;padding:2px 16px 4px}
.fc button{flex:none;min-height:44px;padding:0 16px;border-radius:22px;background:#fff;font-size:15px;font-weight:600;white-space:nowrap}
.fc button span{margin-left:6px;font-weight:500;color:#465049}
.fc button[aria-pressed=true]{background:#2E5547;color:#fff}.fc button[aria-pressed=true] span{color:#fff}
.em{margin:20px 4px;font-size:16px;line-height:1.8;color:#3A3A3C}
.acr{display:flex!important;width:100%;align-items:center;justify-content:space-between;margin-top:16px!important;border-radius:20px;background:#fff!important;padding:14px 16px!important;font-size:16px!important}
.acr small{display:block;font-size:14px;color:#465049;margin-top:2px}
.rt section:has(>img[src*="hero.jpg"]){background:#fff!important}
/* 下のメニュー */
.rt>nav{position:absolute;left:12px;right:12px;bottom:calc(10px + env(safe-area-inset-bottom));height:66px!important;padding:5px!important;border:0!important;border-radius:33px;background:rgba(255,255,255,.82)!important;-webkit-backdrop-filter:saturate(180%) blur(20px);backdrop-filter:saturate(180%) blur(20px);box-shadow:0 6px 28px rgba(20,40,32,.14),0 0 0 .5px rgba(20,40,32,.08);z-index:3}
.rt>nav>button{border-radius:28px;transition:background-color .2s}
/* 詳細の画面 */
.rt .ov .sh{border-radius:28px 28px 0 0!important;padding-bottom:calc(28px + env(safe-area-inset-bottom))!important;padding-top:0!important}
.gb{position:sticky;top:0;z-index:2;height:52px;margin:0 -20px;padding:0 12px;display:flex;align-items:center;justify-content:flex-end;background:linear-gradient(#fff 72%,rgba(255,255,255,0))}
.gb i{position:absolute;left:50%;top:9px;width:38px;height:5px;margin-left:-19px;border-radius:3px;background:#D5D8D5}
.gx{width:44px;height:44px;display:flex!important;align-items:center;justify-content:center;color:#465049!important;position:relative;z-index:0}
.gx::before{content:"";position:absolute;inset:6px;border-radius:50%;background:#EEF0ED;z-index:-1}
.rt .sr{position:relative;width:100%;height:92%;overflow-y:auto;background:#F3F4F1;padding:0 16px 40px!important;box-sizing:border-box}
.sr-h{position:sticky;top:0;z-index:2;display:flex;align-items:center;gap:6px;margin:0 -16px;padding:14px 8px 10px 16px;background:#F3F4F1}
.sr-i{flex:1;min-width:0;display:flex;align-items:center;gap:8px;height:48px;padding:0 14px;border-radius:16px;background:#fff;color:#465049}
.sr-i:focus-within{box-shadow:0 0 0 2px #2E5547}
.sr-i input{flex:1;min-width:0;height:100%;border:0;background:none;outline:0;font:inherit;font-size:17px!important;color:#1D1D1F;-webkit-appearance:none;appearance:none}.sr-i input::placeholder{color:#6A736E}
.sr-x{min-height:44px;padding:0 10px!important;font-size:16px!important;font-weight:600!important;color:#2E5547!important;white-space:nowrap}
.sr h2{font-size:15px;margin:18px 4px 8px;color:#465049}.sr .rows{background:#fff;border-radius:20px;padding:0 16px}
.sr .rows button{display:flex;width:100%;align-items:center;gap:12px;min-height:54px;padding:10px 0}
.sr-n{flex:1;min-width:0;font-size:16px;line-height:1.45}.sr-n small{display:block;font-size:14px;color:#465049;margin-top:2px}
.sr em{font-style:normal;font-size:13px;font-weight:600;color:#2E5547;background:#EAF1ED;border-radius:10px;padding:3px 9px;flex:none}
/* 取り消しの帯・保存の知らせ */
#undo{position:fixed;left:50%;bottom:calc(88px + env(safe-area-inset-bottom));transform:translate(-50%,16px);display:flex;align-items:center;gap:6px;padding:4px 6px 4px 20px;border-radius:26px;background:#1F2E28;color:#fff;font:500 15px/1.4 -apple-system,'Hiragino Sans','Noto Sans JP',sans-serif;white-space:nowrap;box-shadow:0 8px 28px rgba(0,0,0,.22);opacity:0;visibility:hidden;transition:opacity .2s,transform .2s,visibility .2s;z-index:55}
#undo.on{opacity:1;visibility:visible;transform:translate(-50%,0)}
#undo button{min-height:44px;padding:0 14px;font-weight:700;color:#BFE3D3}
#sync{background:#1F2E28;bottom:auto;top:calc(12px + env(safe-area-inset-top));font-size:13px;padding:8px 16px;border-radius:18px;z-index:58}
.ac-sh{border-radius:28px 28px 0 0}.ac-d,.ac-pc{border-radius:18px;border-color:#E1E5E1}.au{background:#F3F4F1}
.au-btn{border-radius:16px!important}
@media (min-width:521px) and (max-width:999px){.rt .ov{position:fixed!important;justify-content:center}.rt .ov .sh{max-width:600px}.rt{max-width:640px!important}.rt img[src*="hero.jpg"]{object-fit:contain!important}}
@media (max-width:360px){.hd img{width:100px;height:64px}.hd h1{font-size:26px}}
@media (min-width:1000px){
.rt{max-width:1160px!important;grid-template-columns:220px minmax(0,1fr);column-gap:12px}
.rt>header{padding:0 28px 0 24px!important;height:72px!important}
.rt>header>div:last-child{gap:8px!important}
.h-search{width:300px!important;justify-content:flex-start!important;gap:10px;padding:0 16px!important;background:#fff!important}.h-st{display:block;font-size:15px;color:#465049}
.h-b:hover{background:#E9ECE8!important}
.rt>main{padding:12px 28px 72px!important}
.rt>nav{position:static;box-shadow:none;border-radius:0;background:transparent!important;-webkit-backdrop-filter:none;backdrop-filter:none;padding:12px!important;height:auto!important}
.rt>nav>button{border-radius:16px!important;height:52px;font-size:16px!important}
.rt>nav>button:nth-child(3){order:0}.rt>nav>button:first-child{order:0}
.rt>nav>button>span{width:22px!important;height:22px!important;margin:0!important}.rt>nav>button>span svg{width:22px;height:22px}
.hm{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:28px;align-items:start}.hml,.hmr{display:block}
.hmr>.o2>section:first-child{margin-top:4px!important}
.hd img{width:200px;height:96px}
.rt .rows>div:hover,.rt .rows>button:hover,.lk a:hover{background:linear-gradient(90deg,transparent,#F4F7F5 8%,#F4F7F5 92%,transparent)}
.fc{margin-left:0;margin-right:0;padding-left:0;flex-wrap:wrap}
/* 詳細は右側に出し、一覧を見ながら確かめられる */
.rt .ov{align-items:stretch!important;justify-content:flex-end!important;background:rgba(20,28,24,.22)!important}
.rt .ov>div.sh{width:min(520px,46vw)!important;max-width:none!important;height:auto!important;max-height:none!important;margin:12px;border-radius:28px!important;padding-left:28px!important;padding-right:28px!important;overflow-y:auto;box-shadow:0 16px 60px rgba(0,0,0,.16)}
.gb{margin:0 -16px}.gb i{display:none}
.rt .so{justify-content:center!important;align-items:flex-start!important}
.rt .so>div.sr{width:min(640px,80vw)!important;margin:64px 0 0;max-height:calc(100dvh - 128px)!important}
.sr-h{margin:0 -28px;padding:20px 20px 12px 28px}
@starting-style{.rt .ov .sh{transform:translateX(40px)}.rt .so .sh{transform:translateY(-12px)}}
.ac{align-items:stretch;justify-content:flex-end;background:rgba(20,28,24,.22)}.ac-sh{width:min(520px,46vw);max-height:none;margin:12px;border-radius:28px;padding:22px 28px}
#undo{bottom:28px}
}
@media (prefers-reduced-motion:reduce){#undo,.pg-b i,.rt>nav>button{transition:none}}
'''
