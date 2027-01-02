from faq_data import FAQ
from articles import ARTICLES
"""各ページの head に、検索・SNS向けの情報（canonical、OGP、構造化データ、GA4）を入れる。
何度実行しても同じ結果になる（<!--seo--> 〜 <!--/seo--> を作り直す）。
python3 gen_pages.py の後に python3 seo.py を実行する。
"""
import json, re

BASE = 'https://bpi.genomix.co.jp'
GA4 = 'G-PZYSWNSXD6'  # GA4 測定ID（プロパティ「BirthPrep Intelligence（bpi.genomix.co.jp）」）
NAME = 'BirthPrep Intelligence'
OGP = BASE + '/img/ogp.jpg'

ORG = {"@type": "Organization", "@id": "https://www.genomix.co.jp/#org", "name": "GENOMIX合同会社",
       "url": "https://www.genomix.co.jp/", "logo": {"@type": "ImageObject", "url": BASE + "/icon/apple-touch-icon.png", "width": 180, "height": 180},
       "contactPoint": {"@type": "ContactPoint", "contactType": "customer support",
                        "url": BASE + "/info#contact", "availableLanguage": "ja"}}
SITE = {"@type": "WebSite", "@id": BASE + "/#website", "name": NAME, "alternateName": "BPI",
        "url": BASE + "/", "inLanguage": "ja", "publisher": {"@id": "https://www.genomix.co.jp/#org"}}

def crumbs(*items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}

import hosp_sets
from wards import WARDS as WL
def hosp_ld(slug):
    D = hosp_sets.get(slug)
    return {"@type": "ItemList", "name": D.NAME + "で出産できる医療機関（五十音順）", "numberOfItems": len(D.HOSPITALS), "itemListElement": [
    {"@type": "ListItem", "position": i + 1, "item": {"@type": "Hospital" if h['kind'].startswith('病院') else "MedicalClinic", "name": h['name'], "telephone": h['tel'],
     "address": {"@type": "PostalAddress", "addressCountry": "JP", "addressRegion": "東京都", "addressLocality": D.NAME, "streetAddress": h['addr'].replace('東京都' + D.NAME, '')},
     "geo": {"@type": "GeoCoordinates", "latitude": D.POS[h['navi']][0], "longitude": D.POS[h['navi']][1]}, "url": BASE + f"{D.PAGE}#h{h['navi']}"}} for i, h in enumerate(D.HOSPITALS)]}
TK = ('区から選ぶ', '/tokyo')
PAGES = {
    'index.html': dict(path='/', index=True, lastmod='2026-12-27',
        title='妻の妊娠・出産、夫は何をする？ 準備と手続きをAIと進める無料サービス｜BPI（世田谷区・港区・中央区対応）',
        desc='妊娠・出産の準備を、夫がAIと一緒に進めるための無料サービス、BirthPrep Intelligence（BPI）。やることの全体像、病院の予約、給付金や出生届の期限を、予定日に合わせて毎日3つに絞ってお知らせします。世田谷区・港区・中央区の手続きと病院検索に対応。',
        ld=[ORG, SITE, {"@type": "Service", "name": NAME, "serviceType": "妊娠・出産準備の支援サービス",
             "description": "妊娠・出産の準備を、AIと一緒に段取りする男性向けのサービス。",
             "provider": {"@id": "https://www.genomix.co.jp/#org"}, "areaServed": "JP", "url": BASE + "/"}]),
    'hospitals.html': dict(path='/hospitals', index=True, og=BASE + '/img/h-town.jpg',
        title='世田谷区で出産できる病院・産婦人科11施設の地図と比較【無痛分娩・個室・産後ケア】｜BPI',
        desc='世田谷区内で分娩を扱う病院・産婦人科11施設を地図で表示。無痛分娩の24時間対応、初産婦の無痛、NICU、全室個室、上の子の立ち会い、産後ケア入院など10項目で比べられます。町を選ぶと車での時間の目安も。2026年12月確認。',
        ld=[crumbs(('トップ', '/'), TK, ('世田谷区ガイド', '/tokyo/setagaya'), ('出産できる病院', '/hospitals')), hosp_ld('setagaya')]),
    'tokyo/minato/hospitals.html': dict(path='/tokyo/minato/hospitals', index=True, lastmod='2026-12-25', og=BASE + '/img/h-minato.jpg',
        title='港区で出産できる病院・産婦人科6施設の地図と比較【費用・無痛分娩・産後ケア】｜BPI',
        desc='港区内で分娩を扱う愛育病院、山王病院、山王バースセンター、慈恵医大病院、済生会中央病院、虎の門病院を地図で表示。出産費用の中央値、最大31万円の区の助成を引いた目安、24時間の無痛分娩、NICU、産後ケアなどで比べられます。2026年12月確認。',
        ld=[crumbs(('トップ', '/'), TK, ('港区ガイド', '/tokyo/minato'), ('出産できる病院', '/tokyo/minato/hospitals')), hosp_ld('minato')]),
    'tokyo/chuo/hospitals.html': dict(path='/tokyo/chuo/hospitals', index=True, lastmod='2026-12-28', og=BASE + '/img/h-chuo.jpg',
        title='中央区で出産するなら｜聖路加国際病院と近くの産院8施設の地図と比較【費用・無痛分娩】｜BPI',
        desc='中央区内で出産できる病院は聖路加国際病院の1か所。三井記念、永寿総合、東峯婦人クリニック、昭和医科大学江東豊洲、慈恵医大、愛育など近くの8施設と合わせて、出産費用の中央値、24時間の無痛分娩、個室、NICU、産後ケアを地図で比べられます。2026年12月確認。',
        ld=[crumbs(('トップ', '/'), TK, ('中央区ガイド', '/tokyo/chuo'), ('出産できる病院', '/tokyo/chuo/hospitals')), hosp_ld('chuo')]),
    'tokyo.html': dict(path='/tokyo', index=True, lastmod='2027-01-02', og=BASE + '/img/h-minato.jpg',
        title='東京の区から選ぶ妊娠・出産ガイド｜世田谷区・港区・中央区の手続き・助成・病院の違い｜BPI',
        desc='お住まいの区を選ぶと、妊娠届や出生届の期限と窓口、出産できる病院を調べられます。区独自の出産の助成（世田谷区5万円、港区最大31万円、中央区は5万円分の買物券）、産後ケアの料金、両親学級、病児保育の違いも一覧で比べられます。',
        ld=[crumbs(('トップ', '/'), TK), {"@type": "ItemList", "name": "区ごとの妊娠・出産ガイド", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": w.name + "の妊娠・出産ガイド", "url": BASE + "/tokyo/" + w.slug} for i, w in enumerate(WL)]}]),
    'junbi.html': dict(path='/junbi', index=True,
        title='出産予定日から逆算する準備カレンダー【世田谷区版】やることと締切が日付でわかる｜BPI',
        desc='出産予定日を入れると、妊娠届、病院の予約、両親学級、産後パパ育休の申出、出生届（14日以内）、児童手当（15日以内）、出産費助成まで、やることの時期を日付で表示。世田谷区の制度に対応。',
        ld=[crumbs(('トップ', '/'), ('準備カレンダー', '/junbi')), {"@type": "WebApplication", "name": "出産予定日から逆算する準備カレンダー（世田谷区版）", "url": BASE + '/junbi', "applicationCategory": "LifestyleApplication", "operatingSystem": "Web", "offers": {"@type": "Offer", "price": 0, "priceCurrency": "JPY"}, "publisher": {"@id": "https://www.genomix.co.jp/#org"}}, ORG]),
    'junbihin.html': dict(path='/junbihin', index=True, lastmod='2027-01-02',
        title='出産準備品リスト｜夫が買う物・2人で決める物・買わなくていい物【チェック表】｜BPI',
        desc='出産前に必要な物を「入院する日」「退院する日」「家に帰った日」の順に整理したチェックリスト。数の目安、夫の担当、選び方、生まれてから買えば間に合う物まで。印は端末に残り、買い忘れを防げます。',
        ld=[crumbs(('トップ', '/'), ('出産準備品リスト', '/junbihin'))]),
    'tabemono.html': dict(path='/tabemono', index=True, lastmod='2027-01-02', og=BASE + '/img/og-tabemono.jpg',
        title='妊娠中に食べられるもの・避けるもの52品｜寿司・コーヒー・チーズを絵で確認【食べもの図鑑】｜BPI',
        desc='妊娠中の食べもの52品を「いつもの食べ方でOK」「火を通せばOK」「量を決めて」「妊娠中は避ける」に分けて絵で紹介。寿司、刺身、まぐろ、コーヒー、チーズ、生ハム、卵の食べ方を公的資料で確認。選んだ物は買い物リストにして夫に送れます。',
        ld=[crumbs(('トップ', '/'), ('妊娠中の食べもの図鑑', '/tabemono')), {"@type": "Article", "@id": BASE + "/tabemono", "headline": "妊娠中の食べもの図鑑 代表的な52品を、絵で確認", "image": BASE + "/img/og-tabemono.jpg", "inLanguage": "ja", "datePublished": "2027-01-02", "dateModified": "2027-01-02", "author": {"@type": "Organization", "name": "BPI編集部（GENOMIX合同会社）", "url": "https://www.genomix.co.jp/"}, "publisher": {"@id": "https://www.genomix.co.jp/#org"}, "citation": [u for _, u in __import__('fun_data').SRC.values()]}, ORG]),
    'minna.html': dict(path='/minna', index=True, lastmod='2027-01-02', og=BASE + '/img/og-minna.jpg',
        title='妊娠中のみんなの声｜今日の気分・つわりで食べられた物・うれしい一言をその場で集計｜BPI',
        desc='妊娠中の方とパートナーが、今日の気分やつわりの時期に食べられた物、言われてうれしい一言をワンタップで投票。結果はその場で集計されます。夫婦でせーので答える今日の一問、いま読まれている言葉、夫ミッションも。',
        ld=[crumbs(('トップ', '/'), ('みんなの声', '/minna')), ORG]),
    'henji.html': dict(path='/henji', index=True, lastmod='2027-01-02', og=BASE + '/img/og-henji.jpg',
        title='妊娠中の妻にかける言葉、なんて返す？｜2分でできる夫の会話ゲーム｜BPI',
        desc='「今日ごはん何も作れてない」「ちゃんと親になれるかな」。妊娠中の妻からの一言に、3つの返事から選んで答える会話ゲーム。8つの場面で、あなたの返し方のタイプが分かります。点数はつきません。',
        ld=[crumbs(('トップ', '/'), ('妻からの一言、なんて返す？', '/henji')), ORG]),
    'columns.html': dict(path='/columns', index=True,
        title='夫のための妊娠・出産コラム｜手続き・お金・育休・健診・つわりのサポート｜BPI',
        desc='妻が妊娠した夫のためのコラム集。妊娠届や出生届の代理提出、出産でもらえるお金、産後パパ育休、妊婦健診の付き添い、つわりの時期の家事、保活まで。世田谷区の制度は公式情報をもとに、図解でわかりやすく紹介します。',
        ld=[crumbs(('トップ', '/'), ('コラム', '/columns'))]),
    'info.html': dict(path='/info', index=True,
        title='よくある質問・お問い合わせ・運営会社｜BirthPrep Intelligence',
        desc='BirthPrep Intelligence のよくある質問、お問い合わせフォーム、運営会社（GENOMIX合同会社）、プライバシーポリシー、医療に関するご注意をまとめたページです。',
        ld=[crumbs(('トップ', '/'), ('ご案内', '/info')),
            {"@type": "ContactPage", "name": "お問い合わせ", "url": BASE + "/info#contact"},
            {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": x}} for q, x in FAQ]}]),
    'sitemap.html': dict(path='/sitemap', index=True, lastmod='2026-12-23',
        title='サイトマップ｜世田谷区・港区・中央区ガイド、コラム、準備リストの全ページ一覧｜BPI',
        desc='BirthPrep Intelligence（BPI）の全ページを目的ごとに並べた一覧です。世田谷区、港区、中央区の手続き、病院、産後ケア、病児保育、双子の支援、コラム、準備カレンダーまで、言葉を入れて探せます。',
        ld=[crumbs(('トップ', '/'), ('サイトマップ', '/sitemap'))]),
    'thanks.html': dict(path='/thanks', index=False,
        title='送信しました｜BirthPrep Intelligence',
        desc='お問い合わせを受け付けました。内容を確認のうえ、担当者からメールでご連絡します。BirthPrep Intelligence のトップページに戻って、引き続きご覧ください。',
        ld=[]),
    'legal-app.html': dict(path='/legal-app', index=False,
        title='ブラウザ版 利用規約・プライバシーポリシー｜BirthPrep Intelligence',
        desc='BirthPrep Intelligence ブラウザ版アプリの利用規約とプライバシーポリシー。お預かりする情報、利用目的、安全管理、削除の方法。',
        ld=[]),
    '404.html': dict(path=None, index=False,
        title='ページが見つかりません｜BirthPrep Intelligence',
        desc='お探しのページは見つかりませんでした。移動したか削除された可能性があります。BirthPrep Intelligence のトップページから、もう一度お探しください。',
        ld=[]),
}

import importlib, ward_page
for w in ['ward_' + x.slug for x in WL]:
    W = importlib.import_module(w); u = f'/tokyo/{W.SLUG}'
    PAGES[f'tokyo/{W.SLUG}.html'] = dict(path=u, index=True, og=BASE + {'minato': '/img/h-minato.jpg', 'chuo': '/img/h-chuo.jpg'}.get(W.SLUG, '/img/h-town.jpg'), lastmod=ward_page.HUBMOD,
        title=getattr(W, 'TITLE', None) or f'{W.NAME}で妊娠したら｜母子手帳・手続きの期限・窓口・もらえるお金を夫婦で確認【2026年12月版】',
        desc=getattr(W, 'DESC', None) or f'{W.NAME}の妊娠・出産の手続きを、図でわかりやすく紹介。妊娠届、ネウボラ面接、両親学級、出生届、児童手当、区の出産費助成5万円まで、夫ができることと妻本人が受けるものに分けました。予定日と町名を入れると、期限と担当窓口がわかります。',
        ld=[crumbs(('トップ', '/'), TK, (f'{W.NAME}ガイド', u)),
            {"@type": "WebPage", "@id": BASE + u, "url": BASE + u, "name": f'{W.NAME}の妊娠・出産ガイド 夫婦で進める手続きと期限', "inLanguage": "ja",
             "datePublished": getattr(W, "PUBLISHED", W.MODIFIED), "dateModified": ward_page.HUBMOD, "isPartOf": {"@id": BASE + "/#website"},
             "about": [{"@type": "Thing", "name": "妊娠・出産の手続き"}, {"@type": "AdministrativeArea", "name": f'東京都{W.NAME}'}],
             "author": {"@type": "Organization", "name": "BPI編集部（GENOMIX合同会社）", "url": "https://www.genomix.co.jp/"}, "publisher": {"@id": "https://www.genomix.co.jp/#org"},
             "citation": [x for _, x in W.SOURCES]}, ORG])

def faq_of(f):
    """ページに表示している「よくある質問」から、同じ内容の構造化データを作る"""
    import html as _h
    b = re.search(r'<section class="afaq">(.*?)</section>', open(f, encoding='utf-8').read(), re.S)[1]
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": _h.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": _h.unescape(re.sub('<.*?>', '', x))}}
            for q, x in re.findall(r'<summary>(.*?)</summary><p>(.*?)</p>', b, re.S)]}
for f in ('tabemono.html', 'minna.html'): PAGES[f]['ld'].append(faq_of(f))
SUBS = []
for w in ['ward_' + x.slug for x in WL]:
    W = importlib.import_module(w); u = f'/tokyo/{W.SLUG}'
    PAGES[f'tokyo/{W.SLUG}.html']['ld'].append(faq_of(f'tokyo/{W.SLUG}.html'))
    for p in importlib.import_module(w + '_sub').PAGES:
        f = f'tokyo/{W.SLUG}/{p["slug"]}.html'; v = f'{u}/{p["slug"]}'; h = re.sub('<.*?>', ' ', p['h1']); SUBS.append((v, h, p['desc']))
        og = BASE + '/img/' + ('' if p['img'][0].startswith('h-') else 'art-') + p['img'][0] + '.jpg' if p['img'] else BASE + {'minato': '/img/h-minato.jpg', 'chuo': '/img/h-chuo.jpg'}.get(W.SLUG, '/img/h-town.jpg')
        PAGES[f] = dict(path=v, index=True, lastmod=p.get('mod', W.MODIFIED), title=p['title'], desc=p['desc'], **({'og': og} if og else {}),
            ld=[crumbs(('トップ', '/'), TK, (f'{W.NAME}ガイド', u), (p['nav'], v)),
                {"@type": "Article", "@id": BASE + v, "headline": h, "description": p['desc'], "mainEntityOfPage": BASE + v, "inLanguage": "ja", "image": og or OGP,
                 "datePublished": p.get('pub', getattr(W, "PUBLISHED", W.MODIFIED)), "dateModified": p.get('mod', W.MODIFIED), "isPartOf": {"@id": BASE + u}, "audience": {"@type": "Audience", "audienceType": f'{W.NAME}で出産を迎える夫婦'},
                 "spatialCoverage": {"@type": "AdministrativeArea", "name": f'東京都{W.NAME}'}, "author": {"@type": "Organization", "name": "BPI編集部（GENOMIX合同会社）", "url": "https://www.genomix.co.jp/"},
                 "publisher": {"@id": "https://www.genomix.co.jp/#org"}, "citation": [x for _, x in p['src']]}, faq_of(f), ORG])

CATN = {'prep': '準備・段取り', 'money': 'お金・手続き', 'ken': '健診・病院', 'work': '仕事と育休', 'partner': 'パートナー', 'ai': 'AI活用'}
EDITOR = {"@type": "Organization", "name": "BPI編集部（GENOMIX合同会社）", "url": "https://www.genomix.co.jp/"}
def WC(a):
    t = open('../content/' + a['slug'] + '.html').read(); return len(re.sub(r'<[^>]+>|\s', '', t))
for a in ARTICLES:
    url = BASE + '/' + a['slug']
    img = BASE + '/img/' + a['img'].replace('.webp', '.jpg')
    PAGES[a['slug'] + '.html'] = dict(path='/' + a['slug'], index=True, title=a['title'] + '｜BPI', desc=a['desc'], og=img, lastmod=a.get('mod', '2026-12-27'),
        ld=[crumbs(('トップ', '/'), ('コラム', '/columns'), (a['h1'], '/' + a['slug'])),
            {"@type": "BlogPosting", "headline": a['h1'], "description": a['desc'], "datePublished": "2026-12-21", "dateModified": a.get('mod', "2026-12-22"), "wordCount": WC(a),
             "inLanguage": "ja", "image": {"@type": "ImageObject", "url": img, "width": 1280, "height": 720}, "articleSection": CATN[a['cat']], "author": EDITOR,
             "publisher": {"@id": "https://www.genomix.co.jp/#org"}, "mainEntityOfPage": url,
             "isAccessibleForFree": True, "spatialCoverage": {"@type": "Place", "name": "東京都世田谷区"}},
            {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": x}} for q, x in a['faq']]},
            ORG])

def esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')

for f, p in PAGES.items():
    s = open(f).read()
    s = re.sub(r'\n?<!--seo-->.*?<!--/seo-->', '', s, flags=re.S)
    s = re.sub(r'<title>.*?</title>', '<title>' + esc(p['title']) + '</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + esc(p['desc']) + '">', s, count=1)
    if not p['index'] and 'name="robots"' not in s:
        s = s.replace('<meta name="description"', '<meta name="robots" content="noindex"><meta name="description"', 1)
    url = BASE + p['path'] if p['path'] else None
    out = []
    if f == '404.html':
        out.append('<base href="/">')
    if url and p['index']:
        out.append(f'<link rel="canonical" href="{url}">')
        out.append('<meta name="robots" content="max-image-preview:large, max-snippet:-1">')
    out += [f'<meta property="og:type" content="{"website" if f == "index.html" else "article"}">',
            f'<meta property="og:site_name" content="{NAME}">',
            f'<meta property="og:title" content="{esc(p["title"])}">',
            f'<meta property="og:description" content="{esc(p["desc"])}">',
            f'<meta property="og:image" content="{p.get("og", OGP)}">',
            ('' if p.get('og') else '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'),
            '<meta property="og:locale" content="ja_JP">',
            '<meta name="twitter:card" content="summary_large_image">']
    if url:
        out.append(f'<meta property="og:url" content="{url}">')
    if p['ld']:
        out.append('<script type="application/ld+json">' + json.dumps(
            {"@context": "https://schema.org", "@graph": p['ld']}, ensure_ascii=False) + '</script>')
    if GA4:
        out.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>'
                   f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA4}");</script>')
    block = '\n<!--seo-->' + '\n'.join(out) + '<!--/seo-->'
    s = re.sub(r'(<meta name="description" content="[^"]*">)', lambda m: m.group(1) + block, s, count=1)
    open(f, 'w').write(s)

# sitemap / robots / llms
idx = [(BASE + p['path'], p.get('lastmod', '2026-12-22')) for f, p in PAGES.items() if p['index']]
open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in idx) + '</urlset>\n')
open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {BASE}/sitemap.xml\n')
print('ok', len(idx))

# llms.txt（生成AI向けのサイト案内）
lines = ['# BirthPrep Intelligence（BPI）', '',
         '> 東京都世田谷区・港区・中央区で妊娠・出産を迎える男性（夫）のための、AIによる伴走型バース支援サービス。運営は GENOMIX合同会社（https://www.genomix.co.jp/）。', '',
         'BPIは、妊娠がわかってから出産・産後までに必要な準備（病院の予約、健診、給付金や自治体の手続き、職場との調整、入院準備）を、AIと一緒に段取りするためのサービスです。医療の診断や治療の判断は行いません。コラムと区のページの事実は、区・東京都・国の公式情報で確認し、各記事の末尾に出典を記載しています。', '',
         '## ページ',
         f'- [トップ]({BASE}/): サービスの概要、夫の関わりと家族への影響に関する公的データ',
         f'- [世田谷区の妊娠・出産の手続きガイド]({BASE}/tokyo/setagaya): 妊娠届から出生後まで、夫が出せる手続きと妻本人の手続き、5地域の担当窓口、給付金の一覧。予定日と町名から締切と窓口を表示',
         f'- [区から選ぶ]({BASE}/tokyo): 世田谷区・港区・中央区の入口。区独自の助成、産後ケア、両親学級などの違いの一覧',
         f'- [港区の妊娠・出産の手続きガイド]({BASE}/tokyo/minato): 妊娠届から出生後まで、夫が出せる手続きと妻本人の手続き、5地区の担当窓口、最大31万円の出産費用の助成',
         f'- [中央区の妊娠・出産の手続きガイド]({BASE}/tokyo/chuo): 妊娠届から出生後まで、夫が出せる手続きと妻本人の手続き、4つの保健所・保健センターの担当地域、タクシー利用券と5万円分の誕生祝品',
         *[f'- [{h}]({BASE}{v}): {d}' for v, h, d in SUBS],
         f'- [世田谷区で出産できる病院・産婦人科の一覧]({BASE}/hospitals): 世田谷区内で分娩を扱う医療機関（厚生労働省「出産なび」に基づく、五十音順、評価や順位はなし）',
         f'- [港区で出産できる病院・産婦人科の一覧]({BASE}/tokyo/minato/hospitals): 港区内で分娩を扱う6つの医療機関（厚生労働省「出産なび」に基づく、五十音順、評価や順位はなし）',
         f'- [中央区と近くの区で出産できる病院・産婦人科の一覧]({BASE}/tokyo/chuo/hospitals): 聖路加国際病院と、隣り合う区の8つの医療機関（厚生労働省「出産なび」に基づく、五十音順、評価や順位はなし）',
         f'- [予定日から逆算する準備カレンダー]({BASE}/junbi): 出産予定日を入れると、妊娠中と産後の手続き・準備の時期を日付で表示（世田谷区の制度に対応）',
         f'- [出産準備品リスト]({BASE}/junbihin): 入院・退院・帰宅後に必要な物を、数の目安と夫婦の担当つきで一覧にしたチェック表',
         f'- [妊娠中の食べもの図鑑]({BASE}/tabemono): 52品を、いつもの食べ方でOK・火を通せばOK・量を決めて・妊娠中は避けるの4つに分けて紹介（食品安全委員会、厚生労働省、農林水産省などの資料に基づく）',
         f'- [みんなの声]({BASE}/minna): 妊娠中の方とパートナーの、その場で集計される投票',
         f'- [妻からの一言、なんて返す？]({BASE}/henji): 8つの場面に答える会話ゲーム',
         f'- [コラム一覧]({BASE}/columns)',
         f'- [ご案内]({BASE}/info): よくある質問、お問い合わせ、運営会社、プライバシーポリシー', '',
         '## コラム']
for a in ARTICLES:
    lines.append(f'- [{a["h1"]}]({BASE}/{a["slug"]}): {a["desc"]}')
open('llms.txt', 'w').write('\n'.join(lines) + '\n')
open('_redirects', 'w').write('/column /column-first-week 301\n/column.html /column-first-week 301\n/hospital /hospitals 301\n/hospital.html /hospitals 301\n/legal/app /legal-app 301\n/setagaya /tokyo/setagaya 301\n/minato /tokyo/minato 301\n/hospitals-minato /tokyo/minato/hospitals 301\n/chuo /tokyo/chuo 301\n')
