(function(){
var D=document,J=JSON.parse(D.getElementById('fd').textContent),T=J.t,Y=J.y,B=D.getElementById('tk2'),n=0,C={};
function el(t,c,x){var e=D.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function ev(a,p){try{window.gtag&&gtag('event',a,p||{})}catch(e){}}
function btn(t,c,f){var b=el('button',c,t);b.type='button';b.onclick=f;return b}
function order(a){a=a.slice();for(var i=a.length-1;i>0;i--){var k=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[k];a[k]=t}return a}
function scene(){var t=T[n];B.textContent='';var h=el('div','hd');h.appendChild(el('span','','場面 '+(n+1)+' / '+T.length));h.appendChild(el('span','','返事を選ぶ'));B.appendChild(h);var l=el('div','lg');l.setAttribute('aria-live','polite');l.appendChild(el('div','wh',t[0]));l.appendChild(el('div','bb1',t[1]));B.appendChild(l);var o=el('div','op');
  order(t[2]).forEach(function(r){o.appendChild(btn(r[0],'',function(){C[r[1]]=(C[r[1]]||0)+1;if(!n)ev('talk_start');l.appendChild(el('div','bb1 me',r[0]));o.textContent='';setTimeout(function(){l.appendChild(el('div','bb1',r[2]));l.appendChild(el('div','memo',r[3]));var b=btn(n+1<T.length?'次の場面へ':'タイプを見る','fb',function(){n++;n<T.length?scene():fin()});o.appendChild(b);b.style.justifyContent='center';b.style.background='#1F3A2E';b.focus({preventScroll:true});b.scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})},500)}))});B.appendChild(o)}
function fin(){var k=['u','k','t'].sort(function(a,b){return (C[b]||0)-(C[a]||0)})[0],y=C[k]?Y[k]:['正直な人','思ったことが、そのまま言葉になるタイプ。口に出す前に「おつかれさま」を1つ置くだけで、伝わり方が変わります。'];B.textContent='';var f=el('div','fin');f.appendChild(el('p','n','あなたの返し方は'));f.firstChild.style.textAlign='center';f.appendChild(el('h3','',y[0]));f.appendChild(el('p','',y[1]));if(C.x&&C[k])f.appendChild(el('p','','「うっかり」は'+C.x+'回。気づいたら、あとから言い直せば大丈夫です。'));var m=el('p','n'),l=el('div','fl');l.style.justifyContent='center';
  l.appendChild(btn('相手に送る','fb',function(){var t='妊娠中の妻への返し方、わたしは「'+y[0]+'」でした。',u=location.origin+'/henji';ev('talk_share');function cp(){(navigator.clipboard?navigator.clipboard.writeText(t+'\n'+u):Promise.reject()).then(function(){m.textContent='コピーしました。LINEなどに貼り付けて送れます。'},function(){m.textContent='コピーできませんでした。'})}navigator.share?navigator.share({text:t,url:u}).catch(function(e){if(e&&e.name!=='AbortError')cp()}):cp()}));
  l.appendChild(btn('もう一度','fb s',function(){n=0;C={};scene()}));f.appendChild(l);f.appendChild(m);B.appendChild(f);B.scrollIntoView({block:'center'});ev('talk_finish',{type:y[0]})}
scene();
})();
