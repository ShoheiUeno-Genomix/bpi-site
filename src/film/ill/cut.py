# 2x2で作ったイラストを1点ずつ切り出し、地の色と余白をそろえて1280x720にする
import cv2,numpy as np,os
U='/mnt/user-data/uploads/Downloads/'; BG=np.array([239,244,240],np.float32)
A=cv2.imread(U+'bpi-ill-colall.png'); S={'c%d'%(k+1):A[1024*k:1024*k+1024] for k in range(3)}
for n,f in(('c4','col4'),('ha1','hospA1'),('ha2','hospA2'),('hb1','hospB1')): S[n]=cv2.imread(U+f'bpi-ill-{f}.png')
M={'c1':['first-week','babycar-childseat','birth-money-setagaya','medical-deduction'],'c2':['ninshin-todoke-otto','otto-dairi-setagaya','checkup-questions','mutsu-bunben'],
'c3':['ikukyu-boss','papa-ikukyu','hokatsu-setagaya','ryoshin-gakkyu'],'c4':['tsuwari','couple-10','ai-paperwork','ai-form-agent'],
'ha1':['h-10987','h-10173','h-10168','h-11187'],'ha2':['h-10851','h-11129','h-10931','h-town'],'hb1':['h-10379','h-10426','h-10135','h-10981']}
os.makedirs('out',exist_ok=True); T=[]
def split(d,axis,lo,hi):  # 中央付近でいちばん絵の少ない線で分ける
    s=d.sum(axis); s=np.convolve(s,np.ones(9),'same'); return lo+int(np.argmin(s[lo:hi]))
for n,ns in M.items():
    i=S[n].astype(np.float32); bg=np.median(i.reshape(-1,3),0); i=np.clip(i*(BG/bg),0,255); d=(np.abs(i-BG).sum(2)>40).astype(np.float32)
    y=split(d,1,440,580)
    for r in(0,1):
        yy=(0,y) if r==0 else (y,1024); x=split(d[yy[0]:yy[1]],0,690,850)
        for c in(0,1):
            xx=(0,x) if c==0 else (x,1536); q=i[yy[0]:yy[1],xx[0]:xx[1]]; e=d[yy[0]:yy[1],xx[0]:xx[1]]
            e=cv2.morphologyEx(e,cv2.MORPH_OPEN,np.ones((2,2))); ys,xs=np.where(e>0); q=q[ys.min():ys.max()+1,xs.min():xs.max()+1]
            k=min(1000/q.shape[1],580/q.shape[0]); q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
            if n[0]=='h':  # 緑の濃さをコラムの絵にそろえ、窓の黄色みを地の色に
                g=np.clip((q[...,1:2]-q[...,0:1]-14)/70,0,1); lum=q[...,1:2]; q=np.where((g>.05)&(lum>95),q*(1-g)+np.array([52,122,92],np.float32)*g,q)
                yl=(q[...,2]>225)&(q[...,1]>225)&(q[...,0]<232); q[yl]=BG
            f=np.abs(q-BG).sum(2,keepdims=True); q=np.where(f<26,BG,q)
            o=np.tile(BG,(720,1280,1)); a=(720-q.shape[0])//2; b=(1280-q.shape[1])//2; o[a:a+q.shape[0],b:b+q.shape[1]]=q; o=np.clip(o,0,255).astype(np.uint8)
            nm=ns[r*2+c]; cv2.imwrite(f'out/{nm}.png',o); cv2.imwrite(f'out/{nm}.webp',o,[cv2.IMWRITE_WEBP_QUALITY,82]); cv2.imwrite(f'out/{nm}.jpg',o,[1,86]); T.append(cv2.resize(o,(480,270),interpolation=cv2.INTER_AREA)); cv2.rectangle(T[-1],(0,0),(479,269),(180,180,180),1)
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(T[j:j+4]) for j in range(0,28,4)]))
