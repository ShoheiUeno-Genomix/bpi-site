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
