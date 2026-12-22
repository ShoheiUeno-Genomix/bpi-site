# 半袖で描かれた2場面の腕に、手首までの長袖を描き足す（絵の線と動きはそのまま）
import cv2,glob,os,sys,numpy as np
from skimage.graph import MCP_Geometric
OL=np.array([48,110,84],np.float32); DK=np.array([27,48,38],np.float32); PA=np.array([239,244,240],np.float32)
LP=240.;LD=42.
def geo(ok,seeds,lim):
    m=MCP_Geometric(np.where(ok,1.,np.inf),fully_connected=True); c,_=m.find_costs(seeds,max_cumulative_cost=None) if False else m.find_costs(seeds)
    return c
def paint(i,box,seed,lim,hem,erase=(34,13)):
    x0,y0,x1,y1=box; r=i[y0:y1,x0:x1]; L=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY); ok=L>165
    sx,sy=int(seed[0]-x0),int(seed[1]-y0)
    ys,xs=np.where(ok[max(0,sy-7):sy+8,max(0,sx-7):sx+8])
    if not len(ys): return i,0
    j=np.argmin((ys-7)**2+(xs-7)**2); s=(int(ys[j]+max(0,sy-7)),int(xs[j]+max(0,sx-7)))
    c=geo(ok,[s],lim); f=(c<lim); n=int(f.sum())
    d=cv2.dilate(f.astype(np.uint8),np.ones((5,5),np.uint8))>0
    rest=ok&~f&(c<lim+9)                       # 手の側（塗らない）
    a=np.clip((L.astype(np.float32)-LD)/(LP-LD),0,1)[...,None]
    sat=(np.abs(r.astype(np.int16)-OL).sum(2)<70)
    m=d&~rest&~sat; new=DK*(1-a)+OL*a; r2=r.astype(np.float32); r2[m]=new[m]
    e=cv2.dilate(f.astype(np.uint8),np.ones((4,4),np.uint8))&cv2.dilate(rest.astype(np.uint8),np.ones((4,4),np.uint8))  # 袖口の線
    e=cv2.GaussianBlur(cv2.dilate(e,np.ones((2,2),np.uint8)).astype(np.float32),(0,0),.5)[...,None]; r2=r2*(1-e)+DK*e
    # もとの半袖の縁の線を消して、1枚の袖につなげる
    hx,hy=hem[0]-x0,hem[1]-y0; Y,X=np.mgrid[0:r.shape[0],0:r.shape[1]]
    G=cv2.cvtColor(np.clip(r2,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY); wh=cv2.dilate((G>125).astype(np.uint8),np.ones((13,13),np.uint8))
    z=(np.abs(X-hx)<erase[0])&(np.abs(Y-hy)<erase[1])&(wh==0); r2[z]=OL
    i[y0:y1,x0:x1]=np.clip(r2,0,255).astype(np.uint8); return i,n
def key(K,k): t=[a[0] for a in K]; return [float(np.interp(k,t,[a[j] for a in K])) for j in range(1,len(K[0]))]
S=1.0453; X0,Y0=640,300
# 場面3: コマ, 縁のx, 縁のy, 腕の長さ
N=[(6,370,188,146),(42,368,184,148),(46,357,181,186),(48,353,180,188),(52,328,173,165),(60,332,172,165),(72,322,172,165),(78,344,180,182),(84,355,184,185),(86,358,185,196),(88,362,187,900),(90,363,187,900),(300,363,186,900)]
R=[(44,142,176,40),(48,138,175,46),(52,130,172,112),(60,127,171,112),(72,125,171,110),(78,133,176,95),(84,138,178,108),(86,141,179,118),(88,145,180,900),(90,147,180,900),(300,150,181,900)]
# 半袖の広がった先を落とし、肩から腕までなめらかな線にする：コマ, A(肩側), T(先), B(腕側)
RT=[(0,1044,377,1081,470,1056,484),(42,1041,380,1072,475,1046,487),(48,1035,389,1059,480,1028,493),(52,1037,402,1049,488,1016,493),(60,1030,385,1044,492,1008,498),(72,1030,385,1041,493,1006,499),(78,1038,401,1058,480,1028,490),(84,1039,384,1071,472,1045,488),(90,1042,379,1077,472,1051,490),(300,1044,377,1078,468,1053,491)]
LT=[(46,787,389,753,462,773,497),(48,786,389,753,462,772,497),(50,785,390,750,464,769,488),(52,783,392,747,467,765,481),(60,777,390,742,466,761,484),(72,775,390,741,465,759,484),(78,784,388,751,464,772,480),(84,792,388,759,465,776,484),(90,793,390,761,464,780,489),(300,794,390,762,463,781,490)]
PLATE=cv2.imread('x3/0060.png')
def bez(a,b,c,n=30): t=np.linspace(0,1,n)[:,None]; return (1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c)
def trim(i,K,k,side):
    ax,ay,tx,ty,bx,by=key(K,k); A,B_,T=(ax,ay),(bx,by),(tx,ty)
    G=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)
    # A と B を、実際の輪郭線の上に合わせる
    def snap(x,y,w):
        x0=int(x)-w; row=G[int(y),x0:x0+2*w]; d=np.where(row<75)[0]
        return x if not len(d) else x0+float(d[-1] if side>0 else d[0])-side*1.5
    ax=snap(ax,ay,14); bx=snap(bx,by,4 if side<0 and k>=88 else 9); b2=snap(bx,by+20,9); c=((ax+bx)/2+side*5,(ay+by)/2-6)
    cv=bez((ax,ay),c,(bx,by)); m=np.zeros(G.shape,np.uint8); lim=1085
    out=np.vstack([cv,[[bx+side*3.5,by+4],[bx+side*4,by+13],[bx+side*12,max(ty,by)+17],[(tx+bx)/2+side*8,max(ty,by)+16],[tx+side*7,ty+9],[tx+side*7,ty-9],[ax+side*7,ay-3]]]); out[:,0]=np.minimum(out[:,0],lim)
    cv2.fillPoly(m,[np.round(out).astype(np.int32)],1); i[m>0]=PA
    if side>0:  # 椅子の横木の続き
        r=i.copy(); r[430:530,1052:1100]=PLATE[430:530,1052:1100]; cv2.line(r,(1012*16,int(457.5*16)),(1054*16,466*16),(27,48,38),3,cv2.LINE_AA,4); i[m>0]=r[m>0]
    n=np.zeros(G.shape,np.uint8); cv2.fillPoly(n,[np.round(np.vstack([cv[12:],[[bx-side*4,by+9],[bx-side*24,by+9],[bx-side*24,by-26]]])).astype(np.int32)],1); i[n>0]=OL
    cv2.line(i,(int(bx*16),int(by*16)),(int(b2*16),int((by+20)*16)),(27,48,38),3,cv2.LINE_AA,4); cv2.polylines(i,[(cv*16).round().astype(np.int32)],False,(27,48,38),3,cv2.LINE_AA,4); return i
if __name__=='__main__':
    only=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None; w=sys.argv[1]
    os.makedirs('y'+w,exist_ok=True)
    for f in sorted(glob.glob(f'x{w}/*.png')):
        k=int(f[-8:-4])
        if w=='3' and k==139: f=f.replace('0139','0138')  # 紙と腕の線がつながり塗りがはみ出すコマ
        if only and k not in only: continue
        i=cv2.imread(f)
        if w=='3':
            x,y,l=key(N,k); h0=h=(X0+x*S,Y0+y*S); i,a=paint(i,(820,430,1120,628),(h[0]+2,h[1]+16),l*S,h)
            b=0
            if k>=46: x,y,l=key(R,k); h=(X0+x*S,Y0+y*S); i,b=paint(i,(640,430,860,628),(h[0]+0,h[1]+18),l*S,(h[0]-3,h[1]),(11,12))
            i=trim(i,RT,k,1)
            if k>=46: i=trim(i,LT,k,-1)
            if k<44 or k>=85: cv2.line(i,(int((h0[0]-37)*16),int((h0[1]+1)*16)),(int((h0[0]-19)*16),int((h0[1]+16)*16)),(27,48,38),3,cv2.LINE_AA,4)
            q=i[int(h0[1])-16:int(h0[1])+24,int(h0[0])-58:int(h0[0])-4]; L=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY); ng=((L>100)&(np.abs(q.astype(int)-OL).sum(2)>60)).astype(np.uint8)
            nn,lb,st,_=cv2.connectedComponentsWithStats(ng,connectivity=4)
            for j in range(1,nn):
                if st[j,4]<170: q[cv2.dilate((lb==j).astype(np.uint8),np.ones((3,3),np.uint8))>0]=OL
            if only: print(k,a,b)
        else:
            i,a=paint(i,(930,470,1180,640),(1140,506),152,(1138,488),(24,12)); i,b=paint(i,(880,470,975,540),(945,499),62,(966,478),(10,10))
            q=i[380:492,945:1005]; L=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY)  # 袖に残る灰色と白のかけら
            gr=((L>100)&(L<228)&(np.abs(q[...,1].astype(int)-q[...,0])<20)).astype(np.uint8); gr=cv2.dilate(cv2.morphologyEx(gr,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),np.ones((5,5),np.uint8)); q[(gr>0)&(L>85)]=OL
            nn,lb,st,_=cv2.connectedComponentsWithStats((cv2.cvtColor(q,cv2.COLOR_BGR2GRAY)>110).astype(np.uint8),connectivity=4)
            for j in range(1,nn):
                if st[j,4]<160 and st[j,0]>0 and st[j,1]>0: q[lb==j]=OL
            if only: print(k,a,b)
        cv2.imwrite(f'y{w}/{k:04d}.png',i,[16,1])
