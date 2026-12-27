"""ブラウザ版の区の切り替え（2026-12-28）。区ごとの違いはここだけに書く。
中身は 2026-12-25〜28 に港区の公式ページで確認（サイトの ward_minato*.py と同じ出典）。
会員の設定 prof.ward が 'minato' のときだけ使う。無いときは世田谷区。"""
import re, json, sys
sys.path.insert(0, '/home/claude/bpi-site/web')
import ward_minato as M, hospitals_minato as H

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

# 両区とも：妊婦のRSウイルス予防接種（2026年4月から）
RS = dict(id='r1', ph=1, n='RSウイルスの予防接種（妻・無料）', where='実施医療機関', who=PT, due='28〜36週', ol=0, ai=1, aiText='28週の前に、予約をお知らせします。', steps=['区から予診票が届く', '28週までに病院を予約', '接種する（1回の妊娠につき1回）'], need=['予診票', '母子健康手帳'])
RSW = {'setagaya': ('妊娠28週0日から36週6日までが対象。区内に住民登録があれば無料。予診票は、20週を過ぎたころに郵送される。届かないときは区へ。', [dict(l='BPI 夫婦の予防接種（世田谷区）', u='https://bpi.genomix.co.jp/tokyo/setagaya/yobo-sesshu')]),
       'minato': ('妊娠28週0日から36週6日までが対象。区内に住民登録があれば無料。予診票は、みなと保健所から順に郵送される。届かないときは 03-6400-0094。', r('RSウイルス感染症定期予防接種', '/hokenyobou/yobousessyu/rs.html'))}

def script(js, myna):
    ov, add = procs(myna)
    towns = [[t, k] for k, o in M.OFFICES.items() for t in o['towns'].split('、')]
    off = {k: dict(n=o['n'] + '地区総合支所', tel=o['tel']) for k, o in M.OFFICES.items()}
    hosps = [dict(id='mn%d' % h['navi'], n=h['name'], sh=h['name'], a=h['addr'].replace('東京都港区', '')) for h in H.HOSPITALS] + [dict(id='other', n='その他の病院（区外など）', sh='病院', a='')]
    rs = {k: {**RS, 'w': w, 'ref': rf} for k, (w, rf) in RSW.items()}
    js = one(js, '  localize(P,items0,procs0){', '''  ward(){const p=this.state&&this.state.prof;return p&&p.ward==='minato'?'minato':'setagaya';}
  wardProcs(list){const WD=this.ward(),o=%s,a=%s,rs=%s;
    if(WD!=='minato')return list.concat([rs.setagaya]);
    return list.map(x=>o[x.id]?{...x,...o[x.id]}:x).concat(a,[rs.minato]);}
  localize(P,items0,procs00){
    const WD=this.ward(),procs0=this.wardProcs(procs00),MO=%s;''' % (J(ov), J(add), J(rs), J(off)))
    js = one(js, "const office=OF[P.office||town[1]]||OF.setagaya;", "const office=WD==='minato'?(MO[P.office]||MO[town[1]]||MO.shiba):(OF[P.office]||OF[town[1]]||OF.setagaya);")
    js = one(js, "||['経堂','setagaya'];", "||this.towns()[0];")
    js = one(js, "find(h=>h.id===P.hosp)||this.hosps()[0];", "find(h=>h.id===P.hosp)||this.hosps().slice(-1)[0];")
    js = one(js, "let y=x.split('〈本人〉さん')", "let y=x.split('〈窓口〉').join(office.n).split('〈本人〉さん')")
    # 会社員・自営業で足される手続きも、区ごとの窓口に合わせる
    js = one(js, "return {items:items0.map(subAll),procs:procs.map(subAll)", "if(WD==='minato'){const wo=%s;procs=procs.map(x=>wo[x.id]?{...x,...wo[x.id]}:x);}\n    return {items:items0.map(subAll),procs:procs.map(subAll)" % J({k: ov[k] for k in ('w4', 'w5')}))
    js = one(js, "  towns(){", "  towns(){if(this.ward()==='minato')return %s;" % J(towns))
    js = one(js, "  hosps(){", "  hosps(){if(this.ward()==='minato')return %s;" % J(hosps))
    # 世田谷区の会員向けの読み替えは、世田谷区だけに
    js = one(js, "const procs=s.ownerData===false?L.procs.filter(x=>['p3','p4','p5'].indexOf(x.id)<0).map(x=>x.id==='s1'", "const WD=this.ward(),WN=WD==='minato'?'港区':'世田谷区';\n    const procs=s.ownerData===false?L.procs.filter(x=>['p3','p4','p5'].indexOf(x.id)<0).map(x=>WD==='minato'&&x.id!=='p12'?x:x.id==='s1'")
    # 持ち主の予定日に合わせた古い書き方を、だれにでも合う書き方に
    js = one(js, "due:'4月ごろ'", "due:'妊娠8か月ごろ'")
    js = one(js, "due:'6月中'", "due:'休業に入る前に'")
    js = one(js, "due:'2月の健診'", "due:'20週・30週ごろ'")
    js = one(js, '20週（2月中旬）と30週（4月下旬）ごろ', '20週と30週ごろ')
    js = one(js, '（令和8年度生まれは10万円相当。7月生まれ＝令和9年度分の内容は未発表）', '（2027年3月31日までに生まれた場合は、赤ちゃんファースト＋と合わせて13万円分。それより後の内容は未発表）')
    js = one(js, "・世田谷区・成育・加入している健康保険の公式サイト", "・'+(this.ward()==='minato'?'港区':'世田谷区')+'・病院・加入している健康保険の公式サイト")
    js = one(js, "'・住まい：東京都世田谷区'+", "'・住まい：東京都'+WN+")
    js = one(js, "'世田谷区内の病院（名前は伏せています）'", "WN+'に住む人が選んだ病院（名前は伏せています）'")
    js = one(js, "（世田谷区の手続き、成育の健診、会社への申出）", "（'+WN+'の手続き、病院の健診、会社への申出）")
    js = one(js, "4. 世田谷区の子育て支援", "4. '+WN+'の子育て支援")
    js = one(js, "wk<16?(OWN?", "wk<16?(WD==='minato'?'安定期に入ったら、プレママ面談を予約しましょう。商品券と給付金の入口になります。':OWN?")
    js = one(js, "const rItemsAll=[", "const LG=WD==='minato'?'両親学級（土曜）':'両親学級（20〜35週）';const rItemsAll=[")
    js = one(js, "[3,RD(1,1),RD(2,27),'両親学級（20〜35週）']", "[3,WD==='minato'?RD(3,1):RD(1,1),WD==='minato'?RD(4,28):RD(2,27),LG]")
    m = re.search(r"'両親学級（20〜35週）':('申込は[^']*')", js)
    js = js.replace(m.group(0), "[LG]:WD==='minato'?'申込みは前の月の1〜20日で、先着順。予定日の月の3か月前から参加でき、夫1人でもよい。':" + m.group(1))
    js = one(js, "{'両親学級（20〜35週）':[", "{[LG]:[")
    js = one(js, "'区の出産費助成5万円、都の", "WD==='minato'?'港区の出産費用の助成（最大31万円）、都の無痛分娩費用助成（最大10万円）、妊婦支援給付金2回目など。':'区の出産費助成5万円、都の")
    js = one(js, "/世田谷|区役所/.test(w)", "/世田谷|港区|総合支所|保健所|区役所/.test(w)")
    # 成育だけの持ち物の説明を、ほかの病院の会員には出さない
    io = {'docs': dict(w='入院の手続きで使う。必要な書類は病院の入院案内で確認し、母子手帳ケースにまとめて、34週までに玄関近くへ。', ref=[]),
          'deposit': dict(n='入院の預り金（必要な病院だけ）', q='金額は病院に確認', w='預り金の有無と金額、現金かカードか、払う時期は病院によって違う。入院案内か分娩予約のときに確認しておく。', ref=[]),
          'under': dict(g='入院中に使うもの', n='下着・ガーゼハンカチ・タオル・洗面用具', q='3〜4日分', w='病院が用意するものと、自分で持って行くものは病院によって違う。入院案内の持ち物リストと見比べて、足りないものだけ入れる。'),
          'nail': dict(w='爪はすぐ伸びて顔をひっかく。入院中に使えるかは病院に確認し、家にも用意しておく。体温計は短時間で測れるものを。')}
    js = one(js, "const items=s.prof.hosp==='seiiku'?L.items:L.items.map(x=>", "const IO=%s;const items=s.prof.hosp==='seiiku'?L.items:L.items.map(x=>IO[x.id]?{...x,...IO[x.id]}:" % J(io))
    js = one(js, '（7月なら薄手のガーゼ）', '（暑い時期なら薄手のガーゼ）')
    js = one(js, '7月生まれなので肌着1枚＋薄手の服で十分。', '暑い時期は肌着1枚＋薄手の服で十分。寒い時期は短肌着にコンビ肌着を重ねる。')
    # 設定
    js = one(js, "const OFN={", "const MOFN=%s;const OFN=WD==='minato'?MOFN:{" % J({k: v['n'] for k, v in off.items()}))
    js = one(js, "on:{name:e=>up({name:e.target.value}),", "on:{ward:e=>set({prof:{...P,ward:e.target.value,town:e.target.value==='minato'?%s:'経堂',office:'',hosp:'other'}}),name:e=>up({name:e.target.value})," % J(towns[0][0]))
    js = one(js, "towns:opt(this.towns()", "wards:opt([['setagaya','世田谷区'],['minato','港区']],WD),towns:opt(this.towns()")
    js = one(js, "officeNote:LOC.office.n+' 健康づくり課（ネウボラ面接・母子手帳など）'", "officeNote:LOC.office.n+(WD==='minato'?' 区民課 保健福祉係（妊娠届・児童手当・出産費用の助成など）':' 健康づくり課（ネウボラ面接・母子手帳など）')")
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
    # build_web.py が入れた世田谷区の合計を、区ごとに
    i = js.index('mnTotal:'); j = js.index("isHome:s.tab==='home',", i)
    old = js[i:j]; assert old.count("'2027-03-31'") == 3, old
    new = ("...(()=>{const lt=!!(P.edd&&P.edd>'2027-03-31'),mnBaby=lt?'2027年4月以降は未発表':'10万＋3万円分',mn=WD==='minato',te=%s;te[0]=mn?null:{n:LOC.office.n+' 健康づくり課',t:LOC.office.tel,h:'tel:'+LOC.office.tel.replace(/-/g,'')};"
           "return {wardN:WN,mnBaby,mnTotal:mn?(lt?11:24):(lt?16:29),mnKind:mn?(lt?'現金10万円と商品券1万円分':'現金10万円とギフトなど14万円分'):(lt?'現金15万円とギフト1万円分':'現金15万円とギフトなど14万円分'),"
           "mnExtra:mn?'これとは別に、条件を満たすと、港区の出産費用の助成（最大31万円）を受け取れます。':'',mnRows:mn?%s:%s,mnTels:mn?%s:te};})()," % (J(st), mr, sr, mts))
    return tpl, js[:i] + new + js[j:]

def template(t):
    # 持ち主だけが使っていたページへのリンクを、公開ページに差し替える
    t = one(t, 'https://claude.ai/artifact/XfNVynMT1yCTi7gNTgvUP5', 'https://bpi.genomix.co.jp/junbihin')
    t = one(t, '入院バッグ全47品目のマスターはこちら', '出産準備品リストを見る')
    assert 'claude.ai/artifact' not in t
    t = one(t, '区の窓口と、病院ごとの手続きに切り替わります。いまは世田谷区に対応しています。', '区の制度・窓口と、病院ごとの手続きに切り替わります。いまは世田谷区と港区に対応しています。')
    i = t.index('<label style="display:block;font-size:15px;font-weight:600;margin-top:20px">町名（世田谷区）'); j = t.index('</label>', i) + 8
    lab = t[i:j]
    t = t[:i] + lab.replace('町名（世田谷区）', 'お住まいの区').replace('{{set.on.town}}', '{{set.on.ward}}').replace('{{set.towns}}', '{{set.wards}}') + lab.replace('町名（世田谷区）', '町名') + t[j:]
    i = t.index('<div style="display:flex;align-items:center;min-height:50px;font-size:16px;border-top:1px solid #ECECE7"><span style="flex:1">区</span>'); j = t.index('</div>', i) + 6
    k = t.index('<label', j); m = t.index('</label>', k) + 8; lab = t[k:m]; assert '{{set.on.town}}' in lab
    t = t[:i] + lab.replace('>町名', '>区', 1).replace('{{set.on.town}}', '{{set.on.ward}}').replace('{{set.towns}}', '{{set.wards}}') + t[j:]
    t = one(t, '病院の一覧は、世田谷区内で分娩を扱う施設のうち国の「出産なび」などで確認できたものです。', '病院の一覧は、{{wardN}}内で分娩を扱う施設のうち国の「出産なび」などで確認できたものです。')
    assert '世田谷' not in re.sub(r'世田谷区と港区', '', t), [t[max(0, m.start() - 60):m.end() + 40] for m in re.finditer('世田谷', t)]
    return t
