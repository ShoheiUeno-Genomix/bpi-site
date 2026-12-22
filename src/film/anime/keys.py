import cv2,numpy as np,glob,os,sys,onnxruntime as ort
PG=np.array([239,244,240],np.float32); OL=np.array([48,110,84],np.float32); DK=np.array([27,48,38],np.float32)
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lum(f): return .114*f[...,0]+.587*f[...,1]+.299*f[...,2]
def tri(i,lo=42,hi=150,olmax=165,white=None,fg=None,gb=(16,28)):
    f=i.astype(np.float32)
    if white: f=np.clip(f*(white/np.percentile(lum(f),97)),0,255)
    L=lum(f); f2=cv2.GaussianBlur(f,(0,0),1.6); B,G,R=f2[...,0],f2[...,1],f2[...,2]; L2=lum(f2)
    o=ss(G-B,*gb)*ss(G-R,-15,-7)*(1-ss(L2,olmax-10,olmax))*ss(L2,lo+6,lo+26)
    core=cv2.morphologyEx((o>.6).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5))); near=cv2.GaussianBlur(cv2.dilate(core,np.ones((9,9))).astype(np.float32),(0,0),1.)
    o=np.maximum(o*cv2.dilate(core,np.ones((9,9))),near*(1-ss(L,olmax-25,olmax-5)))
    a=ss(L,lo,hi)
    blue=ss(B-R,14,26)*ss(L2,45,60); a=np.maximum(a,blue)
    w=np.clip((L-lo)/(105-lo),0,1)[...,None]; a=a[...,None]
    r=(DK+(PG-DK)*a)*(1-o[...,None])+(DK+(OL-DK)*w)*o[...,None]
    if fg is not None: r=PG*(1-fg[...,None])+r*fg[...,None]
    return r.clip(0,255).astype(np.uint8)
sg=None
def man(i):
    global sg
    if sg is None: sg=ort.InferenceSession('/home/claude/promo/human.onnx')
    r=cv2.cvtColor(i,cv2.COLOR_BGR2RGB).astype(np.float32)/255
    m=sg.run(None,{sg.get_inputs()[0].name:(cv2.resize(r,(1024,1024))-.5).transpose(2,0,1)[None]})[0][0,0]
    return cv2.resize((m-m.min())/(m.max()-m.min()),(i.shape[1],i.shape[0]))
PR={1:dict(lo=42,hi=150,olmax=150,gb=(19,25)),3:dict(lo=55,hi=170),4:dict(lo=62,hi=138,olmax=138,white=225),2:dict(lo=72,hi=165)}
PH=False
def do(n,i,ph=False):
    if n!=2: return tri(i,**PR[n])
    m=man(i); H,W=m.shape; T=678
    f=i.astype(np.float32); L=lum(f); f2=cv2.GaussianBlur(f,(0,0),1.5)
    M=(m>.5).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(M); M=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    # 腕と体のすき間に残った背景（青緑の椅子）を抜く
    g=((f2[...,1]-f2[...,2]>7)&(lum(f2)<92)).astype(np.uint8); g[:430]=0; g[T:]=0; gap=np.zeros_like(g); gap[525:674,440:565]=1; gap[525:655,822:885]=1; gr=f2[...,1]-f2[...,2]; lf=(gr>(7 if ph else 2))&(L<105); lf=cv2.morphologyEx((lf*gap).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((13,13)))>0; gp=((np.where(np.arange(W)[None]<700,lf,gr>2))&(L>36)&(L<105)).astype(np.uint8)*gap; g[gap>0]=0; g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((5,5))); g=cv2.dilate(g,np.ones((7,7)))
    n,l,st,_=cv2.connectedComponentsWithStats(g)
    for k in range(1,n):
        if st[k,4]>500 and st[k,3]>72 and not(560<st[k,0]+st[k,2]/2<740 and st[k,3]<200): M[l==k]=0
    M[T+4:]=np.where(M[T+4:]>0,M[T+4:],0)
    fg=cv2.GaussianBlur(M.astype(np.float32),(0,0),.8)
    tan=np.maximum(ss(f2[...,2]-f2[...,0],12,26),ss(lum(f2),85,100)*(1-ss(lum(f2),150,165))); low=np.zeros((H,W),np.uint8); cv2.fillPoly(low,[np.int32([[0,T+42],[118,T],[W-118,T],[W,T+42],[W,H],[0,H]])],1); low=low.astype(np.float32)
    r=tri(i,**PR[2]).astype(np.float32); keep=np.maximum(fg,low*np.maximum(1-tan,1-ss(L,72,100))); r=PG*(1-keep[...,None])+r*keep[...,None]
    gp=gp*(M>0)
    # 腕と体のすき間は、元の線を残して中だけ紙の色にする
    gp=cv2.morphologyEx(cv2.morphologyEx(gp,cv2.MORPH_CLOSE,np.ones((5,5))),cv2.MORPH_OPEN,np.ones((3,3)))
    e=cv2.GaussianBlur(cv2.erode(gp,np.ones((3,3))).astype(np.float32),(0,0),.8)[...,None]; r=r*(1-e)+PG*e
    # 机のふちに残る灰色の帯を線にする
    b=np.zeros((H,W),bool); lr=lum(r); b[T-5:T+14,430:930]=(lr[T-5:T+14,430:930]>75)&(lr[T-5:T+14,430:930]<228)
    b=cv2.morphologyEx(b.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,25))); r[cv2.dilate(b,np.ones((5,5)))>0]=PG
    cx=np.where(b.any(0))[0]
    for x in cx: r[T-1:T+2,x]=DK
    ln=np.zeros((H,W),np.uint8); cv2.polylines(ln,[np.int32([[0,T+42],[118,T],[W-118,T],[W,T+42]])],False,255,4,cv2.LINE_AA)
    k=(ln/255.*(1-fg)*(1-low*(1-tan)*(L>150)))[...,None]; r=r*(1-k)+DK*k
    # 体の外側の輪郭線
    c,_=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=np.zeros((H,W),np.uint8)
    for q in c:
        if len(q)<60: continue
        q=q[:,0].astype(np.float32); w=9; ker=np.ones(w)/w; e=np.vstack([q[-w:],q,q[:w]]); q=np.stack([np.convolve(e[:,j],ker,'same')[w:-w] for j in(0,1)],1)
        cv2.polylines(o,[np.int32(np.round(q*16))],True,255,3,cv2.LINE_AA,4)
    o[T+2:]=0; k=(o/255.)[...,None]; r=r*(1-k)+DK*k
    return r.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        os.makedirs(f'f{n}',exist_ok=True); os.makedirs(f'k{n}',exist_ok=True)
        if not glob.glob(f'f{n}/*'): os.system(f'ffmpeg -y -loglevel error -i {n}.mp4 f{n}/%04d.png')
        F=sorted(glob.glob(f'f{n}/*.png')); p=None; d=[]
        for f in F:
            g=cv2.resize(cv2.imread(f,0),(341,192),interpolation=cv2.INTER_AREA).astype(np.float32); d.append(0 if p is None else float(np.abs(g-p).mean())); p=g
        s=[sum(d[k::3]) for k in range(3)]; print(n,len(F),[round(x) for x in s],'big',[(k,round(x,1)) for k,x in enumerate(d) if x>5])
