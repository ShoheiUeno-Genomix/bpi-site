# 妻の目線版のアプリ場面（12.4秒）：やることが分かる → 入力をAIに任せる → 手続きが片づく
src=open('appscene.py').read()
a=src.index('JS=r"""'); b=src.index('with sync_playwright()')
js=r'''JS=r"""()=>{for(const q of ['#cp','#fr','#bk','#pc','#end'])$(q).style.display='none';$('#bgs').innerHTML='<div style="position:absolute;inset:0;background:#F0F4EF"></div>';mem.clear();anim.clear();$('#rips').innerHTML='';
 const st=document.createElement('style');st.textContent='#ph{background:#F0F4EF!important;box-shadow:none!important;border:5px solid #26301B;border-radius:64px!important;padding:13px!important}#scr{border-radius:46px!important;border:3px solid #26301B;box-sizing:content-box;width:384px!important}#fin{background:rgba(79,106,46,.45)!important;border:4px solid #26301B!important;box-shadow:none!important}.sheet{position:absolute;width:190px;height:250px;background:#F0F4EF;border:4px solid #26301B;border-radius:5px}.sheet i{position:absolute;left:22px;right:22px;height:4px;background:#4F6A2E;border-radius:2px}';document.head.append(st);
 const L=document.createElement('div');L.style.cssText='position:absolute;inset:0';$('#st').insertBefore(L,$('#w'));
 const T=document.createElement('div');$('#st').append(T);const cs=[cap(T,1.7,4.5,150,380,96,'#26301B',['今日やることが、','すぐ分かる。']),cap(T,4.9,8.0,150,380,96,'#26301B',['面倒な入力は、','AIに任せて。']),cap(T,8.4,12.4,150,380,96,'#26301B',['手続きが、','ひとつずつ片づく。'])];
 const sh=[...Array(7)].map((_,i)=>{const e=document.createElement('div');e.className='sheet';e.innerHTML=[34,62,90,118,146,190].map((y,k)=>`<i style="top:${y}px;${k%3==2?'right:70px':''}"></i>`).join('');L.append(e);return e});
 const stk=new Image();stk.src='stack.png';stk.style.cssText='position:absolute;left:785px;top:620px;width:350px';L.append(stk);
 const ln=document.createElement('div');ln.style.cssText='position:absolute;left:0;top:628px;height:5px;background:#26301B;border-radius:3px';L.insertBefore(ln,L.firstChild);
 const done=()=>[...D.querySelectorAll('main button[aria-label="完了にする"]')].filter(vis)[0];
 const TP=[[2.7,done],[3.6,done],[4.7,()=>[...D.querySelectorAll('button')].filter(e=>vis(e)&&/両親学級（区・無料）/.test(e.textContent)).pop()],[6.7,has('Claude用の依頼文をコピー')],[8.3,tab(3),()=>{__c().setState({sheet:null,aiOpen:null,tab:'proc'})}],[10.1,done],[10.8,done],[11.5,done]];
 const pos=[];const ctr=e=>{const r=e.getBoundingClientRect(),l=e.getAttribute('aria-label')=='完了にする';return [l?r.x+12:r.x+r.width/2,l?r.y+12:r.y+r.height/2]};
 window.I=t=>{const M=main();if(M)M.scrollTop=t<8.4?0:330*P(t,8.9,9.7,'io');
  TP.forEach(([k,f,act],i)=>{if(t>=k&&!window['kk'+i]){window['kk'+i]=1;const e=f();if(!e){console.log('NONE',i);return}pos[i]=ctr(e);act?act():e.click()}});
  B.getComputedStyle(D.body).opacity;D.getAnimations().forEach(a=>{if(!anim.has(a)){anim.set(a,t);a.pause()}const ms=(t-anim.get(a))*1000,ee=a.effect.getComputedTiming().endTime;if(ms>=ee&&isFinite(ee))a.finish();else a.currentTime=ms});
  const f=$('#fin');let n=TP.findIndex(([k])=>t<k);let q=null;
  if(n>=0){const e=TP[n][1]();const to=e&&vis(e)?ctr(e):null;const pv=n>0&&pos[n-1]?pos[n-1]:to&&[to[0]+170,to[1]+230];const k0=n>0?TP[n-1][0]+.2:2.0,k1=TP[n][0]-.18;const z=P(t,Math.max(k0,k1-.65),k1,'io');if(to&&pv)q=[pv[0]+(to[0]-pv[0])*z,pv[1]+(to[1]-pv[1])*z]}else q=pos[TP.length-1];
  if(q){f.style.left=q[0]+'px';f.style.top=q[1]+'px'}
  f.style.opacity=Math.min(P(t,2.0,2.25),1-P(t,11.8,12.0),1-P(t,8.5,8.7)+P(t,9.6,9.85));const pr=x=>P(t,x-.15,x,'l')-P(t,x,x+.2,'l');f.style.transform=`scale(${1-.28*TP.reduce((s,x)=>s+pr(x[0]),0)})`;
  $('#rips').innerHTML=TP.map((x,i)=>[x[0],pos[i]]).filter(([x,p])=>p&&t>=x&&t<x+.6).map(([x,p])=>{const z=(t-x)/.6;return `<div class="rip" style="border-color:#4F6A2E;left:${p[0]}px;top:${p[1]}px;opacity:${1-z};transform:scale(${.6+2.2*E.o(z)})"></div>`}).join('');
  const p=P(t,.15,1.1),h=t/12.4;$('#ph').style.display='';$('#ph').style.transform=`translate3d(${430}px,${(1-p)*1000+26-14*h}px,0) scale(${1.1+.03*h})`;
  const g=P(t,.6,1.5,'io');stk.style.transform=`scale(${1-.55*g},${1-.95*g})`;stk.style.transformOrigin='50% 100%';stk.style.opacity=1-P(t,1.35,1.55,'l');
  sh.forEach((e,i)=>{const a=.5+i*.12,z=P(t,a,a+.7,'io'),x=960+(1390-960)*z,y=690-Math.sin(z*Math.PI)*(330+(i%3)*40)+(520-690)*z;e.style.opacity=t>a?1-P(t,a+.55,a+.7,'l'):0;e.style.transform=`translate(${x-95}px,${y-125}px) rotate(${(-18+i*7)*(1-z)+z*8}deg) scale(${.95-.6*z})`});
  ln.style.width='1920px';ln.style.transform=`scaleX(${1-P(t,.1,.9,'io')})`;ln.style.transformOrigin='0 50%';
  cs.forEach(c=>doCap(c,t))}}"""
'''
s=src[:a]+js+src[b:]
s=s.replace('DUR=7.0','DUR=12.4').replace(' appscene.mp4',' appscene4.mp4').replace('/tmp/ap{n}','/tmp/aw{n}').replace('(2,22,32,44,72,88,118,140)','(20,50,66,84,100,120,150,166,195,214,240,250,268,282,295)').replace("pg.on('pageerror'","pg.on('console',lambda m:print('LOG',m.text) if 'NONE' in m.text else None); pg.on('pageerror'")
exec(compile(s,'appscene4','exec'))
