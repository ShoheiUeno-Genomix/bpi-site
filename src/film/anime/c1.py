import cv2,numpy as np
def c1(r):
    R=r.astype(np.int32); L=.114*R[...,0]+.587*R[...,1]+.299*R[...,2]
    green=(R[...,1]-R[...,0]>30).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(green,connectivity=8)
    small=np.isin(l,[k for k in range(1,n) if st[k,4]<1500 and st[k,0]>740 and (st[k,1]>540 or (st[k,1]>400 and st[k,2]<70))])
    # 灰色の面（椅子の背）
    g=((L>120)&(green==0)).astype(np.uint8); g[:400]=0; g[672:]=0; g[:,:740]=0; g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((5,5)))
    d=cv2.dilate((green>0).astype(np.uint8)*(~small),np.ones((5,5)))
    out=r.copy(); s2=cv2.dilate(small.astype(np.uint8),np.ones((5,5)))*(L>95)>0
    out[((g>0)|s2|small)&(d==0)]=(239,244,240); return out
