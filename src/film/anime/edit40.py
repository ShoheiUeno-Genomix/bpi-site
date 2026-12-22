import cv2,numpy as np,glob,subprocess,sys,os
sys.path.insert(0,'/home/claude/promo/src')
from recol import tri
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,24; BG=(239,244,240)
def fit(i,crop=None):
    if crop: x,y,w=crop; i=i[y:y+round(w*9/16),x:x+w]
    else: i=i[6:762]
    return cv2.resize(i,(W,H),interpolation=cv2.INTER_LANCZOS4)
fa=sorted(glob.glob('ill/o/*.png')); fp=sorted(glob.glob('src/rP/*.png')); fs=sorted(glob.glob('src/rS/*.png'))
class V:
    def __init__(s,p): s.c=cv2.VideoCapture(p); s.k=-1; s.f=None
    def __call__(s,n):
        while s.k<n:
            ok,f=s.c.read()
            if not ok: break
            s.f=f; s.k+=1
        return s.f
v1,v2=V('appscene.mp4'),V('appscene2.mp4')
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
LG=Image.open('/home/claude/film/logo.png'); h=270; LG=np.array(LG.resize((round(LG.width*h/LG.height),h),Image.LANCZOS))
def txt(s,size,y,w=700):
    ft=ImageFont.truetype('/home/claude/fonts/NotoSerifJP.ttf',size); ft.set_variation_by_axes([w]); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).text(((W-ft.getlength(s))/2,y),s,font=ft,fill=255); return np.array(m).astype(np.float32)/255
T1=txt('ひとりで、全部を抱えなくていい。',74,640)
gx=np.arange(W,dtype=np.float32)[None,:]
def logo(t):
    f=np.full((H,W,3),BG,np.uint8); a=ease((t-.35)/.9); y=300; x=(W-LG.shape[1])//2; k=LG[...,3:]/255.*a
    f[y:y+h,x:x+LG.shape[1]]=(f[y:y+h,x:x+LG.shape[1]]*(1-k)+LG[...,2::-1]*k).astype(np.uint8)
    r=np.clip((-100+(W+300)*ease((t-1.0)/1.5)-gx)/200,0,1); k=(T1*r)[...,None]
    return (f*(1-k)+np.array([27,48,38],np.float32)*k).astype(np.uint8)
def zoom(t,L,z0,z1): z=z0+(z1-z0)*ease(t/L); return z
SC=[(0,9.35,lambda t:fit(tri(cv2.imread(fa[min(len(fa)-1,int(round(t*FPS)))]),172))),
 (8.95,15.35,lambda t:v1(int(round(t*FPS)))),
 (14.95,23.0,lambda t:fit(cv2.imread(fp[min(len(fp)-1,int(round(t*FPS)))]),(96,10,1010))),
 (22.6,28.0,lambda t:v2(int(round(t*FPS)))),
 (27.6,36.8,lambda t:fit(cv2.imread(fs[min(len(fs)-1,int(round((t+.55)*FPS)))]))),
 (36.3,40.5,logo)]
DUR=40.5
def frame(t):
    f=None
    for a,b,fn in SC:
        if a<=t<b:
            g=fn(t-a)
            f=g if f is None else cv2.addWeighted(f,1-ease((t-a)/.4),g,ease((t-a)/.4),0)
    if t<.4: f=cv2.addWeighted(np.full_like(f,BG),1-ease(t/.4),f,ease(t/.4),0)
    return f
if len(sys.argv)>1:
    ts=[float(x) for x in sys.argv[1].split(',')]; S=[cv2.resize(frame(t),(480,270),interpolation=cv2.INTER_AREA) for t in ts]
    while len(S)%4: S.append(S[0]*0)
    cv2.imwrite('/tmp/e.jpg',np.vstack([np.hstack(S[i:i+4]) for i in range(0,len(S),4)]),[1,92]); sys.exit()
import wave
def rd(p): w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(np.float32)/32768
subprocess.run('ffmpeg -y -loglevel error -i src/P.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-24dB:ratio=2:attack=15:release=180:makeup=2,aecho=0.9:0.5:23|37:0.07|0.05" src/P2.wav && ffmpeg -y -loglevel error -i m40.wav -ar 48000 m48.wav',shell=True,check=True)
SR=48000; n=int(DUR*SR); mix=np.zeros((n,2),np.float32)
def put(x,at,g,fi=.05,fo=.3):
    x=x*g; a=int(fi*SR); b=int(fo*SR); x=x.copy(); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; i=int(at*SR); m=min(len(x),n-i); mix[i:i+m]+=x[:m]
A,P,S,M=rd('ill/a2.wav'),rd('src/P2.wav'),rd('src/S.wav'),rd('m48.wav')
pv=np.abs(P).max(); av=np.abs(A).max(); print('peaks',av,pv,np.abs(S).max(),np.abs(M).max())
put(A[:int(9.9*SR)],0,1,.02,1.3)
o=1.75; put(P[int(o*SR):int((o+8.0)*SR)],14.95,av/pv*.85,.2,.4)
o=.8; put(S[int(o*SR):int((o+9.1)*SR)],27.6,.35/max(.05,np.abs(S).max()),.3,.6)
env=np.interp(np.arange(len(M))/SR,[0,8.2,9.6,16.8,17.3,19.6,20.4,41],[.5,.5,.62,.62,.34,.34,.62,.72]); put((M*env[:,None]).astype(np.float32),0,1,.01,.8)
exec(open('music.py').read().split('def howto')[0]); SR=48000
tp=tap()
for t in(8.95+3.6,8.95+4.7): put(tp.astype(np.float32),t,.16,.001,.02)
mix/=max(1,np.abs(mix).max()/.95)
with wave.open('mix.wav','w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes((mix*32767).astype('<i2').tobytes())
ff=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 24 -i - -i mix.wav -map 0:v -map 1:a -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v libx264 -crf 15 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart bpi40.mp4'.split(),stdin=subprocess.PIPE)
for k in range(int(DUR*FPS)): ff.stdin.write(frame(k/FPS).tobytes())
ff.stdin.close(); print(ff.wait())
