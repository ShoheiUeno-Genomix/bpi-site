(function(){
var D=document,$=function(s,r){return (r||D).querySelector(s)},A=function(s,r){return [].slice.call((r||D).querySelectorAll(s))};
var J=JSON.parse($('#fd').textContent),K='bpi-minna',S={},R=null,seen={};
function ev(n,p){try{window.gtag&&gtag('event',n,p||{})}catch(e){}}
function el(t,c,x){var e=D.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
var day=Math.floor((Date.now()+324e5)/864e5);
try{S=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
function save(){try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}}
function done(q){var s=S[q];return !!s&&(q!=='kibun'||s.d===day)}   /* 気分だけは1日1回答えられる */
function num(n){return n.toLocaleString('ja-JP')}
function say(c,voters){var h=c.id==='sky'?'今日は':'これまでに';return !R?'いまは集計を読み込めません':voters===0?'投票受付中。最初の1票をどうぞ':h+num(voters)+'人が回答'+(voters<10?'。投票受付中':'')}
/* 空もよう：1つの絵が1票。多くなったら割合で40個まで */
function rnd(n){var x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)}
function sky(){var k=$('#sky'),v=R&&R.votes.kibun||{},o=J.v.kibun,t=o.reduce(function(s,x){return s+(v[x[0]]||0)},0),p=$('.pl',k),n=Math.min(40,t),list=[];
  $('[data-t]',k).textContent=say(k,t);
  if(t)o.forEach(function(x){var c=t<=40?(v[x[0]]||0):Math.round((v[x[0]]||0)/t*40);while(c-->0)list.push(x[0])});
  var w=p.clientWidth||320,cols=Math.max(5,Math.floor(w/48)),rows=Math.ceil(40/cols);
  if(p.dataset.k!==list.join('')){p.dataset.k=list.join('');p.textContent='';var cells=[];for(var i=0;i<cols*rows;i++)cells.push(i);cells.sort(function(a,b){return rnd(a+3)-rnd(b+3)});
    list.slice(0,cells.length).forEach(function(a,i){var s=$('.w [data-o="'+a+'"] svg',k).cloneNode(true),c=cells[i];s.style.left=((c%cols)+.5)/cols*100+'%';s.style.marginLeft='-21px';s.style.top=Math.floor(c/cols)/rows*100+rnd(i)*3+'%';s.style.animationDelay=-rnd(i+9)*6+'s';p.appendChild(s)})}
  A('.w button',k).forEach(function(b){var c=v[b.dataset.o]||0;$('small',b).textContent=t?num(c)+'票':'';b.setAttribute('aria-pressed',!!(done('kibun')&&S.kibun.o===b.dataset.o))})}
function vote(c){var q=c.dataset.q,v=R&&R.votes[q]||{},open=done(q)||seen[q],who=R&&R.people&&R.people[q]||0,sum=J.v[q].reduce(function(s,x){return s+(v[x[0]]||0)},0);
  $('[data-t]',c).textContent=say(c,who);
  var mx=Math.max.apply(null,J.v[q].map(function(x){return v[x[0]]||0}));
  A('.op button',c).forEach(function(b){var n=v[b.dataset.o]||0,e=$('em',b),i=$('i',b);b.disabled=open;if(open){e.textContent=who<10?num(n)+'票':who<50?num(n)+'票':Math.round(n/who*100)+'%（'+num(n)+'票）';i.style.width=who>=10&&mx?n/mx*100+'%':'0'}if(done(q))b.setAttribute('aria-pressed',(S[q].o||'').split(',').indexOf(b.dataset.o)>-1)});
  var s=$('[data-see]',c),g=$('[data-go]',c);s.hidden=done(q);s.textContent=seen[q]?'投票に戻る':'答えずに結果を見る';if(g)g.hidden=open;if(!open)A('.op button',c).forEach(function(b){$('em',b).textContent='';$('i',b).style.width='0'})}
function draw(){sky();A('.vt').forEach(vote);if(R){$('#smp').hidden=!R.demo;words();xcount()}}
function send(q,o){S[q]={o:o.join(','),d:day};save();
  if(R){R.votes[q]=R.votes[q]||{};o.forEach(function(x){R.votes[q][x]=(R.votes[q][x]||0)+1});R.people=R.people||{};R.people[q]=(R.people[q]||0)+1}draw();ev('minna_vote',{question:q});
  fetch('/api/voice',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({q:q,o:o})}).then(function(r){if(!r.ok)throw r.status}).catch(function(){delete S[q];save();load().then(function(){var t=$('[data-q="'+q+'"] [data-t]');if(t)t.textContent='投票を送れませんでした。少し待って、もう一度押してください。'})})}
A('#sky .w button').forEach(function(b){b.onclick=function(){if(done('kibun')){$('#sky [data-t]').textContent='今日の分は答え済みです。また明日、教えてください。';return}send('kibun',[b.dataset.o])}});
A('.vt').forEach(function(c){var q=c.dataset.q,multi=c.dataset.m==='1',sel=[];
  A('.op button',c).forEach(function(b){b.onclick=function(){if(done(q)||seen[q])return;if(!multi)return send(q,[b.dataset.o]);var k=sel.indexOf(b.dataset.o);if(k>-1)sel.splice(k,1);else sel.push(b.dataset.o);b.setAttribute('aria-pressed',k<0);$('[data-go]',c).disabled=!sel.length}});
  var g=$('[data-go]',c);if(g)g.onclick=function(){if(sel.length)send(q,sel)};
  $('[data-see]',c).onclick=function(){seen[q]=!seen[q];vote(c)}});
function load(){return fetch('/api/voice',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){R=j;draw()}).catch(function(){if(!R){draw();$('#wk').textContent='';$('#wk').appendChild(el('p','n','いまは読み込めません。少し時間をおいて、もう一度開いてください。'))}})}
/* 言葉の丸 */
var wd='';function words(){var w=R.wiki,b=$('#wk');if(!w||!w.items||!w.items.length){b.textContent='';b.appendChild(el('p','n','いまは読み込めません。少し時間をおいて、もう一度開いてください。'));return}
  if(wd===w.to)return;wd=w.to;b.textContent='';var it=w.items.slice(0,16),mx=it[0].n,W=Math.min(b.clientWidth||330,760);
  it.map(function(x,i){return [rnd(i+5),x]}).sort(function(a,c){return a[0]-c[0]}).forEach(function(y){var x=y[1],d=Math.max(x.t.length>4?88:x.t.length*14+20,64,Math.sqrt(x.n/mx)*W*.34),a=el('a',x.n>x.p?'up':'');a.href='https://ja.wikipedia.org/wiki/'+encodeURIComponent(x.t);a.target='_blank';a.rel='noopener';a.style.width=a.style.height=Math.round(Math.min(d,150))+'px';a.style.fontSize=Math.max(12.5,Math.min(19,d/6.4))+'px';var sp=el('span','',x.t);if(x.t.length>5)sp.style.maxWidth='4.2em';a.appendChild(sp);a.appendChild(el('small','',num(x.n)+'回'));b.appendChild(a)});
  function md(s){return +s.slice(4,6)+'月'+ +s.slice(6,8)+'日'}$('#wk-n').textContent=md(w.from)+'から'+md(w.to)+'までの閲覧回数。1日1回、自動で新しくなります。出典：Wikimedia Analytics API。読んだ人が妊娠中とは限りません。'}
/* Xの件数（鍵が設定されたときだけ） */
function xcount(){var x=R.x;if(!x||!x.items||!x.items.length)return;$('#xs').hidden=false;var b=$('#xc');b.textContent='';x.items.forEach(function(i){var p=el('p'),s=el('span'),m=Math.max.apply(null,i.d)||1;p.appendChild(el('b','',i.t));p.appendChild(el('em','','直近1日 '+num(i.d[i.d.length-1])+'件'));i.d.forEach(function(n){var c=el('i');c.style.height=Math.max(6,n/m*100)+'%';s.appendChild(c)});p.appendChild(s);b.appendChild(p)});
  $('#xc-n').textContent=new Date(x.at).toLocaleString('ja-JP',{month:'long',day:'numeric',hour:'numeric',minute:'2-digit'})+'に集計。棒は直近7日間です。'}
/* せーので */
var P=new URLSearchParams(location.search).get('p')||'',pq=day%J.p.length,pr=$('#pr');
function link(a){return location.origin+'/minna?p='+a.join('.')+'#pair'}
function share(txt,u,box){var m=function(t){box.textContent=t};function cp(){(navigator.clipboard?navigator.clipboard.writeText(txt+'\n'+u):Promise.reject()).then(function(){m('コピーしました。LINEなどに貼り付けて送れます。')},function(){m('コピーできませんでした。このリンクを長押しして送ってください：'+u)})}
  if(navigator.share)navigator.share({text:txt,url:u}).catch(function(e){if(e&&e.name!=='AbortError')cp()});else cp()}
function btn(t,c,f){var b=el('button','fb'+(c?' '+c:''),t);b.type='button';b.onclick=f;return b}
function ask(n,first){var x=J.p[n];pr.textContent='';pr.appendChild(el('p','n',first==null?'今日の一問':'相手は、もう答えました。あなたは？'));pr.appendChild(el('h3','',x[0]));var o=el('div','op');
  x[1].forEach(function(t,k){var b=el('button','',t);b.type='button';b.onclick=function(){ev('pair_answer',{step:first==null?1:2});first==null?sent(n,k):both(n,first,k,true)};o.appendChild(b)});pr.appendChild(o)}
function sent(n,k){var x=J.p[n];pr.textContent='';pr.appendChild(el('h3','',x[0]));pr.appendChild(el('p','','あなたの答えは「'+x[1][k]+'」。相手が答えるまで、送った先では見えません。'));var l=el('div','fl'),m=el('p','n');l.appendChild(btn('相手に送る','',function(){share('せーので答えよう。'+x[0],link([n,k]),m)}));l.appendChild(btn('答え直す','s',function(){ask(n)}));pr.appendChild(l);pr.appendChild(m)}
function both(n,a,b,fresh){var x=J.p[n];pr.textContent='';pr.appendChild(el('h3','',x[0]));var g=el('div','both');[['先に答えた人',a],['あとに答えた人',b]].forEach(function(y){var d=el('div');d.appendChild(el('small','',y[0]));d.appendChild(D.createTextNode(x[1][y[1]]));g.appendChild(d)});pr.appendChild(g);pr.appendChild(el('p','',a===b?'同じ答えでした。今夜、その話の続きをどうぞ。':'違う答えでした。「なんでそれ？」から、話が始まります。'));var l=el('div','fl'),m=el('p','n');if(fresh)l.appendChild(btn('結果を相手にも送る','',function(){share('2人の答えが出ました。',link([n,a,b]),m)}));l.appendChild(btn('別の一問に答える',fresh?'s':'',function(){ask((n+1)%J.p.length)}));pr.appendChild(l);pr.appendChild(m)}
var z=P.split('.').map(Number),okq=/^\d+(\.\d){1,2}$/.test(P)&&J.p[z[0]]&&J.p[z[0]][1][z[1]]&&(z.length<3||J.p[z[0]][1][z[2]]);
if(okq){z.length===3?both(z[0],z[1],z[2]):ask(z[0],z[1]);setTimeout(function(){$('#pair').scrollIntoView();scrollBy(0,-10)},300)}else ask(pq);
/* 夫ミッション */
var last=-1;$('#ms button').onclick=function(){var n;do{n=Math.floor(Math.random()*J.m.length)}while(n===last);last=n;$('#ms .pp1').textContent=J.m[n];this.textContent='もう一度引く';ev('mission_draw')};
A('.sn a').forEach(function(a){a.addEventListener('click',function(){ev('sns_open',{network:a.dataset.n})})});
draw();load();setInterval(function(){if(!D.hidden)load()},30000);
})();
