import cv2,numpy as np
from rife_ncnn_vulkan_python import Rife
MODEL='/tmp/rife/x/rife-ncnn-vulkan-20221029-ubuntu/rife-v4.6'
class I:
    def __init__(s,gpu=-1): s.r=Rife(gpuid=gpu,model=MODEL,num_threads=2)
    def pair(s,a,b,ts):
        d=np.abs(a.astype(np.int16)-b).max(2)>10
        d=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2)))
        ys=np.where(d.any(1))[0]; xs=np.where(d.any(0))[0]
        if not len(ys): return [a.copy() for _ in ts]
        H,W=a.shape[:2]; p=40
        def rng(lo,hi,N):
            lo=max(0,lo-p); hi=min(N,hi+p); n=-(-(hi-lo)//64)*64; n=min(n,N//32*32); lo=min(lo,N-n); return lo,lo+n
        y0,y1=rng(ys[0],ys[-1]+1,H); x0,x1=rng(xs[0],xs[-1]+1,W)
        A=np.ascontiguousarray(a[y0:y1,x0:x1]); B=np.ascontiguousarray(b[y0:y1,x0:x1]); out=[]
        for t in ts:
            o=a.copy(); o[y0:y1,x0:x1]=s.r.process_cv2(A,B,t); out.append(o)
        return out
if __name__=='__main__':
    import time,glob
    K=[cv2.imread(f'ill/k2/{j:04d}.png') for j in(40,41,42)]
    for g in(-1,0):
        try:
            q=I(g); t=time.time(); o=q.pair(K[0],K[1],[1/3,2/3]); t1=time.time(); o2=q.pair(K[1],K[2],[1/3,2/3]); print(g,t1-t,time.time()-t1); cv2.imwrite(f'/tmp/i{g}.png',o[0])
        except Exception as e: print(g,'ERR',e)
