# 区ごとの「妊娠・出産ガイド」ページの型。データは ward_<区>.py。2026-12-23 作成（構想は ChatGPT 6.3 Astra Pro と検討）
import html, json, re, statistics
E = html.escape

CSS = r'''
.wd{max-width:760px}
.wd h1{text-wrap:balance}
.wd .chk{margin:12px 0 0;font-size:13px;color:var(--ink-2)}
.wd-tool{margin:36px 0 0;padding:22px 18px 24px;background:#fff;border:1px solid #C9D1C5;border-radius:8px}
.wd-tool .h{margin:0;font-family:var(--serif);font-weight:600;font-size:19px;line-height:1.6;color:var(--matcha-900)}
.art .wd-tool .s{margin:14px 0 0;font-size:13px;line-height:1.8;color:var(--ink-2)}
.wd-f{display:grid;gap:14px;margin-top:0}
.wd-f label{display:block;font-size:14px;font-weight:700}
.wd-f input,.wd-f select{display:block;width:100%;height:50px;margin-top:6px;padding:0 12px;border:1px solid #A9B1A5;border-radius:6px;background:#fff;font:inherit;font-size:16px;font-weight:400;color:var(--ink)}
.wd-f input:focus,.wd-f select:focus{outline:2px solid var(--matcha-900);outline-offset:1px}
.wd-o{margin-top:20px}
.wd-of{padding:14px 0;border-top:2px solid var(--ink);border-bottom:1px solid var(--line)}
.art .wd-of p{margin:0;font-size:14.5px;line-height:1.8}.art .wd-of .n{font-family:var(--serif);font-weight:600;font-size:18px;color:var(--matcha-900)}
.art .wd-of .p{margin-bottom:2px;font-size:13px;color:var(--ink-2)}
.art .wd-now{margin:18px 0 0;font-size:15px;font-weight:700;color:var(--matcha-900)}
.wd-l{list-style:none;margin:6px 0 0;padding:0}
.wd-l li{display:grid;grid-template-columns:1fr;gap:0 16px;padding:12px 0;border-bottom:1px solid #E3E1D8}
.wd-l .d{font-size:14px;font-weight:700;color:var(--matcha-900);font-variant-numeric:tabular-nums;line-height:1.7}
.wd-l b{display:block;font-size:15px;line-height:1.7}.wd-l span{display:block;font-size:13px;line-height:1.75;color:var(--ink-2)}
.wd-l li.past{opacity:.62}.wd-l li.now .d::after{content:"いま";margin-left:8px;padding:1px 7px;background:#806B3E;color:#fff;font-size:11px;border-radius:3px}
.wd .ameta{margin-top:12px}
.wi{display:block;width:100%;height:auto;border-radius:8px}.wh{margin-top:20px}
.wd h2{scroll-margin-top:124px}
.wd .fig{margin-top:28px}
.wd h2.gh{margin-top:34px;padding:0;border:0;font-size:20px}.wd h2.gh+.gi{margin-top:8px}
.wd summary{cursor:pointer;list-style:none}.wd summary::-webkit-details-marker{display:none}
.wd-no{margin:24px 0 0;border-top:1px solid #806B3E;border-bottom:1px solid #806B3E}
.wd-no summary{position:relative;padding:13px 30px 13px 0;font-size:14.5px;font-weight:700;line-height:1.7;color:#6B5729}
.wd-no summary::after,.rg summary::after,.ml summary::after,.dl summary::after,.arefs summary::after{content:"";position:absolute;right:6px;top:50%;width:8px;height:8px;margin-top:-6px;border-right:1.5px solid var(--matcha-900);border-bottom:1.5px solid var(--matcha-900);transform:rotate(45deg)}
.wd details[open]>summary::after{margin-top:-2px;transform:rotate(225deg)}
.wd .afaq summary::after,.wd .afaq details[open]>summary::after{margin:0;transform:none}
.art .wd-no p{margin:0 0 8px;font-size:14.5px;line-height:1.9}.wd-no ul{margin:0 0 14px;padding:0;list-style:none;font-size:13.5px;line-height:2}
.wt ol{counter-reset:none}
.wn{position:sticky;top:67px;z-index:6;margin:28px -20px 0;background:var(--ivory);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.wn div{position:relative;display:flex;gap:4px;overflow-x:auto;padding:0 12px;scrollbar-width:none}.wn div::-webkit-scrollbar{display:none}
.wn a{flex:none;padding:12px 9px 10px;font-size:13.5px;line-height:1.4;color:var(--ink);text-decoration:none;border-bottom:3px solid transparent}
.wn a[aria-current]{font-weight:700;color:var(--matcha-900);border-color:var(--matcha-900)}
.ic{width:40px;height:40px;fill:none;stroke:var(--matcha-900);stroke-width:1.2;stroke-linecap:round;stroke-linejoin:round}
.fl{list-style:none;margin:0;padding:0}
.fl li{position:relative;padding:0 0 24px 62px}.fl li:last-child{padding-bottom:4px}
.fl li::before{content:"";position:absolute;left:20px;top:46px;bottom:4px;border-left:1.5px solid var(--matcha-900)}.fl li:last-child::before{content:none}
.fl .ic{position:absolute;left:0;top:0}
.art .fl p{margin:2px 0 0;font-size:14px;line-height:1.75}.art .fl .w{margin:0;font-size:13px;font-weight:700;color:#6B5729}
.fl b{display:block;font-family:var(--serif);font-weight:600;font-size:18px;line-height:1.6;color:var(--matcha-900)}
.art .fl .h{margin-top:4px;font-size:13.5px;font-weight:700;color:var(--ink)}
.i3{list-style:none;margin:0;padding:0}.i3 li{display:grid;grid-template-columns:44px 1fr;gap:0 14px;padding:12px 0;border-top:1px solid #E1DED4;align-items:center}.i3 li:first-child{border-top:0;padding-top:0}
.i3 .ic{grid-row:1/4}.i3 b{font-size:15.5px;line-height:1.6}.i3 span{font-size:13.5px;line-height:1.7;color:var(--ink)}
.i3 strong{font-family:var(--serif);font-weight:600;font-size:25px;line-height:1.35;color:var(--matcha-900);font-variant-numeric:tabular-nums}.i3 strong small{margin-left:2px;font-size:13px}
.ck{list-style:none;margin:0;padding:0}.ck li{position:relative;padding:9px 0 9px 32px;border-top:1px solid #E1DED4;font-size:15px;line-height:1.7}.ck li:first-child{border-top:0}
.ck li::before{content:"";position:absolute;left:2px;top:14px;width:15px;height:15px;border:1.5px solid var(--matcha-900);border-radius:2px}
.ck.x li::before{border:0;width:14px;height:1.5px;top:22px;background:var(--matcha-900)}
.wd .fig h3{margin:0;padding:0 0 8px;font-family:var(--serif);font-weight:600;font-size:16px;line-height:1.6;color:var(--matcha-900);border-bottom:1.5px solid var(--matcha-900)}
.wd .fig h3 small{font-size:12.5px;font-weight:400}
.rg section+section,.rg>div{margin-top:28px}
.rg details,.ml details,.dl details,.arefs details{border-bottom:1px solid #E1DED4}
.rg summary{position:relative;display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:13px 28px 13px 0}
.rg summary b,.ml summary b{font-size:15px;line-height:1.6}.rg summary span{flex:none;font-size:13px;color:#6B5729;font-weight:700}
.art details p{line-height:1.85}.art .rg p{margin:0;font-size:14px}
.wd dl{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;margin:0;padding:8px 0 16px;font-size:14px;line-height:1.75}.wd dt{font-weight:700;white-space:nowrap}.wd dd{margin:0}
.wm{display:block;width:100%;max-width:440px;height:auto;margin:0 auto}
.wm text{font-family:var(--serif);font-weight:600;font-size:24px;fill:#17261F;paint-order:stroke;stroke:#fff;stroke-width:5px;stroke-linejoin:round}
.dl{margin-top:16px;border-top:1px solid #E1DED4}
.dl summary{position:relative;display:grid;grid-template-columns:16px auto 1fr;gap:0 10px;align-items:center;padding:13px 28px 13px 0}.dl summary i{width:16px;height:16px;border:1px solid var(--matcha-900)}
.dl summary b{font-family:var(--serif);font-weight:600;font-size:16px;color:var(--matcha-900)}.dl summary span{font-size:13px;line-height:1.6}
.dl a{font-weight:700}
.tw{margin-top:24px}.wd .tw h3{margin-top:18px}.wd .tw p{margin-top:12px}
.s3{list-style:none;margin:0;padding:0}.s3 li{position:relative;padding:12px 0 12px 16px;border-left:3px solid var(--matcha-900)}.s3 li+li{margin-top:26px}
.s3 li+li::before{content:"";position:absolute;left:-7px;top:-20px;width:9px;height:9px;border-right:1.5px solid var(--matcha-900);border-bottom:1.5px solid var(--matcha-900);transform:rotate(45deg)}
.s3 span{display:block;font-size:13.5px;font-weight:700;color:#6B5729;line-height:1.6}.s3 b{display:block;font-family:var(--serif);font-weight:600;font-size:18px;line-height:1.6;color:var(--matcha-900)}.s3 em{display:block;font-style:normal;font-size:14px;line-height:1.75}
.sb{display:flex;height:46px;font-size:13px;font-weight:700}.sb i{display:flex;align-items:center;justify-content:center;font-style:normal;background:var(--matcha-900);color:#fff}.sb i+i{background:#C3CFB4;color:#17261F}
.wd .ml h3{display:flex;justify-content:space-between;margin-top:24px}
.ml summary{position:relative;display:grid;grid-template-columns:1fr auto;gap:4px 12px;align-items:center;padding:12px 28px 12px 0}
.ml .br{grid-column:1/3;grid-row:2;height:7px;background:#E8E5DA}.ml .br i{display:block;height:7px;background:var(--matcha-900)}.ml h3~h3~details .br i{background:#8FA37C}
.ml .am{font-family:var(--serif);font-weight:600;font-size:17px;color:var(--matcha-900)}
.dp{padding:6px 0 4px}.dp .ax{position:relative;height:46px;border-bottom:1.5px solid var(--ink)}
.dp .ax i{position:absolute;bottom:9px;width:15px;height:15px;margin-left:-7px;border-radius:50%;background:var(--matcha-900);opacity:.78}
.dp u{position:absolute;top:0;bottom:0;border-left:1.5px solid #806B3E}
.dp .tk{position:relative;height:26px;margin-top:6px;font-size:12.5px}.dp .tk span{position:absolute;transform:translateX(-50%);white-space:nowrap}.dp .tk .y{transform:translateX(-14%);font-weight:700;color:#6B5729}
.tl{list-style:none;margin:0;padding:0}.tl li{position:relative;padding:0 0 18px 24px;border-left:1.5px solid var(--matcha-900);margin-left:6px}.tl li:last-child{border-color:transparent;padding-bottom:0}
.tl li::before{content:"";position:absolute;left:-7px;top:6px;width:12px;height:12px;border-radius:50%;background:var(--matcha-900)}
.tl b{display:block;font-size:14px;line-height:1.7;color:#6B5729}.tl span{display:block;font-size:15px;line-height:1.75}
.sp{margin-top:32px;border-top:2px solid var(--ink)}.sp a{position:relative;display:block;padding:15px 30px 15px 0;border-bottom:1px solid #D9D6CC;color:var(--ink);text-decoration:none}
.sp a::after{content:"";position:absolute;right:8px;top:50%;width:9px;height:9px;margin-top:-5px;border-top:1.5px solid var(--matcha-900);border-right:1.5px solid var(--matcha-900);transform:rotate(45deg)}
.sp b{display:block;font-family:var(--serif);font-weight:600;font-size:17px;line-height:1.6;color:var(--matcha-900)}.sp span{display:block;font-size:13.5px;line-height:1.7}.sp a:hover b{text-decoration:underline;text-underline-offset:4px}
.ml2 details{border-bottom:1px solid #E1DED4}.ml2 summary{position:relative;padding:14px 28px 14px 0;font-size:15px;font-weight:700;line-height:1.6}
.ml2 summary::after{content:"";position:absolute;right:6px;top:50%;width:8px;height:8px;margin-top:-6px;border-right:1.5px solid var(--matcha-900);border-bottom:1.5px solid var(--matcha-900);transform:rotate(45deg)}
.art .ml2 p{margin:0 0 16px;font-size:14.5px;line-height:1.9}
.wd-ic{display:block;width:100%;min-height:50px;margin-top:20px;border:1px solid var(--matcha-900);border-radius:6px;background:#fff;color:var(--matcha-900);font:inherit;font-size:15px;font-weight:700;cursor:pointer}.wd-ic[hidden]{display:none}
.ws h2{scroll-margin-top:84px}
.wt2{width:100%;border-collapse:collapse}.wt2 th{padding:0 10px 8px 0;font-size:13px;text-align:left;border-bottom:1.5px solid var(--matcha-900);vertical-align:bottom}
.wt2 td{padding:12px 10px 12px 0;border-bottom:1px solid #E1DED4;font-size:14px;line-height:1.7;vertical-align:top}.wt2 td:first-child{font-weight:700}
.wt2.num td+td{font-family:var(--serif);font-size:17px;white-space:nowrap}.wt2 td b{color:var(--matcha-900)}.wt2 a{font-weight:700;white-space:nowrap}
@media (max-width:599px){.wt2:not(.num):not(.cmp) thead{display:none}.wt2:not(.num):not(.cmp) tr{display:block;padding:13px 0;border-bottom:1px solid #E1DED4}.wt2:not(.num):not(.cmp) td{display:grid;grid-template-columns:6.2em 1fr;gap:0 10px;padding:1px 0;border:0}.wt2:not(.num):not(.cmp) td::before{content:attr(data-l);font-size:13px;font-weight:700;color:#6B5729}
.wt2:not(.num):not(.cmp) td:first-child{display:block;margin-bottom:3px;font-size:15.5px;line-height:1.6}.wt2:not(.num):not(.cmp) td:first-child::before{content:none}
.cmp td,.cmp th{font-size:13px!important}.cmp td{line-height:1.6;padding-right:8px}}
@media (min-width:600px){.sp{display:grid;grid-template-columns:1fr 1fr;gap:0 32px}}
.hs{display:grid;grid-template-columns:1fr 1fr;gap:0;margin:14px 0 0;padding:0;list-style:none}
.hs li{padding:12px 10px 12px 0;border-top:1px solid #E3E1D8;font-size:13.5px;line-height:1.6}
.hs b{display:block;font-family:var(--serif);font-weight:600;font-size:26px;line-height:1.4;color:var(--matcha-900);font-variant-numeric:tabular-nums}.hs b small{font-size:13px;font-weight:600}
.arefs summary{position:relative;padding:14px 28px 14px 0;font-size:15px;font-weight:700}
.arefs h2+details{margin-top:14px}
.wd-src{margin:0 0 14px!important;padding:0 0 0 1.2em;font-size:13.5px;line-height:1.9}
@media (min-width:600px){.wh{aspect-ratio:21/9;object-fit:contain;background:#E1E7DC}.wd-tool{padding:26px 28px 28px}.wd-f{grid-template-columns:1fr 1fr}.wd-l li{grid-template-columns:190px 1fr}.hs{grid-template-columns:repeat(4,1fr)}.hs li{padding-right:14px}
.wt ol{display:grid;grid-template-columns:1fr 1fr;gap:0 28px}.wt li:nth-last-child(2) a{border-bottom:0}
.wn{margin-left:0;margin-right:0}.wn div{padding:0;justify-content:space-between}.wn a{padding:13px 4px 11px}
.fl{display:grid;grid-template-columns:repeat(5,1fr);gap:0 16px}.fl li{padding:0}.fl .ic{position:static;display:block;margin-bottom:10px}.fl li::before{left:50px;right:-8px;top:20px;bottom:auto;border-left:0;border-top:1.5px solid var(--matcha-900)}
.fl b{font-size:16px;line-height:1.5}.art .fl p{font-size:13px}.art .fl .w{min-height:3.5em;display:flex;align-items:flex-end}
.i3{display:grid;grid-template-columns:repeat(3,1fr)}.i3 li,.i3 li:first-child{display:block;padding:2px 18px;border-top:0;border-left:1px solid #E1DED4}.i3 li:first-child{border-left:0;padding-left:0}.i3 b,.i3 span,.i3 strong{display:block}.i3 .ic{display:block;margin-bottom:6px}
.ck{columns:2;column-gap:32px}.ck li{break-inside:avoid}
.rg{display:grid;grid-template-columns:1fr 1fr;gap:0 36px;align-items:start}.rg>div{margin-top:0}
.om{display:grid;grid-template-columns:320px 1fr;gap:0 28px;align-items:start}.dl{margin-top:0}.dl summary span{font-size:12.5px}
.tw{display:grid;grid-template-columns:300px 1fr;gap:28px;align-items:center}.wd .tw h3{margin-top:0}
.s3{display:grid;grid-template-columns:repeat(3,1fr);gap:0 34px}.s2{grid-template-columns:repeat(2,1fr)}.s3 li+li{margin-top:0}.s3 li{padding:12px 0 0;border-left:0;border-top:3px solid var(--matcha-900)}.s3 li+li::before{left:-24px;top:30px;transform:rotate(-45deg)}
.ml summary{grid-template-columns:200px 1fr 90px}.ml .br{grid-column:2;grid-row:1}.ml .am{text-align:right}}
'''

JS = r'''<script>
(function(){
var OF=__OF__,due=document.getElementById('wd-due'),tw=document.getElementById('wd-town'),of=document.getElementById('wd-of'),nw=document.getElementById('wd-now'),ls=document.getElementById('wd-list'),ic=document.getElementById('wd-ics'),CAL=[];
if(!due)return;var D=864e5;
function dt(y,m,d){return new Date(y,m,d)}
function add(d,n){return dt(d.getFullYear(),d.getMonth(),d.getDate()+n)}
function f(d,y){return (y?d.getFullYear()+'年':'')+(d.getMonth()+1)+'月'+d.getDate()+'日（'+'日月火水木金土'[d.getDay()]+'）'}
function diff(a,b){return Math.round((Date.UTC(a.getFullYear(),a.getMonth(),a.getDate())-Date.UTC(b.getFullYear(),b.getMonth(),b.getDate()))/D)}
function town(){var o=OF[tw.value];of.hidden=!o;if(!o)return;
 of.querySelector('.n').textContent=o.n+'__DESK__';of.querySelector('.a').textContent=o.place+'／'+o.addr;
 var t=of.querySelector('.tl');t.textContent=o.tel;t.href='tel:'+o.tel.replace(/-/g,'');}
function run(){
 var m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(due.value);ls.innerHTML='';nw.textContent='';ic.hidden=true;if(!m)return;
 var B=dt(+m[1],+m[2]-1,+m[3]),L=add(B,-280),n=new Date(),T=dt(n.getFullYear(),n.getMonth(),n.getDate()),g=diff(T,L);
 if(Math.abs(diff(B,T))>400){nw.textContent='出産予定日をもう一度ご確認ください。';return;}
 nw.textContent=g<0?'':(g<=280?'今日は妊娠'+Math.floor(g/7)+'週'+(g%7)+'日。予定日まで、あと'+diff(B,T)+'日です。':'予定日から'+diff(T,B)+'日たっています。');
 var it=[],a=add(L,140),z=add(L,251),ap=[],q=dt(a.getFullYear(),a.getMonth(),1);
 while(q<=z){var s=dt(q.getFullYear(),q.getMonth()-1,1),e=dt(q.getFullYear(),q.getMonth()-1,15);if(e>=T)ap.push([s,e,q]);q=dt(q.getFullYear(),q.getMonth()+1,1);}
 it.push([null,add(L,84),'できるだけ早く','妊娠届と、出産する病院の予約','分娩の予約がいつ埋まるかは、病院によって違います。']);
 it.push([a,z,f(a)+'〜'+f(z),'両親学級（対面）に出られる期間',ap.length?'次に申し込めるのは、'+(ap[0][2].getMonth()+1)+'月開催分。受付は'+f(ap[0][0])+'〜'+f(ap[0][1])+'（多いときは抽選）。'+(ap[0][2]>=dt(2027,3,1)?'2027年4月以降の日程は、区の発表をお待ちください。':''):'対面の申込み期間は過ぎています。オンライン講座なら、週数の条件なしで参加できます。']);
 var rs=add(L,196),re=add(L,258);it.push([rs,re,f(rs)+'〜'+f(re),'RSウイルスの予防接種（妻・無料）','妊娠28週0日から36週6日まで。予診票は妊娠20週を過ぎたころに郵送されます。']);
 var c=add(L,196);it.push([c,add(B,-1),f(c)+'ごろから','産後ケアの利用登録','区の公式LINEで登録します。利用日の申込みは出産後です。']);
 var p=add(B,-56);it.push([p,add(B,-1),f(p)+'から2年','妊婦支援給付金（2回目）の申請期間','出産後の赤ちゃん訪問で案内を受け取り、妻が申請します。']);
 it.push([B,B,f(B,1),'出産予定日','ここから先は、予定日に生まれた場合の日付です。実際に生まれた日によって変わります。']);
 var s1=add(B,13);it.push([B,s1,f(s1)+'まで','出生届','生まれた日を1日目と数えて14日目です。父が提出できます。']);
 var s2=add(B,15);it.push([B,s2,f(s2)+'まで','児童手当の申請','15日目が土日・祝日の場合は、次の開庁日までです。過ぎると、受け取り始めが1か月遅れることがあります。']);
 var k1=add(B,28),k2=add(B,41);it.push([k1,k2,f(k1)+'〜'+f(k2),'赤ちゃんの1か月児健診（6,000円まで助成）','生まれた日を0日目として、28日から41日までに受けた健診が助成の対象です。']);
 it.push([B,dt(B.getFullYear(),B.getMonth()+3,B.getDate()),'出産から3か月以内','子ども医療証の申請','3か月以内なら、生まれた日までさかのぼって使えます。']);
 var y=dt(B.getFullYear()+1,B.getMonth(),B.getDate()-1);it.push([B,y,'出産から1年以内','世田谷区出産費助成（5万円）','父の名前で申請できます。東京都の無痛分娩費用助成（最大10万円）も1年以内です。']);
 CAL=it.filter(function(x){return x[0]&&x[1]>=T});ic.hidden=!CAL.length;
 it.forEach(function(x){var li=document.createElement('li');if(x[1]<T)li.className='past';else if(x[0]&&x[0]<=T||!x[0])li.className='now';
  var d=document.createElement('div');d.className='d';d.textContent=x[2];var r=document.createElement('div'),b=document.createElement('b'),s=document.createElement('span');b.textContent=x[3];s.textContent=x[4];r.appendChild(b);r.appendChild(s);li.appendChild(d);li.appendChild(r);ls.appendChild(li);});
}
function p2(n){return (n<10?'0':'')+n}function ymd(d){return ''+d.getFullYear()+p2(d.getMonth()+1)+p2(d.getDate())}
ic.addEventListener('click',function(){var o=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//BPI//__CAP__//JA','CALSCALE:GREGORIAN'];
 CAL.forEach(function(x,i){var d=x[3]==='出生届'||x[3]==='児童手当の申請'||/1年以内|3か月以内/.test(x[2])?x[1]:x[0],q=/以内|まで/.test(x[2])?'【期限】':'';
 o.push('BEGIN:VEVENT','UID:bpi-__SLUG__-'+ymd(d)+'-'+i+'@bpi.genomix.co.jp','DTSTAMP:'+ymd(new Date())+'T000000Z','DTSTART;VALUE=DATE:'+ymd(d),'DTEND;VALUE=DATE:'+ymd(add(d,1)),'SUMMARY:'+q+x[3].replace(/,/g,'、'),'DESCRIPTION:'+(x[2]+' '+x[4]).replace(/,/g,'、')+' 予定日から計算した目安です。https://bpi.genomix.co.jp/tokyo/__SLUG__','END:VEVENT')});
 o.push('END:VCALENDAR');var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([o.join('\r\n')],{type:'text/calendar'}));a.download='__SLUG__-shussan.ics';document.body.appendChild(a);a.click();a.remove();if(window.gtag)gtag('event','tool_use',{tool_name:'ward_ics'});});
tw.addEventListener('change',town);due.addEventListener('input',run);due.addEventListener('change',run);town();run();
})();
</script>'''

def towns(W):
    out = []
    for k, o in W.OFFICES.items():
        for t in o['towns'].split('、'): out.append((t, k))
    return out

def hosp_facts(W):
    import hosp_sets
    D = hosp_sets.get(W.SLUG); H, X = D.HOSPITALS, D.DETAIL
    c = [float(X[h['navi']]['cost'][0].rstrip('万円')) for h in H]
    has = lambda k: sum(k in v.split() for v in D.HAS.values())
    return dict(n=len(H), lo=min(c), hi=max(c), h24=has('h24'), first=has('first'), nicu=has('nicu'), tm=len(D.TOKYO_MUTSU), room=has('room'), care=has('care'))

def costs(W):
    import hosp_sets
    D = hosp_sets.get(W.SLUG)
    return sorted(float(D.DETAIL[h['navi']]['cost'][0].rstrip('万円')) for h in D.HOSPITALS)

def parts(W):
    """区の案内ページで使う部品（絵、分担、お金、窓口、町の選択肢、参照先）"""
    import ward_map
    from column_overview import I
    F = hosp_facts(W)
    ic = lambda k: f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{I[k]}</svg>'
    q = lambda i, t: f'<h2 id="{i}">{t}</h2>'
    src = lambda t: f'<p class="fig-src">参照：{t}</p>'
    im = lambda n, a: f'<img class="wi" src="img/art-{n}.webp" alt="{a}" width="1280" height="720" loading="lazy">'
    def role(x):
        return f'<details><summary><b>{E(x[0])}</b><span>{E(x[2])}</span></summary><p>{E(x[3])}</p><dl><dt>期限</dt><dd>{E(x[4])}</dd><dt>窓口</dt><dd>{E(x[5])}</dd></dl></details>'
    grp = lambda c: ''.join(role(x) for x in W.ROLES if x[1] == c)
    def money(kind):
        return ''.join(f'<details><summary><b>{E(a)}</b><span class="br"><i style="width:{n*10}%"></i></span><span class="am">{E(t)}</span></summary><dl><dt>受け取る人</dt><dd>{E(w)}</dd><dt>期限</dt><dd>{E(d)}</dd><dt>制度</dt><dd>{E(o)}</dd></dl></details>' for a, n, t, c, w, d, o in W.MONEY if c == kind)
    tot = lambda kind: sum(m[1] for m in W.MONEY if m[3] == kind)
    offs = ''.join(f'<details><summary><i style="background:{ward_map.FILL[n]}"></i><b>{o["n"]}</b><span>{E(o["place"])}</span></summary><dl><dt>住所</dt><dd>{E(o["addr"])}</dd><dt>電話</dt><dd><a href="tel:{o["tel"].replace("-","")}">{o["tel"]}</a></dd><dt>担当する町</dt><dd>{E(o["towns"])}</dd></dl></details>' for n, o in enumerate(W.OFFICES.values()))
    opts = ''.join(f'<option value="{k}">{E(t)}</option>' for t, k in sorted(towns(W), key=lambda x: YOMI[x[0].split('丁目')[0].rstrip('0123456789〜')] + x[0]))
    notice = ''
    if W.NOTICE:
        nt, nd, nl = W.NOTICE
        notice = f'<details class="wd-no"><summary>{E(nt)}</summary><p>{E(nd)}</p><ul>{"".join(f"<li><a href={chr(34)}{u}{chr(34)} target=_blank rel=noopener>{E(t)}</a></li>" for t, u in nl)}</ul></details>'
    grp_s = [(W.NAME, [x for x in W.SOURCES if x[0].startswith(W.NAME)]), ('東京都・国', [x for x in W.SOURCES if not x[0].startswith(W.NAME)])]
    refs = ''.join(f'<details><summary>{n}（{len(l)}件）</summary><ul class="wd-src">{"".join(f"<li><a href={chr(34)}{u}{chr(34)} target=_blank rel=noopener>{E(t)}</a></li>" for t, u in l)}</ul></details>' for n, l in grp_s)
    from types import SimpleNamespace
    return SimpleNamespace(**{k: v for k, v in locals().items() if k in 'F ic q src im grp money tot offs opts notice refs ward_map'.split()})

def _body(W):
    if hasattr(W, 'body'): return shell(W)
    import ward_map
    p = parts(W); F, ic, q, src, im, grp, money, tot, offs, opts, notice, refs = p.F, p.ic, p.q, p.src, p.im, p.grp, p.money, p.tot, p.offs, p.opts, p.notice, p.refs
    assert (tot('現金'), tot('ギフト')) == (15, 14)
    toc = [('flow', '妊娠から産後までの流れ', '流れ'), ('tool', '予定日と町名で調べる、期限と窓口', '期限を調べる'), ('first', '妊娠届の出し方と持ち物', '妊娠届'), ('roles', '夫ができる手続き、妻本人の手続き', '夫婦の分担'), ('office', 'お住まいの地域の担当窓口', '窓口'), ('more', '見落としやすい世田谷区の制度', '役立つ制度'), ('class', '両親学級と産後ケアの申込み', '両親学級'), ('money', '出産で受け取れるお金', 'お金'), ('hospital', '出産できる病院と費用', '病院'), ('after', '生まれたあとの手続き', '出産後'), ('faq', 'よくある質問', '質問')]
    C = costs(W); px = lambda v: (v - 40) / 110 * 100
    dots = ''.join(f'<i style="left:{px(c):.1f}%"></i>' for c in C)
    flow = [('doc', '妊娠がわかったら', '妊娠届を出す', '母子健康手帳と、健診の費用を助成する受診票を受け取ります。', '代わりに提出できる'),
            ('talk', '妊娠中', 'ネウボラ面接を受ける', '保健師などと話しながら、出産までの準備を相談します。', '予約と同席'),
            ('pair', '妊娠20〜35週', '両親学級に参加する', '沐浴や抱っこを2人で練習できます。申込みは前の月です。', '1人でも参加できる'),
            ('pen', '生まれてすぐ（14日以内）', '出生届と児童手当を出す', '子ども医療証と出産費助成も、同じ日にまとめられます。', '夫の名前で手続きできる'),
            ('yen', '生まれて1年以内', '助成金を受け取る', '区の出産費助成と、都の無痛分娩費用助成の期限です。', '期限の管理')]
    fl = ''.join(f'<li>{ic(k)}<p class="w">{a}</p><b>{b}</b><p>{c}</p><p class="h">夫：{h}</p></li>' for k, a, b, c, h in flow)
    import navdata
    s = f"""<div class="gl">{navdata.side('setagaya/@hub')}<div>{crumb(W)}
<article class="art wd">
<h1>世田谷区の妊娠・出産ガイド<br>夫婦で進める手続きと期限</h1>
<p class="ameta">2027.01.02 更新 ・ BPI編集部</p>
<p class="lead">世田谷区で赤ちゃんを迎えるご夫婦へ。いつ、どちらが、どこへ行けばよいかを紹介します。</p>
<h2 class="gh" id="guide">検索マップ</h2>
<p class="gl-l">知りたいことを、言葉や時期から探せます。</p>
{navdata.finder(True, 'setagaya/@hub')}
{notice}
<nav class="toc wt" aria-label="目次"><p>このページの目次</p><ol>{"".join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in toc)}</ol></nav>
<nav class="wn" aria-label="ページ内の移動"><div>{"".join(f'<a href="#{i}">{t}</a>' for i, _, t in toc)}</div></nav>

<h2 class="gh hp">世田谷区の手続きを、順番に</h2>
{q('flow', '妊娠から産後までの流れ')}
<p><strong class="key">妊娠届から出生届、児童手当、区の助成金まで、手続きは大きく5つの段階に分かれます。</strong>多くは夫が引き受けられます。</p>
<figure class="fig"><p class="fig-t">世田谷区での5つの段階</p><ol class="fl">{fl}</ol>
{src('世田谷区、東京都福祉局の案内をもとに編集部作成')}</figure>

{q('tool', '予定日と町名で調べる、期限と窓口')}
<section class="wd-tool" aria-label="期限と窓口を調べる">
<div class="wd-f"><label for="wd-due">出産予定日<input type="date" id="wd-due" min="2026-01-01" max="2029-12-31"></label>
<label for="wd-town">お住まいの町<select id="wd-town"><option value="">選んでください</option>{opts}</select></label></div>
<p class="s">入力した内容は、この画面の中だけで使います。送信や保存はしません。</p>
<div class="wd-o" aria-live="polite"><div class="wd-of" id="wd-of" hidden><p class="p">妊娠届とネウボラ面接の窓口</p><p class="n"></p><p class="a"></p><p>電話 <a class="tl" href="tel:"></a>（平日8時30分〜17時）</p></div>
<p class="wd-now" id="wd-now"></p><ul class="wd-l" id="wd-list"></ul><button type="button" class="wd-ic" id="wd-ics" hidden>この予定をカレンダーに入れる</button></div>
<noscript><p class="s">この機能を使うには、JavaScriptを有効にしてください。期限と窓口は、下の図でもご覧いただけます。</p></noscript>
</section>

{q('first', '妊娠届の出し方と持ち物')}
<p><strong class="key">病院で妊娠が確認できたら、まず妊娠届を出します。</strong>同じ世帯の夫なら、委任状がなくても代わりに出せます。あわせて、出産する病院の予約も早めに進めましょう。</p>
<figure class="fig"><p class="fig-t">妊娠届を出すと受け取れるもの</p><ul class="i3"><li>{ic('doc')}<b>母子健康手帳</b><span>妊娠中から子どもの成長まで記録します</span></li><li>{ic('hosp')}<b>妊婦健診の受診票</b><span>14回分など。次の健診から使えます</span></li><li>{ic('talk')}<b>ネウボラ面接の案内</b><span>妻が健康づくり課で出すと、その日に受けられることがあります</span></li></ul></figure>
<figure class="fig"><p class="fig-t">夫が代わりに出すときの持ち物</p><ul class="ck"><li>夫の本人確認書類</li><li>妻のマイナンバーがわかるもの</li><li>妊娠週数と出産予定日のメモ</li><li>診断を受けた病院名と医師名のメモ</li><li>委任状（世帯が別の場合だけ）</li></ul>
{src('世田谷区「母子健康手帳（親子健康手帳）と母と子の保健バッグについて」')}</figure>
<p>窓口での流れは、<a href="column-ninshin-todoke-otto.html">世田谷区の母子手帳のもらい方と、夫が妊娠届を出す方法</a>でくわしく紹介しています。</p>
<h3>ネウボラ面接とは？</h3>
<p>保健師などと40分ほど話す、すべての妊婦さんが対象の面接です。受けるのは妻ですが、夫も同席できます。夫が代わりに妊娠届を出した場合は、区の公式LINEで妻の予約を取ってください。面接を受けると、1万円分の「せたがや子育て利用券」がもらえます。</p>

{q('roles', '夫ができる手続き、妻本人の手続き')}
<p><strong class="key">出産後の手続きは、ほとんどを夫の名前で進められます。</strong>一方、ネウボラ面接と妊婦支援給付金は、妻本人が対象です。項目を押すと、くわしい期限と窓口が開きます。</p>
<figure class="fig"><p class="fig-t">夫婦の分担</p><div class="rg">
<section><h3>夫が自分でできる</h3>{grp('出')}</section>
<div><section><h3>夫が代わりに出せる</h3>{grp('代')}</section><section><h3>妻本人が受ける<small>（夫はサポート）</small></h3>{grp('支')}</section></div></div>
<figcaption>通常の出産の場合です。妊娠85日以上の流産・死産では、出産費助成を申請できるのは出産した母だけです。</figcaption>{src('世田谷区の各手続きの案内をもとに編集部作成')}</figure>

{q('office', 'お住まいの地域の担当窓口')}
<p><strong class="key">妊娠・出産の窓口は、総合支所の健康づくり課です。</strong>区内は5つの地域に分かれていて、お住まいの町によって担当が決まっています。</p>
<figure class="fig"><p class="fig-t">5つの総合支所と担当する地域</p><div class="om">{ward_map.svg(W, towns(W), W.SITES)}<div class="dl">{offs}</div></div>
<figcaption>地図の色分けは、おおよその範囲です。池尻4丁目は番地、駒沢は丁目によって担当が変わります。窓口は平日の8時30分から17時まで、祝日と12月29日〜1月3日はお休みです。</figcaption>{src('世田谷区「総合支所業務案内　健康づくり課」、国土地理院の位置情報をもとに編集部作成')}</figure>

{q('more', '見落としやすい世田谷区の制度')}
<p><strong class="key">2026年は、世田谷区で妊娠・出産の助成が大きく増えた年です。</strong>春に妊婦さんのRSウイルスの予防接種、夏に大人のはしか、10月に産婦健診と1か月児健診が加わりました。先に出産した友人の話には、出てこないかもしれません。</p>
<figure class="fig"><p class="fig-t">時期ごとに使える制度</p><ul class="tl">
<li><b>妊娠がわかったら</b><span>夫も、はしかの抗体検査が無料。抗体が低ければワクチンも無料（19〜59歳の区民）</span></li>
<li><b>安定期に入ったら</b><span>妻の歯科健診が無料</span></li>
<li><b>妊娠28週から</b><span>産後ケアの利用登録。RSウイルスの予防接種も無料（36週6日まで）</span></li>
<li><b>産後2週間と1か月</b><span>産婦健診に、1回5,000円まで助成</span></li>
<li><b>生後28〜41日</b><span>1か月児健診に、6,000円まで助成</span></li>
<li><b>生後50日まで</b><span>新生児聴覚検査に、3,000円まで助成</span></li></ul>
{src('世田谷区の各制度の案内をもとに編集部作成')}</figure>
<p>くわしい条件と受け方は、<a href="tokyo/setagaya/kenshin-josei.html">健診と検査の助成</a>、<a href="tokyo/setagaya/yobo-sesshu.html">夫婦の予防接種</a>、<a href="tokyo/setagaya/sango-care.html">産後ケア</a>の各ページで紹介しています。</p>
<figure class="fig"><p class="fig-t">こんなときに使える制度</p><div class="ml2">
<details><summary>もらった子育て利用券の使い道に迷ったら</summary><p>利用券は500円券14枚と100円券30枚のつづりです。健診や陣痛のときのマタニティタクシー、助産師の訪問、家事の代行、ベビーシッター、産後ケア、親子の教室などに使えます。区に登録された事業者だけが対象で、おむつやミルクの購入には使えません。使える事業者は、区のページにある検索サイトで探せます。</p></details>
<details><summary>双子や三つ子を授かったら</summary><p>「ツインズプラスサポート」で、家事や育児を手伝うヘルパーが無料で来てくれます。妊娠中から1歳になるまでは240時間、1歳のあいだは180時間、2歳のあいだは120時間まで使えます。平日と土曜の9時から18時、2時間単位で、申請はオンラインです。<a href="tokyo/setagaya/futago.html">双子の妊娠と育児</a>のページで、受け取れるお金の違いも紹介しています。</p></details>
<details><summary>地震が起きたときの避難先は</summary><p>まず、近くの指定避難所へ向かいます。そこでの生活が難しい妊産婦と1歳未満の赤ちゃんのために、区内9か所の高校・大学に専用の避難所が用意されます。開くのは発災から4日目以降の予定なので、自宅にミルクやおむつを備えておくことが大切です。</p></details>
<details><summary>産後、家事を手伝ってくれる人がいないとき</summary><p>社会福祉協議会の「ふれあいサービス」に、産前産後の家事を手伝う有償の支援があります。世田谷地域の窓口は<a href="tel:0334192311">03-3419-2311</a>です。子育て利用券で使える、家事代行の事業者もあります。</p></details></div>
{src('世田谷区「せたがや子育て利用券」「ツインズプラスサポート」「妊産婦・乳幼児のための災害への備え」、子育て情報冊子')}</figure>

{q('class', '両親学級と産後ケアの申込み')}
<div class="tw">{im('ryoshin-gakkyu', '赤ちゃんの沐浴を練習する夫と、隣で見る妊娠中の妻のイラスト')}<div><h3>両親学級は、前の月に申し込む</h3>
<p>対面の講座に参加できるのは、開催日に妊娠20〜35週の区民の方です。申込みは受けたい月の前の月、1日から15日まで。夫1人でも参加できます。</p></div></div>
<figure class="fig"><p class="fig-t">2027年2月に受けたい場合</p><ol class="s3"><li><span>1月1日〜15日</span><b>申し込む</b></li><li><span>1月22日</span><b>結果が届く</b></li><li><span>2月</span><b>受講する</b></li></ol>
<figcaption>休日の講座は各回25組で、希望者が多いときは抽選です。月1回のオンライン講座は各回100組で、妊娠週数の条件はありません。</figcaption>{src('世田谷区「両親学級へのおさそい」、区の申込みサイト')}</figure>
<p>講座の種類と当日の持ち物は、<a href="column-ryoshin-gakkyu.html">世田谷区の両親学級の申し込みと、夫だけで参加する方法</a>で紹介しています。</p>
<h3>産後ケアは、妊娠28週ごろから登録できる</h3>
<p>出産後に、泊まり・日帰り・自宅への訪問の3つの形で利用できる区の事業です。家族から十分な支援を受けられず、体調や育児に不安がある方が対象です。妊娠中にできるのは登録までで、利用日の申込みは出産後になります。</p>
<figure class="fig"><p class="fig-t">産後ケアの利用料</p><ul class="i3 pr"><li>{ic('bed')}<b>泊まり</b><strong>9,000<small>円から</small></strong><span>1泊2日</span></li><li>{ic('clock')}<b>日帰り</b><strong>3,000<small>円</small></strong><span>1日</span></li><li>{ic('home')}<b>自宅への訪問</b><strong>2,000<small>円</small></strong><span>1回</span></li></ul>
<figcaption>住民税が課税される世帯の場合です。初めて使う方は、1日2,500円引きのクーポンを5枚もらえます。</figcaption>{src('世田谷区「産後ケア事業」')}</figure>
<p>クーポンの使い方と施設ごとの違いは、<a href="tokyo/setagaya/sango-care.html">世田谷区の産後ケアのページ</a>で紹介しています。</p>

{q('money', '出産で受け取れるお金')}
<p><strong class="key">子ども1人の出産で、国・東京都・世田谷区から合わせて29万円分ほどを受け取れます。</strong>2027年3月31日までに生まれ、それぞれの条件を満たした場合の金額です。健康保険から出る出産育児一時金（原則50万円）は、これとは別に受け取れます。</p>
<figure class="fig"><p class="fig-t">一度だけ受け取るお金とギフト（子ども1人の場合）</p>
<div class="sb" aria-hidden="true"><i style="width:{15/29*100:.1f}%">現金 15万円</i><i style="width:{14/29*100:.1f}%">ギフトなど 14万円分</i></div>
<div class="ml"><h3>現金<span>15万円</span></h3>{money('現金')}<h3>ギフト・利用券<span>14万円分</span></h3>{money('ギフト')}</div>
<figcaption>項目を押すと、受け取る人と期限が開きます。2027年4月以降に生まれる場合の東京都のギフトは、まだ発表されていません。</figcaption>{src('世田谷区、東京都福祉局の各制度の案内をもとに編集部作成')}</figure>
<figure class="fig"><p class="fig-t">毎月受け取れるお金と、無痛分娩の助成</p><ul class="i3 pr"><li>{ic('baby')}<b>児童手当</b><strong>15,000<small>円／月</small></strong><span>3歳になるまで。第3子からは月3万円</span></li><li>{ic('yen')}<b>018サポート</b><strong>5,000<small>円／月</small></strong><span>東京都。0〜18歳が対象</span></li><li>{ic('hosp')}<b>無痛分娩の助成</b><strong>最大10<small>万円</small></strong><span>東京都。対象の病院での出産が条件</span></li></ul></figure>
<p>申請の順番と注意点は、<a href="column-birth-money-setagaya.html">出産でもらえるお金の記事</a>にまとめています。</p>

{q('hospital', '出産できる病院と費用')}
<p><strong class="key">世田谷区内で出産できる病院・産婦人科は{F["n"]}施設あり、費用は施設によって大きく変わります。</strong>総額の中央値は、いちばん低い施設で{F["lo"]}万円、いちばん高い施設で{F["hi"]}万円です。出産育児一時金の50万円を引いた残りが、窓口で支払う金額の目安になります。</p>
<figure class="fig"><p class="fig-t">{F["n"]}施設の出産費用（総額の中央値）</p>
<div class="dp" role="img" aria-label="{F["n"]}施設の中央値は{F["lo"]}万円から{F["hi"]}万円に分布"><div class="ax"><u style="left:{px(50):.1f}%"></u>{dots}</div><div class="tk"><span class="y" style="left:{px(50):.1f}%">一時金50万円</span><span style="left:{px(100):.1f}%">100万円</span><span style="left:{px(140):.1f}%">140万円</span></div></div>
<ul class="hs"><li><b>{F["h24"]}<small>施設</small></b>24時間、無痛分娩に対応</li><li><b>{F["first"]}<small>施設</small></b>初産でも無痛分娩ができる</li><li><b>{F["tm"]}<small>施設</small></b>都の無痛分娩費用助成の対象</li><li><b>{F["nicu"]}<small>施設</small></b>NICU（新生児集中治療室）がある</li></ul>
<figcaption>点の1つが1施設です。公式サイトと出産なびに載っている情報から数えました。無痛分娩の体制は変わることがあるので、予約の前に各施設へお問い合わせください。</figcaption>{src('各施設の公式サイト、厚生労働省「出産なび」、東京都福祉局をもとに編集部集計')}</figure>
<aside class="nx"><a href="hospitals.html"><b>{F["n"]}施設を地図と特徴で見比べる</b><span>お住まいの町から車での時間の目安もわかります。費用、無痛分娩、個室、産後ケアなど10項目を並べています。</span></a></aside>

{q('after', '生まれたあとの手続き')}
<div class="tw">{im('otto-dairi-setagaya', '書類の入ったかばんを持って役所へ向かう夫のイラスト')}<div><p><strong class="key">急ぐのは、14日以内の出生届と、15日以内の児童手当です。</strong>平日に1日休めれば、総合支所で4つの手続きをまとめて済ませられます。</p></div></div>
<figure class="fig"><p class="fig-t">平日1日で終わらせる回り方</p><ol class="s3 s2"><li><span>くみん窓口</span><b>出生届を出す</b><em>母子健康手帳に、届出済みの証明をもらいます</em></li><li><span>子ども家庭支援課</span><b>残りの3つを申請する</b><em>児童手当、子ども医療証、出産費助成</em></li></ol>
<figcaption>土曜日のくみん窓口では、出生届を受け取ってもらえますが、ほかの手続きは平日にあらためて必要です。</figcaption></figure>
<figure class="fig"><p class="fig-t">生まれてから1年間の期限</p><div class="gt"><div class="gt-head"><span></span><span>〜2週間</span><span>〜3か月</span><span>〜1年</span></div>
<div class="gt-row"><span class="gt-l">出生届</span><div class="gt-t"><i class="gt-b gt-gold" style="left:0;width:31%"></i><em>14日以内</em></div></div>
<div class="gt-row"><span class="gt-l">児童手当</span><div class="gt-t"><i class="gt-b gt-gold" style="left:0;width:33%"></i><em>翌日から15日以内</em></div></div>
<div class="gt-row"><span class="gt-l">赤ちゃん訪問の連絡票</span><div class="gt-t"><i class="gt-b" style="left:0;width:31%"></i><em>2週間以内が目安</em></div></div>
<div class="gt-row"><span class="gt-l">子ども医療証</span><div class="gt-t"><i class="gt-b" style="left:0;width:57%"></i><em>3か月以内</em></div></div>
<div class="gt-row"><span class="gt-l">出産費助成・無痛分娩の助成</span><div class="gt-t"><i class="gt-b gt-soft" style="left:0;width:100%"></i><em>1年以内</em></div></div></div>
<figcaption>線の長さは、日数に比例していません。児童手当は15日を過ぎると、受け取り始めが1か月遅れることがあります。</figcaption>{src('世田谷区、東京都福祉局の案内をもとに編集部作成')}</figure>
<p>窓口の時間と持ち物は<a href="column-otto-dairi-setagaya.html">世田谷区の出生届と産後の手続き</a>、保育園の申込みは<a href="column-hokatsu-setagaya.html">世田谷区の保活はいつから？</a>をご覧ください。</p>

<section class="afaq"><h2 id="faq">よくある質問</h2>
<details><summary>世田谷区の外で出産しても、区の5万円はもらえますか？</summary><p>もらえます。条件は病院の場所ではなく、生まれた日に子どもの住所が世田谷区にあることです。里帰り出産も対象になります。出産の日から1年以内に申請すると、1〜2か月ほどで振り込まれます。所得税では一時所得として扱われます。</p></details>
<details><summary>土曜日や夜でも、手続きはできますか？</summary><p>総合支所のくみん窓口は、第3土曜日と祝日を除く土曜日の9時から17時も開いています。出生届は時間外の窓口でも出せますが、母子健康手帳への証明は、後日、平日の窓口で受けます。児童手当や医療証を扱う子ども家庭支援課は、平日だけの受付です。</p></details>
<details><summary>里帰り出産でも、健診の助成は使えますか？</summary><p>都外の病院では、世田谷区の受診票をそのまま使えません。いったん自己負担で支払い、出産から1年以内に区へ申請すると、受診票と同じ額を上限に助成を受けられます。領収書と、使わなかった受診票は捨てずに保管しておきましょう。</p></details>
<details><summary>4月入園の保育園は、出産前に申し込めますか？</summary><p>4月入園の選考に限り、出産前の仮申込みができます。2027年4月入園の第一次選考は、2026年11月に受付が終わりました。日程と条件は年度ごとに変わるため、次の年度については区の発表をお待ちください。</p></details>
<details><summary>妊娠中に世田谷区へ引っ越してきた場合は？</summary><p>生まれた日に子どもの住所が世田谷区にあれば、区の出産費助成を受けられます。妊娠中にネウボラ面接を受けていない方は、産後の面接で子育て利用券を受け取れます。妊婦健診の受診票の扱いは前の住所によって違うので、転入届を出すときに健康づくり課でお尋ねください。</p></details>
</section>
<aside class="nx"><a href="https://app.bpi.genomix.co.jp/#signup"><b>予定日に合わせて、夫のやることが毎日届く</b><span>BPIは、手続きや準備を1日3つに絞ってお知らせする無料のサービスです。メールアドレスだけで登録できます。</span></a></aside>
<section class="arefs"><h2 id="src">参照先情報</h2>{refs}
<p class="note">BPI編集部（GENOMIX合同会社）が、2026年12月23日時点の公的な情報をもとに作成しました。世田谷区の公式ページではありません。制度は変わることがあるため、お手続きの前に窓口の最新の案内をご覧ください。体調や治療については、医師・助産師にご相談ください。内容の誤りにお気づきの方は、<a href="info.html#contact">お問い合わせ</a>からお知らせいただけると助かります。</p></section>
</article></div></div>"""
    return s + tool_js(W) + NAVJS

def crumb(W):
    return f'<div class="crumbs" style="max-width:760px"><a href="index.html">トップ</a> ／ <a href="tokyo.html">区から選ぶ</a> ／ {W.NAME}ガイド</div>'

def tool_js(W):
    of = {k: {x: o[x] for x in ('n', 'place', 'addr', 'tel')} for k, o in W.OFFICES.items()}
    j = JS.replace('__OF__', json.dumps(of, ensure_ascii=False)).replace('__SLUG__', W.SLUG).replace('__CAP__', W.SLUG.capitalize()).replace('__DESK__', getattr(W, 'DESK', '総合支所 健康づくり課'))
    ev = getattr(W, 'EVENTS', None)
    if ev: a, b = j.index(' var it=[]'), j.index(' CAL=it.filter'); j = j[:a] + ev.strip('\n') + '\n' + j[b:]
    return j

def shell(W):
    """新しい区の案内ページ。中身は ward_<区>.py の body(部品) が返す dict(h1, lead, toc, sec, faq)"""
    import navdata
    p = parts(W); b = W.body(p); cur = W.SLUG + '/@hub'
    secs = ''.join(f'{p.q(i, t)}\n{h}\n' for i, t, _, h in b['sec'])
    faq = ''.join(f'<details><summary>{E(a)}</summary><p>{E(x)}</p></details>' for a, x in b['faq'])
    toc = [(i, t, n) for i, t, n, _ in b['sec']] + [('faq', 'よくある質問', '質問')]
    return f"""<div class="gl">{navdata.side(cur)}<div>{crumb(W)}
<article class="art wd">
<h1>{b['h1']}</h1>
<p class="ameta">{HUBMOD.replace('-', '.')} 更新 ・ BPI編集部</p>
<p class="lead">{b['lead']}</p>
<h2 class="gh" id="guide">検索マップ</h2>
<p class="gl-l">知りたいことを、言葉や時期から探せます。</p>
{navdata.finder(True, cur)}
{p.notice}
<nav class="toc wt" aria-label="目次"><p>このページの目次</p><ol>{"".join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in toc)}</ol></nav>
<nav class="wn" aria-label="ページ内の移動"><div>{"".join(f'<a href="#{i}">{t}</a>' for i, _, t in toc)}</div></nav>

<h2 class="gh hp">{W.NAME}の手続きを、順番に</h2>
{secs}
<section class="afaq"><h2 id="faq">よくある質問</h2>{faq}</section>
<aside class="nx"><a href="https://app.bpi.genomix.co.jp/#signup"><b>予定日に合わせて、夫のやることが毎日届く</b><span>BPIは、手続きや準備を1日3つに絞ってお知らせする無料のサービスです。メールアドレスだけで登録できます。</span></a></aside>
<section class="arefs"><h2 id="src">参照先情報</h2>{p.refs}
<p class="note">BPI編集部（GENOMIX合同会社）が、{W.CHECKED}時点の公的な情報をもとに作成しました。{W.NAME}の公式ページではありません。制度は変わることがあるため、お手続きの前に窓口の最新の案内をご覧ください。体調や治療については、医師・助産師にご相談ください。内容の誤りにお気づきの方は、<a href="info.html#contact">お問い合わせ</a>からお知らせいただけると助かります。</p></section>
</article></div></div>""" + tool_js(W) + NAVJS

def subs(W, cur=None):
    import importlib
    P = importlib.import_module(f'ward_{W.SLUG}_sub').PAGES
    return ''.join(f'<a href="tokyo/{W.SLUG}/{p["slug"]}.html"><b>{E(p["nav"])}</b><span>{E(p["card"])}</span></a>' for p in P if p['slug'] != cur)

def _sub(W, p):
    """区ページの下に置く、悩みごとのページ"""
    img = f'<img class="wi wh" src="img/{"" if p["img"][0].startswith("h-") else "art-"}{p["img"][0]}.webp" alt="{p["img"][1]}" width="1280" height="720">' if p['img'] else ''
    toc = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in p['body']) + '<li><a href="#faq">よくある質問</a></li>'
    secs = ''.join(f'<h2 id="{i}">{t}</h2>{h}' for i, t, h in p['body'])
    faq = ''.join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in p['faq'])
    refs = ''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{E(t)}</a></li>' for t, u in p['src'])
    import navdata
    cur = f'{W.SLUG}/{p["slug"]}'
    return f"""<div class="gl">{navdata.side(cur)}<div>{navdata.where(cur)}
<article class="art wd ws">
<h1>{p['h1']}</h1>
<p class="ameta">{p.get("mod", W.MODIFIED).replace("-", ".")} 更新 ・ BPI編集部</p>
{img}
<p class="lead">{p['lead']}</p>
<nav class="toc wt" aria-label="目次"><p>このページの目次</p><ol>{toc}</ol></nav>
{secs}
<section class="afaq"><h2 id="faq">よくある質問</h2>{faq}</section>
<h2 id="next">次に読む</h2>
{navdata.nxt(cur)}
{navdata.OPEN}
<aside class="nx"><a href="https://app.bpi.genomix.co.jp/#signup"><b>予定日に合わせて、夫のやることが毎日届く</b><span>BPIは、手続きや準備を1日3つに絞ってお知らせする無料のサービスです。メールアドレスだけで登録できます。</span></a></aside>
<section class="arefs"><h2 id="src">参照先情報</h2><ul class="wd-src">{refs}</ul>
<p class="note">BPI編集部（GENOMIX合同会社）が、{p.get('checked', W.CHECKED)}時点の公的な情報をもとに作成しました。{W.NAME}の公式ページではありません。制度や受付時間は変わることがあるため、ご利用の前に窓口の最新の案内をご覧ください。体調や治療については、医師・助産師にご相談ください。</p></section>
</article></div></div>"""

def air(h):
    """スマホで読みやすいように、長い段落へ区切りを入れる。太字の要点は k1、文の切れ目は <i class="mb">（パソコンでは何も起きない）"""
    def one(m):
        a, t = m[1], m[2]
        if re.search(r'class="(ameta|note|s|p|n|a|w|h|qm|fig|hx|qo|wd-now|gl-l)', a) or len(re.sub('<.*?>', '', t)) < 62: return m[0]
        k = re.match(r'(<strong class="key">.*?</strong>)(.+)$', t, re.S); head = ''
        if k: head, t = k[1] + '<i class="mb"></i>', k[2]
        out, tag, par, n, L = [], 0, 0, 0, len(re.sub('<.*?>', '', t)); seen = 0
        for i, c in enumerate(t):
            out.append(c)
            if c == '<': tag = 1
            elif c == '>': tag = 0; continue
            if tag: continue
            seen += 1; n += 1
            if c in '（「『': par += 1
            elif c in '）」』': par -= 1
            elif c == '。' and par <= 0 and n >= 34 and L - seen >= 16 and not t[i+1:].startswith('</'): out.append('<i class="mb"></i>'); n = 0
        return f'<p{a}>{head}{"".join(out)}</p>'
    return re.sub(r'<p((?:\s[^>]*)?)>(.*?)</p>', one, h, flags=re.S)

HUBMOD = '2027-01-02'  # 3区の総合ガイドを直した日
QUICK = {  # 総合ガイドの最初に置く、よく調べられる6つの入口
 'setagaya': [('column-ninshin-todoke-otto', '母子手帳をもらう', '妊娠届の窓口と、夫が出すときの持ち物'), ('column-ryoshin-gakkyu', '両親学級に申し込む', '2月と3月の回の申込期間'), ('column-birth-money-setagaya', 'もらえるお金を調べる', '一時金、給付金、区の5万円'), ('hospitals', '出産する病院を探す', '区内11施設を地図と特徴で比べる'), ('column-otto-dairi-setagaya', '出生届を出す', '土曜と夜間の窓口、産後の手続き'), ('column-hokatsu-setagaya', '保育園に申し込む', '生まれる前の仮申込みと締切')],
 'minato': [('tokyo/minato/ninshin-todoke', '母子手帳をもらう', '妊娠届の窓口と、夫が出すときの持ち物'), ('tokyo/minato/ryoshin-gakkyu', '両親学級に申し込む', '3月までの日程と申込期間'), ('tokyo/minato/shussan-josei', '出産費用の助成を調べる', '最大31万円の条件と書類'), ('tokyo/minato/hospitals', '出産する病院を探す', '区内6施設を地図と特徴で比べる'), ('tokyo/minato/shussei-todoke', '出生届を出す', '水曜夜間と休日の窓口、産後の手続き'), ('tokyo/minato/hokatsu', '保育園に申し込む', '2027年4月の2次と、入所予約')],
 'chuo': [('tokyo/chuo/ninshin-todoke', '母子手帳をもらう', '妊娠届の窓口と、夫が出すときの委任状'), ('tokyo/chuo/papa-hiroba', 'パパママ教室に申し込む', '3月までの日程と申込期間'), ('tokyo/chuo/shussan-okane', 'もらえるお金を調べる', '誕生祝品5万円分、給付金10万円'), ('tokyo/chuo/hospitals', '出産する病院を探す', '聖路加と近くの8施設を比べる'), ('tokyo/chuo/shussei-todoke', '出生届を出す', '日曜と水曜夜間の窓口、産後の手続き'), ('tokyo/chuo/hokatsu', '保育園に申し込む', '生まれる前の申込みと、2月の締切')]}
def body(W):
    h = _body(W); g = '<h2 class="gh" id="guide">検索マップ</h2>'; assert h.count(g) == 1
    q = f'<h2 class="gh">よく調べられている手続き</h2><nav class="gn qk" aria-label="よく調べられている手続き">' + ''.join(f'<a href="{u}.html">{E(a)}<span>{E(b)}</span></a>' for u, a, b in QUICK[W.SLUG]) + '</nav>'
    return air(h.replace(g, q + g))
def sub(W, p):
    return air(_sub(W, p))

NAVJS = """<script>
(function(){var n=document.querySelector('.wn'),a=[].slice.call(n.querySelectorAll('a')),b=n.firstChild,cur;
function r(){var i,x=a[0];for(i=0;i<a.length;i++){var h=document.getElementById(a[i].getAttribute('href').slice(1));if(h.getBoundingClientRect().top<150)x=a[i];}
if(x!==cur){cur=x;a.forEach(function(y){if(y===x)y.setAttribute('aria-current','true');else y.removeAttribute('aria-current')});b.scrollLeft=x.offsetLeft-b.clientWidth/2+x.offsetWidth/2;}}
addEventListener('scroll',r,{passive:true});r();})();
</script>"""

YOMI = dict(zip('赤堤 池尻 宇奈根 梅丘 大蔵 大原 岡本 奥沢 尾山台 粕谷 鎌田 上馬 上北沢 上祖師谷 上野毛 上用賀 北烏山 北沢 喜多見 砧 砧公園 給田 経堂 豪徳寺 駒沢 駒沢公園 桜 桜丘 桜上水 桜新町 三軒茶屋 下馬 新町 成城 世田谷 瀬田 祖師谷 太子堂 代沢 代田 玉川 玉川台 玉川田園調布 玉堤 千歳台 弦巻 等々力 豪 中町 野毛 野沢 八幡山 羽根木 東玉川 深沢 船橋 松原 三宿 南烏山 宮坂 用賀 若林'.split(),
 'あかづつみ いけじり うなね うめがおか おおくら おおはら おかもと おくさわ おやまだい かすや かまた かみうま かみきたざわ かみそしがや かみのげ かみようが きたからすやま きたざわ きたみ きぬた きぬたこうえん きゅうでん きょうどう ごうとくじ こまざわ こまざわこうえん さくら さくらがおか さくらじょうすい さくらしんまち さんげんぢゃや しもうま しんまち せいじょう せたがや せた そしがや たいしどう だいざわ だいた たまがわ たまがわだい たまがわでんえんちょうふ たまづつみ ちとせだい つるまき とどろき ん なかまち のげ のざわ はちまんやま はねぎ ひがしたまがわ ふかさわ ふなばし まつばら みしゅく みなみからすやま みやさか ようが わかばやし'.split()))

YOMI.update(zip('芝 三田 海岸 東新橋 新橋 西新橋 浜松町 芝大門 芝公園 虎ノ門 愛宕 東麻布 麻布台 麻布狸穴町 麻布永坂町 麻布十番 南麻布 元麻布 西麻布 六本木 元赤坂 赤坂 南青山 北青山 高輪 白金 白金台 芝浦 港南 台場'.split(),
 'しば みた かいがん ひがししんばし しんばし にししんばし はままつちょう しばだいもん しばこうえん とらのもん あたご ひがしあざぶ あざぶだい あざぶまみあなちょう あざぶながさかちょう あざぶじゅうばん みなみあざぶ もとあざぶ にしあざぶ ろっぽんぎ もとあかさか あかさか みなみあおやま きたあおやま たかなわ しろかね しろかねだい しばうら こうなん だいば'.split()))
YOMI.update({'八重洲': 'やえす', '京橋': 'きょうばし', '銀座': 'ぎんざ', '新富': 'しんとみ', '入船': 'いりふね', '湊': 'みなと', '明石町': 'あかしちょう', '築地': 'つきじ', '八丁堀': 'はっちょうぼり', '新川': 'しんかわ', '浜離宮庭園': 'はまりきゅう', '佃': 'つくだ', '月島': 'つきしま', '勝どき': 'かちどき', '豊海町': 'とよみちょう', '晴海': 'はるみ', '東日本橋': 'ひがしにほんばし',
 '日本橋': 'にほんばし', '日本橋本石町': 'にほんばしほんごく', '日本橋室町': 'にほんばしむろ', '日本橋本町': 'にほんばしほんちょう', '日本橋小舟町': 'にほんばしこぶな', '日本橋小伝馬町': 'にほんばしこでんま', '日本橋大伝馬町': 'にほんばしおおでんま', '日本橋堀留町': 'にほんばしほりどめ', '日本橋富沢町': 'にほんばしとみざわ', '日本橋人形町': 'にほんばしにんぎょう', '日本橋小網町': 'にほんばしこあみ', '日本橋蛎殻町': 'にほんばしかきがら', '日本橋箱崎町': 'にほんばしはこざき', '日本橋中洲': 'にほんばしなかす', '日本橋茅場町': 'にほんばしかやば', '日本橋兜町': 'にほんばしかぶと', '日本橋浜町': 'にほんばしはま', '日本橋馬喰町': 'にほんばしばくろ', '日本橋横山町': 'にほんばしよこやま', '日本橋久松町': 'にほんばしひさまつ'})
