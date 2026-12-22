import re,os; os.chdir('/home/claude/promo')
src=open('edit40.py').read()
a=src.index("fa=sorted("); b=src.index("class V:"); src=src[:a]+"R={n:sorted(glob.glob('hs/'+('y' if n in('3','4b') else 'x' if n in('1','2d','5b') else 'r')+n+'/*.png')) for n in('1','2d','3','4b','5b','6a')}\n"+src[b:]
src=src.replace("V('appscene2.mp4')","V('appscene4.mp4')")
src=src.replace("T1=txt('ひとりで、全部を抱えなくていい。',74,640)","T1=txt('「任せて」が、うれしかった。',74,640)")
a=src.index("SC=[(0,9.35"); b=src.index("def frame(t):")
src=src[:a]+'''SEG={'1':[(.5,5.5,1),(5.5,5.51,.02)],'2d':[(.2,7.8,1.15)],'3':[(.3,8.8,1),(8.8,11.6,2)],'4b':[(.2,7.35,.93)],'5b':[(.4,3.68,1),(4.42,7.5,1)],'6a':[(.9,7.6,1)]}
def remap(n,t):
    for a,b,v in SEG[n]:
        L=(b-a)/v
        if t<L: return a+t*v
        t-=L
    return SEG[n][-1][1]
length=lambda n:sum((b-a)/v for a,b,v in SEG[n])
def scene(n,crop=None):
    def f(t):
        s=remap(n,t); return fit(cv2.imread(R[n][max(0,min(len(R[n])-1,int(round(s*24))))]),crop)
    return f
X=.5; S1=0; S2=S1+length('1')-X; S3=S2+length('2d')-X; S4=S3+length('3')-X; A2=S4+length('4b')-X; A2L=12.2; S5=A2+A2L-X; S6=S5+length('5b')-X; LO=S6+length('6a')-.4; DUR=LO+3.7
print('times',[round(x,2) for x in(S1,S2,S3,S4,A2,S5,S6,LO,DUR)])
SC=[(S1,S2+X,scene('1',(135,40,1080))),(S2,S3+X,scene('2d')),(S3,S4+X,scene('3',(50,15,1200))),(S4,A2+X,scene('4b',(52,8,1240))),(A2,S5+X,lambda t:v2(int(round((.05+t)*24)))),(S5,S6+X,lambda t:scene('5b',None if remap('5b',t)<4 else (105,14,1070))(t)),(S6,LO+.5,scene('6a',(52,8,1240))),(LO,DUR+1,logo)]
'''+src[b:]
src=src.replace("ease((t-a)/.4)","ease((t-a)/.5)")
a=src.index("            f=g if f is None"); b=src.index("    if t<.4:")
src=src[:a]+"            k=min(1,(t-a)/.5); P=np.full_like(g,BG)\n            if f is None or k>=1: f=g\n            else: f=cv2.addWeighted(f,1-ease(2*k),P,ease(2*k),0) if k<.5 else cv2.addWeighted(P,1-ease(2*k-1),g,ease(2*k-1),0)\n"+src[b:]
a=src.index("subprocess.run('ffmpeg"); b=src.index("exec(open('music.py')")
src=src[:a]+'''FX="highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-24dB:ratio=2:attack=15:release=180:makeup=2,aecho=0.9:0.5:23|37:"
for n in('1','2','3','4','5b','6a'): subprocess.run(f'ffmpeg -y -loglevel error -i hs/{n}.wav -af "{FX}{"0.16|0.12" if n in("2","4") else "0.06|0.04"}" hs/{n}x.wav',shell=True,check=True)
subprocess.run(['python3','hs/music50.py',*[str(x) for x in(S2,S3,S4,A2,S5,LO,DUR)]],check=True)
subprocess.run('ffmpeg -y -loglevel error -i m50.wav -ar 48000 m48.wav',shell=True,check=True)
SR=48000; n=int(DUR*SR); mix=np.zeros((n,2),np.float32)
def put(x,at,g,fi=.05,fo=.15):
    x=np.array(x*g,np.float32); a=int(fi*SR); b=int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; i=int(at*SR); m=min(len(x),n-i); mix[i:i+m]+=x[:m]
def act(x):
    r=4800; e=np.array([np.sqrt((x[i:i+r]**2).mean()) for i in range(0,len(x)-r,r)]); return np.percentile(e[e>.02],70)
SP=[]
def say(f,a,b,at):
    x=rd(f'hs/{f}x.wav'); put(x[int(a*SR):int(b*SR)],at,.13/act(x),.06,.12); SP.append((at,at+b-a))
VO=__VO__
for v in VO: say(*v)
M=rd('m48.wav'); T=np.arange(len(M))/SR; env=np.full(len(M),.6)
for a,b in SP: env=np.minimum(env,np.interp(T,[a-.35,a,b,b+.5],[.6,.27,.27,.6]))
put((M*env[:,None]).astype(np.float32),0,1,.01,.5)
'''+src[b:]
src=re.sub(r"for t in\(8\.95\+3\.6,8\.95\+4\.7\).*","",src)
src=src.replace("bpi40.mp4","bpi50.mp4")
# (元の音声, 切り出し開始, 終了, 置く時刻)。絵と口が合う場面は、絵と同じ時刻に置く
VO="[('1',.6,5.5,S1+.1),('2',3.75,7.45,S2+2.5),('3',.4,8.7,S3+.1),('4',.4,3.4,S4+.5),('4',4.6,7.3,S4+4.2),('5b',.5,3.68,S5+.1),('5b',4.9,7.1,S5+3.76),('6a',1.6,4.9,S6+.7)]"
src=src.replace('__VO__',VO)
exec(compile(src,'edit50','exec'))
