# 食べもの図鑑（/tabemono）・みんなの声（/minna）・会話ゲーム（/henji）。中身は fun_data.py、絵は fun_icons.py
import html, json
from fun_data import *
from fun_icons import svg
E = html.escape
MOD = '2027-01-02'
VER = '20270102c'
CSS = '''
.fn{max-width:860px}.fn svg{display:block}.fn h2{scroll-margin-top:84px}
.fn .ws h2,.fn>section>h2{border-top:0;padding-top:0}
.fn .n{font-size:14px;color:#465049}
.fc{background:#fff;border-radius:24px;padding:20px;margin:20px 0 0}
#hi .fn .fc>:first-child,#hi .fn .sky>:first-child{margin-top:0!important;padding-top:0}
.fn button{font-family:inherit;color:inherit;cursor:pointer}
.fb{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:52px;padding:0 24px;border:0;border-radius:26px;background:var(--matcha-900);color:#fff!important;font-size:16px;font-weight:700;text-decoration:none!important}
.fb.s{background:#E6E9E4;color:#14231D!important}.fb[disabled]{opacity:.4}
.fn :focus-visible{outline:3px solid #806B3E;outline-offset:2px}
.fl{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 0}
/* 図鑑 */
.fq{position:sticky;top:60px;z-index:6;margin:28px 0 0;padding:10px 0 12px;background:rgba(243,244,241,.96)}
.fq input{width:100%;height:52px;border:0;border-radius:18px;background:#fff;padding:0 18px;font-size:17px;font-family:inherit;color:#14231D}
.fq div{display:flex;gap:8px;margin-top:10px;overflow-x:auto;scrollbar-width:none}.fq div::-webkit-scrollbar{display:none}
.fq button{flex:none;min-height:44px;padding:0 16px;border:0;border-radius:22px;background:#fff;font-size:15px;font-weight:600}.fq button[aria-pressed=true]{background:var(--matcha-900);color:#fff}
.fg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:16px 0 0;padding:0;list-style:none}
.fn .fg li{margin:0;padding:0;position:relative}.fg li::before{content:none!important}
.fg .f{display:flex;flex-direction:column;align-items:center;width:100%;height:100%;min-height:132px;padding:14px 6px 12px;border:0;border-radius:20px;background:#fff;text-align:center}
.fg svg{width:68px;height:68px}.fg .f span{margin-top:6px;font-size:13.5px;font-weight:600;line-height:1.4;word-break:auto-phrase}
.fg .h{position:absolute;right:0;top:0;width:44px;height:44px;border:0;background:none;padding:12px}.fg .h svg,.fd .h svg{width:20px;height:20px;fill:#fff;stroke:#7C8782;stroke-width:1.8}.h[aria-pressed=true] svg{fill:#C9705A!important;stroke:#C9705A!important}
.ck{display:flex;align-items:center;gap:12px;margin:40px 0 0!important}.ck i{flex:none;width:14px;height:14px;border-radius:50%}
.c-ok i,.b-ok{background:#546E30}.c-heat i,.b-heat{background:#C98A2E}.c-amt i,.b-amt{background:#4C7480}.c-no i,.b-no{background:#7B6570}
.fd{width:min(92vw,460px);padding:0;border:0;border-radius:28px;background:#fff;color:#14231D}.fd::backdrop{background:rgba(20,35,29,.45)}
.fd>div{padding:22px 22px 24px}.fd .big svg{display:block;width:120px;height:120px;margin:0 auto}.fd h3{margin:8px 0 0!important;font-size:23px!important;text-align:center}
.fd .t{display:table;margin:10px auto 0;padding:5px 16px;border-radius:16px;color:#fff;font-size:14px;font-weight:700}.b-heat{background:#8F5F14}.fd dl{margin:18px 0 0}.fd dt{font-size:13.5px;font-weight:700;color:#465049}.fd dd{margin:2px 0 14px;font-size:16px;line-height:1.75}.fd .r{font-size:12.5px;line-height:1.6;color:#465049}
.fx{position:fixed;left:12px;right:12px;bottom:calc(92px + env(safe-area-inset-bottom));z-index:20;max-width:480px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 10px 10px 20px;border-radius:30px;background:var(--matcha-900);color:#fff;font-size:15px;font-weight:700;box-shadow:0 8px 28px rgba(20,35,29,.28)}.fx button{min-height:44px;padding:0 18px;border:0;border-radius:22px;background:#fff;color:#14231D!important;font-weight:700;font-size:15px}
@media(min-width:901px){.fx{bottom:24px}}
.fn [hidden],.fx[hidden]{display:none!important}
.got{background:#E4ECDF}.got ul,.pick{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:8px}.fn .got li,.fn .pick li{margin:0;padding:0}.got li::before,.pick li::before{content:none!important}
.got label{display:grid;grid-template-columns:28px 52px 1fr;align-items:center;gap:10px;padding:10px 14px;border-radius:18px;background:#fff;font-size:16px;font-weight:600}.got label svg{width:52px;height:52px}.got small{display:block;font-size:13px;font-weight:400;color:#465049}.got input{width:24px;height:24px;accent-color:#1F3A2E}.got input:checked~span{text-decoration:line-through;opacity:.55}
.qz .op,.pr .op,.vt .op,.tk2 .op{display:grid;gap:10px;margin:16px 0 0}.fn .op button{position:relative;display:flex;align-items:center;gap:12px;width:100%;min-height:56px;padding:10px 18px;border:0;border-radius:18px;background:#F0F2EE;text-align:left;font-size:16px;font-weight:600;line-height:1.5;overflow:hidden}
.fn .op button[aria-pressed=true]{box-shadow:inset 0 0 0 3px var(--matcha)}.qz .op .y{background:#DCE7D0}.qz .op .x{opacity:.6}
.qz .big svg{width:84px;height:84px}.qz h3,.vt h3,.pr h3{margin:0!important;font-size:19px!important;line-height:1.55}
.cf .op{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:16px 0 0}.cf .op button{flex-direction:column;text-align:center;gap:4px;min-height:118px;justify-content:center;font-size:14.5px}.cf svg{width:52px;height:52px}.cf .m{position:relative;height:26px;margin:44px 0 0;border-radius:13px;background:#E6E9E4}.cf .m i{display:block;height:100%;width:0;border-radius:13px;background:#8A6A45;transition:width .5s}.cf .m b{position:absolute;top:-28px;transform:translateX(-50%);font-size:12.5px;white-space:nowrap}.cf .m b::after{content:"";position:absolute;left:50%;top:22px;height:38px;border-left:2px solid #14231D}.cf .v{margin:22px 0 0!important;font-size:17px}
.al{margin:20px 0 0}.al summary{padding:14px 0;font-weight:700;cursor:pointer}.al table{width:100%;border-collapse:collapse;font-size:14.5px;line-height:1.7}.al th,.al td{padding:12px 8px 12px 0;border-top:1px solid #E1E5E0;text-align:left;vertical-align:top}.al th{width:27%;font-weight:700}
/* みんなの声 */
.sky{position:relative;overflow:hidden;padding:22px 20px 20px;border-radius:28px;background:linear-gradient(#CFDCD3,#F1F3EC)}.sky .pl{position:relative;height:210px;margin:10px 0 0}.sky .pl svg{position:absolute;width:42px;height:42px;animation:fl 6s ease-in-out infinite alternate}@keyframes fl{to{transform:translateY(-9px)}}
@media(prefers-reduced-motion:reduce){.sky .pl svg{animation:none}.cf .m i,.vt .op i{transition:none!important}}
.sky .w{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.sky .w button{display:flex;flex-direction:column;align-items:center;min-height:100px;padding:10px 4px;border:0;border-radius:18px;background:#fff;font-size:14px;font-weight:700}.sky .w svg{width:46px;height:46px}.sky .w button[aria-pressed=true]{box-shadow:inset 0 0 0 3px var(--matcha)}.sky .w small{font-weight:600;color:#465049;min-height:20px}
.vt .op button i{position:absolute;left:0;top:0;bottom:0;width:0;background:#D3DFC8;transition:width .7s}.vt .op button>*{position:relative}.vt .op button i{position:absolute}.vt .op svg{flex:none;width:38px;height:38px}.vt .op em{margin-left:auto;font-style:normal;font-size:14px;white-space:nowrap}.vt .op button:disabled{cursor:default;color:#14231D}
.vt .op button[aria-pressed=true]::after{content:"";position:absolute;inset:0;border:3px solid var(--matcha);border-radius:18px;pointer-events:none}.vt .ft1{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin:14px 0 0;font-size:14px;color:#465049}.vt .ft1 button{min-height:44px;padding:0 18px;border:0;border-radius:22px;background:#E6E9E4;font-size:14.5px;font-weight:700}.vt .ft1 .go{background:var(--matcha-900);color:#fff}
.live{display:inline-flex;align-items:center;gap:8px;font-size:14px;font-weight:700}.live::before{content:"";width:9px;height:9px;border-radius:50%;background:#C9705A}
.wk{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px;min-height:220px;padding:22px 12px}.wk a{display:flex;flex-direction:column;align-items:center;justify-content:center;border-radius:50%;background:#DCE5CF;color:#14231D!important;font-weight:700;line-height:1.3;text-align:center;text-decoration:none!important}.wk a.up{background:#E9C88B}.wk a span{max-width:82%;word-break:break-all}.wk a small{font-size:11.5px;font-weight:600}
.xc{display:grid;gap:12px;margin:16px 0 0}.xc p{display:grid;grid-template-columns:1fr auto;gap:2px 10px;margin:0!important;font-size:15px!important;font-weight:600}.xc em{font-style:normal}.xc span{grid-column:1/3;display:flex;align-items:flex-end;gap:3px;height:44px}.xc span i{flex:1;min-height:3px;border-radius:3px 3px 0 0;background:#8FA768}
.sn{display:grid;gap:10px;margin:16px 0 0}.sn div{padding:16px 18px;border-radius:20px;background:#fff}.sn b{display:block;font-size:16px}.sn p{display:flex;gap:8px;margin:10px 0 0!important}.sn a{flex:1;display:flex;align-items:center;justify-content:center;min-height:46px;border-radius:23px;background:#E6E9E4;color:#14231D!important;font-size:14.5px;font-weight:700;text-decoration:none!important}
.ms{text-align:center}.ms .pp1{display:grid;place-items:center;min-height:132px;margin:16px 0;padding:18px;border-radius:20px;background:#F0F2EE;font-size:20px;font-weight:700;line-height:1.6;word-break:auto-phrase}
.pr .both{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:16px 0 0}.pr .both div{padding:16px 12px;border-radius:18px;background:#DCE5CF;text-align:center;font-weight:700}.pr .both small{display:block;font-size:13px;font-weight:600;color:#465049}
.art .smp{margin:16px 0 0;padding:12px 16px!important;border-radius:16px;background:#F4E4C2;font-size:14.5px;font-weight:700}
/* 会話 */
.fn .tb{margin-top:18px}.tk2{max-width:560px;margin:20px auto 0;padding:18px 16px 22px;border-radius:30px;background:#DDE5DC}.tk2 .hd{display:flex;justify-content:space-between;font-size:13.5px;font-weight:700;color:#37453D}.tk2 .lg{display:grid;gap:12px;min-height:220px;align-content:start;padding:16px 0}.tk2 .bb1{max-width:84%;padding:12px 16px;border-radius:20px;background:#fff;font-size:16px;line-height:1.65}.tk2 .bb1.me{justify-self:end;background:#BFD3A6}.tk2 .wh{justify-self:center;padding:4px 14px;border-radius:14px;background:#C4D0C3;font-size:13px;font-weight:700}.tk2 .memo{padding:14px 16px;border-radius:18px;background:#1F3A2E;color:#fff;font-size:15px;line-height:1.75}.tk2 .op{margin:0}.tk2 .op button{background:#fff}.tk2 .sk{display:block;min-height:44px;margin:10px auto 0;padding:0 16px;border:0;background:none;font-size:14px;text-decoration:underline}.tk2 .fin{padding:22px 18px;border-radius:22px;background:#fff;text-align:center}.tk2 .fin h3{margin:0!important;font-size:25px!important}.tk2 .fin p{text-align:left}
/* 入口 */
.fe{display:grid;gap:12px;margin:18px 0 0}@media(min-width:760px){.fe{grid-template-columns:repeat(3,1fr)}.fg{grid-template-columns:repeat(5,minmax(0,1fr))}.sn{grid-template-columns:1fr 1fr}.cf .op{grid-template-columns:repeat(4,1fr)}.sky .w{grid-template-columns:repeat(6,1fr)}.qz .op,.pr .op{grid-template-columns:1fr}.vt .op{grid-template-columns:1fr 1fr}}
.fe a{display:flex;align-items:center;gap:14px;padding:18px;border-radius:24px;background:#fff;color:#14231D!important;text-decoration:none!important}.fe svg{flex:none;width:64px;height:64px}.fe b{display:block;font-size:17px;line-height:1.45}.fe span span{display:block;margin-top:3px;font-size:13.5px;line-height:1.6;color:#465049}
'''
HEART = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5C5 15.5 2.5 11.800 2.500 8.400A5 5 0 0 1 12 6.200A5 5 0 0 1 21.500 8.400C21.500 11.800 19 15.500 12 20.500z"/></svg>'
ENTRY = [('tabemono', 'onigiri', '妊娠中の食べもの図鑑', '44品を、絵でさっと確認。買い物リストも送れます'), ('minna', 'w2', 'みんなの声', '今日の気分や、つわりで食べられた物をワンタップで'), ('henji', 'dots', 'なんて返す？', '妻からの一言に答える、2分の会話ゲーム')]
def entries(skip=None): return '<div class="fe">' + ''.join(f'<a href="{s}.html">{svg(i)}<span><b>{t}</b><span>{d}</span></span></a>' for s, i, t, d in ENTRY if s != skip) + '</div>'
def band():
    return f'<section class="fband" id="fun"><div class="wrap"><h2 class="sec-title"><span class="nb">ひと息つくページ</span></h2><p class="sec-lead">調べものの合間に。夫婦で送り合って楽しめます。</p>{entries()}</div></section>'
BAND_CSS = '.fband{padding:56px 0;background:#E9EDE4}.fe{display:grid;gap:12px;margin:18px 0 0}@media(min-width:760px){.fe{grid-template-columns:repeat(3,1fr)}}.fe a{display:flex;align-items:center;gap:14px;padding:18px;border-radius:24px;background:#fff;color:#14231D;text-decoration:none}.fe svg{flex:none;width:64px;height:64px}.fe b{display:block;font-size:17px;line-height:1.45}.fe span span{display:block;margin-top:3px;font-size:13.5px;line-height:1.6;color:#465049}'
def js(name, data): return f'<script type="application/json" id="fd">{json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}</script><script src="/js/{name}.js?v={VER}" defer></script>'
def head(slug, h1, h2, lead): return f'<div class="crumbs"><a href="index.html">トップ</a> ／ <b>{h1}</b></div><article class="art wd ws fn"><h1>{h1}<br>{h2}</h1><p class="ameta"><time datetime="{MOD}">{MOD.replace("-", ".")}</time> 更新 ・ BPI編集部</p><p class="lead">{lead}</p>'
def faq(slug): return '<section class="afaq"><h2 id="faq">よくある質問</h2>' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ[slug]) + '</section>'

def tabemono():
    N = {k: n for k, n, _ in CAT}
    def grid(k): return f'<h2 class="ck c-{k}" id="{k}"><i></i>{N[k]}</h2><p class="n">{dict((a, c) for a, _, c in CAT)[k]}</p><ul class="fg" data-c="{k}">' + ''.join(f'<li data-i="{f[0]}"><button type="button" class="f" aria-haspopup="dialog">{svg(f[0])}<span>{E(f[1])}</span></button>' + ('' if k == 'no' else f'<button type="button" class="h" aria-pressed="false" aria-label="{E(f[1])}を買い物リストに入れる">{HEART}</button>') + '</li>' for f in FOODS if f[2] == k) + '</ul>'
    def table(k): return f'<h3>{N[k]}</h3><table><tbody>' + ''.join(f'<tr><th scope="row">{E(f[1])}</th><td>{E(f[3])}{E(f[4])}{E(f[5])}</td></tr>' for f in FOODS if f[2] == k) + '</tbody></table>'
    data = dict(f={f[0]: dict(n=f[1], c=f[2], w=f[3], h=f[4], a=f[5], r=[html.unescape(SRC[x][0]) for x in f[6]], k=f[7]) for f in FOODS}, c=N, q=QUIZ)
    cups = [('coffee', 'コーヒー', 120), ('kocha', '紅茶', 60), ('ryokucha', '緑茶（煎茶）', 40), ('mugicha', '麦茶', 0)]
    return head('tabemono', '妊娠中の食べもの図鑑', '代表的な44品を、絵で確認', f'妊娠中は、ほとんどの物をいつもどおり食べられます。気をつけるのは「生のまま」「量」「お酒」の3つです。絵を押すと、理由と食べ方が出ます。ハートを付けると買い物リストになり、そのまま夫に送れます。') + f'''
<section class="fc got" id="got" hidden><h2>届いた買い物リスト</h2><p id="got-m"></p><ul id="got-l"></ul><p class="n">印を付けながら買えます。棚の前で迷ったら、下の図鑑で確かめられます。</p></section>
<div class="fw"><div class="fq"><input type="search" id="fq" placeholder="例：コーヒー、卵、納豆" aria-label="食べものを探す"><div role="toolbar" aria-label="分類"><button type="button" aria-pressed="true" data-c="all">すべて</button>{''.join(f'<button type="button" aria-pressed="false" data-c="{k}">{n}</button>' for k, n, _ in CAT)}</div></div>
<p id="fq-n" class="n" aria-live="polite" hidden></p>
{''.join(grid(k) for k, _, _ in CAT)}</div>
<p>ここに載っていない物でも、生の魚介や肉、生ハムのように火を通していない物は、妊娠中は避けてください。迷う物は食べずに、産院で確かめるのが確実です。</p>
<h2 id="quiz">今日のクイズ</h2><div class="fc qz" id="qz"><p class="n">読み込み中です。</p></div>
<h2 id="caffeine">今日のカフェイン、いま何mg？</h2><p>飲んだ分だけ押してください。1杯200mLで計算します。</p>
<div class="fc cf" id="cf"><div class="op">{''.join(f'<button type="button" data-m="{m}">{svg(i)}<span>{n}</span><small>{m}mg</small></button>' for i, n, m in cups)}</div><div class="m"><i></i><b style="left:50%">200mg</b><b style="left:75%">300mg</b></div><p class="v" aria-live="polite">まだ0mgです。</p><p class="n">200mgは欧州食品安全機関、300mgは世界保健機関とカナダ保健省が示す、妊娠中の1日の目安です。量は商品や淹れ方で変わります。エナジードリンクやココアなど、ここにない物にも入っています。</p><button type="button" class="fb s" data-z>0に戻す</button></div>
<h2 id="eaten">もう食べてしまったときは</h2><p>自分も相手も責めないでください。発熱、腹痛、下痢、嘔吐があるときや、生肉などを食べて心配なときは、食べた物と日時をメモして、かかりつけの産院に電話で相談してください。</p>
<p>持病や食物アレルギーがある方、食事の指導を受けている方は、主治医の指示を優先してください。この図鑑は公的な資料をもとに編集部がまとめたもので、医師の監修は受けていません。</p>
<h2 id="list">44品の一覧</h2><details class="al"><summary>文字の一覧で見る</summary>{''.join(table(k) for k, _, _ in CAT)}</details>
{faq('tabemono')}
<section class="arefs"><h2 id="src">参考にした資料</h2><ul>{''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n, u in SRC.values())}</ul><p class="n">2027年1月2日に確認しました。</p></section>
<h2 id="more">次はこちら</h2>{entries('tabemono')}</article>
<div class="fx" id="fx" hidden><span id="fx-n"></span><button type="button">リストを送る</button></div>
<dialog class="fd" id="fd1" aria-label="食べものの説明"><div></div></dialog>
<dialog class="fd" id="fd2" aria-labelledby="fd2h"><div><h3 id="fd2h">買い物リスト</h3><ul class="pick" id="pk"></ul><p class="n" style="margin:16px 0 6px">ひとこと添える</p><div class="fl" id="memo">{''.join(f'<button type="button" class="fb s" aria-pressed="false" data-m="{i}">{t}</button>' for i, t in enumerate(MEMO))}</div><div class="fl"><button type="button" class="fb" data-s="share">送る</button><button type="button" class="fb s" data-s="copy">文をコピー</button><button type="button" class="fb s" data-s="x">閉じる</button></div><p class="n" id="fd2m" aria-live="polite"></p></div></dialog>''' + js('tabemono', dict(data, m=MEMO))
MEMO = ['冷たい物がいい', '温かい物がいい', 'においの少ない物がいい', '量は少なめで', '急がなくていいよ']

def minna():
    sky = VOTES[0]
    vs = ''.join(f'<section class="fc vt" data-q="{q}" data-m="{m}"><h3>{t}</h3>' + (f'<p class="n">{s}</p>' if s else '') + f'<div class="op">' + ''.join(f'<button type="button" aria-pressed="false" data-o="{o}"><i></i>{svg(ic) if ic else ""}<span>{x}</span><em></em></button>' for o, x, ic in ops) + f'</div><div class="ft1"><span data-t aria-live="polite">投票受付中</span><span>' + ('<button type="button" class="go" data-go disabled>これで投票</button> ' if m else '') + '<button type="button" data-see>答えずに結果を見る</button></span></div></section>' for q, t, s, m, ops in VOTES[1:])
    sns = ''.join(f'<div><b>{t}</b><p><a href="https://x.com/search?q={__import__("urllib.parse").parse.quote(x)}&amp;f=live" target="_blank" rel="noopener nofollow" data-n="x">Xで見る</a><a href="https://www.threads.com/search?q={__import__("urllib.parse").parse.quote(th)}&amp;filter=recent" target="_blank" rel="noopener nofollow" data-n="threads">Threadsで見る</a></p></div>' for t, x, th in SNS)
    return head('minna', 'みんなの声', '妊娠中の今日を、ワンタップで', '今日の気分、つわりの時期に食べられた物、言われてうれしかった一言。押すとその場で数が増えて、みんなの答えが見えます。登録も名前も要りません。') + f'''
<p class="smp" id="smp" hidden>確認用の画面です。数字は見本で、公開したときは0票から始まります。</p>
<section class="sky" id="sky" data-q="{sky[0]}" style="margin-top:24px"><h2 style="margin:0">いまの空もよう</h2><p class="n" style="margin:4px 0 0">{sky[1]}</p><div class="pl" aria-hidden="true"></div><p class="live" data-t aria-live="polite">投票受付中</p><div class="w">{''.join(f'<button type="button" aria-pressed="false" data-o="{o}">{svg(ic)}<span>{x}</span><small></small></button>' for o, x, ic in sky[4])}</div></section>
<h2 id="pair">せーので答える、今日の一問</h2><p>先に答えてリンクを送ると、相手が答えたときに、2人の答えが並びます。正解も点数もありません。</p><section class="fc pr" id="pr"><p class="n">読み込み中です。</p></section>
<h2 id="votes">みんなの答え</h2><p>答えると、結果が開きます。答えずに見るだけでも大丈夫です。</p>{vs}
<h2 id="words">いま読まれている言葉</h2><p>日本語版のWikipediaで、この7日間に読まれた妊娠・出産の項目です。丸が大きいほど、よく読まれています。黄色は、前の7日間より増えた言葉です。</p><section class="fc"><div class="wk" id="wk"><p class="n">読み込み中です。</p></div><p class="n" id="wk-n"></p></section>
<section id="xs" hidden><h2 id="xcount">Xでいま増えている話題</h2><p>言葉ごとの、1日の投稿の数です。投稿の文章や、書いた人の情報は集めていません。</p><div class="fc"><div class="xc" id="xc"></div><p class="n" id="xc-n"></p></div></section>
<h2 id="mission">今日の夫ミッション</h2><section class="fc ms" id="ms"><p class="n">引くと、今日できる小さなことが1つ出ます。引き直しは自由です。</p><div class="pp1" aria-live="polite">何が出るかは、お楽しみ</div><button type="button" class="fb">くじを引く</button></section>
<h2 id="sns">SNSの今をのぞく</h2><p>押すと、XやThreadsの新しい投稿が開きます。ログインしていないと、見られる投稿が少ないことがあります。個人の体験や広告も混ざります。つらい話が目に入ることもあるので、しんどい日は閉じて、休んでください。</p><div class="sn">{sns}</div>
{faq('minna')}
<h2 id="more">次はこちら</h2>{entries('minna')}</article>''' + js('minna', dict(v={v[0]: [[o[0], o[1]] for o in v[4]] for v in VOTES}, p=PAIR, m=MISSION))

def henji():
    return head('henji', '妻からの一言、なんて返す？', '2分でできる会話ゲーム', '妊娠中の妻から届いた一言に、3つの返事から選んで答えます。点数はつきません。8つの場面が終わると、あなたの返し方のタイプが分かります。') + f'''
<section class="tk2" id="tk2"><p style="text-align:center">読み込み中です。</p></section>
<h2 id="hint">返事に迷ったときの、3つの型</h2><p>場面はすべて編集部が作ったものです。正解は家庭ごとに違いますが、迷ったときは次の3つが使えます。</p>
<table class="tb"><thead><tr><th>型</th><th>言い方の例</th><th>向いている場面</th></tr></thead><tbody><tr><td>先に動く</td><td>「洗濯は回しておく」</td><td>疲れている、時間がない</td></tr><tr><td>まず聞く</td><td>「全部話して」</td><td>いやなことがあった</td></tr><tr><td>たずねる</td><td>「うどんと、おにぎりならどっち？」</td><td>決めることが多い</td></tr></tbody></table>
<p>つわりの時期の動き方は、<a href="column-tsuwari.html">つわりの時期に夫ができること</a>で紹介しています。</p>
<h2 id="more">次はこちら</h2>{entries('henji')}</article>''' + js('henji', dict(t=TALK, y=TYPE))
PAGES = [('tabemono', '妊娠中の食べもの図鑑', tabemono), ('minna', 'みんなの声', minna), ('henji', '妻からの一言、なんて返す？', henji)]
