"""ブラウザ版の区の切り替え（2026-12-28）。区ごとの違いはここだけに書く。
中身は 2026-12-25〜28 に港区の公式ページで確認（サイトの ward_minato*.py と同じ出典）。
中央区（2026-12-28 追加）はサイトの ward_chuo*.py と同じ出典。
会員の設定 prof.ward が 'minato' か 'chuo' のときに使う。無いときは世田谷区。
区を足すとき：procs_<区> と OFFICE/PLACE の1行、money() の一覧、ios_web.py の LINKS を足す。"""
import re, json, sys
sys.path.insert(0, '/home/claude/bpi-site/web')
import ward_minato as M, hospitals_minato as H, ward_chuo as CH, hospitals_chuo as HCH

def one(x, a, b):
    assert x.count(a) == 1, (x.count(a), a[:90])
    return x.replace(a, b)

C = 'https://www.city.minato.tokyo.jp'
J = lambda o: json.dumps(o, ensure_ascii=False)
ME, PT, BOTH = '〈本人〉', '〈パートナー〉', 'ふたり'
HF = '〈窓口〉 区民課 保健福祉係'
r = lambda l, u: [dict(l='港区 ' + l, u=C + u)]
TOKYO018 = 'https://018support.metro.tokyo.lg.jp/'

def procs(myna):
    stop = 'マイナポータルの電子申請は停止中です（2026年12月24日時点）。急ぐときは窓口か郵送で。' if myna else ''
    return {
    'p1': dict(where=HF, who=ME, due='早めに', w='妊娠がわかったら、最寄りの総合支所へ。同じ世帯の夫なら、委任状なしで代わりに出せる。届け出る前に受けた健診は助成の対象にならない。母子健康手帳と、健診の受診票を受け取る。',
        ol=0, ai=1, aiText='夫が代わりに出すときの持ち物を一覧にし、窓口の場所と受付時間を調べます。',
        steps=['妻の本人確認書類・マイナンバーがわかるもの・病院の診察券と、夫の本人確認書類を用意', '最寄りの総合支所の区民課 保健福祉係へ（台場分室でも可）', '母子健康手帳と受診票を受け取る'],
        need=['妻の本人確認書類', '妻のマイナンバーがわかるもの', '病院の診察券', '夫の本人確認書類', '委任状（住民票の世帯が別の場合だけ）'], ref=r('妊娠届', '/chiikihoken/kenko/ninshin/ninshin/ninshin.html')),
    's1': dict(n='プレママ面談（子ども商品券1万円分）', where='みなと保健所（三田1-4-10）またはオンライン', who=PT, due='妊娠5か月から出産まで', w='助産師と30分ほど話す面談。終わると、1万円分の子ども商品券と、妊婦支援給付金（1回目）の申請書を受け取れる。安定期に入る妊娠5か月以降がすすめられている。出産したあとは受けられない。',
        ol=0, ai=2, aiText='面接で聞くことをメモにまとめ、予約の手順を案内します。', steps=['みなと母子手帳アプリから予約', '空きがないときは専用ダイヤル（03-3455-4464）で、1週間以内のキャンセルを聞く', '面談を受け、商品券と給付金の申請書を受け取る'], need=['母子健康手帳'], ref=r('みなとプレママ応援事業', '/chiikihoken/puremama.html')),
    'p2': dict(where='港区', who=PT, due='プレママ面談のあと', w='妊婦1人につき5万円。プレママ面談で受け取る申請書で申し込む。申請できるのも、振込先にできるのも妻本人だけ。専用の窓口 03-6722-0310。',
        steps=['プレママ面談で申請書を受け取る', '案内のとおりに申請する（わからない時は 03-6722-0310）', '振込を確認する'], need=['申請書', '〈パートナー〉の本人確認書類', '〈パートナー〉名義の口座'], ref=r('妊婦のための支援給付', '/chiikihoken/kodomo/syusankosodate07.html')),
    's2': dict(where='母子愛育会（南麻布5-6-8）', who=BOTH, due='受けたい月の前月1〜20日に申込', w='土曜の13時15分から15時15分まで。区民の夫婦が対象で、夫1人でも参加できる。予定日の月の3か月前から参加でき、妊娠35週までがおすすめ。定員は40組で、申し込んだ順。',
        ol=1, ai=2, aiText='受けられる月と申込みの期間を予定日から計算し、申込みの画面を開いて、送信の直前で止めます。', steps=['受けたい月の前月1〜20日に、みなと母子手帳アプリか区の予約システムから申し込む', '期間を過ぎたら、空きがあるか電話（03-6400-0084）で聞く', '当日はバスタオルと母子健康手帳を持って行く'], need=['母子健康手帳', 'バスタオル'], ref=r('両親学級', '/chiikihoken/kenko/ninshin/shussan/shussan/ryoshin.html')),
    's3': dict(n='産後ケアの利用登録', where='みなと保健所（電子申請・郵送・窓口）', who=BOTH, due='妊娠8か月から', w='退院後に、泊まりや日帰りで休める区の事業。登録には審査があり、使いたい日の14日前が締切なので、出産前に済ませておくと安心。泊まりと、日帰り・乳房ケアは別々に登録する。電話 03-6400-0084。',
        ol=2, ai=2, aiText='出産する病院と時期から使える施設を選び、登録の入力内容を下書きします。', steps=['妊娠8か月に入ったら、2種類の登録を申請', '保健師か助産師からの電話に出る（体調などを聞かれる）', '通知書が届いたら、施設に電話で予約'], need=['母子健康手帳の表紙の写し', '〈パートナー〉の本人確認書類'], ref=r('産後母子ケア宿泊型ショートステイ事業', '/chiikihoken/kodomo/boshi-shortstay.html') + r('産後母子ケアデイサービス・乳房ケア事業', '/chiikihoken/kodomo/boshi-nyuboucare.html')),
    's4': dict(n='妊産婦歯科健診（無料）', where='みなと保健所', who=PT, due='安定期に', w='妊娠中と産後に1回ずつ受けられる。予約は先着順。', ol=1, ai=1, aiText='次の日程と予約が始まる日を調べて、お知らせします。', steps=['区のページで日程と予約の期間を確認', 'オンラインで予約', '母子健康手帳を持って受診'], need=['母子健康手帳'], ref=r('妊産婦歯科健診', '/chiikihoken/kenko/kenko/shinsa/ninsanpushika.html')),
    's5': dict(n='育児サポート子むすびに会員登録', where='港区社会福祉協議会', who=ME, due='預けたい日の前に', w='地域の協力会員に、送り迎えや短時間の預かりを頼める仕組み。0歳から小学6年生まで。1時間800円で、利用する人が直接支払う。登録は無料で、電話のあとに来所する。電話 03-6230-0284。',
        steps=['港区社会福祉協議会に電話（03-6230-0284）', '来所して登録（説明を含めて30分ほど）', '協力会員と顔合わせ'], ref=r('育児サポート子むすび', '/fukushikatsudou/kodomo/kodomo/shien/ikujisupport.html')),
    'a1': dict(where='〈窓口〉 区民課', w='生まれた日を含めて14日以内。出生証明書（病院が記入）と母子健康手帳を持参。父として署名し、そのまま窓口に出せる。窓口は区民課の窓口サービス係（芝地区は戸籍係）。',
        steps=['病院で出生証明書つきの出生届を受け取る', '名前を決めて記入（届出人は父か母）', '生まれた日を含め14日以内に総合支所の区民課へ', '同じ日に、児童手当と子ども医療証も申請する'], ref=r('出生届について', '/shibamadochou/kuse/kocho/faq/kodomo/018.html')),
    'a2': dict(where='〈窓口〉 区民課', w='出生届と一緒に申請すれば赤ちゃんの来庁は不要で、手数料は無料。1歳未満は顔写真なしのカード。', ref=[]),
    'a4': dict(where=HF, w='出生日の翌日から15日以内。生計の中心になっているほうが申請する（公務員は勤務先へ）。遅れると、その分の手当を受け取れない。' + stop, steps=['認定請求書を記入', '総合支所の区民課 保健福祉係へ、または郵送', '出生日の翌日から15日以内に提出'], ref=r('児童手当', '/kodomokyufu/kodomo/kodomo/jidoteate.html')),
    'a5': dict(n='子ども医療証の申請', where=HF, due='15日以内', ol=1, ai=2, w='赤ちゃんの医療費の自己負担を助成。15日以内に申請すれば、生まれた日から使える。健康保険の情報がそろう前でも、申請書は先に出せる。' + stop, aiText='申請書の記入内容を下書きします。', steps=['申請書を記入（出生届と同じ日に出せる）', '健康保険の情報が決まったら追加で出す', '医療証を受け取る'], ref=r('子ども医療費助成', '/kosodatesien/kodomo/kate/kodomoiryo.html')),
    'a6': dict(n='出生通知書を送る（赤ちゃん訪問の申込み）', where='みなと保健所（郵送）', who=ME, due='退院したら早めに', ol=0, ai=1, w='母子健康手帳にとじ込まれたはがきを送る。助産師か保健師が自宅に来て、体重をはかり、相談に乗ってくれる。生後4か月以内が対象。妊婦支援給付金（2回目）の申請書も、このとき受け取れる。', aiText='退院の時期に合わせて、投函をお知らせします。', steps=['はがき（出生通知書）を記入', 'みなと保健所へ送る', '訪問日の連絡を待つ'], ref=r('こんにちは赤ちゃん訪問', '/chiikihoken/kenko/kenko/boshi/1saimiman/homon.html')),
    'a7': dict(w='港区では、生後28日から41日までに受けた1か月児健診に、6,000円まで助成がある。健診でOKが出たら沐浴を卒業して大人と同じお風呂へ。', ref=r('1か月児健康診査', '/chiikihoken/1shinsa.html')),
    's8': dict(where='港区', due='赤ちゃん訪問のあと', w='妊娠した子の数×5万円。赤ちゃん訪問のときに受け取る申請書で申し込む。申請できるのは妻本人。専用の窓口 03-6722-0310。', ref=r('妊婦のための支援給付', '/chiikihoken/kodomo/syusankosodate07.html')),
    'a9': dict(n='港区 出産費用の助成（最大31万円）', where=HF, who=ME, due='1年以内', w='出産費用（81万円まで）から、一時金などを引いた残りを助成する。子ども1人で最大31万円。申請する日に、続けて1年以上港区に住んでいることなどが条件。都の無痛分娩費用助成や健保の付加金がある場合は、その決定を待ってから申請する。子ども給付係 03-3578-2433。' + stop,
        ol=1, ai=2, aiText='出産費用の明細から助成額の目安を計算し、申請書を下書きします。', steps=['退院のときに、領収書・明細書・直接支払制度の合意文書の写しをそろえる', '都の無痛分娩費用助成や付加金がある場合は、決定通知を待つ', '生まれた日から1年以内に、総合支所か郵送で申請'], need=['申請書', '領収書と明細書の写し', '〈パートナー〉の健康保険がわかるもの', '直接支払制度の合意文書などの写し'], ref=r('出産費用の助成', '/kodomokyufu/kenko/ninshin/shussan/jose.html')),
    's9': dict(where='病院・助産院など（登録した施設）', due='産後（施設で違う）', w='泊まりは1泊2日1,000〜10,000円、日帰りと乳房ケアは1回2,000円まで（住民税が課税される世帯）。施設によって、使える期間と、出産した病院に限るかどうかが違う。', ref=r('産後母子ケア宿泊型ショートステイ事業', '/chiikihoken/kodomo/boshi-shortstay.html')),
    's10': dict(n='ベビーシッター利用支援', where='港区', w='都の認定事業者のシッターを使うと、7〜22時は1時間2,500円、夜間は3,500円まで補助。子ども1人あたり年144時間。予約のときに「都の制度を使う」と伝える。申請は、使った翌月の10日か25日まで。コールセンター 0120-505-323（平日9〜17時）。', ref=r('ベビーシッター利用支援', '/kodomokatei/babysitter.html')),
    's11': dict(n='産婦健康診査（1回5,000円まで、2回）', due='産後2週間ごろと1か月ごろ', w='産後2か月以内の健診に、1回5,000円まで助成。', ref=r('産婦健康診査', '/chiikihoken/sanpu.html')),
    's12': dict(where='港区', w='都の制度により、認可保育所等の0〜2歳児クラスは、課税世帯の第1子も保育料が無料。入園の申込みは復職の時期から逆算する。迷うときは、保育コンシェルジュに相談できる（みなと母子手帳アプリから予約）。', ref=r('保育コンシェルジュのご案内', '/hoikusien/konsheruju_soudan.html')),
    's13': dict(ph=1, n='産前産後の家事支援に登録', where='子ども家庭支援センター', who=ME, due='出産の1か月前までに', w='家事を手伝うヘルパーが2時間1,500円、産後ドゥーラが2時間2,000円。妊娠中から使え、1歳になる前日までは合計128時間。登録に2週間ほどかかる。電話 03-5962-7201。',
        ol=2, ai=2, aiText='事業者の候補と、当日に頼むことのメモを作ります。', steps=['オンラインで登録', '電子クーポンの案内が届いたら、事業者に直接申し込む', '当日、クーポンを見せて支払う'], need=['母子健康手帳の表紙と保護者欄の写真'], ref=r('産前産後家事・育児支援サービス', '/kosodatesien/kenko/ninshin/shussan/mama-support.html')),
    'w5': dict(where='〈窓口〉 区民課 窓口サービス係（芝地区は相談担当）'),
    'w4': dict(where='〈窓口〉 区民課 窓口サービス係（芝地区は相談担当）'),
    }, [
    dict(id='m1', ph=1, n='ちぃばすの無料乗車券', where=HF, who=ME, due='母子健康手帳を受け取ったら', w='母子健康手帳を持って行くと、その場で発行される。ちぃばすとお台場レインボーバスが無料。一緒に乗る家族も1人まで無料。', ol=0, ai=1, aiText='妊娠届と同じ日に済ませられるよう、お知らせします。', steps=['母子健康手帳を持って、総合支所の区民課 保健福祉係か台場分室へ', 'その場で乗車券を受け取る'], need=['母子健康手帳'], ref=r('コミュニティバス乗車券発行', '/kodomokyufu/kenko/ninshin/community-bus.html')),
    ]

CC = 'https://www.city.chuo.lg.jp'
rc = lambda l, u: [dict(l='中央区 ' + l, u=CC + u)]
def procs_chuo(myna):
    SH, SA = '/a0031/kosodate/shussan/shussanshien/', '/a0020/kosodate/shussan/shussanshien/'
    KU = '区役所6階か、日本橋・月島・晴海の特別出張所'
    stop = 'マイナポータルの電子申請は停止中です（2026年12月21日の区の案内）。窓口か郵送で。' if myna else ''
    kn = [dict(l='中央区 出生届・児童手当・医療証（BPIのガイド）', u='https://bpi.genomix.co.jp/tokyo/chuo')]
    return {
    'p1': dict(where='区役所、保健所・保健センター、特別出張所', who=ME, due='早めに', w='区内のどの窓口でも出せる。夫が代わりに出すときも、妻が自分で書いた委任状が必要。母子健康手帳と、健診の受診票を受け取る。タクシー利用券も同じ日に申請できる。',
        ol=0, ai=1, aiText='夫が代わりに出すときの持ち物を一覧にし、窓口の場所と受付時間を調べます。', steps=['妻に委任状を書いてもらう', '妻のマイナンバーがわかるもの・病院の診察券と、夫の本人確認書類を用意', '近い窓口へ行き、母子健康手帳と受診票を受け取る'],
        need=['妻が自分で書いた委任状', '妻のマイナンバーカードなど', '病院の診察券', '夫の本人確認書類'], ref=rc('妊娠届・母子健康手帳の交付', '/a0031/kosodate/shussan/tetyokohu.html')),
    's1': dict(n='妊婦面談', where='〈窓口〉またはオンライン', who=PT, due='妊娠15週から', w='保健師などの専門職と話す面談。予約制で、妊娠15週以降がすすめられている。終わると、妊婦支援給付金（1回目5万円）の案内を受け取れる。',
        ol=0, ai=2, aiText='面談で聞くことをメモにまとめ、予約の手順を案内します。', steps=['「ちゅうおう子育てナビ」のアプリから予約', 'オンラインを希望するときは、先に担当の窓口へ電話', '面談を受け、給付金の案内を受け取る'], need=['母子健康手帳'], ref=rc('妊婦等包括相談支援事業', SH + 'ninpunotamenoshienkyufu.html')),
    'p2': dict(where='中央区', who=PT, due='妊婦面談のあと', w='妊婦1人につき5万円。妊婦面談で受け取る案内から電子申請する。申請できるのも、振込先にできるのも妻本人だけ。毎月末で締め切り、申請した月の2か月後の24日が振込の目安。コールセンター 050-3821-1200。',
        steps=['妊婦面談で案内を受け取る', '電子申請をする（わからない時は 050-3821-1200）', '振込を確認する'], need=['〈パートナー〉の本人確認書類', '〈パートナー〉名義の口座'], ref=rc('妊婦のための支援給付', SH + 'ninpunotamenoshienkyufu.html')),
    's2': dict(n='パパママ教室（土曜）', where='保健所・保健センター（回によって違う）', who=BOTH, due='開催の約2か月前に申込', w='初めて出産する区民の夫婦が対象。開催日に妊娠20〜35週で、1家庭1回。午前（9時30分〜12時）か午後（13時30分〜16時）。各回26組ほどで、多いときは抽選。',
        ol=1, ai=2, aiText='予定日が合う回と申込みの期間を調べ、申込みの画面を開いて、送信の直前で止めます。', steps=['区の年間予定で、予定日が合う回を探す', '申込期間（3週間ほど）に、区の電子申請で申し込む', '期間を過ぎたら、空きがあるか担当の窓口に電話で聞く'], need=['母子健康手帳'], ref=rc('パパママ教室（土曜日開催）', '/a0031/kosodate/shussan/pre-mama/papamama.html')),
    's3': dict(n='産後ケアの申請', where='中央区（電子申請）', who=BOTH, due='使う日の14日前まで', w='退院後に、泊まりや日帰りで休める区の事業。区に申請して電子クーポンを受け取り、そのあと施設に自分で予約する。退院してすぐ使いたいなら、予定日の2週間前までに申請しておく。',
        ol=2, ai=2, aiText='出産する病院と赤ちゃんの月齢から使える施設を選び、申請の入力内容を下書きします。', steps=['行きたい施設と対象の月齢を確認', '使いたい日の14日前までに電子申請', 'クーポンが届いたら、施設に予約'], need=['母子健康手帳', '〈パートナー〉の本人確認書類'], ref=rc('産後ケア事業', SH + 'user_fkensu_time_20170323.html')),
    's4': dict(n='産前・産後の歯科健診（無料）', where='区内の協力歯科医院', who=PT, due='安定期に', w='妊娠中に1回、産後1年未満に1回、無料で受けられる。歯科医院に直接予約する。', ol=1, ai=1, aiText='協力歯科医院を調べて、候補を出します。', steps=['区のページで協力歯科医院を探す', '電話で予約', '受診票と母子健康手帳を持って受診'], need=['受診票', '母子健康手帳'], ref=rc('産前・産後歯科健康診査', '/a0031/kosodate/shussan/kenshin/sanzensango.html')),
    's5': dict(n='ファミリー・サポート・センターに登録', where='中央区社会福祉協議会（八丁堀4-1-5）', who=ME, due='預けたい日の2週間前まで', w='地域の会員に、送り迎えや短時間の預かりを頼める仕組み。生後57日から小学6年生まで。平日の7〜20時は1時間800円、それ以外は1,000円。電話 03-3206-0120。',
        steps=['電話（03-3206-0120）で登録の日を予約', '窓口で登録と説明を受ける', '手伝ってくれる会員と顔合わせ'], ref=[dict(l='中央区社会福祉協議会 ファミリー・サポート・センター', u='https://www.shakyo-chuo-city.jp/jigyo/family_s')]),
    'a1': dict(where='区役所の戸籍係か、日本橋・月島・晴海の特別出張所', w='生まれた日を含めて14日以内。出生証明書（病院が記入）と母子健康手帳を持参。父として署名し、そのまま窓口に出せる。水曜は19時まで、区役所の本庁舎は日曜も開いている（第3土曜の翌日と年末年始を除く）。',
        steps=['病院で出生証明書つきの出生届を受け取る', '名前を決めて記入（届出人は父か母）', '生まれた日を含め14日以内に、区役所か特別出張所へ', '同じ日に、児童手当・子ども医療証・誕生祝品も申請する'], ref=kn),
    'a2': dict(where='区役所か特別出張所', w='出生届と一緒に申請すれば赤ちゃんの来庁は不要で、手数料は無料。1歳未満は顔写真なしのカード。', ref=[]),
    'a4': dict(where=KU, w='出生日の翌日から15日以内。生計の中心になっているほうが申請する（公務員は勤務先へ）。遅れると、その分の手当を受け取れない。' + stop, steps=['認定請求書を記入', '区役所6階か特別出張所へ、または郵送', '出生日の翌日から15日以内に提出'], ref=kn),
    'a5': dict(n='子ども医療証の申請', where=KU, due='出生届と一緒に', ol=1, ai=2, w='赤ちゃんの医療費の自己負担を助成。所得の制限はない。赤ちゃんの健康保険がわかるものか、マイナンバーカードが必要。' + stop, aiText='申請書の記入内容を下書きします。', steps=['赤ちゃんの健康保険の手続きをする', '申請書を記入し、区役所6階か特別出張所へ', '医療証を受け取る'], ref=kn),
    'a6': dict(n='出生通知書を送る（赤ちゃん訪問の申込み）', where='〈窓口〉（郵送か電子申請）', who=ME, due='退院したら早めに', ol=0, ai=1, w='出生届とは別に申し込みが必要。助産師などが自宅に来て、体重をはかり、相談に乗ってくれる。生後4か月までが対象で、連絡が来るまで10日から2週間ほど。妊婦支援給付金（2回目）の案内も、このとき受け取れる。', aiText='退院の時期に合わせて、投函をお知らせします。', steps=['はがき（出生通知書）を記入するか、電子申請をする', '担当の窓口へ送る', '訪問日の連絡を待つ'], ref=rc('新生児訪問（赤ちゃん訪問）', SH + 'homonsido.html')),
    'a7': dict(w='中央区では、生後28日から41日までに受けた1か月児健診に、6,000円まで助成がある。健診でOKが出たら沐浴を卒業して大人と同じお風呂へ。', ref=rc('里帰り出産等に伴う妊産婦健康診査等の費用助成', '/a0031/kosodate/shussan/josei/ninpukennshin.html')),
    's8': dict(where='中央区', due='赤ちゃん訪問のあと', w='妊娠した子の数×5万円。赤ちゃん訪問のときに受け取る案内から電子申請する。申請できるのは妻本人。コールセンター 050-3821-1200。', ref=rc('妊婦のための支援給付', SH + 'ninpunotamenoshienkyufu.html')),
    'a9': dict(n='誕生祝品（5万円分の買物券）', where=KU, who=ME, due='1歳になる前日まで', w='区内のお店で使える買物・食事券。通常の3万円分に、いまは2万円分が上乗せされている。生まれた日に保護者と赤ちゃんの住所が中央区にあることが条件。2027年1〜3月に郵送で申請すると、券が届くのは7月になる。子育て給付係 03-3546-5350。' + stop,
        ol=0, ai=1, aiText='申請の時期ごとに、券の期限と受け取り方を整理します。', steps=['申請書を記入（出生届と同じ日に出せる）', '区役所6階か特別出張所へ、または郵送', '期限を確かめて、対象のお店で使う'], need=['申請書', '夫の本人確認書類'], ref=rc('新生児誕生祝品', SA + 'kaimonokenn.html')),
    's9': dict(where='助産院・病院など（クーポンで予約した施設）', due='産後（施設で違う）', w='泊まりは1泊7,500〜8,500円が中心で合計6日まで。日帰り（1回3,500〜7,500円）と訪問（1回1,600〜2,000円）は合わせて5回まで。住民税が課税される世帯の料金。施設によって、使える月齢と、出産した病院に限るかどうかが違う。', ref=rc('産後ケア事業', SH + 'user_fkensu_time_20170323.html')),
    's10': dict(n='ベビーシッター利用支援', where='中央区', w='都の認定事業者のシッターを使うと、7〜22時は1時間2,500円まで補助。子ども1人あたり年144時間、月20時間まで。予約のときに「都の制度を使う」と伝える。申請は毎月締切があり、オンラインでは出せない。', ref=rc('ベビーシッター利用支援事業', '/a0025/kosodate/kosodate/shien/azukeru/babysr8.html')),
    's11': dict(n='産婦健康診査（1回5,000円まで、2回）', due='産後2週間ごろと1か月ごろ', w='産後2か月以内の健診に、1回5,000円まで助成。', ref=rc('産婦健康診査', '/a0031/kosodate/shussan/kenshin/sanpukenshin.html')),
    's12': dict(where='中央区', w='都の制度により、認可保育所等の0〜2歳児クラスは、課税世帯の第1子も保育料が無料。2027年4月入園の2回目の受付は、2027年2月1日から12日まで。', ref=[dict(l='BPI 中央区ガイド', u='https://bpi.genomix.co.jp/tokyo/chuo')]),
    's13': dict(ph=1, n='育児支援ヘルパーに登録', where='子ども家庭支援センター「きらら中央」（明石町12-1）', who=ME, due='使う日の10日前までに', w='家事と育児を手伝うヘルパー。妊娠中から産後6か月まで、1回2〜3時間を合計15回。料金は世帯の所得で0円、2時間2,000円、5,000円の3段階。初回は平日だけ。電話 03-3542-6321。',
        ol=2, ai=2, aiText='事業者の候補と、当日に頼むことのメモを作ります。', steps=['利用登録申請書を窓口か郵送で出す', '登録カードが届いたら（7〜10日）、事業者に予約', '予約は利用日の3日前の18時まで（土日祝を除く）'], need=['利用登録申請書（保護者全員の署名）', '母子健康手帳'], ref=rc('育児支援ヘルパー', '/a0025/kosodate/shussan/shussanshien/ikujisien.html')),
    'w5': dict(where='区役所4階 保険年金課'),
    'w4': dict(where='区役所4階 保険年金課'),
    }, [
    dict(id='c1', ph=1, n='タクシー利用券（1万2千円分）', where='区役所6階、特別出張所、保健所・保健センター', who=ME, due='出産の前日まで', w='健診や陣痛のときに使える券。同居の夫なら、委任状なしで申請できる。窓口なら原則その場で受け取れる。生まれたあとは申請できない。双子などは2万4千円分。' + stop, ol=0, ai=1, aiText='妊娠届と同じ日に済ませられるよう、お知らせします。', steps=['母子健康手帳と本人確認書類を持って窓口へ', 'その場で利用券を受け取る', '母子健康手帳と一緒にしまう'], need=['母子健康手帳', '夫の本人確認書類'], ref=rc('出産支援祝品（タクシー利用券）', SA + 'taxi.html')),
    dict(id='c2', ph=1, n='江戸バスの無料乗車券', where='区役所6階、保健所・保健センター', who=ME, due='母子健康手帳を受け取ったら', w='予定日の2年後の月末まで、江戸バスが無料。1枚で1人が使える。生まれたあとは、父親が1人で乗るときにも使える。特別出張所では受け取れない。', ol=0, ai=1, aiText='妊娠届と同じ日に済ませられるよう、お知らせします。', steps=['本人確認書類を持って窓口へ', 'その場で乗車券を受け取る'], need=['母子健康手帳', '夫の本人確認書類'], ref=rc('妊産婦用江戸バス無料乗車券', SA + 'edobusfreepass.html')),
    ]

# 区ごとの名前、窓口、病院、文言（世田谷区は元の原稿を使う）
WARDS2 = {'minato': dict(n='港区', d='shiba', P=procs, M=M, H=H, pre='mn', off=lambda o: o['n'] + '地区総合支所'),
          'chuo': dict(n='中央区', d='kyobashi', P=procs_chuo, M=CH, H=HCH, pre='ch', off=lambda o: o['place'].replace(' 健康推進課', ''))}
TOWNS = lambda W: [[t, k] for k, o in W['M'].OFFICES.items() for t in o['towns'].split('、')]
NM = {'setagaya': '世田谷区', **{k: W['n'] for k, W in WARDS2.items()}}

# 両区とも：妊婦のRSウイルス予防接種（2026年4月から）
RS = dict(id='r1', ph=1, n='RSウイルスの予防接種（妻・無料）', where='実施医療機関', who=PT, due='28〜36週', ol=0, ai=1, aiText='28週の前に、予約をお知らせします。', steps=['区から予診票が届く', '28週までに病院を予約', '接種する（1回の妊娠につき1回）'], need=['予診票', '母子健康手帳'])
RSW = {'setagaya': ('妊娠28週0日から36週6日までが対象。区内に住民登録があれば無料。予診票は、20週を過ぎたころに郵送される。届かないときは区へ。', [dict(l='BPI 夫婦の予防接種（世田谷区）', u='https://bpi.genomix.co.jp/tokyo/setagaya/yobo-sesshu')]),
       'minato': ('妊娠28週0日から36週6日までが対象。区内に住民登録があれば無料。予診票は、みなと保健所から順に郵送される。届かないときは 03-6400-0094。', r('RSウイルス感染症定期予防接種', '/hokenyobou/yobousessyu/rs.html')),
       'chuo': ('妊娠28週0日から36週6日までが対象。区内に住民登録があれば無料。予診票は、妊娠届を出したあと1か月以内に届く。なくしたときは、保健所などの窓口で再発行してもらえる。', [dict(l='BPI 夫婦の予防接種（中央区）', u='https://bpi.genomix.co.jp/tokyo/chuo/yobo-sesshu')])}

def script(js, myna):
    PP = {k: W['P'](myna) for k, W in WARDS2.items()}
    ov = {k: v[0] for k, v in PP.items()}; add = {k: v[1] for k, v in PP.items()}
    towns = {k: TOWNS(W) for k, W in WARDS2.items()}
    off = {k: {o: dict(n=W['off'](x), tel=x['tel']) for o, x in W['M'].OFFICES.items()} for k, W in WARDS2.items()}
    hosps = {k: [dict(id=W['pre'] + str(h['navi']), n=h['name'], sh=h['name'], a=h['addr'].replace('東京都' + W['n'], '').replace('東京都', '')) for h in W['H'].HOSPITALS] + [dict(id='other', n='その他の病院（区外など）', sh='病院', a='')] for k, W in WARDS2.items()}
    dflt = {'setagaya': '経堂', **{k: v[0][0] for k, v in towns.items()}}
    rs = {k: {**RS, 'w': w, 'ref': rf} for k, (w, rf) in RSW.items()}
    js = one(js, '  localize(P,items0,procs0){', '''  ward(){const p=this.state&&this.state.prof;return p&&%s[p.ward]?p.ward:'setagaya';}
  wardProcs(list){const WD=this.ward(),o=%s,a=%s,rs=%s;
    if(!o[WD])return list.concat([rs.setagaya]);
    return list.map(x=>o[WD][x.id]?{...x,...o[WD][x.id]}:x).concat(a[WD],[rs[WD]]);}
  localize(P,items0,procs00){
    const WD=this.ward(),procs0=this.wardProcs(procs00),MO=%s[WD]||null;''' % (J(NM), J(ov), J(add), J(rs), J(off)))
    js = one(js, "const office=OF[P.office||town[1]]||OF.setagaya;", "const office=MO?(MO[P.office]||MO[town[1]]||Object.values(MO)[0]):(OF[P.office]||OF[town[1]]||OF.setagaya);")
    js = one(js, "||['経堂','setagaya'];", "||this.towns()[0];")
    js = one(js, "find(h=>h.id===P.hosp)||this.hosps()[0];", "find(h=>h.id===P.hosp)||this.hosps().slice(-1)[0];")
    js = one(js, "let y=x.split('〈本人〉さん')", "let y=x.split('〈窓口〉').join(office.n).split('〈本人〉さん')")
    # 会社員・自営業で足される手続きも、区ごとの窓口に合わせる
    js = one(js, "return {items:items0.map(subAll),procs:procs.map(subAll)", "if(MO){const wo=%s[WD];procs=procs.map(x=>wo[x.id]?{...x,...wo[x.id]}:x);}\n    return {items:items0.map(subAll),procs:procs.map(subAll)" % J({w: {k: ov[w][k] for k in ('w4', 'w5')} for w in ov}))
    js = one(js, "  towns(){", "  towns(){const wt=%s[this.ward()];if(wt)return wt;" % J(towns))
    js = one(js, "  hosps(){", "  hosps(){const wh=%s[this.ward()];if(wh)return wh;" % J(hosps))
    # 世田谷区の会員向けの読み替えは、世田谷区だけに
    js = one(js, "const procs=s.ownerData===false?L.procs.filter(x=>['p3','p4','p5'].indexOf(x.id)<0).map(x=>x.id==='s1'", "const WD=this.ward(),WN=%s[WD],MN=WD!=='setagaya';\n    const procs=s.ownerData===false?L.procs.filter(x=>['p3','p4','p5'].indexOf(x.id)<0).map(x=>MN&&x.id!=='p12'?x:x.id==='s1'" % J(NM))
    # 持ち主の予定日に合わせた古い書き方を、だれにでも合う書き方に
    js = one(js, "due:'4月ごろ'", "due:'妊娠8か月ごろ'")
    js = one(js, "due:'6月中'", "due:'休業に入る前に'")
    js = one(js, "due:'2月の健診'", "due:'20週・30週ごろ'")
    js = one(js, '20週（2月中旬）と30週（4月下旬）ごろ', '20週と30週ごろ')
    js = one(js, '（令和8年度生まれは10万円相当。7月生まれ＝令和9年度分の内容は未発表）', '（2027年3月31日までに生まれた場合は、赤ちゃんファースト＋と合わせて13万円分。それより後の内容は未発表）')
    js = one(js, "・世田谷区・成育・加入している健康保険の公式サイト", "・'+(%s[this.ward()])+'・病院・加入している健康保険の公式サイト" % J(NM))
    js = one(js, "'・住まい：東京都世田谷区'+", "'・住まい：東京都'+WN+")
    js = one(js, "'世田谷区内の病院（名前は伏せています）'", "WN+'に住む人が選んだ病院（名前は伏せています）'")
    js = one(js, "（世田谷区の手続き、成育の健診、会社への申出）", "（'+WN+'の手続き、病院の健診、会社への申出）")
    js = one(js, "4. 世田谷区の子育て支援", "4. '+WN+'の子育て支援")
    js = one(js, "wk<16?(OWN?", "wk<16?(WD==='minato'?'安定期に入ったら、プレママ面談を予約しましょう。商品券と給付金の入口になります。':WD==='chuo'?'15週を過ぎたら、妊婦面談を予約しましょう。給付金5万円の案内を受け取れます。':OWN?")
    js = one(js, "const rItemsAll=[", "const LG=WD==='minato'?'両親学級（土曜）':WD==='chuo'?'パパママ教室（土曜）':'両親学級（20〜35週）';const rItemsAll=[")
    js = one(js, "[3,RD(1,1),RD(2,27),'両親学級（20〜35週）']", "[3,WD==='minato'?RD(3,1):RD(1,1),WD==='minato'?RD(4,28):RD(2,27),LG]")
    m = re.search(r"'両親学級（20〜35週）':('申込は[^']*')", js)
    js = js.replace(m.group(0), "[LG]:WD==='minato'?'申込みは前の月の1〜20日で、先着順。予定日の月の3か月前から参加でき、夫1人でもよい。':WD==='chuo'?'開催の約2か月前に、3週間ほどの受付期間がある。初めての出産が対象で、多いときは抽選。':" + m.group(1))
    js = one(js, "{'両親学級（20〜35週）':[", "{[LG]:[")
    js = one(js, "'区の出産費助成5万円、都の", "WD==='minato'?'港区の出産費用の助成（最大31万円）、都の無痛分娩費用助成（最大10万円）、妊婦支援給付金2回目など。':WD==='chuo'?'中央区の誕生祝品（5万円分の買物券）、都の無痛分娩費用助成（最大10万円）、妊婦支援給付金2回目など。':'区の出産費助成5万円、都の")
    js = one(js, "/世田谷|区役所/.test(w)", "/世田谷|港区|中央区|特別出張所|保健センター|総合支所|保健所|区役所/.test(w)")
    # 成育だけの持ち物の説明を、ほかの病院の会員には出さない
    io = {'docs': dict(w='入院の手続きで使う。必要な書類は病院の入院案内で確認し、母子手帳ケースにまとめて、34週までに玄関近くへ。', ref=[]),
          'deposit': dict(n='入院の預り金（必要な病院だけ）', q='金額は病院に確認', w='預り金の有無と金額、現金かカードか、払う時期は病院によって違う。入院案内か分娩予約のときに確認しておく。', ref=[]),
          'under': dict(g='入院中に使うもの', n='下着・ガーゼハンカチ・タオル・洗面用具', q='3〜4日分', w='病院が用意するものと、自分で持って行くものは病院によって違う。入院案内の持ち物リストと見比べて、足りないものだけ入れる。'),
          'nail': dict(w='爪はすぐ伸びて顔をひっかく。入院中に使えるかは病院に確認し、家にも用意しておく。体温計は短時間で測れるものを。')}
    js = one(js, "const items=s.prof.hosp==='seiiku'?L.items:L.items.map(x=>", "const IO=%s;const items=s.prof.hosp==='seiiku'?L.items:L.items.map(x=>IO[x.id]?{...x,...IO[x.id]}:" % J(io))
    js = one(js, '（7月なら薄手のガーゼ）', '（暑い時期なら薄手のガーゼ）')
    js = one(js, '7月生まれなので肌着1枚＋薄手の服で十分。', '暑い時期は肌着1枚＋薄手の服で十分。寒い時期は短肌着にコンビ肌着を重ねる。')
    # 設定
    js = one(js, "const OFN={", "const MOFN=%s[WD];const OFN=MOFN||{" % J({w: {k: v['n'] for k, v in o.items()} for w, o in off.items()}))
    js = one(js, "on:{name:e=>up({name:e.target.value}),", "on:{ward:e=>set({prof:{...P,ward:e.target.value,town:%s[e.target.value],office:'',hosp:'other'}}),name:e=>up({name:e.target.value})," % J(dflt))
    js = one(js, "towns:opt(this.towns()", "wards:opt(%s,WD),towns:opt(this.towns()" % J(list(map(list, NM.items()))))
    js = one(js, "officeNote:LOC.office.n+' 健康づくり課（ネウボラ面接・母子手帳など）'", "officeNote:LOC.office.n+(WD==='minato'?' 区民課 保健福祉係（妊娠届・児童手当・出産費用の助成など）':WD==='chuo'?'（妊婦面談・健診・赤ちゃん訪問の担当）':' 健康づくり課（ネウボラ面接・母子手帳など）')")
    js = one(js, "{k:'区の窓口',v:LOC.office.n}", "{k:'お住まいの区',v:WN},{k:'区の窓口',v:LOC.office.n}")
    js = one(js, "name:'山田 太郎',", "ward:'setagaya',name:'山田 太郎',")
    return js

ROW = re.compile(r'<div style="display:flex;align-items:baseline;gap:10px;padding:12px 0"><span style="flex:1;font-size:15px">([^<]*)<span style="display:block;font-size:13px;color:#3A3A3C">([^<]*)</span></span><span class="num" style="font-size:15px;font-weight:600;white-space:nowrap">([^<]*)</span></div>')
TEL = re.compile(r'<a href="tel:(\d+)" style="display:flex;align-items:center;padding:12px 0;color:#1D1D1F"><span style="flex:1;font-size:15px">([^<]*)</span><span class="num"[^>]*>([^<]*)</span></a>')

def money(tpl, js):
    """もらえるお金の内訳と問い合わせ先を、区ごとの一覧に置き換える。"""
    a = tpl.index('>内訳<'); a = tpl.index('<div class="rows">', a) + 18
    rows = []; p = a
    while (m := ROW.match(tpl, p)): rows.append(m.groups()); p = m.end()
    assert len(rows) >= 6, len(rows)
    tpl = tpl[:a] + '<sc-for list="{{mnRows}}" as="m"><div style="display:flex;align-items:baseline;gap:10px;padding:12px 0"><span style="flex:1;font-size:15px">{{m.n}}<span style="display:block;font-size:13px;color:#3A3A3C">{{m.s}}</span></span><span class="num" style="font-size:15px;font-weight:600;white-space:nowrap">{{m.v}}</span></div></sc-for>' + tpl[p:]
    a = tpl.index('>問い合わせ先<'); a = tpl.index('<div class="rows">', a) + 18
    tels = []; p = a
    while (m := TEL.match(tpl, p)): tels.append(m.groups()); p = m.end()
    assert len(tels) == 4, tels
    tpl = tpl[:a] + '<sc-for list="{{mnTels}}" as="m"><a href="{{m.h}}" style="display:flex;align-items:center;padding:12px 0;color:#1D1D1F"><span style="flex:1;font-size:15px">{{m.n}}</span><span class="num" style="font-size:15px;color:#4F6A2E;white-space:nowrap">{{m.t}}</span></a></sc-for>' + tpl[p:]
    tpl = one(tpl, '国・東京都・世田谷区からもらえるお金（見込み）', '国・東京都・{{wardN}}からもらえるお金（見込み）')
    tpl = one(tpl, '出産育児一時金50万円は病院で精算します。', '出産育児一時金50万円は病院で精算します。{{mnExtra}}')
    q = lambda s: "mnBaby" if s == '{{mnBaby}}' else J(s)
    sr = '[' + ','.join('{n:%s,s:%s,v:%s}' % (J(n), J(s), q(v)) for n, s, v in rows) + ']'
    st = [dict(n=n, t=t, h='tel:' + h) for h, n, t in tels]; st[0]['n'] = '健康づくり課'
    mr = "[{n:'妊婦支援給付金',s:'国の給付・区へ申請・現金',v:'5万＋5万'},{n:'赤ちゃんファースト',s:'都・ギフト',v:mnBaby},{n:'子ども商品券',s:'区・プレママ面談のあと',v:'1万円分'},{n:'018サポート',s:'都・0〜18歳',v:'月5,000円'},{n:'出産費用の助成',s:'区・条件あり。合計には入れていません',v:'最大31万'},{n:'無痛分娩費用助成',s:'都・受ける人だけ',v:'最大10万'}]"
    mt = [('総合支所の区民課', None), ('プレママ面談・両親学級（みなと保健所）', '03-6400-0084'), ('妊婦支援給付金', '03-6722-0310'), ('出産費用の助成（子ども給付係）', '03-3578-2433'), ('無痛分娩助成（都）', '0120-620-620'), ('ベビーシッター補助', '0120-505-323')]
    mts = '[' + ','.join("{n:LOC.office.n+' 区民課',t:LOC.office.tel,h:'tel:'+LOC.office.tel.replace(/-/g,'')}" if t is None else J(dict(n=n, t=t, h='tel:' + t.replace('-', ''))) for n, t in mt) + ']'
    cr = "[{n:'妊婦支援給付金',s:'国の給付・区へ申請・現金',v:'5万＋5万'},{n:'赤ちゃんファースト',s:'都・ギフト',v:mnBaby},{n:'誕生祝品',s:'区・区内で使える買物券',v:'5万円分'},{n:'タクシー利用券',s:'区・出産の前日まで',v:'1.2万円分'},{n:'018サポート',s:'都・0〜18歳',v:'月5,000円'},{n:'無痛分娩費用助成',s:'都・受ける人だけ',v:'最大10万'}]"
    ct = [('', None), ('児童手当・医療証・誕生祝品（子育て給付係）', '03-3546-5350'), ('妊婦支援給付金', '050-3821-1200'), ('ヘルパー・一時預かり（きらら中央）', '03-3542-6321'), ('無痛分娩助成（都）', '0120-620-620')]
    cts = '[' + ','.join("{n:LOC.office.n,t:LOC.office.tel,h:'tel:'+LOC.office.tel.replace(/-/g,'')}" if t is None else J(dict(n=n, t=t, h='tel:' + t.replace('-', ''))) for n, t in ct) + ']'
    # build_web.py が入れた世田谷区の合計を、区ごとに
    i = js.index('mnTotal:'); j = js.index("isHome:s.tab==='home',", i)
    old = js[i:j]; assert old.count("'2027-03-31'") == 3, old
    new = ("...(()=>{const lt=!!(P.edd&&P.edd>'2027-03-31'),mnBaby=lt?'2027年4月以降は未発表':'10万＋3万円分',mn=WD==='minato',ch=WD==='chuo',te=%s;te[0]=MN?null:{n:LOC.office.n+' 健康づくり課',t:LOC.office.tel,h:'tel:'+LOC.office.tel.replace(/-/g,'')};"
           "return {wardN:WN,mnBaby,mnTotal:ch?(lt?16:29):mn?(lt?11:24):(lt?16:29),mnKind:ch?(lt?'現金10万円と買物券・タクシー券6.2万円分':'現金10万円とギフトなど19.2万円分'):mn?(lt?'現金10万円と商品券1万円分':'現金10万円とギフトなど14万円分'):(lt?'現金15万円とギフト1万円分':'現金15万円とギフトなど14万円分'),"
           "mnExtra:mn?'これとは別に、条件を満たすと、港区の出産費用の助成（最大31万円）を受け取れます。':'',mnRows:ch?%s:mn?%s:%s,mnTels:ch?%s:mn?%s:te};})()," % (J(st), cr, mr, sr, cts, mts))
    return tpl, js[:i] + new + js[j:]

def template(t):
    # 持ち主だけが使っていたページへのリンクを、公開ページに差し替える
    t = one(t, 'https://claude.ai/artifact/XfNVynMT1yCTi7gNTgvUP5', 'https://bpi.genomix.co.jp/junbihin')
    t = one(t, '入院バッグ全47品目のマスターはこちら', '出産準備品リストを見る')
    assert 'claude.ai/artifact' not in t
    t = one(t, '区の窓口と、病院ごとの手続きに切り替わります。いまは世田谷区に対応しています。', '区の制度・窓口と、病院ごとの手続きに切り替わります。いまは世田谷区・港区・中央区に対応しています。')
    i = t.index('<label style="display:block;font-size:15px;font-weight:600;margin-top:20px">町名（世田谷区）'); j = t.index('</label>', i) + 8
    lab = t[i:j]
    t = t[:i] + lab.replace('町名（世田谷区）', 'お住まいの区').replace('{{set.on.town}}', '{{set.on.ward}}').replace('{{set.towns}}', '{{set.wards}}') + lab.replace('町名（世田谷区）', '町名') + t[j:]
    i = t.index('<div style="display:flex;align-items:center;min-height:50px;font-size:16px;border-top:1px solid #ECECE7"><span style="flex:1">区</span>'); j = t.index('</div>', i) + 6
    k = t.index('<label', j); m = t.index('</label>', k) + 8; lab = t[k:m]; assert '{{set.on.town}}' in lab
    t = t[:i] + lab.replace('>町名', '>区', 1).replace('{{set.on.town}}', '{{set.on.ward}}').replace('{{set.towns}}', '{{set.wards}}') + t[j:]
    t = one(t, '病院の一覧は、世田谷区内で分娩を扱う施設のうち国の「出産なび」などで確認できたものです。', '病院の一覧は、{{wardN}}で出産する方が選びやすい施設を、国の「出産なび」などで確認して載せています。')
    assert '世田谷' not in re.sub(r'世田谷区・港区・中央区', '', t), [t[max(0, m.start() - 60):m.end() + 40] for m in re.finditer('世田谷', t)]
    return t
