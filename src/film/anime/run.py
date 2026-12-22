import sys,os,glob,cv2,time; sys.path.insert(0,'/home/claude/promo'); sys.path.insert(0,'/home/claude/promo/st')
from keys import do
from interp import I
q=I(-1); CUT={4:(27,42)}   # この番号のキーの直前は場面の飛び（補間しない）
for n in(2,1,4):
    os.makedirs(f'r{n}',exist_ok=True); F=sorted(glob.glob(f'f{n}/*.png')); ks=list(range(0,len(F),3)); t=time.time()
    if n==4: ks=[k for k in ks if not 204<k<212]
    K=[do(n,cv2.imread(F[k])) for k in ks]; print(n,'keys',time.time()-t,flush=True)
    for a in range(len(ks)):
        k=ks[a]; nx=ks[a+1] if a+1<len(ks) else k+3
        cv2.imwrite(f'r{n}/{k:04d}.png',K[a],[16,1])
        cut=a+1>=len(ks) or (nx//3) in CUT.get(n,()) or nx-k>3
        m=nx-k
        if cut: o=[K[a]]*(m-1)
        else: o=q.pair(K[a],K[a+1],[j/m for j in range(1,m)])
        for j,x in enumerate(o,1): cv2.imwrite(f'r{n}/{k+j:04d}.png',x,[16,1])
    print(n,'done',time.time()-t,flush=True)
os.makedirs('r3',exist_ok=True)
for k,f in enumerate(sorted(glob.glob('f3/*.png'))): cv2.imwrite(f'r3/{k:04d}.png',do(3,cv2.imread(f)),[16,1])
open('done','w').write('1')
