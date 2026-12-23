# 区ごとの「妊娠・出産ガイド」ページの型。データは ward_<区>.py。2026-12-23 作成（構想は ChatGPT 6.3 Astra Pro と検討）
import html, json, re, statistics
E = html.escape

CSS = r'''
.wd{max-width:760px}
.wd h1{text-wrap:balance}
.wd .chk{margin:12px 0 0;font-size:13px;color:var(--ink-2)}
.wd-no{margin:28px 0 0;padding:16px 18px;border-left:3px solid #806B3E;background:#F1ECDF}
.art .wd-no p{margin:0;font-size:14.5px;line-height:1.85}.art .wd-no .t{font-weight:700;font-size:15.5px;margin-bottom:4px}
.wd-no ul{margin:8px 0 0;padding:0;list-style:none;font-size:13px;line-height:1.9}
.wd-tool{margin:36px 0 0;padding:22px 18px 24px;background:#fff;border:1px solid #C9D1C5;border-radius:8px}
.wd-tool .h{margin:0;font-family:var(--serif);font-weight:600;font-size:19px;line-height:1.6;color:var(--matcha-900)}
.art .wd-tool .s{margin:4px 0 0;font-size:13px;line-height:1.8;color:var(--ink-2)}
.wd-f{display:grid;gap:14px;margin-top:16px}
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
.rl{width:100%;border-collapse:collapse}
.rl th{padding:6px 8px 8px 0;font-family:var(--serif);font-weight:600;font-size:13.5px;text-align:left;border-bottom:1px solid var(--ink)}
.rl td{padding:13px 8px 13px 0;border-bottom:1px solid #E3E1D8;vertical-align:top;font-size:13.5px;line-height:1.75;color:var(--ink-2)}
.rl td:first-child{font-weight:700;color:var(--ink);font-size:14.5px}
.rl .k{white-space:nowrap;font-weight:700;color:var(--matcha-900)}
.rl .k.x{color:#6A6F6B}
.of-l{margin:0;padding:0}
.of-l>div{padding:14px 0;border-bottom:1px solid #E3E1D8}
.of-l dt{font-family:var(--serif);font-weight:600;font-size:17px;color:var(--matcha-900)}
.of-l dd{margin:4px 0 0;font-size:14px;line-height:1.8}.of-l dd.t{color:var(--ink-2);font-size:13px}
.of-l a{font-weight:700}
.hs{display:grid;grid-template-columns:1fr 1fr;gap:0;margin:0;padding:0;list-style:none;border-bottom:1px solid var(--line)}
.hs li{padding:12px 10px 12px 0;border-top:1px solid #E3E1D8;font-size:13px;line-height:1.6;color:var(--ink-2)}
.hs b{display:block;font-family:var(--serif);font-weight:600;font-size:24px;line-height:1.4;color:var(--matcha-900);font-variant-numeric:tabular-nums}.hs b small{font-size:13px;font-weight:600}
.wd-src{margin:14px 0 0;padding:0 0 0 1.2em;font-size:13px;line-height:1.9}
@media (max-width:599px){
.rl thead{display:none}.rl tr{display:block;padding:14px 0;border-bottom:1px solid #E3E1D8}.rl td{display:block;padding:0;border:0}
.rl td:first-child{font-family:var(--serif);font-size:16.5px}
.rl td[data-l]::before{content:attr(data-l) "：";color:var(--ink);font-weight:700}
.rl td.k{margin:2px 0}
}
@media (min-width:600px){.wd-tool{padding:26px 28px 28px}.wd-f{grid-template-columns:1fr 1fr}.wd-l li{grid-template-columns:190px 1fr}.hs{grid-template-columns:repeat(4,1fr)}.hs li{padding-right:14px}}
'''

JS = r'''<script>
(function(){
var OF=__OF__,due=document.getElementById('wd-due'),tw=document.getElementById('wd-town'),of=document.getElementById('wd-of'),nw=document.getElementById('wd-now'),ls=document.getElementById('wd-list');
if(!due)return;var D=864e5;
function dt(y,m,d){return new Date(y,m,d)}
function add(d,n){return dt(d.getFullYear(),d.getMonth(),d.getDate()+n)}
function f(d,y){return (y?d.getFullYear()+'年':'')+(d.getMonth()+1)+'月'+d.getDate()+'日（'+'日月火水木金土'[d.getDay()]+'）'}
function diff(a,b){return Math.round((Date.UTC(a.getFullYear(),a.getMonth(),a.getDate())-Date.UTC(b.getFullYear(),b.getMonth(),b.getDate()))/D)}
function town(){var o=OF[tw.value];of.hidden=!o;if(!o)return;
 of.querySelector('.n').textContent=o.n+'総合支所 健康づくり課';of.querySelector('.a').textContent=o.place+'／'+o.addr;
 var t=of.querySelector('.tl');t.textContent=o.tel;t.href='tel:'+o.tel.replace(/-/g,'');}
function run(){
 var m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(due.value);ls.innerHTML='';nw.textContent='';if(!m)return;
 var B=dt(+m[1],+m[2]-1,+m[3]),L=add(B,-280),n=new Date(),T=dt(n.getFullYear(),n.getMonth(),n.getDate()),g=diff(T,L);
 if(Math.abs(diff(B,T))>400){nw.textContent='出産予定日を確かめてください。';return;}
 nw.textContent=g<0?'':(g<=280?'今日は妊娠'+Math.floor(g/7)+'週'+(g%7)+'日。予定日まで、あと'+diff(B,T)+'日です。':'予定日から'+diff(T,B)+'日たっています。');
 var it=[],a=add(L,140),z=add(L,251),ap=[],q=dt(a.getFullYear(),a.getMonth(),1);
 while(q<=z){var s=dt(q.getFullYear(),q.getMonth()-1,1),e=dt(q.getFullYear(),q.getMonth()-1,15);if(e>=T)ap.push([s,e,q]);q=dt(q.getFullYear(),q.getMonth()+1,1);}
 it.push([null,add(L,84),'できるだけ早く','妊娠届と、出産する病院の予約','病院の分娩予約には締切がある。時期は施設ごとに違う。']);
 it.push([a,z,f(a)+'〜'+f(z),'両親学級（対面）に出られる期間',ap.length?'次に申し込めるのは'+(ap[0][2].getMonth()+1)+'月開催分。受付は'+f(ap[0][0])+'〜'+f(ap[0][1])+'（多いときは抽選）。'+(ap[0][2]>=dt(2027,3,1)?'2027年4月以降の日程は、区の発表後に確かめてください。':''):'対面の申込みは終わっています。オンライン講座は週数の条件がありません。']);
 var c=add(L,196);it.push([c,add(B,-1),f(c)+'ごろから','産後ケアの利用登録','区の公式LINEで登録。利用日の申込みは、出産のあとから。']);
 var p=add(B,-56);it.push([p,add(B,-1),f(p)+'から2年','妊婦支援給付金（2回目）の申請期間','案内は、出産後の赤ちゃん訪問で受け取る。受け取るのは妻。']);
 it.push([B,B,f(B,1),'出産予定日','ここから下は、予定日に生まれた場合の日付。生まれた日が変われば、締切も動く。']);
 var s1=add(B,13);it.push([B,s1,f(s1)+'まで','出生届','生まれた日を1日目と数えて14日目。父が出せる。']);
 var s2=add(B,15);it.push([B,s2,f(s2)+'まで','児童手当の申請','15日目が土日・祝日なら、次に開く日まで。過ぎると、もらい始めが1か月遅れることがある。']);
 it.push([B,dt(B.getFullYear(),B.getMonth()+3,B.getDate()),'出産から3か月以内','子ども医療証の申請','3か月以内なら、生まれた日にさかのぼって使える。']);
 var y=dt(B.getFullYear()+1,B.getMonth(),B.getDate()-1);it.push([B,y,'出産から1年以内','世田谷区出産費助成（5万円）','父の名前でも申請できる。無痛分娩の費用助成（都、最大10万円）も1年以内。']);
 it.forEach(function(x){var li=document.createElement('li');if(x[1]<T)li.className='past';else if(x[0]&&x[0]<=T||!x[0])li.className='now';
  var d=document.createElement('div');d.className='d';d.textContent=x[2];var r=document.createElement('div'),b=document.createElement('b'),s=document.createElement('span');b.textContent=x[3];s.textContent=x[4];r.appendChild(b);r.appendChild(s);li.appendChild(d);li.appendChild(r);ls.appendChild(li);});
}
tw.addEventListener('change',town);due.addEventListener('input',run);due.addEventListener('change',run);town();run();
})();
</script>'''

def towns(W):
    out = []
    for k, o in W.OFFICES.items():
        for t in o['towns'].split('、'): out.append((t, k))
    return out

def hosp_facts():
    from hospitals_data import HOSPITALS as H, DETAIL as X, TOKYO_MUTSU
    from hospitals_extra import HAS
    lo = min(H, key=lambda h: float(X[h['navi']]['cost'][0].rstrip('万円'))); hi = max(H, key=lambda h: float(X[h['navi']]['cost'][0].rstrip('万円')))
    c = [float(X[h['navi']]['cost'][0].rstrip('万円')) for h in H]
    has = lambda k: sum(k in v.split() for v in HAS.values())
    return dict(n=len(H), lo=min(c), hi=max(c), h24=has('h24'), first=has('first'), nicu=has('nicu'), tm=len(TOKYO_MUTSU), room=has('room'))

def body(W):
    F = hosp_facts()
    q = lambda i, t: f'<h2 id="{i}">{t}</h2>'
    src = lambda t: f'<p class="fig-src">出所：{t}</p>'
    pos = {'出': ('自分の名前で出せる', ''), '代': ('代わりに出せる', ''), '支': ('支える側', ' x')}
    roles = ''.join(f'<tr><td>{E(a)}</td><td class="k{pos[b][1]}">{pos[b][0]}</td><td>{E(c)}</td><td data-l="いつまで">{E(d)}</td><td data-l="どこへ">{E(e)}</td></tr>' for a, b, c, d, e in W.ROLES)
    money = ''.join(f'<tr><td>{E(a)}</td><td data-l="金額"><strong>{E(b)}</strong>（{E(c)}）</td><td data-l="受け取る人">{E(d)}</td><td data-l="期限">{E(e)}</td><td data-l="どこの制度">{E(f)}</td></tr>' for a, b, c, d, e, f in W.MONEY)
    offs = ''.join(f'<div><dt>{o["n"]}</dt><dd>{E(o["place"])}　{E(o["addr"])}<br>電話 <a href="tel:{o["tel"].replace("-","")}">{o["tel"]}</a></dd><dd class="t">担当する町：{E(o["towns"])}</dd></div>' for o in W.OFFICES.values())
    opts = ''.join(f'<option value="{k}">{E(t)}</option>' for t, k in sorted(towns(W), key=lambda x: YOMI[x[0].split('丁目')[0].rstrip('0123456789〜')] + x[0]))
    nt, nd, nl = W.NOTICE if W.NOTICE else ('', '', [])
    notice = f'<aside class="wd-no" aria-label="お知らせ"><p class="t">{E(nt)}</p><p>{E(nd)}</p><ul>{"".join(f"<li><a href={chr(34)}{u}{chr(34)} target=_blank rel=noopener>{E(t)}</a></li>" for t, u in nl)}</ul></aside>' if nt else ''
    toc = [('first', '妊娠がわかったら、最初にすること'), ('roles', '夫が出せる手続き、妻本人の手続き'), ('office', '5つの地域の担当窓口'), ('class', '両親学級と産後ケアの申込み時期'), ('money', 'もらえるお金'), ('hospital', '出産できる病院と費用'), ('after', '赤ちゃんが生まれたあとの手続き'), ('faq', 'よくある質問')]
    s = f'''<div class="crumbs" style="max-width:760px"><a href="index.html">トップ</a> ／ 世田谷区の妊娠・出産ガイド</div>
<article class="art wd">
<h1>世田谷区の妊娠・出産の手続き<br>夫婦で何を、いつまでに？</h1>
<p class="chk">{W.CHECKED}に、区と都の公式ページで確認 ・ BPI編集部</p>
<p class="lead"><strong class="key">世田谷区で妊娠がわかったら、病院で妊娠を確認したあとに妊娠届を出し、母子健康手帳と妊婦健診の受診票を受け取ります。</strong>妊娠届は、夫が代わりに出すこともできます。そのあとは、妻が受けるネウボラ面接、両親学級、出生届、児童手当、区の出産費助成（5万円）と続きます。このページでは、夫婦のどちらが、いつまでに、どこへ出すのかをまとめました。</p>
{notice}
<section class="wd-tool" id="tool" style="scroll-margin-top:72px" aria-labelledby="tool-h">
<h2 class="h" id="tool-h" style="padding:0;border:0">予定日と町名から、締切と窓口を出す</h2>
<p class="s">入力した内容はこの画面の中だけで計算します。送信も保存もしません。</p>
<div class="wd-f"><label for="wd-due">出産予定日<input type="date" id="wd-due" min="2026-01-01" max="2029-12-31"></label>
<label for="wd-town">住んでいる町<select id="wd-town"><option value="">選んでください</option>{opts}</select></label></div>
<div class="wd-o" aria-live="polite"><div class="wd-of" id="wd-of" hidden><p class="p">妊娠届とネウボラ面接の担当</p><p class="n"></p><p class="a"></p><p>電話 <a class="tl" href="tel:"></a>（平日8時30分〜17時）</p></div>
<p class="wd-now" id="wd-now"></p><ul class="wd-l" id="wd-list"></ul></div>
<noscript><p class="s">この機能にはJavaScriptが必要です。下の表でも、同じ期限と窓口を確認できます。</p></noscript>
</section>
<nav class="toc" aria-label="目次"><p>目次</p><ol>{"".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)}</ol></nav>

{q('first', '妊娠がわかったら、最初にすること')}
<p><strong class="key">最初にするのは、妊娠届と、出産する病院の予約の2つです。</strong>妊娠届を出すと、母子健康手帳と、健診の費用を助成する受診票（14回分など）が入った「母と子の保健バッグ」を受け取れます。受診票は次の健診から使えるので、早めに出しておくと安心です。</p>
<h3>夫だけで母子健康手帳を受け取れる？</h3>
<p><strong class="key">受け取れます。妻が窓口に行けないとき、同じ世帯の夫なら委任状なしで代理の届出ができます。</strong>世帯が別の場合は委任状が必要です。夫の本人確認書類と、妻のマイナンバーが分かるもの、妊娠週数、出産予定日、診断を受けた病院名と医師名を用意します。くわしい持ち物は<a href="column-ninshin-todoke-otto.html">妊娠届を夫が出すときの記事</a>にまとめています。</p>
<h3>ネウボラ面接には、夫も行ける？</h3>
<p><strong class="key">面接を受けるのは妻ですが、夫も同席できます。</strong>世田谷区の「ネウボラ面接」は、保健師などと40分ほど話す、妊婦全員が対象の面接です。健康づくり課の窓口で妻が妊娠届を出せば、その日に受けられます。ほかの窓口で出した場合や夫が代理で出した場合は、あとで妻の予約を取ります。予約は区の公式LINEから、希望日の28日前から取れます。面接では、産前・産後のサービスに使える「せたがや子育て利用券」（1万円分）を受け取ります。</p>

{q('roles', '夫が出せる手続き、妻本人の手続き')}
<p><strong class="key">出生届、児童手当、世田谷区出産費助成は、夫が自分の名前で出せます。妊婦支援給付金を受け取れるのは、妻本人だけです。</strong>「代わりに持って行ける」のと「自分の名前で申請できる」のは別の話なので、分けて整理しました。</p>
<figure class="fig"><p class="fig-t">世田谷区の手続き：夫婦の分担</p>
<table class="rl"><thead><tr><th>手続き</th><th>夫の立場</th><th>夫ができること</th><th>いつまで</th><th>どこへ</th></tr></thead><tbody>{roles}</tbody></table>
<figcaption>通常の出産の場合。流産・死産（妊娠85日以上）のときの出産費助成は、出産した母だけが申請できます。</figcaption>{src('世田谷区の各手続きの案内をもとに編集部作成')}</figure>
<h3>平日に1日だけ休むなら、いつがいい？</h3>
<p><strong class="key">夫が平日に1日休むなら、出生届を出す日にするのが効率的です。</strong>出生届、児童手当、子ども医療証、出産費助成は、どれも総合支所の窓口で扱っています。平日の昼間なら、出生届を出して母子健康手帳に証明をもらい、そのまま子ども家庭支援課で残りを申請できます。土曜日の戸籍の窓口は届書の受け取りだけなので、1回では終わりません。</p>

{q('office', '5つの地域の担当窓口')}
<p><strong class="key">世田谷区の妊娠・出産の相談は、住んでいる町によって、世田谷・北沢・玉川・砧・烏山の5つの総合支所に分かれています。</strong>担当は健康づくり課です。池尻4丁目と駒沢は、番地や丁目で担当が変わるので気をつけてください。</p>
<figure class="fig"><p class="fig-t">総合支所 健康づくり課の一覧</p><dl class="of-l">{offs}</dl>
<figcaption>窓口は平日8時30分〜17時（祝日と12月29日〜1月3日は休み）。電話は保健相談の番号です。</figcaption>{src('世田谷区「総合支所業務案内　健康づくり課」、各総合支所の案内')}</figure>

{q('class', '両親学級と産後ケアの申込み時期')}
<h3>両親学級は、いつ申し込む？</h3>
<p><strong class="key">世田谷区の両親学級は、受けたい月の前の月の1日から15日までに申し込みます。</strong>対面の講座は、開催日に妊娠20週から35週までの区民が対象です。平日と休日があり、休日は各回25組。多いときは抽選になります。月1回のオンライン講座は週数の条件がなく、各回100組です。2027年2月開催分の受付は1月1日から15日まで、結果は1月22日に届きます。夫だけでも参加できます。</p>
<h3>産後ケアは、妊娠中に予約できる？</h3>
<p><strong class="key">妊娠中にできるのは利用登録までで、日にちの申込みは出産のあとです。</strong>登録は妊娠28週ごろから、区の公式LINEでできます。泊まりは1泊2日9,000円から、日帰りは1日3,000円、自宅への訪問は1回2,000円（どれも住民税が課税される世帯の場合）。家族から十分な支援を受けられず、体調や育児に不安がある方が対象です。</p>

{q('money', '世田谷区で出産すると、もらえるお金')}
<p><strong class="key">世田谷区で子どもを1人出産すると、区・都・国から、現金15万円とギフトなど14万円分、合わせて29万円分ほどを受け取れます（2027年3月31日までに生まれ、各制度の条件を満たす場合）。</strong>これとは別に、健康保険から出産育児一時金（原則50万円）が出ます。</p>
<figure class="fig"><p class="fig-t">一度だけ受け取るお金とギフト（子ども1人の場合）</p>
<table class="rl"><thead><tr><th>制度</th><th>金額</th><th>受け取る人</th><th>期限</th><th>どこの制度</th></tr></thead><tbody>{money}</tbody></table>
<figcaption>赤ちゃんファースト＋は、2026年1月1日〜2027年3月31日に生まれた子どもが対象です。2027年4月以降に生まれる場合の都の支援は、東京都の発表を確かめてください。</figcaption>{src('世田谷区、東京都福祉局の各制度の案内（' + W.CHECKED + '確認）をもとに編集部作成')}</figure>
<p>毎月もらえるお金もあります。児童手当は3歳になるまで月1万5,000円（第3子からは月3万円）、東京都の018サポートは月5,000円です。無痛分娩にした場合は、東京都の助成（最大10万円）もあります。申請の順番や注意点は<a href="column-birth-money-setagaya.html">出産でもらえるお金の記事</a>で説明しています。</p>
<h3>世田谷区の外の病院で産んでも、区の5万円はもらえる？</h3>
<p><strong class="key">もらえます。条件は病院の場所ではなく、生まれた日に子どもの住所が世田谷区にあることです。</strong>里帰り出産でも同じです。申請は出産の日から1年以内で、振込まで1〜2か月ほどかかります。この5万円は、所得税では一時所得に入ります。</p>

{q('hospital', '世田谷区で出産できる病院と費用')}
<p><strong class="key">世田谷区内で出産を扱っている病院・産婦人科は{F["n"]}施設あり、出産費用の総額は、施設ごとの中央値で{F["lo"]}万円から{F["hi"]}万円まで差があります。</strong>一時金の50万円を引いた残りが、窓口で払う金額の目安です。</p>
<figure class="fig"><p class="fig-t">世田谷区の{F["n"]}施設を数えると</p><ul class="hs"><li><b>{F["h24"]}<small>施設</small></b>無痛分娩に24時間対応</li><li><b>{F["first"]}<small>施設</small></b>初産婦も無痛分娩の対象</li><li><b>{F["tm"]}<small>施設</small></b>都の無痛分娩費用助成の対象</li><li><b>{F["nicu"]}<small>施設</small></b>NICU（新生児集中治療室）がある</li></ul>
<figcaption>公式サイトか出産なびで確認できた数です。無痛分娩の体制は変わることがあるため、予約の前に各施設へ確認してください。</figcaption>{src('各施設の公式サイト、厚生労働省「出産なび」、東京都福祉局をもとに編集部集計')}</figure>
<aside class="nx"><a href="hospitals.html"><b>{F["n"]}施設を、地図と特徴で見比べる</b><span>町を選ぶと、車での時間の目安も出ます。費用、無痛分娩、個室、産後ケアなど10項目を同じ基準でまとめました。</span></a></aside>

{q('after', '赤ちゃんが生まれたあとの手続き')}
<p><strong class="key">急ぐのは、生まれた日を含めて14日以内の出生届と、出生日の翌日から15日以内の児童手当の2つです。</strong>児童手当は、15日を過ぎるともらい始めが1か月遅れることがあります。子ども医療証は、3か月以内に申請すれば、生まれた日にさかのぼって使えます。</p>
<figure class="fig"><p class="fig-t">生まれてから1年の締切</p><div class="gt"><div class="gt-head"><span></span><span>〜2週</span><span>〜3か月</span><span>〜1年</span></div>
<div class="gt-row"><span class="gt-l">出生届</span><div class="gt-t"><i class="gt-b gt-gold" style="left:0;width:31%"></i><em>14日以内</em></div></div>
<div class="gt-row"><span class="gt-l">児童手当</span><div class="gt-t"><i class="gt-b gt-gold" style="left:0;width:33%"></i><em>翌日から15日以内</em></div></div>
<div class="gt-row"><span class="gt-l">赤ちゃん訪問の連絡票</span><div class="gt-t"><i class="gt-b" style="left:0;width:31%"></i><em>2週間以内が目安</em></div></div>
<div class="gt-row"><span class="gt-l">子ども医療証</span><div class="gt-t"><i class="gt-b" style="left:0;width:57%"></i><em>3か月以内</em></div></div>
<div class="gt-row"><span class="gt-l">出産費助成・無痛分娩の助成</span><div class="gt-t"><i class="gt-b gt-soft" style="left:0;width:100%"></i><em>1年以内</em></div></div></div>
<figcaption>横の長さは日数に比例していません。</figcaption>{src('世田谷区、東京都福祉局の案内をもとに編集部作成')}</figure>
<p>窓口での順番と持ち物は<a href="column-otto-dairi-setagaya.html">産後の手続きを夫が進める記事</a>、保育園の申込みは<a href="column-hokatsu-setagaya.html">世田谷区の保活の記事</a>で説明しています。</p>

<section class="afaq"><h2 id="faq">よくある質問</h2>
<details><summary>土曜日や夜でも、手続きはできますか？</summary><p>総合支所のくみん窓口は、第3土曜日と祝日を除く土曜日の9時から17時も開いています。出生届は時間外の窓口でも出せますが、母子健康手帳への証明は、あとで平日の窓口でもらいます。児童手当や医療証を扱う子ども家庭支援課は平日だけです。</p></details>
<details><summary>里帰り出産でも、健診の助成は使えますか？</summary><p>都外の病院では、世田谷区の受診票をそのまま使えません。いったん自分で払い、出産から1年以内に区へ申請すると、受診票と同じ額まで助成されます。領収書と、使わなかった受診票を取っておいてください。</p></details>
<details><summary>4月の保育園は、生まれる前に申し込めますか？</summary><p>4月入園の選考に限り、生まれる前の仮申込みができます。2027年4月入園の第一次選考の受付は、2026年11月に終わりました。日程と条件は年度ごとに変わるので、次の年度の案内は区の発表を確かめてください。</p></details>
<details><summary>引っ越してきた場合は、どうなりますか？</summary><p>世田谷区出産費助成は、生まれた日に子どもの住所が世田谷区にあることが条件です。妊娠中に面接を受けていない方は、産後の面接で子育て利用券を受け取れます。妊婦健診の受診票の扱いは前の住所によって違うので、転入の届出のときに健康づくり課へ確かめてください。</p></details>
</section>
<aside class="nx"><a href="https://app.bpi.genomix.co.jp/#signup"><b>この締切を、毎日の「今日やること」に変える</b><span>BPIは、予定日に合わせて夫のやることを毎日3つに絞って届ける、無料のサービスです。メールアドレスだけで始められます。</span></a></aside>
<section class="arefs"><h2 id="src">確認した資料</h2><ul class="wd-src">{"".join(f'<li><a href="{u}" target="_blank" rel="noopener">{E(t)}</a></li>' for t, u in W.SOURCES)}</ul>
<p class="note">このページは、BPI編集部（GENOMIX合同会社）が{W.CHECKED}時点の公的な情報をもとに作りました。世田谷区の公式ページではありません。制度は変わることがあるので、手続きの前に各窓口の最新の案内を確かめてください。間違いを見つけた方は<a href="info.html#contact">お問い合わせ</a>からお知らせください。体調や治療については、医師・助産師に相談してください。</p></section>
</article>'''
    of = {k: {x: o[x] for x in ('n', 'place', 'addr', 'tel')} for k, o in W.OFFICES.items()}
    return s + JS.replace('__OF__', json.dumps(of, ensure_ascii=False))

YOMI = dict(zip('赤堤 池尻 宇奈根 梅丘 大蔵 大原 岡本 奥沢 尾山台 粕谷 鎌田 上馬 上北沢 上祖師谷 上野毛 上用賀 北烏山 北沢 喜多見 砧 砧公園 給田 経堂 豪徳寺 駒沢 駒沢公園 桜 桜丘 桜上水 桜新町 三軒茶屋 下馬 新町 成城 世田谷 瀬田 祖師谷 太子堂 代沢 代田 玉川 玉川台 玉川田園調布 玉堤 千歳台 弦巻 等々力 豪 中町 野毛 野沢 八幡山 羽根木 東玉川 深沢 船橋 松原 三宿 南烏山 宮坂 用賀 若林'.split(),
 'あかづつみ いけじり うなね うめがおか おおくら おおはら おかもと おくさわ おやまだい かすや かまた かみうま かみきたざわ かみそしがや かみのげ かみようが きたからすやま きたざわ きたみ きぬた きぬたこうえん きゅうでん きょうどう ごうとくじ こまざわ こまざわこうえん さくら さくらがおか さくらじょうすい さくらしんまち さんげんぢゃや しもうま しんまち せいじょう せたがや せた そしがや たいしどう だいざわ だいた たまがわ たまがわだい たまがわでんえんちょうふ たまづつみ ちとせだい つるまき とどろき ん なかまち のげ のざわ はちまんやま はねぎ ひがしたまがわ ふかさわ ふなばし まつばら みしゅく みなみからすやま みやさか ようが わかばやし'.split()))
