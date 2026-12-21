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
