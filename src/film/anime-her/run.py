import sys,os,glob,cv2,time,numpy as np; sys.path.insert(0,'/home/claude/promo'); sys.path.insert(0,'/home/claude/promo/hs')
from keys0 import tri
from interp import I
P={'6a':dict(lo=62,hi=150,olmax=150,gb=(16,24)),'2d':dict(lo=62,hi=135,olmax=135,gb=(24,34)),'1':dict(lo=62,hi=160,olmax=175,gb=(16,24)),'2c':dict(lo=46,hi=165,olmax=150,gb=(16,24)),'3':dict(lo=60,hi=165,olmax=150,gb=(16,24)),'4b':dict(lo=60,hi=145,olmax=150,gb=(16,24)),'5b':dict(lo=62,hi=150,olmax=150,gb=(16,24))}
tri0=tri
def tri(i,**k):
    return tri0(np.clip(i.astype(np.float32)*1.28,0,255) if k['lo']==46 else i,**k)
def clean(r):  # 椅子などに残る灰色の面を紙の色に
    R=r.astype(np.int16); L=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY); g=((L>95)&(L<232)&(R[...,1]-R[...,0]<25)).astype(np.uint8)
    m=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((9,9))); m=cv2.dilate(m,np.ones((7,7)))&g; r[m>0]=(239,244,240); return r
q=I(-1)
for n in sys.argv[1:]:
    os.makedirs('r'+n,exist_ok=True); F=sorted(glob.glob(f'f{n}/*.png')); t=time.time()
    S=[cv2.resize(cv2.imread(f,0),(336,192),interpolation=cv2.INTER_AREA).astype(np.float32) for f in F]
    d=[0]+[float(np.abs(a-b).mean()) for a,b in zip(S,S[1:])]; s=[sum(d[k::3]) for k in range(3)]; off=int(np.argmax(s))
    ks=[0]+[k for k in range(off,len(F),3) if k>0]; print(n,len(F),'phase',[round(x,1) for x in s],'jumps',[(k,round(d[k],1)) for k in ks if d[k]>4],flush=True)
    if max(s)<1.35*min(s):
        for k,f in enumerate(F): cv2.imwrite(f'r{n}/{k:04d}.png',clean(tri(cv2.imread(f),**P[n])),[16,1])
        print(n,'direct',round(time.time()-t),flush=True); open(f'done{n}','w').write('1'); continue
    K=[clean(tri(cv2.imread(F[k]),**P[n])) for k in ks]
    for a,k in enumerate(ks):
        cv2.imwrite(f'r{n}/{k:04d}.png',K[a],[16,1]); nx=ks[a+1] if a+1<len(ks) else len(F); m=nx-k
        if m<2: continue
        o=[K[a]]*(m-1) if a+1>=len(ks) or d[nx]>9 else q.pair(K[a],K[a+1],[j/m for j in range(1,m)])
        for j,x in enumerate(o,1): cv2.imwrite(f'r{n}/{k+j:04d}.png',x,[16,1])
    print(n,'done',round(time.time()-t),flush=True); open(f'done{n}','w').write('1')
