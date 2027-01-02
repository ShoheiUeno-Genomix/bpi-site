# 「区から選ぶ」（/tokyo）。区ごとの入口と、制度の違いの表。区を足したら DIFF に1行足す
import navdata, ward_page
from wards import WARDS
from ward_setagaya_sub import T
DIFF = {  # 区独自の出産の助成, 妊娠中の面談でもらえるもの, 両親学級の申込み, 産後ケアの宿泊（1泊2日）, 子ども医療証の申請
 'setagaya': ['子ども1人につき<b>5万円</b>', '1万円分の子育て利用券', '前の月の1〜15日', '9,000円（初回はクーポンで4,000円）', '3か月以内'],
 'minato': ['足りない分を<b>最大31万円</b>', '1万円分の子ども商品券', '前の月の1〜20日', '1,000〜10,000円（施設による）', '15日以内'],
 'chuo': ['<b>5万円分</b>の買物券', '（面談とは別に）1.2万円分のタクシー利用券', '開催の約2か月前（回ごとに3週間）', '7,500〜8,500円（施設による）', '出生届と一緒に']}
CSS = ward_page.CSS + '''.tk{max-width:1080px;margin:0 auto;padding:8px 20px 80px}.tk h1{margin:18px 0 10px;font-family:var(--serif);font-weight:600;font-size:28px;line-height:1.5;color:var(--matcha-900)}.tk>p{margin:0;font-size:16px;line-height:1.95}.tk>h2{margin:64px 0 0;padding-bottom:8px;border-bottom:2px solid var(--ink);font-family:var(--serif);font-weight:600;font-size:22px;line-height:1.6;color:var(--matcha-900)}.tk>h2+p{margin-top:16px}.tk .wt2{margin-top:22px}
.tk .hl2{list-style:none;margin:8px 0 0;padding:0}.tk .hl2 a{position:relative;display:block;padding:20px 32px 20px 0;border-bottom:1px solid #D9D6CC;color:var(--ink);text-decoration:none}.tk .hl2 b{display:block;font-size:17px;color:var(--matcha-900)}.tk .hl2 span{font-size:14.5px;line-height:1.7}.tk .hl2 a::after{content:"";position:absolute;right:8px;top:50%;width:9px;height:9px;margin-top:-5px;border-top:2px solid var(--matcha-900);border-right:2px solid var(--matcha-900);transform:rotate(45deg)}.tk .hl2 a:hover b{text-decoration:underline;text-underline-offset:4px}.tk .note{margin-top:14px;font-size:13.5px}.tk .qm{max-width:760px}
.tk .wc{margin-top:26px}@media (max-width:700px){.tk{padding-left:24px;padding-right:24px}.tk .wt2 tr{padding:24px 0!important}.tk .wt2 td{padding:6px 0!important;font-size:15.5px;line-height:1.8}.tk .wt2 td:first-child{font-family:var(--serif);font-size:19px!important;color:var(--matcha-900)}.tk .wt2:not(.num):not(.cmp) td{grid-template-columns:8.4em 1fr}}@media (min-width:700px){.tk h1{font-size:32px}.tk .hl2{display:grid;grid-template-columns:1fr 1fr;gap:0 40px}}'''
OTTO = [['世田谷区', '同じ世帯なら<b>不要</b>。世帯が別なら必要', 'ネウボラ面接', '区役所東棟地下1階。土曜は総合支所も', '<a href="column-ninshin-todoke-otto.html">母子手帳</a>／<a href="column-otto-dairi-setagaya.html">出生届</a>'],
 ['港区', '同じ世帯なら<b>不要</b>。同じ住所でも世帯が別なら必要', 'プレママ面談', '区役所の宿直室。水曜は総合支所が19時まで', '<a href="tokyo/minato/ninshin-todoke.html">母子手帳</a>／<a href="tokyo/minato/shussei-todoke.html">出生届</a>'],
 ['中央区', '<b>必要</b>（妻が自分で書いたもの）', '妊婦面談', '区役所の宿直室。日曜は区役所、水曜は19時まで', '<a href="tokyo/chuo/ninshin-todoke.html">母子手帳</a>／<a href="tokyo/chuo/shussei-todoke.html">出生届</a>']]
HOIKU = [['世田谷区', '<b>できる</b>（2月24日までに生まれる予定）', 'オンライン・郵送は<b>1月27日</b>、窓口は<b>2月1日</b>', '<a href="column-hokatsu-setagaya.html">世田谷区の保活</a>'],
 ['港区', '<b>できない</b>（出生届のあとに申し込む）', '<b>2月5日</b>（1月23日〜2月17日生まれは別の日）', '<a href="tokyo/minato/hokatsu.html">港区の保育園の申込み</a>'],
 ['中央区', '<b>できる</b>（2月3日までに生まれる予定）', '<b>2月12日</b>（2月1日から受付）', '<a href="tokyo/chuo/hokatsu.html">中央区の保育園の申込み</a>']]
def body():
    F = {w.slug: ward_page.hosp_facts(__import__('ward_' + w.slug)) for w in WARDS}
    rows = [[f'<a href="{navdata.hub(w)}">{w.name}</a>', *DIFF[w.slug]] for w in WARDS]
    hl = ''.join(f'<li><a href="{w.hosp}"><b>{w.name}{"と近くの区" if getattr(w, "near", None) else ""}の{w.n}施設</b><span>費用の中央値は{F[w.slug]["lo"]}万〜{F[w.slug]["hi"]}万円。24時間の無痛分娩は{F[w.slug]["h24"]}施設</span></a></li>' for w in WARDS)
    return f'''<div class="crumbs"><a href="index.html">トップ</a> ／ 区から選ぶ</div>
<div class="tk"><h1>お住まいの区から選ぶ</h1>
<p>出産の手続きも、受け取れるお金も、区によって違います。お住まいの区を選ぶと、期限と窓口、出産できる病院を調べられます。</p>
<h2 style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)">区ごとの妊娠・出産ガイド</h2>
{navdata.ward_cards()}
<h2 id="diff">区でこんなに違う、出産の制度</h2>
<p>引っ越しを考えている方や、どちらの区の案内を見ればよいか迷っている方は、ここで見比べてください。</p>
{T(['区', '区独自の出産の助成', '妊娠中の面談で', '両親学級の申込み', '産後ケアの宿泊', '子ども医療証の申請'], rows)}
<p class="note">住民税が課税される世帯で、子ども1人を出産した場合です。助成を受けるには、住んでいる期間などの条件があります。くわしくは各区のページをご覧ください。</p>
<h2 id="todoke">夫が妊娠届を出すとき、委任状は要る？</h2>
<p>中央区だけは、同居している夫でも委任状が必要です。母子健康手帳を受け取りに行く前に確かめてください。</p>
{T(['区', '夫が出すときの委任状', '妻本人が受ける面談', '夜間と休日の出生届', 'くわしく'], OTTO)}
<p class="note">参照：世田谷区・港区・中央区の「妊娠届」「出生届」の案内（2027年1月2日確認）</p>
<h2 id="hoiku">保育園の申込みも、区で違う</h2>
<p>2027年4月に、0歳で認可保育園に入る場合の比較です。港区だけは、生まれる前に申し込めません。</p>
{T(['区', '生まれる前の申込み', '4月入園の2回目の締切', 'くわしく'], HOIKU)}
<p class="note">2026年度に区が公表した案内をもとにしています。締切は、生まれた日や申込みの方法で変わることがあります。参照：世田谷区「令和9年4月入園のご案内」、港区「保育園入園のごあんない 令和9年度」、中央区「令和9年度保育園のごあんない」</p>
<h2 id="hospital">出産できる病院を探す</h2>
<ul class="hl2">{hl}</ul>
<p class="note">住んでいる区の外の病院でも出産できます。家から近い順に、隣の区も見てみてください。</p>
<h2 id="search">検索マップ</h2>
{navdata.finder()}
<p class="note">ほかの区は、準備ができたところから順に加えていきます。</p>
</div>'''
