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
})();
/* ファーストビューの高さを開いた時点の画面で固定（スクロール中のアドレスバー伸縮で動かないように） */
(function(){
  var fv=document.querySelector('.fv'); if(!fv) return;
  var w=innerWidth;
  function lock(){fv.style.setProperty('--fvh',innerHeight+'px');}
  lock();
  addEventListener('resize',function(){ if(innerWidth!==w){w=innerWidth;lock();} });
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
