"""買い物の動線（2027-01-02 上野さんの指示：会員登録後の画面でも、楽天・Amazonへ自然に行けるように）。
- ホームに「次に買う物」3件、買い物リストの行に「探す」、詳細のいちばん上にボタン
- 会員画面には紹介リンクも、お店への直接のリンクも置かない。公開ページ /junbihin の同じ品へ移し、そこにお店のボタンと広告の表示を出す
  （楽天のガイドライン：閲覧制限があり特定の人しか見られないサイトへの紹介リンクの掲載は禁止。2027-01-02 確認）
- 健診・からだの記録・手続き・病院の画面には、買い物のリンクを置かない
"""
import json, re
# 品目ごとの検索語（商品名は出さない）。書類と現金は対象外
BASE = 'https://bpi.genomix.co.jp/junbihin'
NO = ('docs', 'deposit')   # 書類と現金は買う物ではない
CSS = '''
.by-l{display:flex;align-items:center;justify-content:center;height:52px;margin-top:14px;border-radius:14px;background:#2E5547;color:#fff;font-size:16px;font-weight:700;text-decoration:none}
.by-n{margin:8px 0 0;font-size:13px;line-height:1.6;color:#3A3A3C}
.by-g{flex:none;height:32px;padding:0 12px;border-radius:16px;background:#E8EEEA;color:#1F3D33;font-size:14px;font-weight:600;display:flex;align-items:center}
'''
def apply(js, tpl, one, aff):
    import junbihin
    keys = re.findall(r"\{id:'(\w+)',ph:'(?:preg|bag|stock)'", js[js.index('const items=['):js.index('const procs=[')])
    K = {k: junbihin.APP_KEY.get(k, k) for k in keys if k not in NO}
    assert set(K.values()) <= set(junbihin.KEY.values()), set(K.values()) - set(junbihin.KEY.values())
    js = one(js, "\n    ];\n    const procs=[", "\n    ];\n    const KW=%s;items.forEach(i=>{const k=KW[i.id];if(k)i.baz='%s#'+k;});\n    const procs=[" % (json.dumps(K), BASE))
    js = one(js, "alt:src.alt||[],hasAlt:", "baz:src.baz||'',hasBuy:!!src.baz,alt:src.alt||[],hasAlt:")
    js = one(js, "const mkItem=it=>({...it,", "const mkItem=it=>({...it,canBuy:!!it.baz&&!s.done[it.id],noBuy:!it.baz||!!s.done[it.id],")
    # ホーム：妊娠28週までは妊娠中の物から、そのあとは入院の物から。買った物は出さない
    js = one(js, "mnTotal:P.edd", "nb:(()=>{const w=Math.floor((280-daysLeft)/7),o=w>=40?['stock','bag','preg']:w>=28?['bag','stock','preg']:['preg','bag','stock'];"
             "const l=[].concat(...o.map(p=>{const z=items.filter(i=>i.ph===p&&i.baz&&!s.done[i.id]);return z.filter(i=>i.t==='必須').concat(z.filter(i=>i.t!=='必須'));}));"
             "return {show:l.length>0,l:l.slice(0,3).map(mkItem),note:w>=40?'毎日使う物から、切らさないように。':w>=34?'入院の準備は、そろそろ仕上げの時期です。':'急がなくて大丈夫です。妊娠34週ごろまでにそろえます。',go:()=>set({tab:'prep',phase:l.length?l[0].ph:'preg',filter:'todo'})};})(),mnTotal:P.edd")
    # 詳細：説明より前にボタン
    buy = ('<sc-if value="{{sh.hasBuy}}" hint-placeholder-val="{{ false }}"><a class="by-l" href="{{sh.baz}}" target="_blank" rel="noopener">Amazon・楽天市場で探す</a>'
           '<p class="by-n">BPIの出産準備品リストが別のタブで開き、この品のお店のボタンが出ます。アプリの記録は渡りません。</p></sc-if>\n')
    q = '<div style="font-size:14px;color:#3A3A3C">{{sh.q}}</div>\n'
    tpl = one(tpl, q, q + buy)
    # 候補は、お店で探すときの目印として名前と特徴だけを残す（直接のリンクは外す）
    tpl = one(tpl, '候補（最終決裁はふたりで）</span><span style="font-size:13px;color:#3A3A3C">PR</span>', '探すときの目印</span>')
    k0 = tpl.index('<div style="display:flex;gap:8px;margin-top:10px">\n<a href="{{c.az}}"'); k1 = tpl.index('</div>', k0) + 6
    tpl = tpl[:k0] + tpl[k1:]
    tpl = one(tpl, '<div style="border:0;background:#FFFFFF;border-radius:14px;padding:12px;margin-top:8px">\n<div style="font-size:14px;font-weight:700;line-height:1.4">{{c.n}}', '<div style="padding:10px 0;border-bottom:1px solid #ECECE7">\n<div style="font-size:14px;font-weight:600;line-height:1.4">{{c.n}}')
    # 買い物の「用意した」は白いボタンにして、探すボタンを主役にする
    m = re.search(r"btnStyle:'[^']*'\+\(d\?'[^']*':", js); assert m and js.count(m.group(0)) == 1
    js = js.replace(m.group(0), m.group(0) + "isItem&&src.baz?'border:0;background:#FFFFFF;box-shadow:inset 0 0 0 1.5px #2E5547;color:#2E5547':")
    # 一覧の行
    i = tpl.index('list="{{prepGroups}}"'); a, b = tpl[:i], tpl[i:]
    ch = '<span style="font-size:20px;color:#3A3A3C">›</span>'
    k0 = b.index('<sc-if value="{{it.noImg}}"'); k1 = b.index('</sc-if>', k0) + 8; b = b[:k0] + b[k1:]  # 品名の幅を広くするため、汎用の絵は出さない
    b = b.replace(ch, '<sc-if value="{{it.canBuy}}" hint-placeholder-val="{{ true }}"><span class="by-g">探す</span></sc-if><sc-if value="{{it.noBuy}}" hint-placeholder-val="{{ false }}">' + ch + '</sc-if>', 1)
    tpl = a + b
    # ホームの「準備」の前
    h = '<h2 style="font-size:20px;margin:28px 4px 10px">準備</h2>'
    card = ('<sc-if value="{{nb.show}}" hint-placeholder-val="{{ false }}"><div style="display:flex;justify-content:space-between;align-items:baseline;margin:28px 4px 10px"><h2 style="font-size:20px;margin:0">次に買う物</h2>'
            '<button x-onClick="{{nb.go}}" style="min-height:44px;margin:-12px 0;padding:0 4px;font-size:15px;font-weight:600;color:#2E5547">リストを見る</button></div>'
            '<div class="rows" style="background:#FFFFFF;border-radius:20px;padding:0 16px"><sc-for list="{{nb.l}}" as="it" hint-placeholder-count="3">'
            '<button x-onClick="{{it.open}}" style="width:100%;display:flex;align-items:center;gap:12px;padding:12px 0;text-align:left"><span style="flex:1;min-width:0"><span style="display:block;font-size:16px;font-weight:500;line-height:1.4">{{it.n}}</span><span class="num" style="display:block;font-size:14px;color:#3A3A3C;margin-top:2px">{{it.q}}</span></span><span class="by-g">探す</span></button>'
            '</sc-for></div><p class="by-n" style="margin:8px 4px 0">{{nb.note}}</p></sc-if>')
    tpl = one(tpl, h, card + h)
    return js, tpl
