/* 検索マップ：言葉の検索、時期の切り替え、開いて使う画面、スマホの章の開閉 */
(function(){
  var D=document, H=D.documentElement; H.classList.add('js');
  var V=(D.currentScript&&D.currentScript.src.split('?')[1])||'', data=null, wait=null;
  function ev(n,p){try{if(window.gtag) window.gtag('event',n,p);}catch(e){}}
  function norm(s){return s.normalize('NFKC').toLowerCase().replace(/[\u30a1-\u30f6]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-96);}).replace(/\s+/g,' ');}
  function load(){return data?Promise.resolve(data):wait||(wait=fetch('/js/search.json?'+V).then(function(r){if(!r.ok) throw 0; return r.json();}).then(function(j){
    j.forEach(function(p){p._t=norm(p.t);p._k=norm(p.k+' '+p.d+' '+p.g);p.s.forEach(function(s){s[3]=norm(s[1]);s[4]=norm(s[2]);});}); return data=j;}).catch(function(e){wait=null;throw e;}));}
  function find(q){
    var W=norm(q).split(' ').filter(Boolean), out=[]; if(!W.length) return out;
    data.forEach(function(p){
      var sc=0, best=null, bs=0, all=W.every(function(w){
        var n=0; if(p._t.indexOf(w)>-1) n+=30; if(p._k.indexOf(w)>-1) n+=16; var body=0;
        p.s.forEach(function(s){ if(s[3].indexOf(w)>-1) body=Math.max(body,12); else if(s[4].indexOf(w)>-1) body=Math.max(body,3); });
        n+=body; sc+=n; return n>0; });
      if(!all) return;
      p.s.forEach(function(s){var n=0; W.forEach(function(w){ if(s[3].indexOf(w)>-1) n+=10; else if(s[4].indexOf(w)>-1) n+=2+Math.min(4,s[4].split(w).length-1); }); if(n>bs){bs=n;best=s;}});
      out.push({p:p,n:sc,s:best});
    });
    return out.sort(function(a,b){return b.n-a.n;});
  }
  function el(t,c,x){var e=D.createElement(t); if(c) e.className=c; if(x!=null) e.textContent=x; return e;}
  function snip(s,q){ // 見つかった言葉の前後を抜き出す
    var w=q.trim().split(/\s+/)[0], i=s.toLowerCase().indexOf(w.toLowerCase()), f=D.createDocumentFragment();
    if(i<0){f.appendChild(D.createTextNode(s.slice(0,46)+(s.length>46?'…':''))); return f;}
    var a=Math.max(0,i-14); f.appendChild(D.createTextNode((a?'…':'')+s.slice(a,i))); f.appendChild(el('mark','',s.substr(i,w.length))); f.appendChild(D.createTextNode(s.substr(i+w.length,32)+'…')); return f;
  }
  /* 区の切り替え：選んだ区はこの端末だけに覚え、次に来たときも同じ区を出す */
  var WK='bpi-ward', NAV={};
  function mem(v){try{if(v) localStorage.setItem(WK,v); return localStorage.getItem(WK);}catch(e){return null;}}
  function ward(m,v){
    var s=m.querySelector('.qm-w select'), box=m.querySelector('.qm-m'); if(!s||s.dataset.v===v||![].some.call(s.options,function(o){return o.value===v;})) return Promise.resolve();
    s.value=v; s.dataset.v=v; if(!box) return Promise.resolve();
    return (NAV[v]||(NAV[v]=fetch('/js/nav-'+v+'.txt?'+V).then(function(r){if(!r.ok) throw 0; return r.text();}))).then(function(t){
      if(s.value!==v) return; box.innerHTML=t; [].forEach.call(box.querySelectorAll('a'),function(a){if(a.pathname===location.pathname) a.setAttribute('aria-current','page');});
    }).catch(function(){NAV[v]=null; location.href='/tokyo';});
  }
  function home(v){var h=D.querySelector('.bb [data-home]'), o=v&&D.querySelector('.qm-w option[value="'+v+'"]'); if(h&&o){h.href='/tokyo/'+v; h.querySelector('span').textContent=o.textContent;}}
  function setup(m){
    var ws=m.querySelector('.qm-w select'), all=false; ws.dataset.v=ws.value;
    ws.addEventListener('change',function(){var v=ws.value; ws.dataset.v=''; mem(v); home(v); all=false; ev('ward_select',{ward:v,page_path:location.pathname}); ward(m,v); [].forEach.call(D.querySelectorAll('.qm'),function(x){if(x!==m) ward(x,v);}); show();});
    var f=m.querySelector('form'), i=m.querySelector('input'), r=m.querySelector('.qm-r'), map=m.querySelector('.qm-m'), t=0, sent=0;
    function show(){
      var q=i.value.trim(); if(!q){r.hidden=true; if(map) map.hidden=false; return;}
      load().then(function(){
        if(i.value.trim()!==q) return; var A=find(q), R=all?A:A.filter(function(x){return !x.p.w||x.p.w===ws.value;}), n=R.length, oth=A.length-n, wn=ws.options[ws.selectedIndex].textContent; r.textContent=''; r.hidden=false; if(map) map.hidden=true;
        r.appendChild(el('p','',n?(all?'すべての区':wn)+'の「'+q+'」：'+n+'件':wn+'のページに「'+q+'」は見つかりませんでした。短い言葉に変えるか、下の時期から選んでください。'));
        if(!n&&map) map.hidden=false;
        var ul=el('ul'), lim=6;
        R.forEach(function(x,k){var li=el('li'), a=el('a'), sp=el('span'); a.href=x.p.u+(x.s?'#'+x.s[0]:''); sp.appendChild(el('em','',x.p.g)); sp.appendChild(el('b','',x.p.t));
          var d=el('i'); if(x.s){d.appendChild(D.createTextNode(x.s[1]+'：')); d.appendChild(snip(x.s[2],q));} else d.textContent=x.p.d; sp.appendChild(d); a.appendChild(sp); li.appendChild(a); if(k>=lim) li.hidden=true; ul.appendChild(li);});
        r.appendChild(ul);
        if(n>lim){var b=el('button','','残りの'+(n-lim)+'件を見る'); b.type='button'; b.onclick=function(){[].forEach.call(ul.children,function(l){l.hidden=false;}); b.remove();}; r.appendChild(b);}
        if(oth>0){var ob=el('button','oth','ほかの区のページも見る（'+oth+'件）'); ob.type='button'; ob.onclick=function(){all=true; show();}; r.appendChild(ob);}
        clearTimeout(sent); sent=setTimeout(function(){ev('guide_search',{hits:n,page_path:location.pathname});},1500);
      }).catch(function(){r.hidden=false; r.textContent=''; r.appendChild(el('p','','検索を読み込めませんでした。下の一覧から選んでください。'));});
    }
    i.addEventListener('focus',function(){load().catch(function(){});},{once:true});
    i.addEventListener('input',function(){all=false; clearTimeout(t); t=setTimeout(show,120);});
    f.addEventListener('submit',function(e){e.preventDefault(); show(); i.blur();});
    [].forEach.call(m.querySelectorAll('.qm-c button'),function(b){b.addEventListener('click',function(){i.value=i.value===b.textContent?'':b.textContent; show();});});
    if(map) map.addEventListener('click',function(e){var b=e.target.closest('.qm-t button'); if(!b) return; pick(m,b.dataset.g);
      ev('guide_tab',{page_path:location.pathname});
      var s=m.querySelector('.qm-m section:not([data-off])'), y=s.getBoundingClientRect(); if(y.top>innerHeight-190) s.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});
    });
  }
  function pick(m,g){if(![].some.call(m.querySelectorAll('.qm-m section'),function(s){return s.dataset.g===g;})) return;
    [].forEach.call(m.querySelectorAll('.qm-t button'),function(b){b.setAttribute('aria-pressed',b.dataset.g===g?'true':'false');}); [].forEach.call(m.querySelectorAll('.qm-m section'),function(s){s.toggleAttribute('data-off',s.dataset.g!==g);});}
  [].forEach.call(D.querySelectorAll('.qm'),setup);
  var pw=location.pathname.match(/^\/tokyo\/([a-z]+)/), ready=Promise.resolve();
  if(pw||location.pathname==='/hospitals') mem(pw?pw[1]:'setagaya');
  else if(mem()){home(mem()); ready=Promise.all([].map.call(D.querySelectorAll('.qm[data-free]'),function(m){return ward(m,mem());}));}
  var q0=new URLSearchParams(location.search).get('q'); if(q0){var i0=D.querySelector('main .qm input'); if(i0){i0.value=q0; i0.dispatchEvent(new Event('input'));}}

  /* スマホの章の開閉（区のガイド）。見出しを押すと開く */
  var art=D.querySelector('.wd:not(.ws)');
  if(art&&matchMedia('(max-width:700px)').matches){
    var hs=[].filter.call(art.children,function(e){return e.tagName==='H2'&&e.id&&e.id!=='guide';}), n=0;
    hs.forEach(function(h){
      var p=el('div','acp'), x=h.nextSibling; while(x&&!(x.tagName==='H2')&&!(x.tagName==='SECTION'&&x.className!=='wd-tool')&&!(x.tagName==='ASIDE'&&x.querySelector('a[href*="app.bpi"]'))){var y=x.nextSibling; p.appendChild(x); x=y;}
      h.after(p); p.id='p-'+h.id; n++; var b=el('button','',h.textContent), op=n===1; b.type='button'; b.dataset.n=n; b.setAttribute('aria-controls',p.id); h.textContent=''; h.appendChild(b); h.classList.add('ac'); if(n===1) h.classList.add('first');
      function set(o){b.setAttribute('aria-expanded',o?'true':'false'); if(o) p.removeAttribute('hidden'); else p.setAttribute('hidden','until-found');}
      set(op); b.addEventListener('click',function(){set(b.getAttribute('aria-expanded')!=='true');}); p.addEventListener('beforematch',function(){set(true);}); h._open=function(){set(true);};
    });
  }
  function reveal(id){var t=id&&D.getElementById(id); if(!t) return null; var h=t._open?t:null; if(!h){var p=t.closest('.acp'); h=p&&p.previousElementSibling;} if(h&&h._open) h._open(); return t;}
  function go(id){var t=reveal(id); if(t) t.scrollIntoView();}
  if(location.hash) {var h0=decodeURIComponent(location.hash.slice(1)); if(D.querySelector('.ac')) go(h0);}
  addEventListener('hashchange',function(){if(D.querySelector('.ac')) go(decodeURIComponent(location.hash.slice(1)));});
  D.addEventListener('click',function(e){var a=e.target.closest('main a[href*="#"]'); if(a&&a.pathname===location.pathname&&a.hash) reveal(decodeURIComponent(a.hash.slice(1)));});

  /* 戻る：サイト内の前の画面へ。検索やSNSから直接来たときは、1つ上のページへ */
  var bk=D.querySelector('.bb [data-back]'), inside=false;
  try{inside=!!D.referrer&&new URL(D.referrer).origin===location.origin&&history.length>1;}catch(e){}
  if(bk){
    if(!inside&&bk.parentNode.hasAttribute('data-top')) bk.hidden=true;
    bk.addEventListener('click',function(e){if(inside&&!e.metaKey&&!e.ctrlKey){e.preventDefault(); history.back();}});
  }
  /* 前の画面に戻ったとき、開いていた章・選んでいた時期・検索・読んでいた位置を元に戻す */
  var KEY='bpi-pos:'+location.pathname, mq=D.querySelector('main .qm, .hx .qm');
  addEventListener('pagehide',function(){try{sessionStorage.setItem(KEY,JSON.stringify({y:scrollY,o:[].map.call(D.querySelectorAll('.ac button[aria-expanded=true]'),function(b){return b.parentNode.id;}),
    g:mq&&(mq.querySelector('.qm-t [aria-pressed=true]')||{dataset:{}}).dataset.g,q:mq&&mq.querySelector('input').value}));}catch(e){}});
  try{
    var nt=performance.getEntriesByType('navigation')[0], sv=nt&&nt.type==='back_forward'&&JSON.parse(sessionStorage.getItem(KEY)||'null');
    if(sv){
      [].forEach.call(D.querySelectorAll('.ac'),function(h){var b=h.querySelector('button'); if((sv.o.indexOf(h.id)>-1)!==(b.getAttribute('aria-expanded')==='true')) b.click();});
      if(mq&&sv.g) ready.then(function(){pick(mq,sv.g);});
      if(mq&&sv.q){var qi=mq.querySelector('input'); qi.value=sv.q; qi.dispatchEvent(new Event('input'));}
      var rs=function(){scrollTo(0,sv.y);}; rs(); addEventListener('load',function(){rs(); if(sv.q) setTimeout(rs,350);});
    }
  }catch(e){}

  /* 開いて使う画面：戻るボタンでも閉じる */
  var map=D.getElementById('qd-map'), toc=D.getElementById('qd-toc'), after=null;
  if(!map||!map.showModal) return;
  function open(d){d.showModal(); d.scrollTop=0; H.style.overflow='hidden'; history.pushState({qd:1},''); ev('guide_open',{kind:d.id.slice(3),page_path:location.pathname});}
  function shut(d){if(d.open) d.close(); H.style.overflow='';}
  function back(){if(history.state&&history.state.qd) history.back(); else [map,toc].forEach(shut);}
  addEventListener('popstate',function(){[map,toc].forEach(shut); if(after){var x=after; after=null; setTimeout(function(){go(x);},30);}});
  [map,toc].forEach(function(d){d.addEventListener('cancel',function(e){e.preventDefault(); back();}); d.addEventListener('click',function(e){if(e.target===d||e.target.closest('[data-close]')) back();});});
  map.addEventListener('click',function(e){var a=e.target.closest('a'); if(a&&a.pathname===location.pathname){e.preventDefault(); after=a.hash?decodeURIComponent(a.hash.slice(1)):null; back(); if(!a.hash) setTimeout(function(){scrollTo(0,0);},40);}});
  var L=[].map.call(D.querySelectorAll('main .toc a[href*="#"]'),function(a){return [decodeURIComponent(a.hash.slice(1)),a.textContent];}), T=toc.querySelector('ol'), tb=D.querySelector('.bb [data-open=toc]');
  if(L.length>1){tb.hidden=false; L.forEach(function(x){var li=el('li'), a=el('a','',x[1]); a.href='#'+x[0]; a.onclick=function(e){e.preventDefault(); after=x[0]; back();}; li.appendChild(a); T.appendChild(li);});}
  D.addEventListener('click',function(e){var b=e.target.closest('[data-open]'); if(!b||e.metaKey||e.ctrlKey) return; e.preventDefault(); if(b.dataset.open==='map') return open(map);
    var c=null; L.forEach(function(x){var t=D.getElementById(x[0]); if(t&&t.getBoundingClientRect().top<160) c=x[0];}); [].forEach.call(T.querySelectorAll('a'),function(a){if(a.hash==='#'+encodeURIComponent(c)||a.hash==='#'+c) a.setAttribute('aria-current','true'); else a.removeAttribute('aria-current');}); open(toc);});
})();
/* 期限を過ぎた案内を隠す。<i data-until="日付"> は、表の行・箇条書き、または見出し（h2）の直後に置くとその章を、その日の翌日から隠す。data-from は、その日から出す */
(function(){
  var D=document, n=new Date(Date.now()+324e5).toISOString().slice(0,10);
  function hide(e){e.hidden=true; e.style.display='none';}
  [].forEach.call(D.querySelectorAll('[data-from]'),function(e){if(n>=e.dataset.from) e.hidden=false;});
  [].forEach.call(D.querySelectorAll('[data-until]'),function(e){if(n<=e.dataset.until) return;
    var h=e.previousElementSibling, t, x;
    if(e.tagName!=='I') return hide(e);
    if(h&&h.tagName==='H2'){for(x=h.nextElementSibling;x&&x.tagName!=='H2';x=x.nextElementSibling) hide(x); hide(h);
      [].forEach.call(D.querySelectorAll('a[href$="#'+h.id+'"]'),function(a){hide(a.closest('li')||a);}); return;}
    t=e.closest('tr,li'); if(!t) return; hide(t);
    x=t.closest('figure'); if(x&&![].some.call(x.querySelectorAll('tbody tr,ol>li'),function(r){return !r.hidden;})) hide(x);});
})();
