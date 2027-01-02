# 出産準備品リスト（/junbihin）。2026-12-23 作成。商品名は出さず、種類と選び方だけを書く。
# 紹介料（アフィリエイト）は、aff.py に上野さんのIDが入ったときだけリンクと広告表示が出る。
import html, re
from urllib.parse import quote
import aff
E = html.escape
MUST, GOOD, LATER = '必要', 'あると楽', '産後でも間に合う'
# (名前, 数の目安, 区分, 担当, 選び方・注意, 検索語)
G = [
 ('trip', '入院する日までに', '妊娠34週ごろまでにそろえ、玄関の近くに置く。病院が用意する物は施設ごとに違うので、先に「入院のしおり」を確かめる。', [
  ('前開きのパジャマ', '1〜2枚', MUST, '妻', '診察や授乳のときに楽な前開きを選ぶ。病院が貸し出す場合は買わなくてよい', '前開き マタニティパジャマ'),
  ('前開きの羽織り', '1〜2枚', GOOD, '妻', '院内の冷房対策と、面会のときに。押すだけのスナップボタンなら、授乳や診察で脱ぎ着しやすい', '授乳 羽織り 前開き'),
  ('産褥ショーツ', '2〜3枚', MUST, '妻', '股の部分が開くもの。病院の入院セットに入っていることもある', '産褥ショーツ'),
  ('授乳用のブラ', '2〜3枚', MUST, '妻', 'ワイヤーなし。サイズが変わるので、買うのは妊娠後期に', '授乳ブラ ノンワイヤー'),
  ('母乳パッド', '1箱', GOOD, '夫が買う', '使う量は人によって違う。最初は1箱で足りる', '母乳パッド 使い捨て'),
  ('下着・タオル・洗面用具', '3〜4日分', MUST, '2人で', '病院が用意する物は施設で違う。「入院のしおり」を見てから、足りない分だけ買う', '入院準備 洗面用具 セット'),
  ('ペットボトル用のストローキャップ', '1〜2個', GOOD, '夫が買う', '横になったまま飲める。口の大きさが合うかを確かめる', 'ペットボトル ストローキャップ'),
  ('長い充電ケーブル（2m）', '1本', GOOD, '夫が買う', 'ベッドからコンセントが遠いことがある', '充電ケーブル 2m'),
  ('耳栓・アイマスク', '各1', GOOD, '夫が買う', '大部屋では、夜の音や明かりが気になることがある', '耳栓 アイマスク セット'),
 ]),
 ('home', '退院する日に必要', '出産のあとに店を回る時間はないと考え、ここまでは出産前に済ませる。', [
  ('チャイルドシート', '1台', MUST, '夫が担当', '車で帰るなら退院の日から必要。安全基準「R129」に合い、新生児から後ろ向きで使えるもの。取り付けの練習まで済ませる', 'チャイルドシート 新生児 R129 ISOFIX'),
  ('赤ちゃんの肌着', '4〜5枚', MUST, '夫が買う', '短い肌着と長い肌着を合わせて。生まれる季節で枚数を変える', '新生児 肌着 セット'),
  ('ツーウェイオール', '2〜3枚', MUST, '夫が買う', '退院の日の服にもなる。50〜60サイズ', 'ツーウェイオール 新生児'),
  ('おくるみ・ガーゼのハンカチ', '1枚・5〜10枚', MUST, '夫が買う', 'ガーゼは毎日何枚も使う', 'ガーゼハンカチ 新生児'),
 ]),
 ('day1', '家に帰った日から使う', '毎日なくなる物は、置き場所と買い足す人まで決めておく。', [
  ('新生児用の紙おむつ', '2パックから', MUST, '夫が担当', '体が大きくなると合わなくなるので、買いだめしない。1日に10回ほど替える', '新生児 おむつ'),
  ('おしりふき', '1ケース', MUST, '夫が担当', 'おむつより多く減る。ケースで買っても使い切れる', 'おしりふき 厚手 ケース'),
  ('防臭袋・おむつ用のゴミ箱', '1つ', GOOD, '夫が担当', 'ごみの日が週2回なら、3〜4日分が入る大きさ。専用の袋が要るかどうかで、続ける費用が変わる', 'おむつ 防臭袋'),
  ('ベビーバス', '1つ', MUST, '夫が担当', '使うのは生後1か月ごろまで。空気で膨らませる物やレンタルでも足りる', 'ベビーバス'),
  ('湯温計・ベビーソープ・保湿剤', '各1', MUST, '夫が買う', 'お湯は38〜40℃が目安。退院前に病院で教わる手順に合わせて選ぶ', 'ベビーソープ 新生児'),
  ('爪切り・体温計・綿棒', '各1', MUST, '夫が買う', '爪切りは新生児用のはさみ型。綿棒を耳の奥に入れない', '新生児 爪切り'),
  ('ベビーベッドか、赤ちゃん用の布団', '1式', MUST, '2人で', '寝具は硬めのものを。枕やぬいぐるみ、クッションは入れない。ベッドは安全の印「PSCマーク」を確かめる。レンタルもある', 'ベビーベッド PSC'),
 ]),
 ('care', '妻の体に合わせて選ぶ物', '要るかどうかも、合う形も人によって違う。使う前に、助産師や医師に聞いてから選ぶと無駄がない。', [
  ('乳頭ケアクリーム', '1本', GOOD, '妻', '授乳の前に拭き取りが要るかどうかを、表示で確かめる', '乳頭ケアクリーム'),
  ('乳頭保護器', '1組', LATER, '妻', '使うかどうかとサイズは、入院中に助産師に相談してから決める', '乳頭保護器'),
  ('骨盤ベルト', '1本', LATER, '妻', '産前から使える物と、産後用の物がある。着ける時期と位置は、助産師に教わる', '骨盤ベルト 産後'),
  ('着圧ソックス', '1〜2足', GOOD, '妻', '妊娠中に使える物かを、表示で確かめる。きつすぎないサイズを選ぶ', '着圧ソックス マタニティ'),
  ('円座クッション', '1個', LATER, '夫が買う', '病院で借りられることもある。退院のときに、要るかどうかを聞いて決める', '円座クッション 産後'),
 ]),
 ('milk', 'ミルクの道具', '母乳の予定でも、量が足りるかは生まれるまで分からない。最小限だけ置いておく。', [
  ('哺乳瓶', '1〜2本', MUST, '夫が担当', '病院で使っている物に合わせると迷わない', '哺乳瓶 新生児'),
  ('洗う・消毒する道具', '1式', MUST, '夫が担当', '電子レンジ、薬、煮沸から、台所の広さに合う方法を選ぶ', '哺乳瓶 消毒'),
  ('粉ミルク・液体ミルク', '粉1缶・液体を数本', GOOD, '夫が担当', '粉ミルクは70℃以上のお湯で溶かし、2時間以内に使わなかった分は捨てる。液体ミルクはお湯が要らず、災害のときにも使える', '液体ミルク'),
  ('70℃で保温できるポット', '1台', GOOD, '夫が担当', '家の電気ポットに70℃の設定があれば買わなくてよい', '電気ポット 70℃ 保温'),
 ]),
 ('later', '生まれてから決めていい物', '赤ちゃんとの相性や、家の広さで答えが変わる。急いで買うと使わないことがある。', [
  ('抱っこひも', '1つ', LATER, '2人で', '夫も使うなら、2人で試着する。新生児から使えるかを確かめる', '抱っこひも 新生児'),
  ('ベビーカー', '1台', LATER, '2人で', '使い始めは生後1か月ごろから。駅までの道と、玄関の置き場所で選ぶ', 'ベビーカー A型'),
  ('バウンサー', '1台', LATER, '2人で', '沐浴や家事の間に待たせる場所。眠ったら、平らで硬めの寝床に移す', 'バウンサー 新生児'),
  ('授乳クッション', '1つ', LATER, '妻', '家のクッションで足りることもある', '授乳クッション'),
  ('プレイマット', '1枚', LATER, '2人で', '寝返りを始めるころでも遅くない', 'プレイマット 赤ちゃん'),
 ]),
]
KEY = {'前開きのパジャマ': 'pj', '前開きの羽織り': 'haori', '産褥ショーツ': 'shoju', '授乳用のブラ': 'bra', '母乳パッド': 'pad', '下着・タオル・洗面用具': 'under', 'ペットボトル用のストローキャップ': 'straw', '長い充電ケーブル（2m）': 'cable', '耳栓・アイマスク': 'ear', 'チャイルドシート': 'seat', '赤ちゃんの肌着': 'gauze', 'ツーウェイオール': 'twoway', 'おくるみ・ガーゼのハンカチ': 'gauzeh', '新生児用の紙おむつ': 'diaper', 'おしりふき': 'wipe', '防臭袋・おむつ用のゴミ箱': 'bin', 'ベビーバス': 'bath', '湯温計・ベビーソープ・保湿剤': 'bathset', '爪切り・体温計・綿棒': 'nail', 'ベビーベッドか、赤ちゃん用の布団': 'bed', '乳頭ケアクリーム': 'lanolin', '乳頭保護器': 'shield', '骨盤ベルト': 'belt', '着圧ソックス': 'sock', '円座クッション': 'enza', '哺乳瓶': 'bottle', '洗う・消毒する道具': 'steril', '粉ミルク・液体ミルク': 'milk', '70℃で保温できるポット': 'pot', '抱っこひも': 'carrier', 'ベビーカー': 'stroller', 'バウンサー': 'bouncer', '授乳クッション': 'nursing', 'プレイマット': 'mat'}
# アプリの品目のうち、このリストでは1つにまとめている物
APP_KEY = {'babyout': 'twoway', 'swab': 'nail', 'bag': 'bin'}
assert all(i[0] in KEY for g in G for i in g[3]) and len(set(KEY.values())) == len(KEY)
REFS = [
 ('こども家庭庁「窒息・誤飲事故」（寝具は硬めで平らなもの、あお向けに寝かせる）', 'https://www.cfa.go.jp/policies/child-safety-actions/handbook/content-1/'),
 ('消費者庁「就寝時の窒息事故に注意しましょう」', 'https://www.caa.go.jp/policies/policy/consumer_safety/child/project_001/mail/20231102/'),
 ('消費者庁「こども向けの製品に関する新しい制度、『子供PSCマーク』がはじまりました」', 'https://www.caa.go.jp/policies/policy/consumer_safety/child/project_001/mail/20260123/'),
 ('厚生労働省「乳児用調製粉乳の安全な調乳、保存及び取扱いに関するガイドラインについて」', 'https://www.mhlw.go.jp/topics/syokuchu/kanren/kanshi/070605-1.html'),
 ('警察庁「子供を守るチャイルドシート」', 'https://www.npa.go.jp/bureau/traffic/anzen/childseat.html'),
 ('消費者庁「チャイルドシートを正しく使用していますか？」', 'https://www.caa.go.jp/policies/policy/consumer_safety/child/project_001/mail/20240920/'),
]
CSS = '''
.jh{max-width:760px}
.jh-i{list-style:none;margin:18px 0 0;padding:0;border-top:2px solid var(--ink)}
.jh-i li{border-bottom:1px solid #E3E1D8}
.jh-i label{display:grid;grid-template-columns:30px 1fr;gap:0 10px;padding:14px 0;cursor:pointer}
.jh-i input{width:22px;height:22px;margin:3px 0 0;accent-color:var(--matcha-900)}
.jh-i b{font-size:15.5px;line-height:1.6;color:var(--ink)}
.jh-i .q{font-size:13px;line-height:1.7;color:var(--ink-2)}.jh-i .q em{font-style:normal;font-weight:700;color:var(--matcha-900);margin-right:10px}
.jh-i .w{display:block;font-size:13.5px;line-height:1.8;color:var(--ink)}
.jh-i input:checked~div{opacity:.5}.jh-i input:checked~div b{text-decoration:line-through}
.jh-b{display:grid;grid-template-columns:1fr 1fr;gap:8px;max-width:440px;padding:0 0 18px 40px}
.art .jh-b a{display:flex;align-items:center;justify-content:center;height:46px;border-radius:23px;border:1px solid #9AA59C;background:#fff;color:var(--matcha-900);font-size:14px;font-weight:700;text-decoration:none}
.art .jh-b a:hover{background:#EEF2EE}
.jh h2{scroll-margin-top:130px}.jh-i li{scroll-margin-top:130px}.jh-i li.on{background:#E8EEEA;box-shadow:0 0 0 10px #E8EEEA;border-radius:4px}.jh-i li.on .jh-b a{background:var(--matcha-900);border-color:var(--matcha-900);color:#fff}
.jh-i li.on a[href*="amazon"]:hover{opacity:.9}
.jh-n{position:sticky;top:68px;z-index:5;margin:28px 0 0;padding:10px 0;background:var(--ivory);border-bottom:1px solid var(--line);font-size:14px;font-weight:700;color:var(--matcha-900)}
.jh-n small{display:block;font-size:12.5px;font-weight:400;line-height:1.6;color:var(--ink)}
.art .jh-ad{margin:14px 0 0;padding:10px 0;border-top:1px solid var(--ink-2);border-bottom:1px solid var(--ink-2);font-size:13.5px;line-height:1.8}
@media print{.jh-n,.hdr,.drawer,.ft,.nx{display:none!important}}
'''
JS = '''<script>
(function(){var b=[].slice.call(document.querySelectorAll('.jh-i input')),n=document.getElementById('jh-n'),K='bpi-junbihin',s={};
try{s=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
function r(){var c=b.filter(function(x){return x.checked}).length;n.textContent=c?b.length+'品のうち、'+c+'品が済みました':'印を付けると、この端末にだけ残ります';}
b.forEach(function(x){x.checked=!!s[x.id];x.addEventListener('change',function(){s[x.id]=x.checked?1:0;try{localStorage.setItem(K,JSON.stringify(s))}catch(e){}r();});});r();
function h(){var k=decodeURIComponent(location.hash.slice(1)),e=k&&document.getElementById(k);[].forEach.call(document.querySelectorAll('.jh-i li.on'),function(x){x.classList.remove('on')});if(e&&e.tagName==='LI'){e.classList.add('on');setTimeout(function(){e.scrollIntoView({block:'center'})},60)}}
addEventListener('hashchange',h);addEventListener('load',h);})();
</script>'''

def az_url(q): return f'https://www.amazon.co.jp/s?k={quote(q)}' + (f'&amp;tag={aff.AMAZON_TAG}' if aff.AMAZON_TAG else '')
def rk_url(q): return f'https://search.rakuten.co.jp/search/mall/{quote(q)}/'
def links(key, q):
    a = f'<a href="{az_url(q)}" target="_blank" rel="{"sponsored " if aff.AMAZON_TAG else ""}noopener">Amazonで探す</a>'
    r = aff.RAKUTEN.get(key) or f'<a href="{rk_url(q)}" target="_blank" rel="noopener">楽天市場で探す</a>'  # 紹介リンクは管理画面が作ったHTMLのまま
    return f'<div class="jh-b"><span class="am">{a}</span><span class="rk">{r}</span></div>'

N = sum(len(g[3]) for g in G)
def band():
    """トップの案内。使い始める日ごとに、リストの該当する所へ"""
    A = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
    D = dict(trip='パジャマ、母乳パッドなど', home='チャイルドシート、肌着など', day1='おむつ、ベビーバスなど', milk='哺乳瓶、消毒の道具など', later='抱っこひも、ベビーカーなど')
    li = ''.join(f'<li><a href="junbihin.html#{g[0]}"><span><b>{g[1]}</b><i>{D[g[0]]}・{len(g[3])}品</i></span>{A}</a></li>' for g in G if g[0] in D)
    return f'''<section class="bb-s" id="shopping"><div class="bb-w"><img src="img/h-shop.webp" alt="スマホを見ながら赤ちゃんの物をそろえる男性のイラスト" width="1000" height="600" loading="lazy"><div class="bb-t"><h2>買う物を、使う日の順に</h2><p>出産準備品は{N}品。選び方を読んで、Amazonと楽天市場でそのまま探せます。</p><ul>{li}</ul><p class="bb-a"><a href="junbihin.html">出産準備品リストをすべて見る</a></p></div></div></section>'''

def body():
    n = sum(len(g[3]) for g in G); must = sum(i[2] == MUST for g in G for i in g[3])
    on = aff.ON
    shop = '、'.join(x for x, f in (('Amazon', aff.AMAZON_TAG), ('楽天市場', aff.RAKUTEN)) if f)
    ad = f'<p class="jh-ad"><strong>広告</strong>　{shop}のボタンから商品を買うと、BPIの運営会社（GENOMIX合同会社）に紹介料が入ります。選ぶ品と選び方の内容は、紹介料の有無で変えていません。{"Amazonのアソシエイトとして、GENOMIX合同会社は適格販売により収入を得ています。" if aff.AMAZON_TAG else ""}</p>' if on else ''
    bar = f'<small>広告：{shop}のボタンには紹介料が入ります</small>' if on else ''
    secs = ''; k = 0
    for gid, t, lead, items in G:
        lis = ''
        for a, q, c, who, w, kw in items:
            k += 1
            lis += f'<li id="{KEY[a]}"><label for="i{k}"><input type="checkbox" id="i{k}"><div><b>{E(a)}</b><span class="q" style="display:block"><em>{c}</em>{E(q)} ・ {E(who)}</span><span class="w">{E(w)}</span></div></label>{links(KEY[a], kw)}</li>'
        secs += f'<h2 id="{gid}">{t}（{len(items)}品）</h2><p>{E(lead)}</p><ul class="jh-i">{lis}</ul>'
    toc = ''.join(f'<li><a href="#{g[0]}">{g[1]}</a></li>' for g in G)
    return f'''<div class="crumbs" style="max-width:760px"><a href="index.html">トップ</a> ／ 出産準備品リスト</div>
<article class="art jh">
<h1>出産準備品リスト<br>夫が買う物、2人で決める物</h1>
<p class="ameta">2027.1.2 更新 ・ BPI編集部</p>{ad}
<p class="lead"><strong class="key">出産前にそろえる必要があるのは、このリストの{n}品のうち{must}品です。</strong>残りは、あると楽な物と、生まれてから決めて間に合う物です。「入院する日」「退院する日」「家に帰った日」と、使い始める日の順に並べました。各品の下のボタンから、Amazonと楽天市場でそのまま探せます。重い物と、毎日なくなる物は夫の担当にすると、妻の体への負担が減ります。</p>
<nav class="toc" aria-label="目次"><p>目次</p><ol>{toc}<li><a href="#not">買わなくてもいい物の見分け方</a></li></ol></nav>
<div class="jh-n"><span id="jh-n" aria-live="polite">印を付けると、この端末にだけ残ります</span>{bar}</div>
{secs}
<h2 id="not">買わなくてもいい物の見分け方</h2>
<p><strong class="key">迷ったら、「最初の1か月に、毎日使うか」で決めます。</strong>毎日使う物は買い、短い間しか使わない物はレンタルやお下がりを先に考えます。チャイルドシートのお下がりは、事故にあっていないか、説明書があるか、今の安全基準に合うかを確かめてください。</p>
<p>お金の話もしておくと、世田谷区なら区・都・国の支援を合わせて、現金とギフトで29万円分ほどを受け取れます（子ども1人、2027年3月31日までに生まれた場合）。何に使えるかは<a href="column-birth-money-setagaya.html">出産でもらえるお金の記事</a>、チャイルドシートとベビーカーの選び方は<a href="column-babycar-childseat.html">買う順番の記事</a>で説明しています。</p>
<aside class="nx"><a href="junbi.html"><b>予定日を入れて、締切を日付で見る</b><span>買い物のほかに、病院の予約、両親学級、出生届、児童手当の時期も日付で並べます。</span></a></aside>
<section class="arefs"><h2>参考にした資料</h2><ul>{"".join(f'<li><a href="{u}" target="_blank" rel="noopener">{E(t)}</a></li>' for t, u in REFS)}</ul>
<p class="note">数と時期は一般的な目安で、BPI編集部（GENOMIX合同会社）が2027年1月2日に更新しました。病院の指示がある場合は、そちらを優先してください。体調や授乳の相談は、医師・助産師へ。</p></section>
</article>{JS}'''
