# 女性視点版ののアプリ場面：全体ロードマップ → 手続き
src=open('appscene.py').read()
a=src.index('JS=r"""'); b=src.index('with sync_playwright()')
js=r'''JS=r"""()=>{for(const q of ['#cp','#fr','#bk','#pc','#end','#fin'])$(q).style.display='none';$('#bgs').innerHTML='<div style="position:absolute;inset:0;background:#F0F4EF"></div>';mem.clear();anim.clear();$('#rips').innerHTML='';
 const st=document.createElement('style');st.textContent='#ph{background:#F0F4EF!important;box-shadow:none!important;border:5px solid #26301B;border-radius:64px!important;padding:13px!important}#scr{border-radius:46px!important;border:3px solid #26301B;box-sizing:content-box;width:384px!important}.lk{position:absolute}';document.head.append(st);
 const T=document.createElement('div');$('#st').append(T);const cs=[cap(T,.5,5.2,1000,330,104,'#26301B',['必要な手続きも、','期限も、','ひと目でわかる。'])];
 __c().setState({tab:'road'});
 const L=document.createElement('div');L.style.cssText='position:absolute;inset:0';$('#st').insertBefore(L,$('#w'));
 L.innerHTML='<svg width="1920" height="1080" style="position:absolute"><path id="pl" d="M-20 905 C 300 905 330 905 420 905 L 1940 905" fill="none" stroke="#26301B" stroke-width="5"/></svg>';const pl=L.querySelector('path'),len=pl.getTotalLength();
 window.I=t=>{B.getComputedStyle(D.body).opacity;D.getAnimations().forEach(a=>{if(!anim.has(a)){anim.set(a,t);a.pause()}const ms=(t-anim.get(a))*1000,ee=a.effect.getComputedTiming().endTime;if(ms>=ee&&isFinite(ee))a.finish();else a.currentTime=ms});
  const m=SCR[8][2]();if(m)m.scrollTop=430*P(t,1.3,4.6,'io');
  const p=P(t,.0,.95),h=t/6;$('#ph').style.display='';$('#ph').style.transform=`translate3d(${-430}px,${(1-p)*1000+26-14*h}px,0) scale(${1.1+.03*h})`;
  pl.style.strokeDasharray=len;pl.style.strokeDashoffset=len*(1-P(t,0,1.3,'io'));pl.style.opacity=.0;
  cs.forEach(c=>doCap(c,t))}}"""
'''
s=src[:a]+js+src[b:]
s=s.replace('DUR=7.0','DUR=6.0').replace("'appscene.mp4'","'appscene3.mp4'").replace(' appscene.mp4',' appscene3.mp4').replace('/tmp/ap{n}','/tmp/ar{n}').replace('(2,22,32,44,72,88,118,140)','(6,24,60,110)')
exec(compile(s,'appscene2','exec'))
