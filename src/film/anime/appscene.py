import sys,subprocess; sys.path.insert(0,'/home/claude/film')
from lib import *
from playwright.sync_api import sync_playwright
DUR=7.0; N=int(DUR*24); still='s' in sys.argv
JS=r"""()=>{for(const q of ['#cp','#fr','#bk','#pc','#end'])$(q).style.display='none';$('#bgs').innerHTML='<div style="position:absolute;inset:0;background:#F0F4EF"></div>';mem.clear();anim.clear();$('#rips').innerHTML='';
 const st=document.createElement('style');st.textContent='#ph{background:#F0F4EF!important;box-shadow:none!important;border:5px solid #26301B;border-radius:64px!important;padding:13px!important}#scr{border-radius:46px!important;border:3px solid #26301B;box-sizing:content-box;width:384px!important}#fin{background:rgba(79,106,46,.45)!important;border:4px solid #26301B!important;box-shadow:none!important}.sheet{position:absolute;width:190px;height:250px;background:#F0F4EF;border:4px solid #26301B;border-radius:5px}.sheet i{position:absolute;left:22px;right:22px;height:4px;background:#4F6A2E;border-radius:2px}';document.head.append(st);
 const L=document.createElement('div');L.style.cssText='position:absolute;inset:0';$('#st').insertBefore(L,$('#w'));
 const T=document.createElement('div');$('#st').append(T);const cs=[cap(T,1.9,6.2,150,330,108,'#26301B',['今日やることは、','<3つ>だけ。'])];
 T.querySelectorAll('.c').forEach(e=>{if('<>'.includes(e.textContent))e.remove()});cs[0].c=[...T.querySelectorAll('.c')];cs[0].c.slice(8,10).forEach(e=>{e.style.color='#4F6A2E';e.style.fontWeight=900});
 const sh=[...Array(7)].map((_,i)=>{const e=document.createElement('div');e.className='sheet';e.innerHTML=[34,62,90,118,146,190].map((y,k)=>`<i style="top:${y}px;${k%3==2?'right:70px':''}"></i>`).join('');L.append(e);return e});
 const stk=new Image();stk.src='stack.png';stk.style.cssText='position:absolute;left:785px;top:620px;width:350px';L.append(stk);
 const ln=document.createElement('div');ln.style.cssText='position:absolute;left:0;top:628px;height:5px;background:#26301B;border-radius:3px';L.insertBefore(ln,L.firstChild);
 window.I=t=>{const el=[...D.querySelectorAll('main button[aria-label="完了にする"]')].filter(vis);main().scrollTop=0;
  [[3.6],[4.7]].forEach(([k],i)=>{if(t>=k&&!window['kk'+i]){window['kk'+i]=1;const r=el[0].getBoundingClientRect();window.fp2=[r.x+12,r.y+12];el[0].click()}});
  B.getComputedStyle(D.body).opacity;D.getAnimations().forEach(a=>{if(!anim.has(a)){anim.set(a,t);a.pause()}const ms=(t-anim.get(a))*1000,ee=a.effect.getComputedTiming().endTime;if(ms>=ee&&isFinite(ee))a.finish();else a.currentTime=ms});
  const e0=[...D.querySelectorAll('main button[aria-label="完了にする"]')].filter(vis)[0].getBoundingClientRect(),q=[e0.x+12,e0.y+12];const k=P(t,2.9,3.45,'io');const f=$('#fin');f.style.left=q[0]+(1-k)*170+'px';f.style.top=q[1]+(1-k)*230+'px';f.style.opacity=Math.min(P(t,2.85,3.1),1-P(t,5.0,5.3));const pr=x=>P(t,x-.15,x,'l')-P(t,x,x+.2,'l');f.style.transform=`scale(${1-.28*(pr(3.6)+pr(4.7))})`;
  $('#rips').innerHTML=[3.6,4.7].filter(x=>t>=x&&t<x+.6).map(x=>{const z=(t-x)/.6;return `<div class="rip" style="border-color:#4F6A2E;left:${q[0]}px;top:${q[1]}px;opacity:${1-z};transform:scale(${.6+2.2*E.o(z)})"></div>`}).join('');
  const p=P(t,.35,1.35),h=t/7;$('#ph').style.display='';$('#ph').style.transform=`translate3d(${430}px,${(1-p)*1000+26-14*h}px,0) scale(${1.1+.03*h})`;
  // 紙の束 → 1枚ずつスマホへ
  const g=P(t,.9,1.9,'io');stk.style.transform=`scale(${1-.55*g},${1-.95*g})`;stk.style.transformOrigin='50% 100%';stk.style.opacity=1-P(t,1.75,1.95,'l');
  sh.forEach((e,i)=>{const a=.75+i*.14,z=P(t,a,a+.75,'io'),x=960+(1390-960)*z,y=690-Math.sin(z*Math.PI)*(330+(i%3)*40)+(520-690)*z;e.style.opacity=t>a?1-P(t,a+.6,a+.75,'l'):0;e.style.transform=`translate(${x-95}px,${y-125}px) rotate(${(-18+i*7)*(1-z)+z*8}deg) scale(${.95-.6*z})`});
  ln.style.width='1920px';ln.style.transform=`scaleX(${1-P(t,.2,1.1,'io')})`;ln.style.transformOrigin='0 50%';
  cs.forEach(c=>doCap(c,t))}}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--force-color-profile=srgb']); pg=b.new_page(viewport={'width':1920,'height':1080}); install(pg,{})
    pg.goto('http://film.local/film.html'); pg.wait_for_timeout(2500); pg.evaluate('setup()')
    for n in range(0,int(8.6*30),3): pg.evaluate(f'R({n/30})')
    pg.evaluate(JS); pg.wait_for_timeout(400); pg.on('pageerror',lambda e:print('ERR',e))
    if still:
        for n in range(0,N):
            pg.evaluate(f'I({n/24})')
            if n in(2,22,32,44,72,88,118,140): pg.wait_for_timeout(50); pg.screenshot(path=f'/tmp/ap{n}.jpg',type='jpeg',quality=88)
    else:
        ff=subprocess.Popen('ffmpeg -y -loglevel error -f image2pipe -framerate 24 -c:v mjpeg -i - -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p appscene.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(N): pg.evaluate(f'new Promise(r=>{{I({n/24});requestAnimationFrame(()=>r())}})'); ff.stdin.write(pg.screenshot(type='jpeg',quality=95))
        ff.stdin.close(); print(ff.wait())
    b.close()
