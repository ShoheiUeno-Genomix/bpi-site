"""区のガイド・専用ページ・病院ページの見た目（iPhone風、2026-12-27）。
文章・部品・URLは変えず、最後に読み込む css/ward.css だけで見た目を上書きする。
body に id="hi" を付けたページだけに効く。ここを直したら gen_pages.py を動かす（apply() が呼ばれる）。"""
import re, glob

CSS = r'''
@ {--ivory:#F3F4F1;--line:#E1E5E0;--c:#fff;--fill:#E6E9E4;--sub:#465049;--when:#6B5729;--ch:#7C8782;--serif:var(--sans);--sans:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Noto Sans JP","Yu Gothic UI",sans-serif;background:var(--ivory);line-height:1.6}
/* 上の帯・パンくず・見出し */
.hdr{background:rgba(243,244,241,.86);-webkit-backdrop-filter:blur(18px) saturate(1.6);backdrop-filter:blur(18px) saturate(1.6);border-bottom:0;box-shadow:0 .5px 0 rgba(20,35,29,.16)}
.menu-btn{background:#fff;box-shadow:0 1px 8px rgba(20,35,29,.10)}
.crumbs,.crumbs a{color:var(--sub);text-decoration:none}.crumbs b{font-weight:600}
h1{font-weight:700;line-height:1.3;letter-spacing:-.01em;color:var(--ink)}
.wd h1 .t1,.hs-top h1 .t1,.tk h1 .t1{display:block;font-size:clamp(24px,6.75vw,40px);line-height:1.32;text-wrap:balance}
.wd h1 .t2,.hs-top h1 .t2{display:block;margin-top:8px;font-size:clamp(18px,4.9vw,24px);font-weight:600;line-height:1.5;letter-spacing:0;color:var(--matcha);text-wrap:balance}
.wd .ameta{font-size:13px;color:var(--sub)}
.wd .lead{color:var(--ink);font-weight:400}
.wd h2{font-weight:700;color:var(--ink);letter-spacing:-.005em}
.ws h2{border-top:0;padding-top:0;font-size:24px;line-height:1.45}
.wd h3{font-weight:700;color:var(--ink);font-size:19px}
.wi{border-radius:24px}.wh{margin-top:24px}
/* 検索マップ */
.wd h2.gh{font-size:24px;line-height:1.45;color:var(--ink)}
.qm-w>span:first-child,.qm-f label>span:first-child,.qm-h,.wd.art .qm-h{font-size:15px;font-weight:600;color:var(--sub);padding-left:4px}
.qm-s select{height:56px;border-radius:18px;background:var(--c);color:var(--ink);font-weight:600;padding-left:52px}.qm-s svg{left:16px;top:15px;color:var(--matcha)}
.qm-s::after{top:21px;border-color:var(--matcha)}
.qm-i input{height:56px;border:0;border-radius:18px;background:var(--c);font-size:17px;padding-left:52px}.qm-i svg{left:16px;top:15px;color:var(--matcha)}.qm-i input::placeholder{color:#66716B}
.qm-c button{border:0;border-radius:22px;padding:0 17px;background:var(--c);font-size:15px;font-weight:500}
.qm-t,.qm-t.t2{gap:3px;padding:4px;border-radius:24px;background:var(--fill)}
.qm-t button,.qm-t.t2 button{border:0;border-radius:20px;background:transparent;color:var(--ink)}.qm-t.t3 button{min-height:80px;gap:5px}.qm-t.t2 button{min-height:58px}
.qm-t button[aria-pressed=true]{background:var(--c);color:var(--matcha);box-shadow:0 1px 6px rgba(20,35,29,.12)}
.qm-t button::before,.qm-t button::after,.qm-t button[aria-pressed=true]::after,.t3 button+button::before{content:none}
.qm-m h3,.wd.art .qm-m h3{border:0;font-size:22px;font-weight:700;color:var(--ink);padding:0 4px 14px}.qm-m h3 small{font-size:14px;color:var(--sub)}
.qm-m ul,.wd.art .qm-m ul,.qm-r ul,.wd.art .qm-r ul{overflow:hidden;border-radius:24px;background:var(--c)}
.qm li a{grid-template-columns:38px 1fr;gap:0 14px;padding:16px 40px 16px 16px;min-height:80px;border:0}
.qm li+li a::before{content:"";position:absolute;left:68px;right:0;top:0;border-top:1px solid var(--line)}
.qm-r li a{grid-template-columns:1fr;padding-left:20px}.qm-r li+li a::before{left:20px}
.qm li svg{width:38px;height:38px;padding:6px;border-radius:11px;background:var(--matcha);color:#fff}
.qm li b,.qm li a b{font-size:17px;font-weight:600;color:var(--ink)}.qm li i{margin-top:2px;font-size:14.5px;color:var(--sub)}
.qm li a::after,.qo a::after,.gn a::after{right:20px;width:8px;height:8px;border-width:2px 2px 0 0;border-color:var(--ch)}
.qm li a[aria-current]{margin:0;padding-left:16px;padding-right:84px;background:#EAF0EB}.qm li a[aria-current]::after{width:auto;height:auto;border:0;white-space:nowrap;right:18px;color:var(--matcha);font-weight:600}
.qm-r>p,.wd.art .qm-r>p{border:0;padding:0 4px 14px;font-size:17px}.qm-r em{font-weight:600;color:var(--when)}.qm-r button,.wd-ic,.arel .back a,.qd-h button,.qo a,.sm-j a{border:0;border-radius:26px}
.qm-r button{background:var(--c);color:var(--matcha);min-height:48px;padding:0 22px}
.qo a{border-radius:24px;padding:18px 44px 18px 18px}.qo svg{width:38px;height:38px;padding:6px;border-radius:11px;background:var(--matcha);color:#fff}.qo b{font-weight:600;color:var(--ink)}
.qd-h{border:0}.qd-h h2{font-size:22px;font-weight:700;color:var(--ink)}.qd-h button{background:#fff;color:var(--matcha);font-weight:600}
.qd-t{margin-top:12px;overflow:hidden;border-radius:24px;background:#fff}.qd-t a{padding-left:52px;padding-right:20px;border-color:var(--line)}.qd-t li:last-child a{border:0}.qd-t a[aria-current]{background:#EAF0EB;font-weight:600}.qd-t a::before{left:20px;font-size:16px;color:var(--matcha)}
/* お知らせ */
.wd-no{border:0;border-radius:20px;background:#F4EBDA;padding:0 20px}.wd-no summary{font-weight:600}.wd-no summary::after{right:2px}
/* 章（スマホで開閉） */
.ac button{font-size:18px;font-weight:600;color:var(--ink)}
/* 白い面にのせる図・道具・質問 */
.wd .fig,.wd-tool,.wd .toc,.afaq>details,.arefs>details,.wd .gn{background:var(--c);border:0;border-radius:24px}
.wd .fig{padding:24px 24px 22px;margin-top:28px}.wd .fig .fig-t{margin-bottom:20px!important;padding-top:0;font-size:19px!important;font-weight:700;line-height:1.5!important}
.wd .fig figcaption{border:0;padding-top:0;margin-top:18px;font-size:14px;color:var(--sub)}.wd.art .fig-src{font-size:12.5px!important;color:#5A655F;margin-top:12px!important}
.wd .fig h3{border:0;padding:0 0 4px;font-size:16px;font-weight:600;color:var(--matcha)}
.rg details,.ml details,.dl details,.ml2 details,.i3 li,.ck li,.wt2 td,.wd-l li,.hs li{border-color:var(--line)}.rg details:last-child,.ml details:last-of-type,.dl details:last-child,.ml2 details:last-child{border-bottom:0}
.rg summary::after,.ml summary::after,.dl summary::after,.arefs summary::after,.wd-no summary::after,.ml2 summary::after{border-color:var(--ch);border-width:0 2px 2px 0}
.rg summary b,.ml summary b,.ml2 summary{font-weight:600}.rg summary span{font-size:14.5px;font-weight:500;color:var(--when)}
.wd dt{font-weight:600;color:var(--sub)}.wd dl{background:var(--ivory);border-radius:16px;padding:16px 18px!important;margin:0 0 18px}
.fl .ic,.i3 .ic{width:40px;height:40px;padding:7px;border-radius:12px;background:var(--matcha);stroke:#fff;stroke-width:1.6}
.fl li::before{border-color:#BFCBC3;border-width:0 0 0 2px;left:19px}.fl .w,.wd.art .fl .w,.tl b,.s3 span{font-weight:600;color:var(--when)}.fl b,.s3 b{font-weight:600;color:var(--ink)}.art .fl .h{color:var(--matcha);font-weight:600}
.i3 b{font-weight:600}.i3 strong,.hs b{font-weight:700;color:var(--ink)}
.ck li::before{width:22px;height:22px;top:12px;left:0;border:1.8px solid #A9B5AD;border-radius:50%}.ck li{padding-left:38px}.wd.art .ck.x li::before{border-radius:0}
.tl li{border-left:2px solid #BFCBC3}.tl li::before{background:var(--matcha);box-shadow:0 0 0 4px #fff}
.s3{counter-reset:s}.s3 li,.wd.art .s3 li{counter-increment:s;margin:0;padding:18px 0 18px 48px;border:0;border-top:1px solid var(--line)}.s3 li:first-child,.wd.art .s3 li:first-child{border-top:0;padding-top:0}.wd.art .s3 li+li{margin-top:0}
.s3 li::before,.wd.art .s3 li+li::before{content:counter(s);position:absolute;left:0;top:18px;width:32px;height:32px;margin:0;border:0;border-radius:50%;background:#E4ECE7;color:var(--matcha);font-size:15px;font-weight:700;line-height:32px;text-align:center;transform:none}.wd.art .s3 li:first-child::before{top:0}
.s3 em{color:var(--sub)}
.sb{gap:3px;overflow:hidden;border-radius:14px}.sb i{font-weight:600;background:var(--matcha)}.sb i+i{background:#B9CDBF}
.ml .br,.ml .br i{height:6px;border-radius:3px}.ml .br{background:var(--fill)}.ml .br i{background:var(--matcha)}.ml .am{font-weight:600;color:var(--ink)}
.dp .ax{border-color:#A9B5AD}.dp .ax i{background:var(--matcha)}
.wm text{font-weight:700}.dl{border:0}.dl summary i{border:0;border-radius:5px;box-shadow:inset 0 0 0 1px rgba(20,35,29,.25)}.dl summary b{color:var(--ink);font-weight:600}
.wt2 th{border-bottom:1px solid var(--line);font-weight:600;color:var(--sub)}.wt2 tr:last-child td{border-bottom:0}.wt2 td:first-child{font-weight:600}.wt2.num td+td{font-weight:600}.wt2 td b{color:var(--matcha)}
.wd-tool{padding:8px 22px 24px}.wd-f input,.wd-f select{border:0;border-radius:14px;background:#EFF1ED;font-size:17px;font-weight:600;color:var(--matcha)}.wd-f label{font-weight:600}
.wd-of{border:0;border-radius:18px;background:#EAF0EB;padding:18px 20px}.wd-now{font-size:18px!important}.wd-l .d{font-weight:600;color:var(--when)}.wd-l b{font-weight:600;font-size:17px}.wd-l span{font-size:14.5px;color:var(--sub)}.wd-l li:last-child{border:0}.wd-l li.past{opacity:1}.wd-l li.past b,.wd-l li.past .d{color:var(--sub)}.wd-l li.now .d::after{border-radius:9px;padding:2px 9px;background:var(--matcha)}
.wd-ic{background:var(--matcha);color:#fff;min-height:54px;font-size:17px;font-weight:600}.wd-ic[hidden]{display:none}
.wd .toc{padding:22px 24px 10px}.wd .toc p{font-size:15px;font-weight:600;color:var(--sub)}.wd .toc ol{margin-top:4px}.wd .toc a{font-size:17px;border-color:var(--line);color:var(--ink)}.wd .toc li:last-child a{padding-bottom:14px}
.afaq>details{margin-top:12px;padding:0 24px;border-bottom:0}.afaq>h2+details{margin-top:24px}.wd .afaq summary{font-weight:600}.afaq summary::after,.wd .afaq details[open]>summary::after{font-family:var(--sans);font-weight:300;font-size:26px;color:var(--matcha);right:0}
.arefs>details{margin-top:24px;padding:0 24px;border-bottom:0}.arefs summary{font-weight:600}
.wd .gn{overflow:hidden}.wd .gn.qk{margin-top:20px}.gn a{padding-left:24px;padding-right:48px;border-color:var(--line);font-weight:600;color:var(--ink)}.gn a:last-child{border:0}.gn span{color:var(--sub)}
.nx a,.wd.art .nx a{border-radius:24px;background:var(--matcha);padding-left:24px}.nx b{font-weight:700}
.sp{border:0}
/* 下の固定ボタン：浮かせる */
.wd .wn{background:rgba(243,244,241,.9);border:0;-webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px)}.wn a[aria-current]{border-color:var(--matcha);font-weight:600}
.gl-s p{border:0;font-weight:700;color:var(--ink)}.gl-s a{border:0;border-radius:10px;padding:7px 12px}.gl-s nav{overflow-x:hidden}.gl-s p a,.gl-s .all{border:0;padding-left:0}.gl-s a[aria-current]{background:#E4ECE7}
/* 病院ページ */
.hs-top{text-align:left;max-width:1040px}.hs-top p{margin-left:0;text-align:left;font-size:16px;color:var(--ink)}
.hsec>h2,.hs-note h2{font-size:24px;font-weight:700;color:var(--ink)}.hsec>.sub{font-size:15.5px;color:var(--ink)}
.hm-wrap,.hcard{border:0;border-radius:28px;background:var(--c)}.hm-side{padding:22px 20px;border:0}
.hm-pick>p{font-size:16px;font-weight:600}.hm-row select{min-height:50px;border:0;border-radius:14px;background:#EFF1ED;font-weight:600;color:var(--matcha)}.hm-row select:disabled{color:#5A655F}.hm-row button{min-height:50px;border:0;border-radius:25px;background:#E4ECE7;color:var(--matcha);font-size:16px;font-weight:600}
.hm-pick>p.hm-msg{font-size:14px;font-weight:400;color:var(--sub)}.hm-list a{min-height:54px;font-size:16px;font-weight:600}.hm-list li:last-child a{border:0}.hm-list{border:0}
.hpin i{background:var(--matcha)}.hpin b{border-radius:8px;padding:2px 7px}#hmap .leaflet-popup-content-wrapper{border-radius:20px}#hmap .pa,#hmap .pb{border-radius:22px}
.hq table{overflow:hidden;border:0;border-radius:24px}.hq thead th{border-bottom:1px solid var(--line);font-weight:600}.hq tbody th a{font-weight:600;color:var(--ink);padding-left:16px;min-height:54px}.hq td i{background:var(--matcha)}.hq td span{color:#8A948E}
.hs-fg>span{font-size:15px;font-weight:600;color:var(--sub)}.hs-fg button{border:0;border-radius:22px;padding:0 17px;background:var(--c);font-size:15px}.hs-fg button[aria-pressed=true]{background:var(--matcha)}
.hs-count{font-size:16px;font-weight:600}
.hc-h{padding:26px 24px 18px;background:none;color:var(--ink)}.hc-h h3{font-size:24px;font-weight:700;color:var(--ink)}.hc-h p{margin-top:4px;font-size:15px;color:var(--sub)}
.hc-img{border:0;background:#EDF2EC}.hc-c{font-size:20px;font-weight:700;color:var(--ink)}.hc-p li{font-size:16px;line-height:1.8}.hc-p li::before{border-radius:50%;background:var(--matcha)}
.hc-s{border-color:var(--line)}.hc-s h4{font-size:17px;font-weight:700;color:var(--ink);margin-bottom:12px}
.hf li{border:0;border-radius:14px;background:#F1F3EF;color:#5F6963;padding:11px 1px 10px}.hf .ic{stroke:#95A099}.hf li.on .ic{stroke:var(--matcha)}.hf li.on{background:#DDE8E0;color:var(--matcha-900);font-weight:600}
.hc-ad{font-size:16px}.hc-ad span{font-size:14.5px;color:var(--sub)}
.go,.acts a,.acts span{min-height:50px;border:0;border-radius:25px;background:#E4ECE7;color:var(--matcha);font-size:16px;font-weight:600}.acts a.tel{background:var(--matcha);color:#fff}.acts span{color:var(--sub);background:#F1F3EF;font-size:14px}
.met .mv{font-size:28px}.scale,.scale .band,.bar,.bar span{border-radius:5px}.met .ml,.met small{font-size:14px;color:var(--sub)}.scale,.bar{background:var(--fill)}.bar span,.scale .med{background:var(--matcha)}
.more{border-color:var(--line)}.more summary{min-height:58px;font-size:16px;font-weight:600;color:var(--matcha)}.more dl{font-size:15px}.more dt,.more dd{border-color:var(--line);padding-top:10px;padding-bottom:10px}
.hs-note p,.hs-note li{font-size:15px;color:var(--ink)}
/* 区から選ぶ */
.tk h2{border:0;font-weight:700;font-size:24px;color:var(--ink)}.wc-c{border:0;border-radius:28px}.wc-c img{border-radius:28px 28px 0 0}.wc-c img{border:0}.wc-c h3{font-weight:700;color:var(--ink)}.wc-c a{background:none;color:var(--ink);border-top:1px solid var(--line)}.wc-c a.b{color:var(--ink);border-top:1px solid var(--line)}.wc-c a>svg:first-child{width:38px;height:38px;padding:7px;border-radius:11px;background:var(--matcha);color:#fff}.wc-c a{grid-template-columns:38px 1fr 20px}.wc-c b{font-weight:600}.wc-c i{color:var(--sub)}
@media (max-width:1159px){
.bb{left:14px;right:14px;bottom:calc(12px + env(safe-area-inset-bottom));padding:4px;border:0;border-radius:34px;background:rgba(255,255,255,.84);-webkit-backdrop-filter:blur(22px) saturate(1.7);backdrop-filter:blur(22px) saturate(1.7);box-shadow:0 0 0 .5px rgba(20,35,29,.10),0 8px 28px rgba(20,35,29,.18);max-width:520px;margin:0 auto}
.bb a,.bb button{min-height:56px;border:0!important;border-radius:28px;color:var(--ink);font-size:11.5px;font-weight:600}.bb svg{width:24px;height:24px}
main::after{content:"";position:fixed;left:0;right:0;bottom:0;z-index:20;height:calc(92px + env(safe-area-inset-bottom));pointer-events:none;background:linear-gradient(rgba(243,244,241,0),rgba(243,244,241,.95) 62%)}
@ {padding-bottom:calc(96px + env(safe-area-inset-bottom))}}
@media (max-width:900px){.hsec{padding-left:16px;padding-right:16px;padding-top:44px}.hsec>h2,.hsec>.sub,.hq-n,.hs-count,.hs-fg>span{padding-left:4px}.hs-top{padding:20px 20px 0}.hc-t{padding:22px 24px 0}.hc-s,.more,.acts{margin-left:24px;margin-right:24px}.hc-b{padding-bottom:26px}.hc-s{margin-top:28px;padding-top:22px}.acts{margin-top:22px}.acts a.tel{grid-column:1/-1}.acts a.navi{grid-column:auto}.hq{margin-left:-16px;margin-right:-16px;padding:0 16px 6px}.hl{gap:24px}.hs-note{padding-left:20px;padding-right:20px}}
@media (max-width:700px){
.wd.art{padding:14px 16px 72px}.gl{padding:0}.gl .crumbs{padding:12px 20px 0}
.wd.art>h1,.wd.art>.ameta,.wd.art>.lead,.wd.art>h2,.wd.art>p,.wd.art>h3,.acp>p,.acp>h3,.arefs>p,.arefs>h2,.afaq>h2,.wd .tw>div{padding-left:4px;padding-right:4px}
.wd.art p{line-height:1.9}.wd.art .lead{line-height:1.9}
.wd.ws h2{margin-top:64px;padding-top:0}.wd.ws h2.gh,.wd h2.gh{margin-top:52px}
.wd h2.ac,.wd h2.ac.first{margin:10px 0 0!important;padding:0!important;border:0!important;border-radius:22px;background:var(--c)}
.ac button{min-height:72px;padding:16px 46px 16px 20px;grid-template-columns:30px 1fr}.ac button::before{font-size:17px;font-weight:600;color:var(--matcha)}.ac button::after{right:22px;width:8px;height:8px;border-color:var(--ch)}
.acp{border:0;padding-bottom:52px}
.wd .fig{padding:24px 20px 20px;margin-top:28px}.wd-tool,.wd.art .wd-tool{padding:26px 20px 24px}
.wd.art .fl li::before{top:50px;bottom:10px}.wd.art .fl p,.wd.art .i3 span,.wd.art .tl span{color:var(--ink)}
.wd.art .ck li{padding-left:38px}.wd.art .ck li::before{top:18px}.wd.art .ck.x li::before{top:29px;width:14px;height:2px;border:0}
.wd.art .wt2:not(.num):not(.cmp) tr{border-color:var(--line)}.wd.art .wt2:not(.num):not(.cmp) tr:first-child{padding-top:0}.wd.art .wt2:not(.num):not(.cmp) tr:last-child{border:0;padding-bottom:0}.wt2:not(.num):not(.cmp) td::before{font-weight:600}
.wd.art .rg section+section,.wd.art .rg>div{margin-top:32px}
.wd .toc{padding:22px 22px 8px}.afaq>details,.arefs>details{padding:0 20px}.gn a{padding-left:20px}
.tk{padding-left:16px;padding-right:16px}}
@media (min-width:600px){.fl li::before{border-width:2px 0 0;left:52px;top:19px}.fl .ic,.i3 .ic{box-sizing:border-box}.s3 li,.wd.art .s3 li{padding:44px 0 0;border:0}.s3 li:first-child,.wd.art .s3 li:first-child{padding-top:44px}.s3 li::before,.wd.art .s3 li+li::before,.wd.art .s3 li:first-child::before{top:0}.wh{background:#E1E7DC}.wd .fig{padding:30px 32px 26px}.wd-tool{padding:28px 32px 30px}}
@media (min-width:901px){.hc-h{padding:30px 32px 0}.hc-b{padding:24px 32px 32px}.hc-img{border-radius:20px}.hc-h h3{font-size:27px}.hs-top p{text-align:left}}
@media (max-width:599px){.wt2.cmp td:first-child{min-width:4.6em}.wt2.cmp td+td{min-width:4.4em}.wt2.cmp td,.wt2.cmp th{padding-right:6px}}
@media print{main::after,.bb{display:none}}
@media (prefers-reduced-transparency:reduce){.bb,.hdr{background:#fff;-webkit-backdrop-filter:none;backdrop-filter:none}}
'''

def _rules(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    def fix(m):
        sel = ','.join('#hi' if x.strip() == '@' else '#hi ' + x.strip() for x in _split(m[1]))
        return sel + '{' + m[2].strip() + '}'
    return re.sub(r'([^{}]+)\{([^{}]*)\}', fix, s)

def _split(x):
    out, d, cur = [], 0, ''
    for c in x:
        d += (c == '(') - (c == ')')
        if c == ',' and not d: out.append(cur); cur = ''
        else: cur += c
    return out + [cur]

def build():
    out, i = '', 0
    s = re.sub(r'/\*.*?\*/', '', CSS, flags=re.S)
    while i < len(s):
        j = s.find('@media', i)
        if j < 0: out += _rules(s[i:]); break
        out += _rules(s[i:j]); k = s.index('{', j); d, e = 1, k + 1
        while d: d += {'{': 1, '}': -1}.get(s[e], 0); e += 1
        out += s[j:k].strip() + '{' + _rules(s[k + 1:e - 1]) + '}'; i = e
    return re.sub(r'\n+', '\n', out)

def apply(ver):
    open('css/ward.css', 'w', encoding='utf-8').write(build())
    for f in ['tokyo.html', 'hospitals.html', 'tabemono.html', 'minna.html', 'henji.html'] + glob.glob('tokyo/*.html') + glob.glob('tokyo/*/*.html'):
        s = open(f, encoding='utf-8').read()
        if 'css/ward.css' in s: continue
        s = s.replace('</head>', f'<link rel="stylesheet" href="css/ward.css?v={ver}">\n</head>', 1).replace('<body>', '<body id="hi">', 1)
        s = re.sub(r'<link rel="preload" href="css/(?:serif|sans-400)[^>]*>', '', s)  # この画面では端末の書体を使うので先読みしない
        def h1(m):
            a, _, b = m[1].partition('<br>')
            if a.endswith(('で', 'できる')): a, b = a + b, ''  # 1つの文を途中で切らない
            return f'<h1><span class="t1">{a}</span>' + (f'<span class="t2">{b.replace("<br>", "")}</span>' if b else '') + '</h1>'
        s = re.sub(r'<h1>(.*?)</h1>', h1, s, count=1, flags=re.S)
        open(f, 'w', encoding='utf-8').write(s)
