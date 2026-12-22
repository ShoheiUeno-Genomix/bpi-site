import sys,subprocess; sys.path.insert(0,'/home/claude/film')
from lib import *
from playwright.sync_api import sync_playwright
import cv2
im=cv2.imread('couple.png'); im=cv2.GaussianBlur(cv2.resize(im,(1920,1080)),(0,0),26); cv2.imwrite('/home/claude/film/ibg.jpg',im)
still='s' in sys.argv; N=int(6.3*30)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--force-color-profile=srgb']); pg=b.new_page(viewport={'width':1920,'height':1080}); install(pg,{})
    pg.goto('http://film.local/film.html'); pg.wait_for_timeout(2500); pg.evaluate('setup()')
    for n in range(0,int(8.6*30),3): pg.evaluate(f'R({n/30})')
    pg.evaluate("""()=>{for(const q of ['#cp','#fr','#bk','#pc','#end'])$(q).style.display='none';$('#bgs').innerHTML='<img src="ibg.jpg" style="position:absolute;left:-5%;top:-5%;width:110%"><div style="position:absolute;inset:0;background:rgba(255,253,247,.35)"></div>';mem.clear();anim.clear();$('#rips').innerHTML='';
     window.I=t=>{const m=main(),el=[...D.querySelectorAll('main button')].filter(e=>vis(e)&&e.getAttribute('aria-label')&&Math.abs(e.getBoundingClientRect().width-24)<8);
      m.scrollTop=330*P(t,3.3,5.6,'io');
      if(t>=1.9&&!window.k1){window.k1=1;const e=el[0]||null;console.log('TAP',e&&e.outerHTML.slice(0,80));if(e)e.click()}
      D.getAnimations().forEach(a=>{if(!anim.has(a)){anim.set(a,t);a.pause()}const ms=(t-anim.get(a))*1000,ee=a.effect.getComputedTiming().endTime;if(ms>=ee&&isFinite(ee))a.finish();else a.currentTime=ms});
      const f=$('#fin');const e=el[0];if(e&&t<1.9){const r=e.getBoundingClientRect();window.fp2=[r.x+r.width/2,r.y+r.height/2]}const q=window.fp2||[60,180],k=P(t,1.1,1.75,'io');f.style.left=q[0]+(1-k)*150+'px';f.style.top=q[1]+(1-k)*220+'px';f.style.opacity=t<1.9?P(t,1.05,1.3):1-P(t,2.1,2.4);f.style.transform=`scale(${1-.25*P(t,1.75,1.9)+.25*P(t,1.9,2.1)})`;
      const h=t/6.3;$('#ph').style.display='';$('#ph').style.transform=`translate3d(${430-30*h}px,${30-20*h}px,0) rotateX(${5-3*h}deg) rotateY(${-22+13*h}deg) rotateZ(${3-1.5*h}deg) scale(${1.12+.1*h})`}}""")
    pg.on('console',lambda m:print(m.text))
    if still:
        for n in range(0,N,2):
            pg.evaluate(f'I({n/30})')
            if n in(48,120,170): pg.wait_for_timeout(80); pg.screenshot(path=f'/tmp/in{n}.jpg',type='jpeg',quality=90)
    else:
        ff=subprocess.Popen('ffmpeg -y -loglevel error -f image2pipe -framerate 30 -c:v mjpeg -i - -c:v libx264 -crf 12 -preset veryfast -pix_fmt yuv420p insert.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(N): pg.evaluate(f'new Promise(r=>{{I({n/30});requestAnimationFrame(()=>r())}})'); ff.stdin.write(pg.screenshot(type='jpeg',quality=94))
        ff.stdin.close(); ff.wait()
    b.close()
