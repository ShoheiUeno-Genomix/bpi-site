import numpy as np,cv2,sys,subprocess,math
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080; SW,SH=2208,1242; DUR=38.0; FPS=30
gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
def load(n):
    im=cv2.imread(n+'.png'); m=cv2.imread(n+'_m.png',0); d=cv2.imread(n+'_d.png',0).astype(np.float32)/255
    d=np.maximum(d, (m>90)*np.percentile(d[m>128],30)) if n!='hold' else d
    d=cv2.dilate(d,np.ones((25,25))); d=cv2.GaussianBlur(d,(0,0),9)
    return im,d
CACHE={}
def io(x): x=min(1,max(0,x)); return x*x*(3-2*x)
# 揺れ（カーテン・葉）：背景だけをゆっくり動かす
def shot(n,t,L,c0,c1,par,dol,sway):
    """c=(中心x,中心y,画角幅 1=1920/2208) par=横の視差px dol=奥行きズーム"""
    if n not in CACHE: CACHE[n]=load(n)
    im,D=CACHE[n]; p=t/L; e=p*.6+io(p)*.4
    cx=c0[0]+(c1[0]-c0[0])*e; cy=c0[1]+(c1[1]-c0[1])*e; z=c0[2]+(c1[2]-c0[2])*e
    x=(gx-W/2)*z+cx*SW; y=(gy-H/2)*z+cy*SH
    d=cv2.remap(D,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    k=(e-.5)
    sx=x-(d-.4)*par*k*2-(x-cx*SW)*(d-.35)*dol*k; sy=y-(y-cy*SH)*(d-.35)*dol*k
    if sway:
        b=np.clip((sway[1]-d)/.12,0,1)*sway[0]
        if n=='street':  # 葉：上側だけ細かく
            b=np.clip((560-y)/160,0,1)*np.clip((x-900)/200,0,1)*sway[0]
            sx=sx+b*(np.sin(y*.012+x*.009+t*2.1)+.6*np.sin(x*.03-t*3.3)); sy=sy+b*.7*np.sin(x*.014+t*2.6+y*.02)
        else: sx=sx+b*(np.sin(x*.008+y*.0022+t*1.25)+.5*np.sin(x*.019-t*1.9)); 
    # 呼吸
    if n in('hold','couple','lift'): sy=sy+d*1.6*math.sin(t*2*math.pi/3.4)
    return cv2.remap(im,sx,sy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
# 光とほこり
rng=np.random.default_rng(4); DU=[(rng.random(),rng.random(),rng.uniform(1.5,5.5),rng.uniform(.3,1),rng.random()*6) for _ in range(46)]
def light(f,t,k=1.):
    q=np.zeros((H//4,W//4),np.float32); yy,xx=gy[::4,::4],gx[::4,::4]
    a=(xx*.82-yy*.57)/W; q=(np.sin(a*13+t*.23)+np.sin(a*23-t*.17+1)+np.sin(a*37+t*.31+2))/3
    q=np.clip(q,0,1)*np.clip(1.1-xx/W*.7-yy/H*.45,0,1)
    q=cv2.GaussianBlur(q,(0,0),6)
    dl=np.zeros((H//2,W//2),np.uint8)
    for x,y,r,s,ph in DU:
        X=((x+t*.008*s)%1)*W/2; Y=((y-t*.012*s)%1)*H/2; A=.5+.5*math.sin(t*1.1+ph)
        cv2.circle(dl,(int(X*8),int(Y*8)),int(r*8),int(150*A*s),-1,cv2.LINE_AA,3)
    dl=cv2.GaussianBlur(dl,(0,0),1.6)
    add=np.clip(q*34*k,0,255).astype(np.uint8); add=cv2.resize(add,(W,H)); dl=cv2.resize(dl,(W,H))
    f=cv2.add(f,cv2.merge([cv2.convertScaleAbs(add,alpha=.72),cv2.convertScaleAbs(add,alpha=.9),add]))
    return cv2.add(f,cv2.merge([cv2.convertScaleAbs(dl,alpha=.28*k),cv2.convertScaleAbs(dl,alpha=.34*k),cv2.convertScaleAbs(dl,alpha=.38*k)]))
VG=1-.16*np.clip(np.hypot((gx-W/2)/W,(gy-H/2)/H)*1.5-.35,0,1)**1.5; VG=cv2.merge([VG,VG,VG])
LUTS=np.stack([np.clip(np.interp(np.arange(256),[0,64,128,200,255],v),0,255) for v in([6,60,122,196,250],[4,61,127,201,253],[4,63,131,205,255])],1).astype(np.uint8)[None]
def grade(f,vg=True):
    f=cv2.LUT(f,LUTS); return cv2.multiply(f,VG,dtype=cv2.CV_8U) if vg else f
# 文字
def text(lines,size,col,x,y,al='l',glow=None,w=700,gap=1.5):
    ft=ImageFont.truetype('/home/claude/fonts/NotoSerifJP.ttf',size); ft.set_variation_by_axes([w])
    A=[]
    for i,l in enumerate(lines):
        tw=ft.getlength(l)*1.0; X=x if al=='l' else x-tw/2; Y=y+i*size*gap
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).text((X,Y),l,font=ft,fill=255); m=np.array(m)
        g=cv2.GaussianBlur(m,(0,0),22) if glow else None
        A.append((m,g,X,tw))
    return dict(A=A,col=np.array(col[::-1],np.float32),glow=glow)
def put(f,T,t,a,b,st=.55):
    if t<a or t>b: return f
    out=1-io((t-b+.6)/.6); o=f
    for i,(m,g,X,tw) in enumerate(T['A']):
        s=t-a-i*st
        if s<=0: continue
        edge=X-160+(tw+420)*min(1,s/1.25)   # 左から光が通るように現れる
        ramp=np.clip((edge-gx[0])/160,0,1).astype(np.float32)[None,:]
        if g is not None:
            k=(g.astype(np.float32)/255*ramp*out*T['glow'][1]).clip(0,1)[...,None]; o=(o*(1-k)+np.array(T['glow'][0][::-1],np.float32)*k).astype(np.uint8)
        ys=np.where(m.any(1))[0]; y0,y1=ys[0],ys[-1]+1
        k=(m[y0:y1].astype(np.float32)/255*ramp*out)[...,None]; o=o.copy(); o[y0:y1]=(o[y0:y1]*(1-k)+T['col']*k).astype(np.uint8)
    return o
G=(31,61,51); WH=(255,255,255); CR=(255,252,246)
TX=[(text(['うれしい。でも、','何から始めればいいんだろう。'],70,WH,960,806,'c',((20,34,28),.75)),.9,5.0),
 (text(['届け出、給付金、病院えらび。','やることは、待ってくれない。'],70,WH,960,806,'c',((20,34,28),.75)),5.6,8.9),
 (text(['やることは、','毎日みっつだけ。'],104,G,150,400,'l',(CR,.6)),9.6,13.9),
 (text(['段取りは、','おまかせください。'],74,G,90,130,'l',(CR,.85)),15.0,19.3),
 (text(['あなたは、','家族のとなりに。'],96,G,130,410,'l',(CR,.8)),20.2,24.5),
 (text(['その日を、','笑顔でむかえるために。'],88,G,120,420,'l',(CR,.7)),25.4,29.7),
 (text(['ひとりで、ぜんぶを、','抱えなくていい。'],90,G,130,250,'l',(CR,.9)),30.2,33.5)]
logo=Image.open('/home/claude/film/logo.png'); lh=300; logo=logo.resize((round(logo.width*lh/logo.height),lh),Image.LANCZOS); LG=np.array(logo)
ET=text(['はじめての出産準備を、ふたりの安心に。'],52,G,960,690,'c',None,600)
INS=None
def ins(n):
    global INS
    if INS is None: INS=cv2.VideoCapture('insert.mp4'); ins.k=-1
    while ins.k<n:
        ok,f=INS.read()
        if not ok: break
        ins.f=f; ins.k+=1
    return ins.f
Z=1.0
SC=[(0,5.7,lambda t:light(shot('desk',t,5.7,(.5,.5,1.13),(.49,.47,.94),26,.10,(3,.12)),t,.8)),
 (5.0,9.6,lambda t:light(shot('desk',t,4.6,(.64,.735,.56),(.56,.725,.60),40,.05,None),t+5,.6)),
 (8.9,14.9,lambda t:light(ins(int(round(t*30))),t+9,.6)),
 (14.1,20.1,lambda t:light(shot('couple',t,6.0,(.47,.5,1.13),(.44,.47,.96),44,.10,(4,.22)),t+14,1)),
 (19.3,25.3,lambda t:light(shot('hold',t,6.0,(.52,.52,.98),(.46,.5,1.12),40,.08,(5,.2)),t+19,1)),
 (24.5,30.4,lambda t:light(shot('lift',t,5.9,(.5,.52,1.13),(.52,.48,.95),44,.10,(5,.3)),t+24,1.1)),
 (29.6,34.4,lambda t:light(shot('street',t,4.8,(.5,.5,.96),(.5,.5,1.12),-46,-.06,(3.2,1)),t+29,.8))]
def end(t):
    f=np.full((H,W,3),(250,253,254),np.uint8); r=np.hypot((gx-960)/W,(gy-480)/H); f=cv2.subtract(f,cv2.merge([(r*26).astype(np.uint8),(r*17).astype(np.uint8),(r*13).astype(np.uint8)]))
    f=light(f,t+33,.35); a=io((t-.7)/1.2); s=1+.03*(1-io(t/4.5)); 
    h,w=LG.shape[:2]; h2,w2=int(h*s),int(w*s); L=cv2.resize(LG,(w2,h2),interpolation=cv2.INTER_AREA); x=960-w2//2; y=450-h2//2
    k=(L[...,3:]/255.*a); f[y:y+h2,x:x+w2]=(f[y:y+h2,x:x+w2]*(1-k)+L[...,2::-1]*k).astype(np.uint8)
    return put(f,ET,t,1.5,99)
def frame(t):
    act=[(s,fn) for s in SC for fn in[s[2]] if s[0]<=t<s[1]]; f=None
    for (a,b,fn),_ in act:
        g=grade(fn(t-a),True)
        if f is None: f=g
        else:
            k=io((t-a)/.75); f=cv2.addWeighted(f,1-k,g,k,0)
    if t>=33.6:
        e=end(t-33.6); k=io((t-33.6)/.8); f=e if f is None else cv2.addWeighted(f,1-k,e,k,0)
    # 冒頭2場面は下を少し暗く
    if t<9.6:
        k=io(t/1)*(1-io((t-8.9)/.7)); sh=np.clip((gy[:,:1]-620)/460,0,1)*.72*k; f=(f*(1-sh[...,None])).astype(np.uint8)
    for T,a,b in TX: f=put(f,T,t,a,b)
    if t<.8: f=cv2.convertScaleAbs(f,alpha=1-0,beta=0); w=np.full_like(f,255); k=io(t/.8); f=cv2.addWeighted(w,1-k,f,k,0)
    if t>DUR-.7: k=io((t-DUR+.7)/.7); f=cv2.addWeighted(f,1-k,np.full_like(f,255),k,0)
    return f
if __name__=='__main__':
    if len(sys.argv)>1:
        ts=[float(x) for x in sys.argv[1].split(',')]; S=[]
        for t in ts: S.append(cv2.resize(frame(t),(640,360),interpolation=cv2.INTER_AREA))
        while len(S)%3: S.append(S[0]*0)
        cv2.imwrite('/tmp/ps.jpg',np.vstack([np.hstack(S[i:i+3]) for i in range(0,len(S),3)]),[1,90])
    else:
        ff=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p promo_silent.tmp.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(int(DUR*FPS)):
            ff.stdin.write(frame(n/FPS).tobytes())
            if n%150==0: print(n,flush=True)
        ff.stdin.close(); assert ff.wait()==0; import os; os.rename('promo_silent.tmp.mp4','promo_silent.mp4')
