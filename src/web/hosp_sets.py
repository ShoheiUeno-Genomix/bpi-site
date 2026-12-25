# 区ごとの病院データを、同じ名前でそろえて返す
from types import SimpleNamespace as N
import importlib
def get(slug):
    if slug == 'setagaya':
        import hospitals_data as a, hospitals_extra as b
        d = {**vars(a), **vars(b)}
        d.update(NAME='世田谷区', SLUG='setagaya', CMAX=150, MAPJS='hospmap.js', V='2', PAGE='/hospitals', JALA='https://www.jalasite.org/area/3_13_13112_0', C='https://www.city.setagaya.lg.jp/03648/1213.html', CT='世田谷区「【産後ケア事業】産後のお母さんを応援します」',
          GEO='', EXTRA=None, READ='<p><a href="column-mutsu-bunben.html">無痛分娩を選ぶなら何週までに何を決めるか</a></p>',
          PUB='''<h3>世田谷区の産後ケア（ショートステイ・デイケア・訪問）</h3>
<p>出産後4か月未満で、心身の不調や育児の不安があり、家族などから十分な支援を受けられない区民が利用できる区の事業です。家族と同居していても、事情により支援を受けられなければ対象になります。区の公式LINEで利用登録と申し込みをします。料金は住民税課税世帯の場合、ショートステイが1泊2日9,000円（以後1日4,500円）、デイケアが1日3,000円、訪問が1回2,000円です（非課税世帯などは減免あり）。</p>
<p>ショートステイ（宿泊）は、区立産後ケアセンター（桜新町）と、各施設の情報で「区の産後ケア（宿泊）」が「利用できる」となっている施設で利用できます。デイケア（日帰り）は区立産後ケアセンターとママズルーム（下馬）です（2026年12月1日更新の区ホームページによる）。</p>
<p><a href="https://www.city.setagaya.lg.jp/03648/1213.html" target="_blank" rel="noopener">世田谷区「【産後ケア事業】産後のお母さんを応援します」</a></p>''')
    else:
        import hospitals_extra as b
        d = {'FEATS': b.FEATS, **vars(importlib.import_module('hospitals_' + slug))}
    return N(**{k: v for k, v in d.items() if k[0] != '_'})
