# 3色化した絵の後処理：場面1の机の端に見える指のかけらを服の色で塗る／服の中の白いにじみを消す
import cv2,glob,os,numpy as np
OL=np.array([48,110,84],np.int16)
def halo(i,k=7):
    d=np.abs(i.astype(np.int16)-OL).sum(2); ol=(d<60).astype(np.uint8)
    L=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY); li=(L>105).astype(np.uint8)
    thin=li&(1-cv2.morphologyEx(li,cv2.MORPH_OPEN,np.ones((k,k),np.uint8)))
    fr=cv2.blur(ol.astype(np.float32),(25,25)); lf=cv2.blur((L>225).astype(np.float32),(25,25))
    m=(thin>0)&(fr>.52)&(lf<.22); i[m]=OL
    c=i.astype(np.int16); g=((L>100)&(L<226)&(np.abs(c[...,1]-c[...,0])<22)).astype(np.uint8)
    g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((4,4),np.uint8)); g=cv2.dilate(g,np.ones((5,5),np.uint8))
    dk=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)<78; i[(g>0)&(fr>.22)&~dk]=OL; return i
for n in('2d','4b'):
    os.makedirs('hs/x'+n,exist_ok=True)
    for f in sorted(glob.glob(f'hs/r{n}/*.png')): cv2.imwrite(f.replace('/r'+n,'/x'+n),halo(cv2.imread(f),7 if n=='2d' else 13),[16,1])
os.makedirs('hs/x1',exist_ok=True)
for f in sorted(glob.glob('hs/r1/*.png'))[:134]:
    i=cv2.imread(f); b=i[506:519,890:972]; L=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY); b[:]=OL; cv2.imwrite(f.replace('/r1','/x1'),i,[16,1])

# 第三者チェックで見つかった一瞬の乱れ（手が重なるコマ）を前後のコマに置き換える
P='hs/x1/%04d.png'
for k in range(21,30): cv2.imwrite(P%k,cv2.imread(P%(20 if k<25 else 30)),[16,1])
os.makedirs('hs/x3',exist_ok=True)
import shutil
for f in sorted(glob.glob('hs/r3/*.png')): shutil.copy(f,f.replace('/r3','/x3'))
for k,j in((49,48),(50,48),(51,52)): shutil.copy('hs/r3/%04d.png'%j,'hs/x3/%04d.png'%k)
# 場面5の後半：ほめられている夫の口元を、控えめな笑みに
os.makedirs('hs/x5b',exist_ok=True)
def bez(a,b,c,n=40): t=np.linspace(0,1,n)[:,None]; return (1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c)
for f in sorted(glob.glob('hs/r5b/*.png')):
    k=int(f[-8:-4]); o=f.replace('/r5b','/x5b')
    if k<104: shutil.copy(f,o); continue
    i=cv2.imread(f); i[248:271,390:431]=(239,244,240)
    pts=(bez((397,256.5),(411,264.5),(425,254))*16).round().astype(np.int32)
    cv2.polylines(i,[pts],False,(60,78,69),2,cv2.LINE_AA,4); cv2.imwrite(o,i,[16,1])
