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
       "url": "https://www.genomix.co.jp/", "logo": BASE + "/img/favicon.svg",
       "contactPoint": {"@type": "ContactPoint", "contactType": "customer support",
                        "url": BASE + "/info#contact", "availableLanguage": "ja"}}
SITE = {"@type": "WebSite", "@id": BASE + "/#website", "name": NAME, "alternateName": "BPI",
        "url": BASE + "/", "inLanguage": "ja", "publisher": {"@id": "https://www.genomix.co.jp/#org"}}

def crumbs(*items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}

PAGES = {
    'index.html': dict(path='/', index=True,
        title='BirthPrep Intelligence｜AIによる伴走型バース支援サービス',
        desc='仕事には自信がある。でも妊娠・出産は分からない。そんな男性のための、AIによる伴走型バース支援サービス。やることの全体像、病院の予約の期限、給付金の手続きまで、AIと一緒に段取りできます。',
        ld=[ORG, SITE, {"@type": "Service", "name": NAME, "serviceType": "妊娠・出産準備の支援サービス",
             "description": "妊娠・出産の準備を、AIと一緒に段取りする男性向けのサービス。",
             "provider": {"@id": "https://www.genomix.co.jp/#org"}, "areaServed": "JP", "url": BASE + "/"}]),
    'hospitals.html': dict(path='/hospitals', index=True,
        title='病院をさがす｜BirthPrep Intelligence',
        desc='出産する病院を、分娩費用、エリア、支援の手厚さ、ホスピタリティ、予約の取りやすさで比べられます。妊娠何週までに予約が必要かもひと目で分かります（掲載内容は現在サンプルです）。',
        ld=[crumbs(('トップ', '/'), ('病院をさがす', '/hospitals'))]),
    'hospital.html': dict(path='/hospital', index=False,
        title='病院の詳細（サンプル）｜BirthPrep Intelligence',
        desc='病院の詳細ページの見本です。予約の期限、評価、費用の目安、支援の内容、アクセスをまとめて確認できます。掲載している病院・金額・評価はサンプルです。',
        ld=[]),
    'columns.html': dict(path='/columns', index=True,
        title='コラム｜BirthPrep Intelligence',
        desc='妊娠・出産の準備と段取り、お金と手続き、健診と病院選び、仕事と育休、パートナーとの関わり方、AIの活用まで。男性が知っておきたいことをコラムにまとめます。',
        ld=[crumbs(('トップ', '/'), ('コラム', '/columns'))]),
    'column.html': dict(path='/column', index=False,
        title='妊娠がわかったら最初の1週間でやること5つ｜BirthPrep Intelligence',
        desc='妊娠がわかった直後の1週間に、夫がやっておきたいことを5つにまとめたコラムの見本ページです。病院の予約、職場への伝え方、お金の準備などを順に紹介します。',
        ld=[]),
    'info.html': dict(path='/info', index=True,
        title='よくある質問・お問い合わせ・運営会社｜BirthPrep Intelligence',
        desc='BirthPrep Intelligence のよくある質問、お問い合わせフォーム、運営会社（GENOMIX合同会社）、プライバシーポリシー、医療に関するご注意をまとめたページです。',
        ld=[crumbs(('トップ', '/'), ('ご案内', '/info')),
            {"@type": "ContactPage", "name": "お問い合わせ", "url": BASE + "/info#contact"},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in [
                    ("無料で使えますか？", "料金は準備中です。"),
                    ("医療の相談にのってくれますか？", "BPIは医療の判断を行いません。体調や治療については、必ず医師・助産師にご相談ください。"),
                    ("AIが勝手に申請を送ることはありますか？", "ありません。送信や予約の確定は、必ずご本人が確認して行います。")]]}]),
    'thanks.html': dict(path='/thanks', index=False,
        title='送信しました｜BirthPrep Intelligence',
        desc='お問い合わせを受け付けました。内容を確認のうえ、担当者からメールでご連絡します。BirthPrep Intelligence のトップページに戻って、引き続きご覧ください。',
        ld=[]),
    '404.html': dict(path=None, index=False,
        title='ページが見つかりません｜BirthPrep Intelligence',
        desc='お探しのページは見つかりませんでした。移動したか削除された可能性があります。BirthPrep Intelligence のトップページから、もう一度お探しください。',
        ld=[]),
}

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
    out += [f'<meta property="og:type" content="{"website" if f == "index.html" else "article"}">',
            f'<meta property="og:site_name" content="{NAME}">',
            f'<meta property="og:title" content="{esc(p["title"])}">',
            f'<meta property="og:description" content="{esc(p["desc"])}">',
            f'<meta property="og:image" content="{OGP}">',
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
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
idx = [(BASE + p['path']) for f, p in PAGES.items() if p['index']]
open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{u}</loc><lastmod>2026-12-21</lastmod></url>\n' for u in idx) + '</urlset>\n')
open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {BASE}/sitemap.xml\n')
print('ok', idx)
