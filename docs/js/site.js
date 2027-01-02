(function(){
  var btn=document.querySelector('.menu-btn'), drawer=document.getElementById('drawer');
  if(!btn||!drawer) return;
  function set(open){
    document.body.classList.toggle('menu-open',open);
    btn.setAttribute('aria-expanded',open?'true':'false');
    btn.setAttribute('aria-label',open?'メニューを閉じる':'メニューを開く');
    drawer.setAttribute('aria-hidden',open?'false':'true');
  }
  btn.addEventListener('click',function(){set(!document.body.classList.contains('menu-open'));});
  drawer.addEventListener('click',function(e){if(e.target.closest('a')) set(false);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape') set(false);});
  /* いま見ているページに印をつけ */
  var here=location.pathname.replace(/\.html$/,'').replace(/\/$/,'')||'/';
  [].forEach.call(document.querySelectorAll('.drawer nav a,.hn a'),function(a){var h=(a.getAttribute('href')||''); if(h.indexOf('#')<0&&(a.pathname.replace(/\.html$/,'').replace(/\/$/,'')||'/')===here) a.setAttribute('aria-current','page');});
  
})();
/* 画像を先に展開しておき、スクロール中のカクつきと黒い表示を防ぐ */
(function(){
  function run(){
    var imgs=[].slice.call(document.images), i=0;
    (function next(){
      if(i>=imgs.length) return;
      var im=imgs[i++];
      var p=(im.decode?im.decode():Promise.resolve()).catch(function(){});
      p.then(function(){ (window.requestIdleCallback||setTimeout)(next); });
    })();
  }
  if(document.readyState==='complete') run(); else addEventListener('load',run);
})();

/* アクセス解析（GA4）：押された場所だけを数える。入力した予定日・町名は送らない */
(function(){
  function ev(n,p){try{if(window.gtag) window.gtag('event',n,p||{});}catch(e){}}
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a'); if(!a) return; var h=a.getAttribute('href')||'';
    var where=a.closest('.drawer')?'menu':a.closest('footer')?'footer':a.closest('.nx')?'banner':'body';
    var gd=a.closest('.qm,.bb,.gl-s,.gn,.dw,.sm,.wc'); if(gd) ev('guide_nav',{place:a.closest('.dw')?'menu':a.closest('.wc')?'ward_banner':a.closest('.gl-s')?'side':a.closest('.qd')?'sheet':a.closest('.bb')?(a.hasAttribute('data-back')?'back':'bar'):a.closest('.gn')?'next':a.closest('.sm')?'sitemap':'index',page_path:location.pathname});
    if(h.indexOf('app.bpi.genomix.co.jp')>-1) ev(h.indexOf('#signup')>-1?'signup_click':'login_click',{place:where,page_path:location.pathname});
    else if(h.indexOf('tel:')===0&&h.length>4) ev('tel_click',{page_path:location.pathname});
    else if(a.closest('.jh-b')) ev('shop_click',{shop:a.closest('.rk')?'rakuten':'amazon',item:(a.closest('li')||{}).id||'',page_path:location.pathname});
    else if(/^https?:/.test(h)&&h.indexOf('bpi.genomix.co.jp')<0) ev('official_link_click',{link_domain:a.hostname,page_path:location.pathname});
  });
  ['wd-due','wd-town','due'].forEach(function(id){var x=document.getElementById(id),d=0;if(x) x.addEventListener('change',function(){if(!d&&x.value){d=1;ev('tool_use',{tool:id==='due'?'calendar':id==='wd-due'?'ward_date':'ward_town',page_path:location.pathname});}});});
})();
