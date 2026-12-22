import re
src=open('edit40.py').read()
a=src.index("fa=sorted("); b=src.index("class V:"); src=src[:a]+"R={n:sorted(glob.glob(f'st/r{n}/*.png')) for n in(1,2,3,4)}\n"+src[b:]
a=src.index("SC=[(0,9.35"); b=src.index("def frame(t):")
src=src[:a]+'''SEG={1:[(.5,9.0,1),(9.0,11.5,1.5)],2:[(.3,6.0,1),(6.0,7.3,2),(7.3,10.5,1)],3:[(.4,7.6,1.5)],4:[(.5,3.0,1),(3.0,5.9,1.4),(5.9,10.6,1)]}
def remap(n,t):
    for a,b,v in SEG[n]:
        L=(b-a)/v
        if t<L: return a+t*v
        t-=L
    return SEG[n][-1][1]
length=lambda n:sum((b-a)/v for a,b,v in SEG[n])
CUTS={4:(81/24,126/24,208/24)}; CD=5/24
def scene(n,crop=None):
    def f(t):
        s=remap(n,t); g=lambda x:fit(cv2.imread(R[n][max(0,min(len(R[n])-1,int(round(x*24))))]),crop)
        o=g(s)
        for c in CUTS.get(n,()):
            if c<=s<c+CD and c>8: o=cv2.addWeighted(g(c-2/24),1-ease((s-c)/CD),o,ease((s-c)/CD),0)
        return o
    return f
S1=0; S2=S1+length(1)-.35; A1=S2+length(2)-.35; A1L=3.8; S3=A1+A1L-.35; A2=S3+length(3)-.35; A2L=3.0; S4=A2+A2L-.35; LO=S4+length(4)-.4; DUR=LO+3.7
print('times',[round(x,2) for x in(S1,S2,A1,S3,A2,S4,LO,DUR)])
SC=[(S1,S2+.35,scene(1)),(S2,A1+.35,scene(2)),(A1,S3+.35,lambda t:v1(int(round((.3+t*1.36)*24)))),(S3,A2+.35,scene(3,(50,14,1150))),(A2,S4+.35,lambda t:v2(int(round((.1+t*1.5)*24)))),(S4,LO+.4,scene(4)),(LO,DUR+1,logo)]
'''+src[b:]
src=src.replace("ease((t-a)/.4)","ease((t-a)/.35)")
a=src.index("subprocess.run('ffmpeg"); b=src.index("exec(open('music.py')")
src=src[:a]+'''FX="highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-24dB:ratio=2:attack=15:release=180:makeup=2,aecho=0.9:0.5:23|37:0.06|0.04"
for n in(1,2,4): subprocess.run(f'ffmpeg -y -loglevel error -i st/{n}.wav -af "{FX}" st/{n}b.wav',shell=True,check=True)
subprocess.run('ffmpeg -y -loglevel error -ss 0.4 -t 7.2 -i st/3.wav -af atempo=1.5 st/3b.wav && ffmpeg -y -loglevel error -i m41.wav -ar 48000 m48.wav',shell=True,check=True)
SR=48000; n=int(DUR*SR); mix=np.zeros((n,2),np.float32)
def put(x,at,g,fi=.05,fo=.15):
    x=np.array(x*g,np.float32); a=int(fi*SR); b=int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; i=int(at*SR); m=min(len(x),n-i); mix[i:i+m]+=x[:m]
def act(x):  # 声のある部分だけの音量
    r=4800; e=np.array([np.sqrt((x[i:i+r]**2).mean()) for i in range(0,len(x)-r,r)]); return np.percentile(e[e>.02],70)
for k,at in((1,S1),(2,S2),(4,S4)):
    x=rd(f'st/{k}b.wav'); g=.13/act(x); t=at; print(k,round(float(g),2))
    for a,b,v in SEG[k]:
        L=(b-a)/v; put(x[int(a*SR):int((a+L+.08)*SR)],t,g,.03,.08); t+=L
x=rd('st/3b.wav'); put(x,S3,.32/np.abs(x).max(),.1,.4)
M=rd('m48.wav'); env=np.interp(np.arange(len(M))/SR,[0,9.6,10,18.6,19,29,29.8,38,38.6,43],[.5,.5,.26,.26,.62,.62,.42,.42,.7,.7]); put((M*env[:,None]).astype(np.float32),0,1,.01,.5)
'''+src[b:]
src=re.sub(r"for t in\(8\.95\+3\.6,8\.95\+4\.7\).*","for t in((3.6-.3)/1.36,(4.7-.3)/1.36): put(tp.astype(np.float32),A1+t,.16,.001,.02)",src)
src=src.replace("bpi40.mp4","bpi41.mp4")
exec(compile(src,'edit41','exec'))
