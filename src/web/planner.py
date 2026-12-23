# 予定日から逆算する準備カレンダー（junbi.html）。2026-12-22 作成。
# 時期は既存記事で一次情報を確認済みのもの、または「目安」と明記したもの。
import html

# (開始週, 終了週 or None, 予定日からの日数 or None, 見出し, 説明, リンク, ラベル)
# 週は妊娠週数。day は出生日（予定日で代用）からの日数
ITEMS = [
    (5, 11, None, '妊娠届を出し、ネウボラ面接を受ける', '受診で妊娠がわかったら提出。妊婦本人が行けない日は夫が代理で出せる（面接は本人）。', 'column-ninshin-todoke-otto.html', '手続き'),
    (5, 12, None, '出産する病院を決めて予約する', '人気の病院は早く締切になる。分娩件数・費用・入院日数を比べて決める。時期は目安。', 'hospitals.html', '病院'),
    (8, 16, None, '無痛分娩にするか話し合う', '対応する病院が限られる。東京都の無痛分娩の費用助成の対象施設も確認する。', 'column-mutsu-bunben.html', '病院'),
    (12, 20, None, '職場に伝え、育休の時期を相談する', '伝える時期は夫婦で決める。上司には休む期間と引き継ぎの案を持っていく。時期は目安。', 'column-ikukyu-boss.html', '仕事'),
    (20, 35, None, '両親学級に参加する', '世田谷区の対面講座は開催日に妊娠20〜35週が対象。休日の回もある。', 'column-ryoshin-gakkyu.html', '準備'),
    (28, 34, None, '産後パパ育休を会社に申し出る', '申出は原則、休業開始の2週間前まで。会社によっては1か月前までのこともある。', 'column-papa-ikukyu.html', '仕事'),
    (30, 36, None, 'チャイルドシートとベビー用品をそろえる', '車で退院するならチャイルドシートは出産前に必要（6歳未満は使用義務）。', 'column-babycar-childseat.html', '準備'),
    (34, 37, None, '陣痛から入院までの段取りを決める', '病院への連絡、移動手段、上の子や仕事の連絡先を、紙1枚にまとめて共有する。時期は目安。', 'column-couple-10.html', '準備'),
    (None, None, 13, '出生届を出す', '生まれた日を1日目と数えて14日以内。父が届出人になれる。平日昼なら母子健康手帳の証明まで1回で済む。', 'column-otto-dairi-setagaya.html', '手続き'),
    (None, None, 15, '児童手当を申請する', '出生日の翌日から15日以内に申請すると、申請した月の分から支給される。', 'column-otto-dairi-setagaya.html', '手続き'),
    (None, None, 14, '赤ちゃん訪問の連絡票を出す・医療証を申請する', '連絡票はできるだけ生後2週間以内（オンライン可）。医療証は出生届のあとすみやかに。', 'column-otto-dairi-setagaya.html', '手続き'),
    (None, None, 365, '世田谷区出産費助成（5万円）を申請する', '出産の日から1年以内。郵送か窓口で出せる（電子申請は2026年12月23日時点で停止中）。', 'column-birth-money-setagaya.html', 'お金'),
]

CSS = '''
.pl{max-width:760px;margin:0 auto;padding:28px 20px 72px}
.pl h1{font-family:var(--serif);font-size:clamp(24px,5vw,34px);line-height:1.45;color:var(--matcha-900);margin:8px 0 10px}
.pl .lead{font-size:15px}
.pl-in{margin:24px 0 8px;padding:20px;background:#fff;border:1px solid var(--line,#e3dfd2);border-radius:14px;display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end}
.pl-in label{font-weight:700;font-size:14px;display:block;margin-bottom:6px}
.pl-in input{font:inherit;font-size:17px;padding:10px 12px;border:1px solid #bdb8a8;border-radius:10px;min-width:210px}
.pl-in p{flex-basis:100%;margin:4px 0 0;font-size:12.5px;color:var(--ink-2,#666)}
.pl-now{font-size:14px;margin:10px 0 0;min-height:1.5em;font-weight:700;color:var(--matcha-900)}
.pl-list{list-style:none;margin:28px 0 0;padding:0;position:relative}
.pl-list:before{content:"";position:absolute;left:15px;top:6px;bottom:6px;width:2px;background:#d9d4c4}
.pl-it{position:relative;padding:0 0 22px 46px}
.pl-it:before{content:"";position:absolute;left:8px;top:6px;width:16px;height:16px;border-radius:50%;background:var(--ivory);border:3px solid var(--matcha)}
.pl-it.past:before{background:var(--matcha)}
.pl-it.now:before{background:#e5b93c;border-color:#e5b93c;box-shadow:0 0 0 5px rgba(229,185,60,.25)}
.pl-it.birth:before{border-color:#c9643f;background:#c9643f}
.pl-w{font-size:12.5px;font-weight:700;color:var(--matcha);letter-spacing:.02em}
.pl-d{font-size:15px;font-weight:700;color:var(--ink);margin-left:6px}
.pl-tag{display:inline-block;font-size:11px;padding:1px 8px;border-radius:99px;background:#ece8dc;margin-left:6px;vertical-align:2px}
.pl-it h2{font-size:17px;margin:2px 0 4px;line-height:1.5}
.pl-it p{margin:0;font-size:14px}
.pl-it a{font-size:13.5px}
.pl-note{margin-top:32px;font-size:12.5px;color:var(--ink-2,#666)}
.pl-cta{margin-top:28px;padding:18px 20px;border-radius:14px;background:var(--matcha-900,#2f4a3a);color:#fff}
.pl-cta a{color:#fff;font-weight:700}
'''

JS = r'''<script>
(function(){
var inp=document.getElementById('due'),now=document.getElementById('plnow');
function d2(t){var d=new Date(t);return (d.getMonth()+1)+'/'+d.getDate()+'（'+'日月火水木金土'[d.getDay()]+'）';}
function ymd(t){var d=new Date(t);return d.getFullYear()+'年'+(d.getMonth()+1)+'月'+d.getDate()+'日';}
function run(){
  var v=inp.value,items=document.querySelectorAll('.pl-it');
  if(!/^\d{4}-\d{2}-\d{2}$/.test(v)){items.forEach(function(e){var o=e.querySelector('.pl-d');o.textContent='';e.classList.remove('past','now');});now.textContent='';return;}
  var p=v.split('-'),due=new Date(+p[0],+p[1]-1,+p[2]).getTime(),D=864e5,today=new Date();today.setHours(0,0,0,0);var t=today.getTime();
  var wk=Math.floor((t-(due-280*D))/(7*D)),dd=Math.floor(((t-(due-280*D))%(7*D))/D);
  now.textContent=(t<due-280*D)?'':(t<=due?'今日は妊娠'+wk+'週'+dd+'日（予定日まであと'+Math.round((due-t)/D)+'日）':'予定日から'+Math.round((t-due)/D)+'日たっています');
  items.forEach(function(e){
    var s=e.dataset.s,en=e.dataset.e,day=e.dataset.day,a,b,txt;
    if(day){a=due;b=due+(+day)*D;txt='〜'+(+day>=365?ymd(b):d2(b))+(+day<365?'（予定日に生まれた場合）':'');}
    else if(s==='birth'){a=b=due;txt=ymd(due);}
    else{a=due-(280-7*(+s))*D;b=due-(280-7*(+en+1))*D-D;txt=d2(a)+'〜'+d2(b);}
    e.querySelector('.pl-d').textContent=txt;
    e.classList.toggle('past',t>b);e.classList.toggle('now',t>=a&&t<=b);
  });
}
inp.addEventListener('input',run);inp.addEventListener('change',run);run();
})();
</script>'''


def body():
    lis = []
    def li(cls, data, w, title, desc, href, tag):
        return (f'<li class="pl-it{cls}" {data}><span class="pl-w">{w}</span><span class="pl-d"></span><span class="pl-tag">{tag}</span>'
                f'<h2>{html.escape(title)}</h2><p>{html.escape(desc)}</p><a href="{href}">くわしく読む →</a></li>')
    for s, e, day, t, d, href, tag in ITEMS:
        if day is not None:
            if not any('予定日' in x for x in lis):
                lis.append(li(' birth', 'data-s="birth"', '出産予定日', '出産予定日', '前後2週間は、いつ生まれてもおかしくない時期。ここから夫の手続きが始まる。', 'column-first-week.html', '節目').replace('<a href="column-first-week.html">くわしく読む →</a>', ''))
            w = '生まれた日を含めて14日以内' if day == 13 else f'生後{day}日まで' if day < 365 else '出産から1年以内'
            lis.append(li('', f'data-day="{day}"', w, t, d, href, tag))
        else:
            lis.append(li('', f'data-s="{s}" data-e="{e}"', f'妊娠{s}〜{e}週', t, d, href, tag))
    return f'''<div class="crumbs" style="max-width:760px"><a href="index.html">トップ</a> ／ 予定日から逆算する準備カレンダー</div>
<div class="pl">
<h1>予定日を入れるだけ。<br>出産までにやることカレンダー（世田谷区版）</h1>
<p class="lead">出産予定日を入れると、妊娠届から産後パパ育休の申出、出生届・児童手当の締切まで、やることの時期を日付で出します。世田谷区の制度に合わせていますが、病院選びや育休などの多くは、どこに住んでいても使えます。</p>
<div class="pl-in"><div><label for="due">出産予定日</label><input type="date" id="due" min="2025-01-01" max="2029-12-31"></div>
<p>入力した日付はこの画面の中だけで計算し、どこにも送信・保存しません。</p></div>
<p class="pl-now" id="plnow" aria-live="polite"></p>
<ol class="pl-list">{''.join(lis)}</ol>
<p class="pl-note"><a href="tokyo/setagaya.html">世田谷区の手続きガイド</a>では、町名から担当の窓口と電話番号も調べられます。</p><p class="pl-note">妊娠週数は、出産予定日を妊娠40週0日として逆算しています。「目安」とある時期は一般的なもので、体調や病院、勤め先の規則によって変わります。期限は2026年12月時点の世田谷区・国の案内にもとづきます。手続きの前に、各機関の最新の案内を確認してください。保育園の4月入園は、前年11月上旬が第一次選考の締切で、出生前でも仮申込みができます（<a href="column-hokatsu-setagaya.html">保活の記事</a>）。</p>
<div class="pl-cta">このカレンダーを、夫婦で毎日使える形にしたのが BirthPrep Intelligence です。<br><a href="index.html">サービスを見る →</a></div>
</div>{JS}'''


def planner_page(sub_page):
    title = '出産予定日から逆算する準備カレンダー【世田谷区版】やることと締切が日付でわかる'
    desc = '出産予定日を入れると、妊娠届、病院の予約、両親学級、産後パパ育休の申出、出生届（14日以内）、児童手当（15日以内）、出産費助成まで、やることの時期を日付で表示。世田谷区の制度に対応。'
    return sub_page(title, desc, body(), CSS)
