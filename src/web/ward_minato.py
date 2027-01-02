# 港区ページのデータと原稿。2026-12-25 に区・都の公式ページで確認。型は ward_page.py の shell()、部品は parts()
C = 'https://www.city.minato.tokyo.jp'
SLUG = 'minato'
NAME = '港区'
CHECKED = '2026年12月25日'
MODIFIED = '2026-12-25'
MAP_S = 9000
DESK = '地区総合支所 区民課保健福祉係'
TITLE = '港区で妊娠したら｜母子手帳・手続きの期限・窓口・最大31万円の出産費用助成【2026年12月版】'
DESC = '港区の妊娠・出産の手続きを、図でわかりやすく紹介。妊娠届、プレママ面談、土曜の両親学級、出生届、児童手当、最大31万円の出産費用の助成まで、夫ができることと妻本人が受けるものに分けました。予定日と町名を入れると、期限と担当窓口がわかります。'
NOTICE = ('マイナポータルの電子申請は停止中です（12月24日時点）',
          'マイナポータルからの児童手当、子ども医療証、出産費用の助成の申請は、いま使えません。お急ぎの場合は、総合支所の窓口か郵送をご利用ください。区が独自に設けている電子申請や、みなと母子手帳アプリの予約は別の仕組みです。',
          [('港区：児童手当', C + '/kodomokyufu/kodomo/kodomo/jidoteate.html'), ('マイナポータル：障害・メンテナンス情報', 'https://myna.go.jp/html/info/index.html')])
# 各地区総合支所 区民課 保健福祉係（妊娠届・児童手当・医療証・出産費用の助成の窓口）
OFFICES = {
 'shiba': dict(n='芝', place='芝地区総合支所（港区役所）', addr='芝公園1-5-25', tel='03-3578-3161', towns='芝、三田1〜3丁目、海岸1丁目、東新橋、新橋、西新橋、浜松町、芝大門、芝公園、虎ノ門、愛宕'),
 'azabu': dict(n='麻布', place='麻布地区総合支所', addr='六本木5-16-45', tel='03-5114-8822', towns='東麻布、麻布台、麻布狸穴町、麻布永坂町、麻布十番、南麻布、元麻布、西麻布、六本木'),
 'akasaka': dict(n='赤坂', place='赤坂地区総合支所', addr='赤坂4-18-13', tel='03-5413-7276', towns='元赤坂、赤坂、南青山、北青山'),
 'takanawa': dict(n='高輪', place='高輪地区総合支所（白金高輪駅の上）', addr='高輪1-16-25', tel='03-5421-7085', towns='三田4〜5丁目、高輪、白金、白金台'),
 'shibaura': dict(n='芝浦港南', place='芝浦港南地区総合支所（みなとパーク芝浦）', addr='芝浦1-16-1', tel='03-6400-0022', towns='芝浦、海岸2〜3丁目、港南、台場'),
}
SITES = {'shiba': ('芝公園', 1), 'azabu': ('六本木', 5), 'akasaka': ('赤坂', 4), 'takanawa': ('高輪', 1), 'shibaura': ('芝浦', 1)}
_HF = '総合支所の区民課保健福祉係'
ROLES = [
 ('両親学級', '出', '前の月の1〜20日', '夫婦での受講はもちろん、夫1人でも参加できます。', '受けたい月の、前の月の1日から20日まで。先着順で、空きがあれば期間のあとも電話で受け付けます', 'みなと母子手帳アプリ、または区の予約システム'),
 ('出生届', '出', '14日以内', '父として署名し、そのまま窓口に提出できます。', '生まれた日を含めて14日以内', '総合支所の区民課窓口サービス係（芝地区は戸籍係）'),
 ('児童手当', '出', '15日以内', '父母のうち、生計の中心になっているほうが申請します。公務員の方は勤務先に申請します。', '生まれた日の翌日から15日以内', _HF + '、または郵送'),
 ('子ども医療証', '出', '15日以内', '子どもの健康保険の情報がそろう前でも、申請書は先に出せます。', '生まれた日から15日以内。間に合えば、生まれた日から使えます', _HF + '、または郵送'),
 ('港区の出産費用の助成', '出', '1年以内', '父の名前で申請できます。領収書や、病院との合意文書の写しが必要です。', '生まれた日から1年以内', _HF + '、または郵送'),
 ('出生通知書（赤ちゃん訪問の申込み）', '出', '退院したら早めに', '母子健康手帳にとじ込まれたはがきを、みなと保健所へ送ります。', '訪問は生後4か月以内が対象です', 'みなと保健所へ郵送'),
 ('妊娠届', '代', '早めに', '同じ世帯の夫なら、委任状なしで代わりに出せます。住民票の世帯が別の場合は、妻が書いた委任状が必要です。', '妊娠がわかったら早めに。届け出る前に受けた健診は、助成の対象になりません', _HF + '、台場分室'),
 ('プレママ面談', '支', '出産まで', '助産師と30分ほど話すのは妻です。夫は、予約や当日の付き添いで力になれます。', '妊娠5か月以降がおすすめ。出産したあとは受けられません', 'みなと保健所、またはオンライン'),
 ('妊婦支援給付金', '支', '面談と訪問のあと', '申請できるのも、振込先にできるのも妻本人だけです。', '1回目はプレママ面談、2回目は赤ちゃん訪問のときに申請書を受け取ります', '専用の窓口 03-6722-0310'),
 ('産後ケアの登録', '支', '妊娠8か月から', '利用するのは妻と赤ちゃんです。登録の時期を夫が覚えておくと安心です。', '妊娠8か月から、利用する日の14日前まで', 'みなと保健所（オンライン、郵送、窓口）'),
]
MONEY = [
 ('妊婦支援給付金', 10, '10万円', '現金', '妻', '1回目（5万円）はプレママ面談、2回目（子ども1人につき5万円）は赤ちゃん訪問のときに案内を受け取ります', '国の制度。窓口は港区。電子クーポンも選べます'),
 ('赤ちゃんファースト', 10, '10万円分', 'ギフト', '赤ちゃんを育てている人', '2026年度に生まれた場合は、2027年9月15日まで', '東京都の制度。都へ申請します'),
 ('赤ちゃんファースト＋', 3, '3万円分', 'ギフト', '赤ちゃんを育てている人', '赤ちゃんファーストと同時に申請', '東京都の制度。2026年1月1日から2027年3月31日までに生まれた子どもが対象'),
 ('子ども商品券', 1, '1万円分', 'ギフト', 'プレママ面談を受けた妻', '面談が終わったあとに受け取ります', '港区の制度。タクシーや育児用品に使えます'),
]
_S = [('妊娠届', '/chiikihoken/kenko/ninshin/ninshin/ninshin.html'), ('みなとプレママ応援事業（妊婦全員面接）', '/chiikihoken/puremama.html'), ('妊婦のための支援給付', '/chiikihoken/kodomo/syusankosodate07.html'),
 ('両親学級', '/chiikihoken/kenko/ninshin/shussan/shussan/ryoshin.html'), ('母親学級', '/chiikihoken/kenko/ninshin/shussan/shussan/hahaoya.html'), ('港区の区域と総合支所', '/kouhou/kuse/gaiyo/shisho.html'), ('芝地区総合支所所管区域', '/shibakanri/shiba/annai/shokankuiki-02.html'),
 ('出生届について知りたい', '/shibamadochou/kuse/kocho/faq/kodomo/018.html'), ('児童手当', '/kodomokyufu/kodomo/kodomo/jidoteate.html'), ('子ども医療費助成', '/kosodatesien/kodomo/kate/kodomoiryo.html'), ('出産費用の助成', '/kodomokyufu/kenko/ninshin/shussan/jose.html'),
 ('こんにちは赤ちゃん訪問', '/chiikihoken/kenko/kenko/boshi/1saimiman/homon.html'), ('妊婦健康診査', '/chiikihoken/kenko/ninshin/ninshin/ninpukennshin.html'), ('産婦健康診査', '/chiikihoken/sanpu.html'), ('1か月児健康診査', '/chiikihoken/1shinsa.html'), ('妊産婦歯科健診', '/chiikihoken/kenko/kenko/shinsa/ninsanpushika.html'),
 ('RSウイルス感染症定期予防接種（母子免疫ワクチン）', '/hokenyobou/yobousessyu/rs.html'), ('成人の風しん対策', '/hokenyobou/kenko/kenko/yobosesshu/huusinn/huusinn.html'), ('産後母子ケア宿泊型ショートステイ事業', '/chiikihoken/kodomo/boshi-shortstay.html'), ('産後母子ケアデイサービス・乳房ケア事業', '/chiikihoken/kodomo/boshi-nyuboucare.html'),
 ('産前産後家事・育児支援サービス', '/kosodatesien/kenko/ninshin/shussan/mama-support.html'), ('コミュニティバス乗車券発行', '/kodomokyufu/kenko/ninshin/community-bus.html'), ('バースデーサポート事業', '/kodomokyufu/202306birthday.html'), ('港区父親手帳', '/seishounenikusei/papa.html'), ('港区出産・子育て応援メール配信事業', '/kosodatesien/ouenmail/mail.html'),
 ('子育て家庭の防災手帳', '/kodomo/kodomo/bousai/kosodatekatei-bousai-techo.html'), ('保育コンシェルジュのご案内', '/hoikusien/konsheruju_soudan.html')]
SOURCES = [(f'港区「{t}」', C + u) for t, u in _S] + [
 ('東京都福祉局「東京都出産・子育て応援事業 〜赤ちゃんファースト〜」「018サポート」「無痛分娩費用の助成」（福祉局トップページから検索）', 'https://www.fukushi.metro.tokyo.lg.jp/'),
 ('厚生労働省「出産なび」', 'https://birth-navi.mhlw.go.jp/')]
FLOW_LD = 'プレママ面談'

EVENTS = r'''
 var it=[],ap=[],q=dt(B.getFullYear(),B.getMonth()-3,1),qe=dt(B.getFullYear(),B.getMonth(),1);
 while(q<=qe){var s=dt(q.getFullYear(),q.getMonth()-1,1),e=dt(q.getFullYear(),q.getMonth()-1,20);if(e>=T)ap.push([s,e,q]);q=dt(q.getFullYear(),q.getMonth()+1,1);}
 it.push([null,add(L,84),'できるだけ早く','妊娠届と、出産する病院の予約','届け出る前に受けた健診は、助成の対象になりません。分娩の予約がいつ埋まるかは、病院によって違います。']);
 var c0=add(L,112);it.push([c0,add(B,-1),f(c0)+'ごろから出産まで','プレママ面談（妻）','助産師と30分ほど話します。終わると、1万円分の子ども商品券と、給付金（1回目5万円）の申請書を受け取れます。']);
 var a=dt(B.getFullYear(),B.getMonth()-3,1),z=dt(B.getFullYear(),B.getMonth()+1,0);it.push([a,z,(a.getMonth()+1)+'月〜'+(B.getMonth()+1)+'月の土曜','両親学級に参加できる月',ap.length?'次に申し込めるのは、'+(ap[0][2].getMonth()+1)+'月開催分。受付は'+f(ap[0][0])+'〜'+f(ap[0][1])+'で、先着順です。'+(ap[0][2]>=dt(2027,3,1)?'2027年4月以降の日程は、区の発表をお待ちください。':''):'申込み期間は過ぎています。空きがあれば電話（03-6400-0084）で申し込めます。']);
 var rs=add(L,196),re=add(L,258);it.push([rs,re,f(rs)+'〜'+f(re),'RSウイルスの予防接種（妻・無料）','妊娠28週0日から36週6日まで。予診票は、みなと保健所から順に郵送されます。']);
 it.push([rs,add(B,-1),f(rs)+'ごろから','産後ケアの利用登録','妊娠8か月から登録できます。使いたい日の14日前までに済ませます。']);
 it.push([B,B,f(B,1),'出産予定日','ここから先は、予定日に生まれた場合の日付です。実際に生まれた日によって変わります。']);
 var s1=add(B,13);it.push([B,s1,f(s1)+'まで','出生届','生まれた日を1日目と数えて14日目です。父が提出できます。']);
 var s2=add(B,15);it.push([B,s2,f(s2)+'まで','児童手当の申請','15日目が土日・祝日の場合は、次の開庁日までです。過ぎると、遅れた分の手当を受け取れません。子ども医療証の申請も、同じ窓口で15日以内に済ませます。']);
 var k1=add(B,28),k2=add(B,41);it.push([k1,k2,f(k1)+'〜'+f(k2),'赤ちゃんの1か月児健診（6,000円まで助成）','生まれた日を0日目として、28日から41日までに受けた健診が助成の対象です。']);
 it.push([B,dt(B.getFullYear(),B.getMonth()+2,B.getDate()),'出産から2か月以内','産婦健診（1回5,000円まで、2回）','産後2週間ごろと1か月ごろに受けます。']);
 var y=dt(B.getFullYear()+1,B.getMonth(),B.getDate()-1);it.push([B,y,'出産から1年以内','港区の出産費用の助成（最大31万円）','父の名前で申請できます。東京都の無痛分娩費用助成（最大10万円）も1年以内です。']);
'''

def body(p):
    ic, src, im, F = p.ic, p.src, p.im, p.F
    import ward_page
    from ward_page import towns, costs
    c = costs(_self()); px = lambda v: (v - 40) / 130 * 100
    dots = ''.join(f'<i style="left:{px(x):.1f}%"></i>' for x in c)
    assert (p.tot('現金'), p.tot('ギフト')) == (10, 14)
    flow = [('doc', '妊娠がわかったら', '妊娠届を出す', '母子健康手帳と、健診の費用を助成する受診票を受け取ります。', '代わりに提出できる'),
            ('talk', '妊娠5か月から', 'プレママ面談を受ける', '助産師と30分ほど話します。1万円分の商品券を受け取れます。', '予約と付き添い'),
            ('pair', '予定日の3か月前から', '両親学級に参加する', '土曜の午後に、沐浴などを練習します。申込みは前の月です。', '1人でも参加できる'),
            ('pen', '生まれてすぐ（14日以内）', '出生届と児童手当を出す', '子ども医療証も、同じ日に総合支所でまとめられます。', '夫の名前で手続きできる'),
            ('yen', '生まれて1年以内', '出産費用の助成を受け取る', '最大31万円。都の無痛分娩費用助成も同じ期限です。', '書類集めと申請')]
    fl = ''.join(f'<li>{ic(k)}<p class="w">{a}</p><b>{b}</b><p>{t}</p><p class="h">夫：{h}</p></li>' for k, a, b, t, h in flow)
    grp, money, offs = p.grp, p.money, p.offs
    sec = [
('flow', '妊娠から産後までの流れ', '流れ', f'''<p><strong class="key">妊娠届から出生届、児童手当、区の助成金まで、手続きは大きく5つの段階に分かれます。</strong>多くは夫が引き受けられます。</p>
<figure class="fig"><p class="fig-t">港区での5つの段階</p><ol class="fl">{fl}</ol>
{src('港区、東京都福祉局の案内をもとに編集部作成')}</figure>'''),
('tool', '予定日と町名で調べる、期限と窓口', '期限を調べる', f'''<section class="wd-tool" aria-label="期限と窓口を調べる">
<div class="wd-f"><label for="wd-due">出産予定日<input type="date" id="wd-due" min="2026-01-01" max="2029-12-31"></label>
<label for="wd-town">お住まいの町<select id="wd-town"><option value="">選んでください</option>{p.opts}</select></label></div>
<p class="s">入力した内容は、この画面の中だけで使います。送信や保存はしません。</p>
<div class="wd-o" aria-live="polite"><div class="wd-of" id="wd-of" hidden><p class="p">妊娠届と、出生後の申請の窓口</p><p class="n"></p><p class="a"></p><p>電話 <a class="tl" href="tel:"></a>（平日の日中）</p></div>
<p class="wd-now" id="wd-now"></p><ul class="wd-l" id="wd-list"></ul><button type="button" class="wd-ic" id="wd-ics" hidden>この予定をカレンダーに入れる</button></div>
<noscript><p class="s">この機能を使うには、JavaScriptを有効にしてください。期限と窓口は、下の図でもご覧いただけます。</p></noscript>
</section>'''),
('first', '妊娠届の出し方と持ち物', '妊娠届', f'''<p><strong class="key">病院で妊娠が確認できたら、まず妊娠届を出します。</strong>同じ世帯の夫なら、委任状がなくても代わりに出せます。届け出る前に受けた健診は助成の対象にならないので、早めに済ませておきましょう。</p>
<figure class="fig"><p class="fig-t">妊娠届を出すと受け取れるもの</p><ul class="i3"><li>{ic('doc')}<b>母子健康手帳</b><span>妊娠中から子どもの成長まで記録します</span></li><li>{ic('hosp')}<b>妊婦健診の受診票</b><span>14回分など。次の健診から使えます</span></li><li>{ic('talk')}<b>プレママ面談の申請書</b><span>面談の予約は、みなと母子手帳アプリから取ります</span></li></ul></figure>
<figure class="fig"><p class="fig-t">夫が代わりに出すときの持ち物</p><ul class="ck"><li>妻の本人確認書類（マイナンバーカードなど）</li><li>妻のマイナンバーがわかるもの</li><li>病院の診察券（医師名がわかるもの）</li><li>夫の本人確認書類</li><li>委任状（住民票の世帯が別の場合だけ。書式は自由）</li></ul>
<figcaption>妊娠届出書とアンケートは窓口にあります。区のページから印刷して、書いてから持って行くこともできます。代理で出した場合は、保健師から妻に電話がかかってくることがあります。</figcaption>{src('港区「妊娠届」')}</figure>
<h3>プレママ面談とは？</h3>
<p>みなと保健所（三田1-4-10）で助産師と30分ほど話す、すべての妊婦さんが対象の面談です。体調が心配なときは、オンラインでも受けられます。<strong class="key">終わると、1万円分の子ども商品券と、妊婦支援給付金（1回目5万円）の申請書を受け取れます。</strong>安定期に入る妊娠5か月以降がすすめられていて、出産したあとは受けられません。</p>
<p>予約がいっぱいのときは、専用ダイヤル（<a href="tel:0334554464">03-3455-4464</a>）で、1週間以内のキャンセルが出ていないか聞けます。</p>
<p>窓口の一覧と電子申請の注意点は、<a href="tokyo/minato/ninshin-todoke.html">港区の妊娠届と母子手帳のページ</a>にまとめています。</p>'''),
('roles', '夫ができる手続き、妻本人の手続き', '夫婦の分担', f'''<p><strong class="key">出産後の手続きは、ほとんどを夫の名前で進められます。</strong>一方、プレママ面談と妊婦支援給付金は、妻本人が対象です。項目を押すと、くわしい期限と窓口が開きます。</p>
<figure class="fig"><p class="fig-t">夫婦の分担</p><div class="rg">
<section><h3>夫が自分でできる</h3>{grp('出')}</section>
<div><section><h3>夫が代わりに出せる</h3>{grp('代')}</section><section><h3>妻本人が受ける<small>（夫はサポート）</small></h3>{grp('支')}</section></div></div>
{src('港区の各手続きの案内をもとに編集部作成')}</figure>'''),
('office', 'お住まいの地域の担当窓口', '窓口', f'''<p><strong class="key">妊娠届も、出生後の申請も、窓口は総合支所の区民課です。</strong>区内は5つの地区に分かれています。妊娠届は、最寄りの総合支所で出せます。</p>
<figure class="fig"><p class="fig-t">5つの総合支所と担当する地域</p><div class="om">{p.ward_map.svg(_self(), towns(_self()), SITES)}<div class="dl">{offs}</div></div>
<figcaption>地図の色分けは、おおよその範囲です。三田は1〜3丁目が芝、4・5丁目が高輪、海岸は1丁目が芝、2・3丁目が芝浦港南の担当です。台場には分室（台場1-5-1、電話03-5500-2352）があります。</figcaption>{src('港区「総合支所」の案内、国土地理院の位置情報をもとに編集部作成')}</figure>
<p>プレママ面談や産後ケアの登録は、5地区とも<strong>みなと保健所</strong>（三田1-4-10、地域保健係 <a href="tel:0364000084">03-6400-0084</a>）が窓口です。</p>'''),
('more', '見落としやすい港区の制度', '役立つ制度', f'''<p><strong class="key">2026年は、港区でも助成が増えた年です。</strong>4月に産婦健診と1か月児健診、妊婦さんのRSウイルスの予防接種が加わり、7月には、大人の風しん・はしかの助成の対象が広がりました。</p>
<figure class="fig"><p class="fig-t">時期ごとに使える制度</p><ul class="tl">
<li><b>母子健康手帳を受け取ったら</b><span>ちぃばすとお台場レインボーバスが無料になる乗車券。一緒に乗る家族も1人まで無料</span></li>
<li><b>妊娠中から</b><span>家事を手伝うヘルパーの派遣。2時間1,500円で、1歳になる前日まで合計128時間</span></li>
<li><b>妊娠中と産後に1回ずつ</b><span>みなと保健所での妻の歯科健診</span></li>
<li><b>妊娠28週から</b><span>産後ケアの登録と、無料のRSウイルスの予防接種（36週6日まで）</span></li>
<li><b>産後2か月まで</b><span>産婦健診に、1回5,000円まで助成（2回）</span></li>
<li><b>2歳の誕生日のあと</b><span>1人目の子で6万円分の電子クーポン。申請は不要で、案内が届きます</span></li></ul>
{src('港区の各制度の案内をもとに編集部作成')}</figure>
<p>くわしい条件と受け方は、<a href="tokyo/minato/kaji-shien.html">産前産後の家事支援</a>、<a href="tokyo/minato/kenshin-josei.html">健診と検査の助成</a>、<a href="tokyo/minato/yobo-sesshu.html">夫婦の予防接種</a>、<a href="tokyo/minato/sango-care.html">産後ケア</a>の各ページで紹介しています。</p>
<figure class="fig"><p class="fig-t">こんなときに使える制度</p><div class="ml2">
<details><summary>無料のバス乗車券をもらうには</summary><p>母子健康手帳を持って、総合支所の区民課保健福祉係か台場分室へ行くと、その場で発行されます。使えるのは、母子健康手帳を受け取った日から、出産の1年後の前の月末までです。双子を出産した場合は3年後の前の月末まで延び、子どもの人数に合わせて枚数も増えます。</p></details>
<details><summary>妊娠や育児のことを、助産師に聞きたいとき</summary><p>みなと保健所の相談専用ダイヤル（<a href="tel:0334554431">03-3455-4431</a>）で、助産師が電話や面接の相談を受けています。平日の9時から17時までです。妊娠中に1回、助産師に無料で自宅へ来てもらうこともできます。</p></details>
<details><summary>夫向けの本や、毎日のメッセージがほしいとき</summary><p>区は、妊娠から育児までの基礎をまとめた「港区父親手帳」をPDFで公開しています。「港区出産・子育て応援メール」は、LINEかメールで無料で届きます。父親向けのメッセージもあり、出産後100日までは毎日配信されます。</p></details>
<details><summary>災害に備えるとき</summary><p>「子育て家庭の防災手帳」には、マンションの高い階での備えや、津波からの避難など、港区の暮らしに合わせた行動がまとまっています。区のページから無料でダウンロードできます。</p></details></div>
{src('港区「コミュニティバス乗車券発行」「助産師による相談窓口」「港区父親手帳」「子育て家庭の防災手帳」ほか')}</figure>'''),
('class', '両親学級と産後ケアの申込み', '両親学級', f'''<div class="tw">{im('ryoshin-gakkyu', '赤ちゃんの沐浴を練習する夫と、隣で見る妊娠中の妻のイラスト')}<div><h3>両親学級は、土曜の午後に1回</h3>
<p>会場は南麻布の母子愛育会（南麻布5-6-8の4階）で、時間は13時15分から15時15分まで。区民の夫婦が対象で、夫1人でも参加できます。定員は40組、申し込んだ順です。</p></div></div>
<figure class="fig" data-until="2027-01-20"><p class="fig-t">2027年2月に受けたい場合</p><ol class="s3 s2"><li><span>1月1日〜20日</span><b>申し込む</b><em>みなと母子手帳アプリか、区の予約システムから</em></li><li><span>2月6日か20日</span><b>受講する</b><em>バスタオルと母子健康手帳を持って行きます</em></li></ol>
<figcaption>2月の回の対象は、2027年2月から5月に出産予定の方です。このように、予定日の月の3か月前から参加できます。妊婦さんは、妊娠35週までに受けるのがおすすめです。</figcaption>{src('港区「両親学級」')}</figure>
<p>妻だけが対象の母親学級は、金曜の午後に3回続けて開かれます。会場はみなと保健所で、妊娠20週から参加できます。</p>
<p>2027年3月までの日程と申し込み方は、<a href="tokyo/minato/ryoshin-gakkyu.html">港区の両親学級のページ</a>で紹介しています。</p>
<h3>産後ケアは、妊娠8か月から登録できる</h3>
<p>退院したあとに、病院などに泊まったり、日帰りで休んだりできる区の事業です。港区に住民登録のあるお母さんと赤ちゃんが使えます。登録には審査があり、使いたい日の14日前が締切なので、妊娠中に済ませておくと安心です。</p>
<figure class="fig"><p class="fig-t">産後ケアの利用料（住民税が課税される世帯）</p><ul class="i3 pr"><li>{ic('bed')}<b>泊まり</b><strong>1,000〜10,000<small>円</small></strong><span>1泊2日。施設によって違います</span></li><li>{ic('clock')}<b>日帰り</b><strong>2,000<small>円まで</small></strong><span>1回。料金の1割を負担します</span></li><li>{ic('home')}<b>乳房ケア</b><strong>2,000<small>円まで</small></strong><span>1回。訪問も選べます</span></li></ul>
<figcaption>住民税が非課税の世帯は無料です。</figcaption>{src('港区「産後母子ケア宿泊型ショートステイ事業」「産後母子ケアデイサービス・乳房ケア事業」')}</figure>
<p>施設ごとの料金と対象は、<a href="tokyo/minato/sango-care.html">港区の産後ケアのページ</a>で紹介しています。</p>'''),
('money', '出産で受け取れるお金', 'お金', f'''<p><strong class="key">港区でいちばん大きいのは、出産費用の助成です。子ども1人の場合で最大31万円を受け取れます。</strong>健康保険から出る出産育児一時金（原則50万円）で足りなかった分を、区が補う仕組みです。</p>
<figure class="fig"><p class="fig-t">出産費用が80万円だった場合</p>
<div class="sb" aria-hidden="true"><i style="width:62.5%">一時金 50万円</i><i style="width:37.5%">区の助成 30万円</i></div>
<figcaption>この例では、自己負担がなくなります。助成の対象になる費用は81万円までなので、90万円かかった場合は、31万円の助成を受けて9万円が自己負担です。</figcaption>{src('港区「出産費用の助成」')}</figure>
<p>申請する日まで1年以上続けて区内に住んでいることなど、条件があります。<a href="tokyo/minato/shussan-josei.html">出産費用の助成のページ</a>で、条件と書類を順番に確認できます。</p>
<h3>このほかに、24万円分ほどを受け取れる</h3>
<p>国・東京都・港区から受け取れる現金とギフトです。2027年3月31日までに生まれ、それぞれの条件を満たした場合の金額です。</p>
<figure class="fig"><p class="fig-t">一度だけ受け取るお金とギフト（子ども1人の場合）</p>
<div class="sb" aria-hidden="true"><i style="width:{10/24*100:.1f}%">現金 10万円</i><i style="width:{14/24*100:.1f}%">ギフトなど 14万円分</i></div>
<div class="ml"><h3>現金<span>10万円</span></h3>{money('現金')}<h3>ギフト・商品券<span>14万円分</span></h3>{money('ギフト')}</div>
<figcaption>項目を押すと、受け取る人と期限が開きます。2027年4月以降に生まれる場合の東京都のギフトは、まだ発表されていません。</figcaption>{src('港区、東京都福祉局の各制度の案内をもとに編集部作成')}</figure>
<figure class="fig"><p class="fig-t">毎月受け取れるお金と、無痛分娩の助成</p><ul class="i3 pr"><li>{ic('baby')}<b>児童手当</b><strong>15,000<small>円／月</small></strong><span>3歳になるまで。第3子からは月3万円</span></li><li>{ic('yen')}<b>018サポート</b><strong>5,000<small>円／月</small></strong><span>東京都。0〜18歳が対象</span></li><li>{ic('hosp')}<b>無痛分娩の助成</b><strong>最大10<small>万円</small></strong><span>東京都。対象の病院での出産が条件</span></li></ul></figure>'''),
('hospital', '出産できる病院と費用', '病院', f'''<p><strong class="key">港区内で出産できる病院・産婦人科は{F["n"]}施設あり、費用は施設によって大きく変わります。</strong>総額の中央値は、いちばん低い施設で{F["lo"]}万円、いちばん高い施設で{F["hi"]}万円です。一時金と区の助成を合わせると、条件を満たす場合は81万円までの分をまかなえます。</p>
<figure class="fig"><p class="fig-t">{F["n"]}施設の出産費用（総額の中央値）</p>
<div class="dp" role="img" aria-label="{F["n"]}施設の中央値は{F["lo"]}万円から{F["hi"]}万円に分布"><div class="ax"><u style="left:{px(81):.1f}%"></u>{dots}</div><div class="tk"><span class="y" style="left:{px(81):.1f}%">一時金＋助成 81万円</span><span style="left:{px(150):.1f}%">150万円</span></div></div>
<ul class="hs"><li><b>{F["h24"]}<small>施設</small></b>24時間、無痛分娩に対応</li><li><b>{F["first"]}<small>施設</small></b>初産でも無痛分娩ができる</li><li><b>{F["tm"]}<small>施設</small></b>都の無痛分娩費用助成の対象</li><li><b>{F["nicu"]}<small>施設</small></b>NICU（新生児集中治療室）がある</li></ul>
<figcaption>点の1つが1施設です。公式サイトと出産なび、JALA（無痛分娩関係学会・団体連絡協議会）の情報から数えました。無痛分娩の体制は変わることがあるので、予約の前に各施設へお問い合わせください。</figcaption>{src('各施設の公式サイト、厚生労働省「出産なび」、JALA、東京都福祉局をもとに編集部集計')}</figure>
<aside class="nx"><a href="tokyo/minato/hospitals.html"><b>{F["n"]}施設を地図と特徴で見比べる</b><span>お住まいの町から車での時間の目安もわかります。費用、無痛分娩、個室、産後ケアなど10項目を並べています。</span></a></aside>'''),
('after', '生まれたあとの手続き', '出産後', f'''<div class="tw">{im('otto-dairi-setagaya', '書類の入ったかばんを持って役所へ向かう夫のイラスト')}<div><p><strong class="key">急ぐのは、14日以内の出生届と、15日以内の児童手当・子ども医療証です。</strong>どれも総合支所の区民課が窓口なので、平日に1日休めれば、まとめて済ませられます。</p></div></div>
<figure class="fig"><p class="fig-t">平日1日で終わらせる回り方</p><ol class="s3 s2"><li><span>区民課 窓口サービス係</span><b>出生届を出す</b><em>母子健康手帳も忘れずに。芝地区は戸籍係です</em></li><li><span>区民課 保健福祉係</span><b>残りを申請する</b><em>児童手当と子ども医療証。出産費用の助成は、書類がそろっていれば一緒に</em></li></ol>
<figcaption>出生届の窓口は、水曜日だけ19時まで開いています（台場分室を除く）。夜間や休日は、区役所本庁舎の宿直室で預かってもらえます。</figcaption></figure>
<p>窓口の電話番号と持ち物は<a href="tokyo/minato/shussei-todoke.html">港区の出生届のページ</a>、保育園の締切は<a href="tokyo/minato/hokatsu.html">保育園の申込みのページ</a>をご覧ください。</p>
<figure class="fig"><p class="fig-t">生まれてから1年間の期限</p><div class="gt"><div class="gt-head"><span></span><span>〜2週間</span><span>〜2か月</span><span>〜1年</span></div>
<div class="gt-row"><span class="gt-l">出生届</span><div class="gt-t"><i class="gt-b gt-gold" style="left:0;width:31%"></i><em>14日以内</em></div></div>
<div class="gt-row"><span class="gt-l">児童手当・子ども医療証</span><div class="gt-t"><i class="gt-b gt-gold" style="left:0;width:33%"></i><em>15日以内</em></div></div>
<div class="gt-row"><span class="gt-l">赤ちゃん訪問の出生通知書</span><div class="gt-t"><i class="gt-b" style="left:0;width:40%"></i><em>退院したら早めに</em></div></div>
<div class="gt-row"><span class="gt-l">1か月児健診・産婦健診</span><div class="gt-t"><i class="gt-b" style="left:0;width:57%"></i><em>生後41日／産後2か月まで</em></div></div>
<div class="gt-row"><span class="gt-l">出産費用・無痛分娩の助成</span><div class="gt-t"><i class="gt-b gt-soft" style="left:0;width:100%"></i><em>1年以内</em></div></div></div>
<figcaption>線の長さは、日数に比例していません。児童手当は、申請が遅れると、その分を受け取れなくなります。</figcaption>{src('港区、東京都福祉局の案内をもとに編集部作成')}</figure>
<p>赤ちゃん訪問は、助産師か保健師が自宅に来て、体重をはかったり、相談に乗ったりしてくれる無料のサービスです。このとき、妊婦支援給付金（2回目）の申請書も受け取れます。保育園のことは、総合支所などで受けられる保育コンシェルジュの相談が頼りになります。予約は、みなと母子手帳アプリからできます。</p>'''),
    ]
    faq = [
     ('港区の外の病院で出産しても、最大31万円の助成を受けられますか？', '条件に、病院の場所は含まれていません。夫婦のどちらかが出産の日より前から港区に住み、赤ちゃんも生まれた日から港区に住所があることなどが条件です。里帰り出産の場合も、同じ条件で確認します。'),
     ('港区に引っ越したばかりです。出産費用の助成は使えますか？', '申請する日の時点で、続けて1年以上港区に住んでいることが条件です。申請の期限は生まれた日から1年以内なので、引っ越しから1年を迎える日が期限より前にくるかどうかを確かめてください。迷うときは、子ども給付係（03-3578-2433）に相談できます。'),
     ('妊娠中に港区へ転入しました。健診の受診票はどうなりますか？', '母子健康手帳を持って、総合支所の区民課保健福祉係で住所変更の届けを出してください。前の住所での使用状況を見て、受診票を交換するか、追加で受け取れます。プレママ面談も、みなと母子手帳アプリから予約すれば受けられます。'),
     ('仕事のあとに、出生届を出せますか？', '総合支所の窓口は、水曜日だけ19時まで開いています。それ以外の夜間や休日は、区役所本庁舎の宿直室で預かってもらえますが、内容によっては後日、直しに行くことがあります。'),
     ('両親学級に、上の子を連れて行けますか？', '連れて行けますが、保育はありません。申し込んだあとに、みなと保健所（03-6400-0084）へ連絡してください。')]
    return dict(h1='港区の妊娠・出産ガイド<br>夫婦で進める手続きと期限', lead='港区で赤ちゃんを迎えるご夫婦へ。いつ、どちらが、どこへ行けばよいかを紹介します。', sec=sec, faq=faq)

def _self():
    import sys
    return sys.modules[__name__]
