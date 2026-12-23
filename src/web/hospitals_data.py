# 世田谷区内で分娩を扱う医療機関（厚生労働省「出産なび」で世田谷区・出産施設を検索した結果。2026-12-21 確認）
# 出張専門の助産師（施設を持たない）は除外。並びは五十音順（濁点を除いた読み）。
# jala: 無痛分娩関係学会・団体連絡協議会（JALA）の「無痛分娩 世田谷区 一覧」への掲載（2026-12-21 確認）
# tel/access/beds/births（年間経腟分娩取扱件数の区分）/nicu（NICU病床数、病院のみ）: 出産なびの掲載値（2026-12-21確認、件数は直近の実績で施設により時点が異なる）
# web: 公式サイト。リンク規定で営利目的のリンクに制限がある施設は None（出産なびのページのみ案内）
CHECKED = '2026年12月21日'
HOSPITALS = [
    dict(name='青木産婦人科医院', kana='あおきさんふじんかいいん', addr='東京都世田谷区赤堤5-30-15', kind='有床診療所', jala=False, navi=10987, web='https://aoki-sanfujinka.jp/', tel='03-3327-0702', access='京王線「下高井戸」駅から徒歩3分', beds='14床', births='301〜400件', nicu=None),
    dict(name='久我山病院', kana='くがやまびょういん', addr='東京都世田谷区北烏山2-14-20', kind='病院', jala=True, navi=10173, web='https://www.kugayama-hp.org/osan/index.html', tel='03-3309-1111', access='京王井の頭線「久我山」駅から徒歩約10分', beds='32床', births='301〜400件', nicu='0床'),
    dict(name='国立成育医療研究センター', kana='こくりつせいいくいりょうけんきゅうせんたー', addr='東京都世田谷区大蔵2-10-1', kind='病院（総合周産期母子医療センター）', jala=True, navi=10168, web=None, tel='03-3416-0181', access='小田急線「祖師ヶ谷大蔵」駅から徒歩20分、「成育医療研究センター前」バス停からすぐ', beds='90床', births='2001〜2500件', nicu='21床'),
    dict(name='自衛隊中央病院', kana='じえいたいちゅうおうびょういん', addr='東京都世田谷区池尻1-2-24', kind='病院', jala=True, navi=10379, web='https://www.mod.go.jp/gsdf/chosp/210-osan.html', tel='03-3411-0151', access='東急田園都市線「池尻大橋」駅から徒歩10分', beds='46床', births='201〜300件', nicu='0床'),
    dict(name='至誠会第二病院', kana='しせいかいだいにびょういん', addr='東京都世田谷区上祖師谷5-19-1', kind='病院', jala=True, navi=10426, web='http://www.shiseikai-daini-hosp.jp/', tel='03-3300-0366', access='京王線「仙川」駅前・小田急線「成城学園前」駅前から送迎バス', beds='10床', births='41〜60件', nicu='0床'),
    dict(name='杉山産婦人科', kana='すぎやまさんふじんか', addr='東京都世田谷区大原1-53-1', kind='有床診療所', jala=True, navi=11187, web='https://www.sugiyama.or.jp/', tel='03-5454-8181', access=None, beds='19床', births='801〜900件', nicu=None),
    dict(name='成城木下病院', kana='せいじょうきのしたびょういん', addr='東京都世田谷区成城6-13-20', kind='病院', jala=True, navi=10135, web='https://kinohosp.com/', tel='03-3482-1702', access='小田急線「成城学園前」駅から徒歩3分', beds='36床', births='601〜700件', nicu='0床'),
    dict(name='成城マタニティクリニック', kana='せいじょうまたにてぃくりにっく', addr='東京都世田谷区成城1-1-2', kind='有床診療所', jala=True, navi=10981, web='https://www.seijo-mc.com/', tel='03-5727-5335', access='「成城学園前」駅からバス5分・徒歩13分', beds='13床', births='301〜400件', nicu=None),
    dict(name='玉川病院', kana='たまがわびょういん', addr='東京都世田谷区瀬田4-8-1', kind='病院', jala=True, navi=10851, web='https://www.tamagawa-hosp-oag.jp/', tel='03-3700-1151', access='「二子玉川」駅からバス、または徒歩約15分', beds='16床', births='151〜200件', nicu=None),
    dict(name='東京マザーズクリニック', kana='とうきょうまざーずくりにっく', addr='東京都世田谷区上用賀4-5-1', kind='有床診療所', jala=True, navi=11129, web=None, tel='03-3426-1131', access='東急田園都市線「用賀」駅から徒歩約13分', beds='9床', births='601〜700件', nicu=None),
    dict(name='等々力産婦人科', kana='とどろきさんふじんか', addr='東京都世田谷区等々力7-3-20', kind='有床診療所', jala=True, navi=10931, web='https://todoroki-7.jp/', tel='03-3701-3033', access='東急大井町線「尾山台」駅から徒歩10分', beds='11床', births='201〜300件', nicu=None),
]

# 出産なびの「出産」「妊娠」タブと施設の機能（2026-12-21確認）
# cost: 分娩・出産にかかる費用の総額（中央値, 半数が収まる幅）。2025年10月〜2026年3月、直接支払制度の請求データ、保険診療を行った分娩を除く
# mutsu: (24時間対応か, 無痛分娩の加算費用の表記)  stay: 入院日数の目安  room: 個室の差額  tachi: 立ち会い  sato: 里帰りの分娩予約期限
# staff: (産科医師, 小児科医師, 助産師)  kenshin: 妊婦健診14回の総額（施設の費用、助成前）  w2: 2週間健診  pay: 入院費用の支払い方法
DETAIL = {
 10987: dict(cost=('81.6万円','78.4〜85.1万円'), mutsu=None, stay='5〜7日', room='1泊0〜10,000円', tachi='夫（パートナー）', boshi='母子同室', sato='16週', staff=('2人','0.1人','13.7人'), kenshin='149,440円', w2='あり', pay='現金・クレジットカード', parking='あり', center=None),
 10173: dict(cost=('66.0万円','57.1〜72.0万円'), mutsu=(False,'15万円を加算'), mutsu_style='計画分娩', stay='7日', room='1日23,000円（税別）', tachi='夫（パートナー）', boshi='母子同室', sato='20週', staff=('5人','4人','13人'), kenshin='143,900円', w2='あり', pay='現金・クレジットカード', parking='あり', center='指定なし'),
 10168: dict(cost=('108.5万円','100.6〜117.1万円'), mutsu=(True,'18万円'), mutsu_style='自然陣痛がきてから', stay='7〜8日', room=None, tachi='夫（パートナー）', boshi='母子同室', sato='16週', staff=('29人','20人','108人'), kenshin=None, w2='なし', pay='現金・クレジットカード・QRコード決済', parking='あり', center='総合周産期母子医療センター'),
 10379: dict(cost=('51.1万円','48.7〜59.6万円'), mutsu=(True,'施設に問い合わせ'), mutsu_style='計画分娩と自然陣痛の両方', stay='6〜7日', room='27,500円', tachi='夫（パートナー）', boshi='母子同室', sato='36週', staff=('8人','6人','20人'), kenshin=None, w2='あり', pay='現金・クレジットカード', parking='あり', center='指定なし'),
 10426: dict(cost=('70.4万円','66.8〜73.1万円'), mutsu=(False,'13万円'), mutsu_style='計画分娩', stay='6日前後', room='1日3,000〜10,000円', tachi='夫（パートナー）', boshi='母子同室', sato='32週', staff=('2人','0.6人','7.8人'), kenshin='93,500円', w2='あり', pay='現金・クレジットカード', parking='あり', center='指定なし'),
 11187: dict(cost=('104.2万円','94.7〜107.7万円'), mutsu=(False,None), mutsu_style='計画分娩', stay='5〜6日', room=None, tachi='あり', boshi='母子同室', sato=None, staff=('6人','1人','18人'), kenshin=None, w2='なし', pay=None, parking='なし', center=None),
 10135: dict(cost=('95.3万円','88.5〜99.4万円'), mutsu=(True,'14万〜17万円'), mutsu_style='自然陣痛がきてから', stay='5〜6日', room='1日14,300〜30,800円', tachi='制限なし', boshi='場合による', sato='12週', staff=('2人','1人','22.7人'), kenshin='211,600円', w2='なし', pay='現金・クレジットカード', parking='あり', center='指定なし'),
 10981: dict(cost=('89.5万円','87.3〜93.8万円'), mutsu=(True,None), mutsu_style='計画分娩', stay='6〜7日', room=None, tachi='制限なし', boshi='母子同室', sato=None, staff=('3人','1人','13人'), kenshin=None, w2='なし', pay='現金', parking='あり', center=None),
 10851: dict(cost=('76.3万円','74.2〜77.4万円'), mutsu=(False,None), mutsu_style='計画分娩', stay='6〜7日', room=None, tachi='あり', boshi='母子同室', sato=None, staff=('4人','2人','18人'), kenshin=None, w2='あり', pay=None, parking='あり', center='指定なし', inhouse=True),
 11129: dict(cost=('138.3万円','134.3〜140.8万円'), mutsu=(True,'21.5万円（麻酔手技・管理料）'), mutsu_style='計画分娩', stay='5〜6日', room=None, tachi='夫（パートナー）', boshi='母子同室', sato='12週', staff=('2人','1人','18人'), kenshin='274,380円', w2='あり', pay='現金・クレジットカード', parking='あり', center=None),
 10931: dict(cost=('123.6万円','118.3〜130.3万円'), mutsu=(True,'初産婦 日勤帯15万円・時間外18万円'), mutsu_style='計画分娩と自然陣痛の両方', stay='6〜7日', room=None, tachi='夫（パートナー）', boshi='母子同室', sato=None, staff=('2人','0人','10人'), kenshin='185,310円', w2='あり', pay='現金・クレジットカード', parking='あり', center=None),
}

# 東京都無痛分娩費用助成事業の対象医療機関リスト（令和8年12月1日時点、東京都福祉局）に掲載のある施設（出産なびID）
TOKYO_MUTSU_DATE = '2026年12月1日'
TOKYO_MUTSU = {10135, 10173, 10981, 11129, 10931, 10168, 11187, 10426, 10851, 10379}
# 世田谷区産後ケア事業のショートステイ（宿泊）実施施設（区ホームページ、2026年12月1日更新）
SANGO_DATE = '2026年12月1日'
SANGO = {10426: '', 10173: '出産後3か月未満。体重5.0kg以上や寝返りをする赤ちゃんは利用できません', 10981: ''}
