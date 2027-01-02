(function(){
var D=document,$=function(s,r){return (r||D).querySelector(s)},A=function(s,r){return [].slice.call((r||D).querySelectorAll(s))};
var J=JSON.parse($('#fd').textContent),F=J.f,K='bpi-tabemono',pick=[],memo=null;
function ev(n,p){try{window.gtag&&gtag('event',n,p||{})}catch(e){}}
function el(t,c,x){var e=D.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function icon(i){return $('.fg li[data-i="'+i+'"] svg').cloneNode(true)}
function valid(a){return a.filter(function(i,n){return F.hasOwnProperty(i)&&F[i].c!=='no'&&a.indexOf(i)===n}).slice(0,30)}
function norm(s){return s.normalize('NFKC').toLowerCase().replace(/[\u30a1-\u30f6]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-96)}).replace(/\s+/g,'')}
try{pick=valid(JSON.parse(localStorage.getItem(K)||'[]'))}catch(e){}
function save(){try{localStorage.setItem(K,JSON.stringify(pick))}catch(e){}
  A('.fg li').forEach(function(l){var h=$('.h',l);if(h)h.setAttribute('aria-pressed',pick.indexOf(l.dataset.i)>-1)});
  $('#fx').hidden=!pick.length;$('#fx-n').textContent='買い物リスト '+pick.length+'品'}
function toggle(i){var n=pick.indexOf(i);if(n>-1)pick.splice(n,1);else{if(pick.length>=30)return;pick.push(i);ev('food_pick',{food:i})}save()}
/* 説明 */
var d1=$('#fd1');
function open(i){var f=F[i],b=d1.firstElementChild;b.textContent='';var g=el('div','big');g.appendChild(icon(i));b.appendChild(g);b.appendChild(el('h3','',f.n));b.appendChild(el('span','t b-'+f.c,J.c[f.c]));
  var l=el('dl');[['理由',f.w],['食べ方・選び方',f.h],['覚えておくと楽',f.a]].forEach(function(x){l.appendChild(el('dt','',x[0]));l.appendChild(el('dd','',x[1]))});b.appendChild(l);b.appendChild(el('p','r','もとにした資料：'+f.r.join('、')));
  var r=el('div','fl');if(f.c!=='no'){var h=el('button','fb');h.type='button';var t=function(){h.textContent=pick.indexOf(i)>-1?'リストから外す':'買い物リストに入れる'};t();h.onclick=function(){toggle(i);t()};r.appendChild(h)}
  var c=el('button','fb s','閉じる');c.type='button';c.onclick=function(){d1.close()};r.appendChild(c);b.appendChild(r);d1.showModal();d1.scrollTop=0;ev('food_open',{food:i})}
A('.fg li').forEach(function(l){$('.f',l).addEventListener('click',function(){open(l.dataset.i)});var h=$('.h',l);if(h)h.addEventListener('click',function(){toggle(l.dataset.i)})});
A('dialog').forEach(function(d){d.addEventListener('click',function(e){if(e.target===d)d.close()})});
/* 探す・分類 */
var q=$('#fq'),cat='all',tm;
function filter(){var w=norm(q.value),n=0;A('.fg').forEach(function(u){var s=0;A('li',u).forEach(function(l){var f=F[l.dataset.i],ok=(cat==='all'||f.c===cat)&&(!w||norm(f.n+' '+f.k).indexOf(w)>-1);l.hidden=!ok;if(ok)s++});n+=s;u.hidden=!s;$('#'+u.dataset.c).hidden=!s;$('#'+u.dataset.c).nextElementSibling.hidden=!s});
  var m=$('#fq-n');m.hidden=!w;m.textContent=n?n+'品が見つかりました。':'この図鑑では扱っていません。生の魚や肉など、火を通していない物は避けてください。迷う物は食べずに、産院で確かめてください。';clearTimeout(tm);if(w)tm=setTimeout(function(){ev('food_search',{found:n})},1500)}
q.addEventListener('input',filter);
A('.fq button').forEach(function(b){b.addEventListener('click',function(){cat=b.dataset.c;A('.fq button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});filter()})});
/* 買い物リストを送る */
var d2=$('#fd2');
function text(){return '今日、食べられそうなもの\n'+pick.map(function(i){return '・'+F[i].n+(F[i].c==='heat'?'（中まで火を通して）':F[i].c==='amt'?'（'+F[i].h.split('。')[0]+'）':'')}).join('\n')+(memo!=null?'\n'+J.m[memo]:'')}
function url(){return location.origin+'/tabemono?l='+pick.join('.')+(memo!=null?'&m='+memo:'')+'#got'}
function list(){var u=$('#pk');u.textContent='';pick.forEach(function(i){var l=el('li');var b=el('button','fb s',F[i].n+' を外す');b.type='button';b.style.width='100%';b.onclick=function(){toggle(i);if(pick.length)list();else d2.close()};l.appendChild(b);u.appendChild(l)})}
$('#fx button').onclick=function(){list();$('#fd2m').textContent='';d2.showModal()};
A('#memo button').forEach(function(b){b.onclick=function(){memo=memo===+b.dataset.m?null:+b.dataset.m;A('#memo button').forEach(function(x){var on=+x.dataset.m===memo;x.setAttribute('aria-pressed',on);x.style.boxShadow=on?'inset 0 0 0 3px #2F5D45':''})}});
function copy(t){return navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(t):Promise.reject()}
function copied(){copy(text()+'\n'+url()).then(function(){$('#fd2m').textContent='コピーしました。LINEなどに貼り付けて送れます。'},function(){$('#fd2m').textContent='コピーできませんでした。画面の写真を撮って送ってください。'})}
A('#fd2 [data-s]').forEach(function(b){b.onclick=function(){var k=b.dataset.s;if(k==='x')return d2.close();ev('food_list_send',{items:pick.length,method:k});
  if(k==='share'&&navigator.share)navigator.share({title:'買い物リスト',text:text(),url:url()}).catch(function(e){if(e&&e.name!=='AbortError')copied()});else copied()}});
/* 届いたリスト */
var P=new URLSearchParams(location.search),got=valid((P.get('l')||'').split('.'));
if(got.length){var g=$('#got');g.hidden=false;var mm=J.m[P.get('m')];$('#got-m').textContent=(P.get('m')!==null&&mm)?'「'+mm+'」':'これなら食べられそう、というものです。';
  got.forEach(function(i){var l=el('li'),b=el('label'),c=el('input');c.type='checkbox';b.appendChild(c);b.appendChild(icon(i));var s=el('span','',F[i].n);if(F[i].c==='heat')s.appendChild(el('small','','中まで火を通してから'));if(F[i].c==='amt')s.appendChild(el('small','',F[i].h));b.appendChild(s);l.appendChild(b);$('#got-l').appendChild(l)});ev('food_list_open',{items:got.length});setTimeout(function(){g.scrollIntoView({block:'start'});scrollBy(0,-80)},200)}
/* 今日のクイズ（日本時間の日付で決まる） */
var day=Math.floor((Date.now()+324e5)/864e5),qi=day%J.q.length;
function quiz(n){var x=J.q[n],b=$('#qz');b.textContent='';var g=el('div','big');g.appendChild(icon(x[4]));b.appendChild(g);b.appendChild(el('h3','',x[0]));var o=el('div','op');
  x[1].forEach(function(t,k){var u=el('button','',t);u.type='button';u.onclick=function(){A('button',o).forEach(function(z,m){z.disabled=true;z.classList.add(m===x[2]?'y':'x')});var r=el('p','',(k===x[2]?'そのとおり。':'答えは「'+x[1][x[2]]+'」。')+x[3]);r.setAttribute('aria-live','polite');b.appendChild(r);var l=el('div','fl'),m1=el('button','fb s','図鑑で見る'),m2=el('button','fb','もう1問');m1.type=m2.type='button';m1.onclick=function(){open(x[4])};m2.onclick=function(){quiz((n+1)%J.q.length)};l.appendChild(m1);l.appendChild(m2);b.appendChild(l);ev('food_quiz',{correct:k===x[2]?1:0})};o.appendChild(u)});b.appendChild(o)}
quiz(qi);
/* カフェイン */
var mg=0,cf=$('#cf');function caf(){$('.m i',cf).style.width=Math.min(100,mg/4)+'%';$('.v',cf).textContent=mg===0?'まだ0mgです。':'入力した分の合計は、約'+mg+'mg。'+(mg<=200?'どちらの目安も、まだ超えていません。':mg<=300?'200mgを超えました。次の1杯は、麦茶かデカフェに。':'300mgを超えました。今日はここまでにして、麦茶に替えましょう。')}
A('[data-m]',cf).forEach(function(b){b.onclick=function(){mg=Math.min(2000,mg+ +b.dataset.m);caf();if(b.dataset.m==='0'&&!mg)$('.v',cf).textContent='麦茶は0mg。何杯でも増えません。'}});$('[data-z]',cf).onclick=function(){mg=0;caf()};
save();
})();
