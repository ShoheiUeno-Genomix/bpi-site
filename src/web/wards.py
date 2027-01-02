# 区の一覧と、区ごとのページの並び。区を足すときは (1) ward_<区>.py と ward_<区>_sub.py、hospitals_<区>.py を作り (2) ここに1つ足す。
# メニュー、検索マップ、左の一覧、サイトマップ、「区から選ぶ」(/tokyo)、トップのバナー、検索データはすべてここから作られる
from types import SimpleNamespace as N
GI = {'妊娠中に': ('heart', '妊娠中'), '生まれたら': ('baby', '生まれたら'), '子どもを預ける': ('bag', '預ける・復職'), '2人目・双子': ('pair', '2人目・双子'), '住んでいる街': ('pin', '街から探す')}
CHIPS = ['もらえるお金', '発熱', '保育園', '児童手当', '無痛分娩', '産後ケア']
setagaya = N(slug='setagaya', name='世田谷区', hosp='hospitals.html', n=11, img='img/h-town.webp', alt='川と線路と家が並ぶ町のイラスト',
 catch='両親学級、区の出産費助成5万円、産後ケア。5つの地域ごとに窓口が分かれています。',
 EXTRA={'boshi': ('妊娠届と母子手帳', 'column-ninshin-todoke-otto.html', '窓口と持ち物、夫が出す方法、ネウボラ面接'), 'ryoshin': ('両親学級', 'column-ryoshin-gakkyu.html', '申込期間と、夫だけで参加する方法'), 'shussei': ('出生届と産後の手続き', 'column-otto-dairi-setagaya.html', '土曜と夜間の窓口、児童手当、医療証'), 'hokatsu': ('保育園の申込み', 'column-hokatsu-setagaya.html', '生まれる前の仮申込みと、4月入園の締切')},
 GROUPS=[
 ('妊娠中に', ['@hub', '@hosp', 'boshi', 'ryoshin', 'kenshin-josei', 'yobo-sesshu', 'satogaeri']),
 ('生まれたら', ['shussei', 'sango-care', 'yakan-kyujitsu', 'papa-hiroba']),
 ('子どもを預ける', ['hokatsu', 'sitter-azukari', 'byoji-hoiku']),
 ('2人目・双子', ['kyodai', 'futago']),
 ('住んでいる街', ['futako-tamagawa', 'sangenjaya'])],
 NEXT={
 'sango-care': ['yakan-kyujitsu', 'papa-hiroba', 'kyodai'], 'kenshin-josei': ['yobo-sesshu', 'satogaeri', '@hosp'],
 'yobo-sesshu': ['kenshin-josei', 'satogaeri', '@hosp'], 'yakan-kyujitsu': ['byoji-hoiku', 'sango-care', 'papa-hiroba'],
 'papa-hiroba': ['sango-care', 'futako-tamagawa', 'sangenjaya'], 'sitter-azukari': ['byoji-hoiku', 'kyodai', 'sango-care'],
 'byoji-hoiku': ['sitter-azukari', 'yakan-kyujitsu', 'kyodai'], 'satogaeri': ['kenshin-josei', 'yobo-sesshu', 'sango-care'],
 'kyodai': ['sitter-azukari', 'sango-care', 'byoji-hoiku'], 'futago': ['sango-care', 'sitter-azukari', 'kenshin-josei'],
 'futako-tamagawa': ['@hosp', 'papa-hiroba', 'sango-care'], 'sangenjaya': ['@hosp', 'papa-hiroba', 'byoji-hoiku']},
 ASK={'boshi': ('doc', '母子手帳はどこでもらえる？'), 'ryoshin': ('pair', '両親学級はいつ、どう申し込む？'), 'shussei': ('doc', '出生届は、いつまでにどこへ？'), 'hokatsu': ('bag', '保育園は、いつ申し込む？'), '@hub': ('doc', 'いつ、どこに、何を出す？'), '@hosp': ('hosp', 'どこで産む？　11施設を比べる'), 'kenshin-josei': ('yen', '健診はいくらまで助成される？'), 'yobo-sesshu': ('shot', '夫婦で受けておく予防接種は？'), 'satogaeri': ('home', '実家で産むときの手続きは？'),
       'sango-care': ('bed', '退院後、妻が休める場所は？'), 'yakan-kyujitsu': ('phone', '夜や休日に、具合が悪くなったら？'), 'papa-hiroba': ('pair', '休みの日、赤ちゃんとどこへ行く？'),
       'sitter-azukari': ('clock', '数時間だけ預けたいときは？'), 'byoji-hoiku': ('temp', '熱で保育園に行けない日は？'), 'kyodai': ('home', '入院中、上の子は誰がみる？'), 'futago': ('baby', '双子なら、何が使える？'),
       'futako-tamagawa': ('pin', '玉川地域の病院・窓口・ひろば'), 'sangenjaya': ('pin', '世田谷地域の病院・窓口・ひろば')},
 KW={'boshi': '妊娠届 母子手帳 母子健康手帳 親子手帳 ネウボラ 委任状 代理', 'ryoshin': '両親学級 父親学級 パパママ教室 沐浴 講座', 'shussei': '出生届 児童手当 医療証 マイナンバー 土曜 夜間 休日 出産後 手続き', 'hokatsu': '保活 保育園 入園 申し込み 締切 仮申込み', 'sango-care': 'さんごケア 宿泊 日帰り 訪問 クーポン', 'kenshin-josei': '補助 受診票 検査 1か月児健診 産婦健診', 'yobo-sesshu': 'ワクチン 風疹 風しん はしか 麻疹 RSウイルス', 'yakan-kyujitsu': '熱 発熱 救急 小児科 年末年始 #8000 病気',
      'papa-hiroba': '児童館 父親 遊び場 おでかけひろば パパモ', 'sitter-azukari': 'シッター 補助 ファミサポ 保育 見守りカメラ', 'byoji-hoiku': '病気 熱 発熱 保育園 病後児', 'satogaeri': '実家 都外 帰省', 'kyodai': '二人目 第二子 上の子 ショートステイ 緊急保育 保育園',
      'futago': 'ふたご 多胎 三つ子 ヘルパー タクシー', 'futako-tamagawa': '桜新町 奥沢 上野毛 玉川 瀬田 尾山台 ニコタマ', 'sangenjaya': '太子堂 下馬 上馬 世田谷 若林 三宿 駒沢', '@hub': '妊娠届 出生届 児童手当 ネウボラ 窓口 給付金 もらえるお金 母子手帳', '@hosp': '産院 産婦人科 無痛分娩 個室 費用 成育 地図'})
minato = N(slug='minato', name='港区', hosp='tokyo/minato/hospitals.html', n=6, img='img/h-minato.webp', alt='運河にかかる橋とビルが並ぶ町のイラスト',
 catch='出産費用の助成は最大31万円。産後の家事支援や、土日も開いているひろばがあります。',
 GROUPS=[
 ('妊娠中に', ['@hub', '@hosp', 'ninshin-todoke', 'ryoshin-gakkyu', 'shussan-josei', 'kenshin-josei', 'yobo-sesshu', 'satogaeri']),
 ('生まれたら', ['shussei-todoke', 'sango-care', 'kaji-shien', 'yakan-kyujitsu', 'papa-hiroba']),
 ('子どもを預ける', ['hokatsu', 'sitter-azukari', 'byoji-hoiku']),
 ('2人目・双子', ['kyodai', 'futago']),
 ('住んでいる街', ['shibaura-konan', 'shirokane-takanawa'])],
 NEXT={
 'ninshin-todoke': ['ryoshin-gakkyu', 'kenshin-josei', '@hosp'], 'ryoshin-gakkyu': ['ninshin-todoke', 'shussei-todoke', 'sango-care'],
 'shussei-todoke': ['shussan-josei', 'sango-care', 'hokatsu'], 'hokatsu': ['sitter-azukari', 'byoji-hoiku', 'kyodai'],
 'shussan-josei': ['@hosp', 'kenshin-josei', 'satogaeri'], 'kaji-shien': ['sango-care', 'sitter-azukari', 'futago'],
 'sango-care': ['kaji-shien', 'yakan-kyujitsu', 'papa-hiroba'], 'kenshin-josei': ['shussan-josei', 'yobo-sesshu', 'satogaeri'],
 'yobo-sesshu': ['kenshin-josei', 'satogaeri', '@hosp'], 'yakan-kyujitsu': ['byoji-hoiku', 'sango-care', 'papa-hiroba'],
 'papa-hiroba': ['shibaura-konan', 'shirokane-takanawa', 'sitter-azukari'], 'sitter-azukari': ['kaji-shien', 'byoji-hoiku', 'kyodai'],
 'byoji-hoiku': ['sitter-azukari', 'yakan-kyujitsu', 'kyodai'], 'satogaeri': ['shussan-josei', 'kenshin-josei', 'yobo-sesshu'],
 'kyodai': ['sitter-azukari', 'kaji-shien', 'byoji-hoiku'], 'futago': ['kaji-shien', 'sango-care', 'sitter-azukari'],
 'shibaura-konan': ['@hosp', 'papa-hiroba', 'byoji-hoiku'], 'shirokane-takanawa': ['@hosp', 'papa-hiroba', 'byoji-hoiku']},
 ASK={'@hub': ('doc', 'いつ、どこに、何を出す？'), '@hosp': ('hosp', 'どこで産む？　6施設を比べる'), 'ninshin-todoke': ('doc', '母子手帳はどこでもらえる？'), 'ryoshin-gakkyu': ('pair', '両親学級はいつ、どう申し込む？'), 'shussei-todoke': ('doc', '出生届は、いつまでにどこへ？'), 'hokatsu': ('bag', '保育園は、いつ申し込む？'), 'shussan-josei': ('yen', '最大31万円。いくら戻ってくる？'), 'kenshin-josei': ('doc', '健診はいくらまで助成される？'), 'yobo-sesshu': ('shot', '夫婦で受けておく予防接種は？'), 'satogaeri': ('home', '実家で産むときの手続きは？'),
       'sango-care': ('bed', '退院後、妻が休める場所は？'), 'kaji-shien': ('home', '産後の家事を手伝ってもらうには？'), 'yakan-kyujitsu': ('phone', '夜や休日に、具合が悪くなったら？'), 'papa-hiroba': ('pair', '休みの日、赤ちゃんとどこへ行く？'),
       'sitter-azukari': ('clock', '数時間だけ預けたいときは？'), 'byoji-hoiku': ('temp', '熱で保育園に行けない日は？'), 'kyodai': ('home', '入院中、上の子は誰がみる？'), 'futago': ('baby', '双子なら、何が使える？'),
       'shibaura-konan': ('pin', '芝浦・港南・台場の病院とひろば'), 'shirokane-takanawa': ('pin', '白金・高輪・三田の病院とひろば')},
 KW={'ninshin-todoke': '妊娠届 母子手帳 母子健康手帳 親子手帳 プレママ面談 妊婦面談 委任状 代理 商品券', 'ryoshin-gakkyu': '両親学級 父親学級 パパママ教室 母親学級 沐浴 講座', 'shussei-todoke': '出生届 児童手当 医療証 マイナンバー 夜間 休日 名前 出産後 手続き', 'hokatsu': '保活 保育園 入園 申し込み 締切 2次 育休明け 入所予約 点数 指数 就労証明書',
 'shussan-josei': '出産費用 助成金 31万円 81万円 一時金 差額 もらえるお金 無痛分娩', 'kaji-shien': '家事 ヘルパー 産後ドゥーラ 料理 掃除 産前産後 ミネイト家事', 'sango-care': 'さんごケア 宿泊 ショートステイ デイサービス 乳房ケア 母乳', 'kenshin-josei': '補助 受診票 検査 1か月児健診 産婦健診 歯科', 'yobo-sesshu': 'ワクチン 風疹 風しん はしか 麻疹 RSウイルス',
      'yakan-kyujitsu': '熱 発熱 救急 小児科 年末年始 #8000 病気 愛育病院', 'papa-hiroba': 'あっぴぃ 児童館 父親 遊び場 プラザ ポッケ Pokke 父親手帳', 'sitter-azukari': 'シッター 補助 子むすび 一時保育 あっぴぃ あい・ぽーと Pokke 保育', 'byoji-hoiku': '病気 熱 発熱 保育園 病後児', 'satogaeri': '実家 都外 帰省',
      'kyodai': '二人目 第二子 上の子 ショートステイ 緊急一時保育 乳児院 保育園 子どもタクシー', 'futago': 'ふたご 多胎 三つ子 ヘルパー タクシー', 'shibaura-konan': '芝浦 海岸 港南 台場 田町 品川 お台場 愛育病院 あいぷら', 'shirokane-takanawa': '白金 白金台 高輪 三田 泉岳寺 白金高輪 coco 魚籃坂',
      '@hub': '妊娠届 出生届 児童手当 プレママ 窓口 給付金 もらえるお金 母子手帳 商品券 両親学級 保育園', '@hosp': '産院 産婦人科 無痛分娩 個室 費用 愛育 山王 慈恵 虎の門 済生会 地図'})
chuo = N(slug='chuo', name='中央区', hosp='tokyo/chuo/hospitals.html', n=9, near=True, img='img/h-chuo.webp', alt='川にかかる橋と、商店や高い建物が並ぶ町のイラスト',
 catch='5万円分の誕生祝品と、1万2千円分のタクシー利用券。日曜も開いている、無料の子育てサロンがあります。',
 GROUPS=[
 ('妊娠中に', ['@hub', '@hosp', 'ninshin-todoke', 'taxi-bus', 'shussan-okane', 'kenshin-josei', 'yobo-sesshu', 'satogaeri']),
 ('生まれたら', ['shussei-todoke', 'sango-care', 'kaji-shien', 'yakan-kyujitsu', 'papa-hiroba']),
 ('子どもを預ける', ['hokatsu', 'sitter-azukari', 'byoji-hoiku']),
 ('2人目・双子', ['kyodai', 'futago']),
 ('住んでいる街', ['tsukishima-harumi', 'nihonbashi-ginza'])],
 NEXT={
 'ninshin-todoke': ['taxi-bus', 'kenshin-josei', 'papa-hiroba'], 'shussei-todoke': ['shussan-okane', 'sango-care', 'hokatsu'], 'hokatsu': ['sitter-azukari', 'byoji-hoiku', 'kyodai'],
 'shussan-okane': ['taxi-bus', 'kenshin-josei', '@hosp'], 'taxi-bus': ['shussan-okane', '@hosp', 'kenshin-josei'], 'kaji-shien': ['sango-care', 'sitter-azukari', 'futago'],
 'sango-care': ['kaji-shien', 'yakan-kyujitsu', 'papa-hiroba'], 'kenshin-josei': ['yobo-sesshu', 'satogaeri', 'shussan-okane'],
 'yobo-sesshu': ['kenshin-josei', 'satogaeri', '@hosp'], 'yakan-kyujitsu': ['byoji-hoiku', 'sango-care', 'papa-hiroba'],
 'papa-hiroba': ['tsukishima-harumi', 'nihonbashi-ginza', 'sitter-azukari'], 'sitter-azukari': ['kaji-shien', 'byoji-hoiku', 'kyodai'],
 'byoji-hoiku': ['sitter-azukari', 'yakan-kyujitsu', 'kyodai'], 'satogaeri': ['taxi-bus', 'kenshin-josei', 'yobo-sesshu'],
 'kyodai': ['sitter-azukari', 'kaji-shien', 'byoji-hoiku'], 'futago': ['kaji-shien', 'sango-care', 'sitter-azukari'],
 'tsukishima-harumi': ['@hosp', 'papa-hiroba', 'byoji-hoiku'], 'nihonbashi-ginza': ['@hosp', 'papa-hiroba', 'sango-care']},
 ASK={'@hub': ('doc', 'いつ、どこに、何を出す？'), '@hosp': ('hosp', '聖路加と、近くの8施設を比べる'), 'ninshin-todoke': ('doc', '母子手帳はどこでもらえる？'), 'shussei-todoke': ('doc', '出生届は、いつまでにどこへ？'), 'hokatsu': ('bag', '保育園は、いつ申し込む？'), 'shussan-okane': ('yen', '誕生祝品5万円分はどう受け取る？'), 'taxi-bus': ('pin', '1万2千円分の券はどこでもらえる？'), 'kenshin-josei': ('doc', '健診はいくらまで助成される？'), 'yobo-sesshu': ('shot', '夫婦で受けておく予防接種は？'), 'satogaeri': ('home', '実家で産むときの手続きは？'),
       'sango-care': ('bed', '退院後、妻が休める場所は？'), 'kaji-shien': ('home', '家事を手伝ってもらうには？'), 'yakan-kyujitsu': ('phone', '夜や休日に、具合が悪くなったら？'), 'papa-hiroba': ('pair', '休みの日、赤ちゃんとどこへ行く？'),
       'sitter-azukari': ('clock', '数時間だけ預けたいときは？'), 'byoji-hoiku': ('temp', '熱で保育園に行けない日は？'), 'kyodai': ('home', '入院中、上の子は誰がみる？'), 'futago': ('baby', '双子なら、何が使える？'),
       'tsukishima-harumi': ('pin', '月島・勝どき・晴海の病院と窓口'), 'nihonbashi-ginza': ('pin', '日本橋・銀座・築地の病院と窓口')},
 KW={'ninshin-todoke': '妊娠届 母子手帳 母子健康手帳 親子手帳 妊婦面談 委任状 代理', 'shussei-todoke': '出生届 児童手当 医療証 マイナンバー 夜間 休日 日曜 名前 出産後 手続き', 'hokatsu': '保活 保育園 入園 申し込み 締切 第2回 出生前 点数 指数 就労証明書',
 'shussan-okane': '出産祝い金 誕生祝品 買物券 ハッピー買物券 5万円 給付金 助成金 もらえるお金 出産費用 一時金 赤ちゃんファースト', 'taxi-bus': 'タクシー券 利用券 江戸バス 無料 乗車券 陣痛 通院', 'kaji-shien': '家事 ヘルパー 料理 掃除 産前産後 虹のサービス', 'sango-care': 'さんごケア 宿泊 ショートステイ 日帰り 訪問 聖路加助産院 東峯サライ 母乳 クーポン', 'kenshin-josei': '補助 受診票 補助券 検査 超音波 エコー 1か月児健診 産婦健診 歯科', 'yobo-sesshu': 'ワクチン 風疹 風しん はしか 麻疹 RSウイルス',
      'yakan-kyujitsu': '熱 発熱 救急 小児科 年末年始 #8000 病気 聖路加 準夜間 休日診療所', 'papa-hiroba': 'パパママ教室 両親学級 プレママ教室 沐浴 あかちゃん天国 児童館 父親 遊び場', 'sitter-azukari': 'シッター 補助 ファミサポ 一時保育 きらら中央 十思 保育 誰でも通園', 'byoji-hoiku': '病気 熱 発熱 保育園 病後児 聖路加ナーサリー ゆめみらい', 'satogaeri': '実家 都外 帰省',
      'kyodai': '二人目 第二子 上の子 ショートステイ 緊急保育 乳児院 保育園', 'futago': 'ふたご 多胎 三つ子 ツインズクラブ ヘルパー タクシー', 'tsukishima-harumi': '月島 佃 勝どき 豊海町 晴海 晴海フラッグ 豊洲 トリトン', 'nihonbashi-ginza': '日本橋 人形町 浜町 馬喰町 小伝馬町 茅場町 八丁堀 新川 入船 湊 新富 築地 明石町 銀座 京橋 八重洲',
      '@hub': '妊娠届 委任状 出生届 児童手当 妊婦面談 窓口 給付金 もらえるお金 母子手帳 両親学級 保育園 日曜開庁 国民年金 国民健康保険', '@hosp': '産院 産婦人科 無痛分娩 個室 費用 聖路加 三井記念 永寿 東峯 昭和 江東豊洲 慈恵 愛育 済生会 虎の門 地図'})
WARDS = [setagaya, minato, chuo]
def of(cur):
    """'minato/sango-care' のような名前から区を返す。区のページでなければ None"""
    return next((w for w in WARDS if cur and cur.split('/')[0] == w.slug), None)
