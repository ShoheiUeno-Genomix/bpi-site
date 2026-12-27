# 「〇〇区で出産できる病院」ページ：地図・特徴の早見表・施設ごとのカード
import navdata, html,re,math
from urllib.parse import quote
import hosp_sets
D=None
def use(slug):
    """どの区の病院を書き出すか"""
    global D; D=hosp_sets.get(slug); globals().update({'H1':None,'INTRO':None,'TITLE2':None,'QNOTE':''}); globals().update({k:v for k,v in vars(D).items() if k!='C'})
    return D
E=html.escape
def svg(p,c='ic'): return f'<svg class="{c}" viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'
CSS='''
.hs-top{max-width:880px;margin:0 auto;padding:24px 20px 4px;text-align:center}
.hs-top h1{margin:0;font-family:var(--serif);font-weight:600;font-size:clamp(23px,6.2vw,34px);line-height:1.55;color:var(--matcha-900)}
.hs-top p{margin:12px auto 0;max-width:640px;font-size:14.5px;line-height:1.9;color:var(--ink-2);text-align:left}
.hsec{max-width:1040px;margin:0 auto;padding:28px 20px 0}
.hsec>h2{margin:0;font-family:var(--serif);font-weight:600;font-size:21px;line-height:1.6;color:var(--matcha-900)}
.hsec>.sub{margin:6px 0 0;font-size:14px;line-height:1.85;color:var(--ink-2)}
.hm-wrap{margin-top:14px;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}
#hmap{height:min(112vw,470px);background:#E9ECE6;z-index:0}
.hm-side{padding:16px}
.hm-pick[hidden]{display:none}
.hm-pick>p{margin:0 0 8px;font-size:14px;font-weight:700;color:var(--ink)}
.hm-row{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.hm-row select,.hm-row button{width:100%;min-height:46px;padding:0 10px;border:1px solid var(--ink-2);border-radius:4px;background:#fff;color:var(--ink);font:500 16px var(--sans)}
.hm-row select:disabled{border-color:var(--line);color:var(--ink-2)}
.hm-row button{grid-column:1/-1;border-color:var(--matcha-900);color:var(--matcha-900);font-weight:700;font-size:14px;cursor:pointer}
.hm-pick>p.hm-msg{margin:10px 0 0;font-weight:400;font-size:12.5px;line-height:1.75;color:var(--ink-2)}
.hm-list{list-style:none;margin:14px 0 0;padding:0;border-top:1px solid var(--line)}
.hm-list a{display:flex;justify-content:space-between;align-items:center;gap:10px;min-height:44px;padding:6px 2px;border-bottom:1px solid var(--line);color:var(--ink);font-size:14.5px;font-weight:700;text-decoration:none;line-height:1.5}
.hm-list a:hover{color:var(--matcha-900);background:#F6F7F3}
.hm-list .mn{flex:none;font-size:13.5px;color:var(--matcha-900);font-variant-numeric:tabular-nums}
.hm-list .mn::after{content:"↓";margin-left:8px;font-weight:400;color:var(--ink-2)}
.hpin{width:0!important;height:0!important}
.hpin i{position:absolute;left:-9px;top:-22px;width:18px;height:18px;border:2px solid #fff;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:var(--matcha-900);box-shadow:0 1px 3px rgba(0,0,0,.35)}
.hpin i::after{content:"";position:absolute;left:4px;top:4px;width:6px;height:6px;border-radius:50%;background:#fff}
.hpin b{position:absolute;white-space:nowrap;padding:1px 5px;border-radius:3px;background:rgba(255,255,255,.94);box-shadow:0 0 0 1px rgba(31,74,58,.35);font:700 11.5px/1.5 var(--sans);color:var(--matcha-900)}
.hpin-right b{left:12px;top:-22px}.hpin-left b{right:12px;top:-22px}.hpin-top b{left:0;top:-44px;transform:translateX(-50%)}.hpin-bottom b{left:0;top:4px;transform:translateX(-50%)}
.hpin:hover{z-index:9999!important}.hpin:hover b{background:var(--matcha-900);color:#fff}
.hhome i{position:absolute;left:-8px;top:-8px;width:16px;height:16px;border:3px solid #fff;border-radius:50%;background:#B5562B;box-shadow:0 1px 4px rgba(0,0,0,.45)}
.hhome b{position:absolute;left:0;top:12px;transform:translateX(-50%);white-space:nowrap;padding:1px 6px;border-radius:3px;background:#B5562B;color:#fff;font:700 11.5px/1.5 var(--sans)}
#hmap .leaflet-popup-content{margin:14px 16px;font-family:var(--sans);line-height:1.6}
#hmap .pn{display:block;font-size:15px;color:var(--ink)}#hmap .pm{display:block;margin-top:2px;font-size:12.5px;color:var(--ink-2)}
#hmap .pa,#hmap .pb{display:flex;align-items:center;justify-content:center;min-height:44px;margin-top:8px;padding:0 10px;border:1px solid var(--matcha-900);border-radius:4px;font-size:13px;font-weight:700;text-decoration:none;color:var(--matcha-900)}
#hmap .pa{background:var(--matcha-900);color:#fff}
#hmap .leaflet-control-attribution a{color:var(--ink-2)}
.hq{overflow-x:auto;margin:14px -20px 0;padding:0 20px 6px;-webkit-overflow-scrolling:touch}
.hq table{border-collapse:separate;border-spacing:0;min-width:830px;width:100%;background:#fff;border:1px solid var(--line)}
.hq th,.hq td{border-bottom:1px solid var(--line);text-align:center;vertical-align:middle}
.hq thead th{padding:10px 4px 8px;font-size:11.5px;font-weight:700;line-height:1.45;color:var(--ink);white-space:pre-line;border-bottom:2px solid var(--matcha-900);background:#fff}
.hq thead .ic{display:block;width:24px;height:24px;margin:0 auto 4px}
.hq tbody th{position:sticky;left:0;z-index:1;width:9.6em;min-width:9.6em;padding:0;background:#fff;text-align:left;border-right:1px solid var(--line)}
.hq thead th:first-child{position:sticky;left:0;z-index:2;border-right:1px solid var(--line)}
.hq tbody th a{display:flex;align-items:center;min-height:44px;padding:6px 8px;font-size:13px;line-height:1.45;font-weight:700;color:var(--matcha-900);text-decoration:none}
.hq td i{display:inline-block;width:14px;height:14px;border-radius:50%;background:var(--matcha-900);vertical-align:middle}
.hq td span{color:#B5AEA0}
.hq tr:last-child th,.hq tr:last-child td{border-bottom:0}
.hq-n{margin:8px 0 0;font-size:12.5px;line-height:1.8;color:var(--ink-2)}
.ic{fill:none;stroke:var(--matcha-900);stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
.hs-filter{margin-top:14px;display:grid;gap:14px}
.hs-fg{display:flex;flex-wrap:wrap;gap:8px}
.hs-fg>span{flex:0 0 100%;font-size:12.5px;color:var(--ink-2)}
.hs-fg button{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 13px;border:1px solid var(--ink-2);border-radius:4px;background:#fff;color:var(--ink);font:500 13.5px var(--sans);cursor:pointer}
.hs-fg button .ic{width:20px;height:20px}
.hs-fg button[aria-pressed=true]{background:var(--matcha-900);border-color:var(--matcha-900);color:#fff}
.hs-fg button[aria-pressed=true] .ic{stroke:#fff}
.hs-count{margin:16px 0 0;font-size:13.5px;font-weight:700;color:var(--ink)}
.hl{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:32px}
.hcard{scroll-margin-top:76px;border:1px solid #BFC8BF;border-radius:8px;overflow:hidden;background:#fff;outline:0}
.hcard[hidden]{display:none}
.hcard.hit{box-shadow:0 0 0 4px #C9A96A}
.hc-h{padding:14px 16px 13px;background:var(--matcha-900);color:#fff}
.hc-h h3{margin:0;font-family:var(--serif);font-weight:600;font-size:20px;line-height:1.45;color:#fff}
.hc-h p{margin:2px 0 0;font-size:12.5px;line-height:1.6;color:#DDE6DE}
.hc-img{margin:0;background:#F0F4EF;border-bottom:1px solid var(--line)}
.hc-img img{width:100%;aspect-ratio:16/9;object-fit:contain}
.hc-b{padding:16px}
.hc-c{margin:0;font-family:var(--serif);font-weight:600;font-size:18.5px;line-height:1.65;color:var(--matcha-900)}
.hc-p{list-style:none;margin:10px 0 0;padding:0}
.hc-p li{position:relative;margin-top:7px;padding-left:16px;font-size:14.5px;line-height:1.8;color:var(--ink)}
.hc-p li::before{content:"";position:absolute;left:2px;top:.78em;width:6px;height:6px;background:var(--matcha-900)}
.hc-s{margin:20px 0 0;padding-top:14px;border-top:1px solid var(--line)}
.hc-s h4{margin:0 0 8px;font-size:13px;font-weight:700;color:var(--ink-2)}
.hf{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px}
.hf li{display:flex;flex-direction:column;align-items:center;gap:4px;padding:8px 1px 7px;border:1px solid var(--line);border-radius:4px;text-align:center;font-size:10.5px;line-height:1.4;color:#767065;white-space:pre-line;font-feature-settings:"palt"}
.hf .ic{width:24px;height:24px;stroke:#BDB6A8}
.hf li.on{border-color:var(--matcha-900);background:#E4EBE3;color:var(--matcha-900);font-weight:700}.hf li.on .ic{stroke:var(--matcha-900);stroke-width:1.7}
.hc-ad{margin:0;font-size:14px;line-height:1.75}.hc-ad span{display:block;font-size:13px;color:var(--ink-2)}
.hc-ad .tm{margin-top:4px;font-size:14.5px;font-weight:700;color:#8A3F1D}.hc-ad .tm[hidden]{display:none}
.go{display:flex;align-items:center;justify-content:center;gap:6px;min-height:46px;margin-top:10px;border:1px solid var(--matcha-900);border-radius:4px;font-size:14px;font-weight:700;color:var(--matcha-900);text-decoration:none}
.mets{display:grid;gap:14px}
.ml{margin:0;font-size:12.5px;color:var(--ink-2)}
.mv{margin:0;font-size:22px;font-weight:700;line-height:1.35;color:var(--ink);font-feature-settings:"palt"}
.mv span{margin-left:2px;font-size:13px}
.met small{display:block;font-size:12px;color:var(--ink-2);line-height:1.5}
.scale{position:relative;height:10px;margin:8px 0 0;background:#E6E1D6}
.scale .band{position:absolute;top:0;bottom:0;background:#8FA596}
.scale .med{position:absolute;top:-4px;bottom:-4px;width:3px;margin-left:-1px;background:var(--matcha-900)}
.scale .ref{position:absolute;top:-3px;bottom:-3px;width:0;border-left:1px dashed #7A6235}
.ticks{position:relative;height:16px;margin-top:4px;font-size:10.5px;color:var(--ink-2)}
.ticks span{position:absolute;transform:translateX(-50%);white-space:nowrap}
.ticks span:nth-child(1){left:9.1%;transform:translateX(-2px);color:#7A6235}.ticks span:nth-child(2){left:54.5%}.ticks span:nth-child(3){right:0;left:auto;transform:none}
.ticks.t3 span:nth-child(1){left:28.8%;transform:translateX(-50%);color:var(--ink-2)}.ticks.t3 span:nth-child(2){left:57.5%}.ticks.t3 span:nth-child(3){left:86.3%;right:auto;transform:translateX(-50%)}
.bar{height:10px;margin-top:8px;background:#E6E1D6}.bar span{display:block;height:100%;background:var(--matcha-900)}
.more{margin-top:16px;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.more summary{min-height:48px;display:flex;align-items:center;justify-content:space-between;font-size:14px;font-weight:700;color:var(--matcha-900);cursor:pointer;list-style:none}
.more summary::-webkit-details-marker{display:none}
.more summary::after{content:"＋";font-weight:400}.more[open] summary::after{content:"－"}
.more dl{display:grid;grid-template-columns:9.5em 1fr;margin:0 0 12px;font-size:13.5px;line-height:1.65}
.more dt{padding:7px 8px 7px 0;color:var(--ink-2);border-top:1px solid var(--line)}.more dd{margin:0;padding:7px 0;border-top:1px solid var(--line);color:var(--ink)}
.acts{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:14px}
.acts a,.acts span{display:flex;align-items:center;justify-content:center;min-height:46px;padding:0 8px;border:1px solid var(--matcha-900);border-radius:4px;font-size:14px;font-weight:700;color:var(--matcha-900);text-decoration:none;text-align:center;line-height:1.4}
.acts a.tel{background:var(--matcha-900);color:#fff}
.acts a.navi{grid-column:1/-1}
.acts span{border-color:var(--line);color:var(--ink-2);font-weight:500;font-size:12.5px}
.hs-empty{margin:20px 0 0;font-size:14px;color:var(--ink-2)}
.hs-note{max-width:880px;margin:28px auto 0;padding:0 20px 80px}
.hs-pub{margin-top:24px;padding-bottom:0}.hs-note h3{margin:20px 0 0;font-size:15px;font-weight:700;color:var(--ink)}
.hs-note h2{margin:32px 0 0;font-family:var(--serif);font-weight:600;font-size:18px;color:var(--matcha-900)}
.hs-note p,.hs-note li{font-size:14px;line-height:1.9;color:var(--ink-2)}
.hs-note ul{padding-left:1.2em}.hs-note a{color:var(--matcha-900)}
@media (min-width:901px){
.hs-top{padding-top:44px}.hs-top p{text-align:center}
.hsec{padding-top:44px}.hsec>h2{font-size:25px}
.hm-wrap{display:grid;grid-template-columns:minmax(0,1fr) 340px}
#hmap{height:auto;min-height:640px}.hm-side{border-left:1px solid var(--line);padding:18px 20px}
.hm-list a{min-height:36px;padding:3px 2px;font-size:14px}
.hq{margin-left:0;margin-right:0;padding:0 0 6px}
.hpin b{font-size:12.5px}
.hl{gap:40px}
.hc-h{padding:16px 24px;display:flex;align-items:baseline;gap:16px}.hc-h h3{font-size:23px}
.hc-b{padding:24px;display:grid;grid-template-columns:380px minmax(0,1fr);gap:0 32px;grid-template-areas:"i t" "i t" "a f"}
.hc-img{grid-area:i;align-self:start;border:1px solid var(--line);border-radius:4px;overflow:hidden}
.hc-t{grid-area:t}.hc-c{font-size:21px}
.hc-a{grid-area:a}.hc-f{grid-area:f}
.hf{grid-template-columns:repeat(5,1fr)}.hf li{font-size:12px;padding:10px 4px 9px}
.hc-m{grid-column:1/-1}.mets{grid-template-columns:1fr 1fr;gap:32px}
.more{grid-column:1/-1}.more dl{grid-template-columns:11em 1fr 11em 1fr}.more dt:nth-of-type(even){padding-left:20px}
.acts{grid-column:1/-1;grid-template-columns:repeat(3,1fr)}.acts a.navi{grid-column:auto}
}
@media (max-width:900px){.hc-b{padding:0 0 16px}.hc-t{padding:16px 16px 0}.hc-s,.more,.acts{margin-left:16px;margin-right:16px}.hc-s{padding-left:0}}
'''
def leaflet_css():  # 地図の装飾はページに組み込む（公開直後に404が端末へ残る事故を防ぐ）
    s=open('css/leaflet.css').read(); s=re.sub(r'/\*.*?\*/','',s,flags=re.S); s=re.sub(r'\.leaflet-(?:control-layers-toggle|retina|default-icon-path)[^{]*\{[^}]*\}','',s)
    return re.sub(r'\s*([{};,:])\s*',r'\1',re.sub(r'\s+',' ',s)).replace(';}','}')
def card(h):
    n=h['navi']; x=DETAIL[n]; hosp=h['kind'].startswith('病院'); has=HAS[n].split(); ct,pts=ABOUT[n]
    ku=re.match('東京都(.+?区)',h['addr'])[1]; town=h['addr'].replace('東京都'+ku,'')
    man=lambda s: float(s.replace('万円',''))
    lo,hi=[man(v) for v in x['cost'][1].split('〜')]; med=man(x['cost'][0]); pct=lambda v:max(0,min(100,(v-40)/(CMAX-40)*100))
    cost=(f'<div class="scale" aria-hidden="true"><span class="band" style="left:{pct(lo):.1f}%;width:{pct(hi)-pct(lo):.1f}%"></span><span class="med" style="left:{pct(med):.1f}%"></span><span class="ref" style="left:{pct(50):.1f}%"></span></div>'
          +('<div class="ticks" aria-hidden="true"><span>出産育児一時金50万</span><span>100万</span><span>150万</span></div>' if CMAX==150 else f'<div class="ticks" aria-hidden="true"><span style="left:{pct(50):.1f}%">出産育児一時金50万</span><span style="left:{pct(100):.1f}%">100万</span><span style="left:{pct(150):.1f}%;right:auto;transform:translateX(-50%)">150万</span></div>'))
    bn=[int(v) for v in re.findall(r'\d+',(h.get('births') or '0').replace(',',''))]; bw=math.log10(max(sum(bn)/max(1,len(bn)),10))/math.log10(3000)*100
    birth=f'<div class="bar" aria-hidden="true"><span style="width:{bw:.0f}%"></span></div><div class="ticks t3" aria-hidden="true"><span>10件</span><span>100件</span><span>1000件</span></div>'
    met=lambda l,v,u,sub,vis: f'<div class="met"><p class="ml">{l}</p><p class="mv">{E(v)}<span>{u}</span></p>{f"<small>{E(sub)}</small>" if sub else ""}{vis}</div>'
    mets=met('出産費用の総額（中央値）',x['cost'][0].replace('万円',''),'万円','半数が '+x['cost'][1]+'・帯がその幅',cost)+met('年間の経腟分娩',(h.get('births') or '—').replace('件',''),'件','&#8203;' and '',birth)
    feats=''.join(f'<li class="{"on" if k in has else ""}">{svg(p)}{E(s)}<span class="vh">{"：あり" if k in has else "：公式サイトなどに記載を確認できず"}</span></li>' for k,s,_,p in FEATS)
    if n==11187: mu='24時間365日（公式サイトの案内。出産なびの登録は24時間対応ではない）'
    elif x['mutsu'] is None: mu='施設に確認'
    else: mu=('24時間対応' if x['mutsu'][0] else '対応')+(f'・{x["mutsu"][1]}' if x['mutsu'][1] else '')
    st=x['staff']; nicu=h.get('nicu') if hosp else None
    rows=[('無痛分娩',mu),('無痛分娩の進め方',(x.get('mutsu_style') or '施設に確認')),
          ('都の無痛分娩費用助成','対象（最大10万円）' if n in TOKYO_MUTSU else '都の一覧に掲載なし'),
          ('立ち会い出産',x['tachi'] if x['tachi']!='あり' else '可（範囲は施設に確認）'),
          ('区の産後ケア（宿泊）',('利用できる'+(f'。{SANGO[n]}' if SANGO[n] else '')) if n in SANGO else '区の一覧に掲載なし'),
          ('個室の差額',x['room'] or '施設に確認'),
          ('産科医師・小児科医師・助産師',f'{st[0]}・{st[1]}・{st[2]}'),
          ('周産期センター指定',x['center'] or ('指定なし' if not hosp else '—')),
          ('産科病床・NICU',f'{h.get("beds") or "—"}・{(nicu or "なし") if hosp else "なし"}'),
          ('母子同室','あり' if x['boshi']=='母子同室' else x['boshi']),
          ('里帰り出産の分娩予約',f'妊娠{x["sato"]}まで' if x['sato'] else '施設に確認'),
          ('妊婦健診14回の総額',(x['kenshin']+'（区の助成を引く前）') if x['kenshin'] else '施設に確認'),
          ('産後2週間健診',x['w2']),('入院費用の支払い',x['pay'] or '施設に確認'),
          ('駐車場','あり（井の頭通り側。公式サイトの案内）' if n==11187 else x['parking']),
          ('JALAの無痛分娩施設一覧','掲載あり' if h['jala'] else '掲載なし')]
    if EXTRA: rows[3:3]=EXTRA(h,x)
    if x.get('inhouse'): rows.append(('院内助産','あり'))
    if len(rows)%2: rows.append(('施設の種類',h['kind']))
    more='<details class="more"><summary>体制・健診・支払いなどを見る</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{E(b)}</dd>' for a,b in rows)+'</dl></details>'
    go='https://www.google.com/maps/dir/?api=1&amp;travelmode=driving&amp;destination='+quote(h['name']+' '+h['addr'])
    web=f'<a href="{h["web"]}" target="_blank" rel="noopener" aria-label="{E(h["name"])}の公式サイト（新しいタブ）">公式サイト ↗</a>' if h['web'] else '<span>公式サイトは施設名で検索</span>'
    acc=f'<span>{E(h["access"])}</span>' if h.get('access') else ''
    return f'''<li class="hcard" id="h{n}" tabindex="-1" data-kind="{'hospital' if hosp else 'clinic'}" data-f="{HAS[n]}{' tm' if n in TOKYO_MUTSU else ''}">
<div class="hc-h"><h3>{E(h['name'])}</h3><p>{E(h['kind'])}・{ku if ku!=NAME else ''}{E(re.sub(r'[0-9０-９].*$','',town))}</p></div>
<div class="hc-b">
<figure class="hc-img"><img src="img/h-{n}.webp?v={V}" alt="{ILL_ALT[n]}" width="1280" height="720" loading="lazy"></figure>
<div class="hc-t"><p class="hc-c">{E(ct)}</p><ul class="hc-p">{''.join(f'<li>{E(p)}</li>' for p in pts)}</ul></div>
<div class="hc-s hc-f"><h4>特徴（色つきが該当）</h4><ul class="hf">{feats}</ul></div>
<div class="hc-s hc-a"><h4>場所</h4><p class="hc-ad">{ku}{E(town)}{acc}<span class="tm" hidden></span></p><a class="go" href="{go}" target="_blank" rel="noopener" aria-label="{E(h['name'])}までの道順をGoogleマップで見る（新しいタブ）">Googleマップで道順を見る ↗</a></div>
<div class="hc-s hc-m"><h4>費用と件数</h4><div class="mets">{mets}</div></div>
{more}
<div class="acts"><a class="tel" href="tel:{h['tel'].replace('-','')}" aria-label="{E(h['name'])}に電話する">電話 {h['tel']}</a>{web}<a class="navi" href="https://birth-navi.mhlw.go.jp/facilities/{n}" target="_blank" rel="noopener" aria-label="{E(h['name'])}を出産なびで見る（新しいタブ）">出産なびで見る ↗</a></div>
</div></li>'''
def page(sub_page,old_notes,slug):
    use(slug); N=len(HOSPITALS); W=navdata.of(slug); assert W.n==N
    lst=''.join(f'<li data-i="{h["navi"]}"><a href="#h{h["navi"]}">{E(h["name"])}<span class="mn"></span></a></li>' for h in HOSPITALS)
    th='<th scope="col">医療機関</th>'+''.join(f'<th scope="col">{svg(p)}{E(s)}</th>' for _,s,_,p in FEATS)
    tr=''.join(f'<tr><th scope="row"><a href="#h{h["navi"]}">{E(h["name"])}</a></th>'+''.join('<td><i role="img" aria-label="あり"></i></td>' if k in HAS[h['navi']].split() else '<td><span aria-label="記載を確認できず">－</span></td>' for k,*_ in FEATS)+'</tr>' for h in HOSPITALS)
    fb=''.join(f'<button type="button" aria-pressed="false" data-f="{k}">{svg(p)}{E(s.replace(chr(10),""))}</button>' for k,s,_,p in FEATS)
    body=f'''{navdata.where(slug+"/@hosp")}
<div class="hs-top"><h1>{H1 or NAME+'で出産できる<br>病院・産婦人科の一覧'}</h1>
<p>{(INTRO or NAME+f'内で分娩を扱う{N}の医療機関を、地図と特徴で見比べられるページです。各施設の公式サイトと厚生労働省「出産なび」で確かめた事実だけを、同じ項目でまとめました（<span style="white-space:nowrap">'+'{SITE_CHECKED}</span>確認）。').replace('{SITE_CHECKED}',SITE_CHECKED)}</p></div>
<section class="hsec" id="map"><h2>{NAME}の産婦人科マップ</h2><p class="sub">ピンを押すと、その施設の情報と道順が開きます。陣痛が来てから向かう場所なので、家からの近さも確かめておきましょう。</p>
<div class="hm-wrap"><div id="hmap" role="region" aria-label="{NAME}で出産できる医療機関の地図"></div>
<div class="hm-side"><div class="hm-pick" hidden><p>住んでいる町を選ぶと、車での時間の目安が出ます</p><div class="hm-row"><select id="hm-town" aria-label="町名"><option value="">町名を選ぶ</option></select><select id="hm-cho" aria-label="丁目" disabled><option value="">丁目</option></select><button type="button" id="hm-geo">現在地から調べる</button></div>
<p class="hm-msg" id="hm-msg" aria-live="polite">選んだ町や現在地は、この画面の中だけで使います。どこにも送信しません。</p></div>
<ul class="hm-list">{lst}</ul></div></div>
<p class="hq-n">自宅からの正確な道順と時間は、各施設の「Googleマップで道順を見る」で確かめられます。破水したときや痛みが強いときは、移動の前に施設へ電話して指示を受けてください。</p></section>
<section class="hsec" id="compare"><h2>特徴の早見表</h2><p class="sub">10の項目を、全施設で同じようにそろえました。施設名を押すと、くわしい情報に移ります。</p>
<div class="hq" tabindex="0" role="region" aria-label="特徴の早見表（横に動かせます）"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>
<p class="hq-n">●は、公式サイトか出産なびで確認できた項目です。「－」は記載を確認できなかったもので、対応していないという意味ではありません。条件や対象は施設ごとに違います。{QNOTE}</p></section>
<section class="hsec" id="list"><h2>施設ごとの情報</h2>
<div class="hs-filter" role="group" aria-label="絞り込み"><div class="hs-fg"><span>施設の種類</span><button type="button" aria-pressed="true" data-k="all">すべて</button><button type="button" aria-pressed="false" data-k="hospital">病院</button><button type="button" aria-pressed="false" data-k="clinic">診療所</button></div>
<div class="hs-fg"><span>希望する特徴（いくつでも）</span>{fb}<button type="button" aria-pressed="false" data-f="tm">都の無痛分娩助成の対象</button></div></div>
<p class="hs-count" id="hs-count" aria-live="polite">{N}施設を五十音順に表示しています</p>
<ul class="hl" id="hl">{''.join(card(h) for h in HOSPITALS)}</ul>
<p class="hs-empty" id="hs-empty" hidden>条件に合う施設はありません。希望する特徴を減らしてみてください。</p></section>
{old_notes}
<script>
(function(){{var K=[].slice.call(document.querySelectorAll('.hs-fg button[data-k]')),F=[].slice.call(document.querySelectorAll('.hs-fg button[data-f]')),C=[].slice.call(document.querySelectorAll('.hcard')),c=document.getElementById('hs-count'),e=document.getElementById('hs-empty'),k='all';
function on(b,v){{b.setAttribute('aria-pressed',v?'true':'false')}}
function run(){{var f=F.filter(function(b){{return b.getAttribute('aria-pressed')==='true'}}).map(function(b){{return b.dataset.f}}),n=0;C.forEach(function(l){{var h=l.dataset.f.split(' '),ok=(k==='all'||l.dataset.kind===k)&&f.every(function(x){{return h.indexOf(x)>=0}});l.hidden=!ok;if(ok)n++}});c.textContent=n+'施設を五十音順に表示しています';e.hidden=n>0}}
K.forEach(function(b){{b.addEventListener('click',function(){{k=b.dataset.k;K.forEach(function(x){{on(x,x===b)}});run()}})}});
F.forEach(function(b){{b.addEventListener('click',function(){{on(b,b.getAttribute('aria-pressed')!=='true');run()}})}});
window.hospReset=function(){{k='all';K.forEach(function(x){{on(x,x.dataset.k==='all')}});F.forEach(function(x){{on(x,false)}});run()}};
document.querySelectorAll('.hq a').forEach(function(a){{a.addEventListener('click',function(){{window.hospReset()}})}});}})();
</script>
<script src="js/leaflet.js?v=1.9.4" defer></script><script src="js/{MAPJS}?v=2" defer></script>'''
    return sub_page(*(TITLE2 or (NAME+'で出産できる病院・産婦人科の一覧と地図',NAME+'内で分娩を扱う医療機関を地図と特徴で比較')),body,leaflet_css()+CSS+'.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}.hf li{position:relative}')
