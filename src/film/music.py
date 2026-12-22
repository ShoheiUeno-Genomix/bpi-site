import tinysoundfont,numpy as np,wave
SR=44100; SF='/usr/share/sounds/sf2/TimGM6mb.sf2'
def render(ev,dur,progs,gain=-6):
    """ev: (時刻, 長さ, ch, 音, 強さ)。chごとに分けて返す"""
    out={}
    for ch,(prog,drum) in progs.items():
        s=tinysoundfont.Synth(samplerate=SR,gain=gain); i=s.sfload(SF); s.program_select(ch,i,128 if drum else 0,prog,drum)
        q=sorted([(t,1,n,v) for t,l,c,n,v in ev if c==ch]+[(t+l,0,n,0) for t,l,c,n,v in ev if c==ch],key=lambda x:(x[0],x[1])); buf=[];pos=0
        for t,on,n,v in q:
            k=int(t*SR)-pos
            if k>0: buf.append(np.frombuffer(bytes(s.generate(k)),np.float32).reshape(-1,2).copy()); pos+=k
            s.noteon(ch,n,v) if on else s.noteoff(ch,n)
        k=int(dur*SR)-pos
        if k>0: buf.append(np.frombuffer(bytes(s.generate(k)),np.float32).reshape(-1,2).copy())
        out[ch]=np.concatenate(buf)[:int(dur*SR)]
    return out
def rev(x,sec=2.4,mix=.25,seed=1):
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR
    ir=r.normal(size=(n,2))*np.exp(-t*4.2/sec*1.5)[:,None]; k=np.ones(12)/12
    ir=np.stack([np.convolve(ir[:,c],k,'same') for c in(0,1)],1); ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
    N=1<<int(np.ceil(np.log2(len(x)+n))); y=np.fft.irfft(np.fft.rfft(x,N,axis=0)*np.fft.rfft(ir,N,axis=0),N,axis=0)[:len(x)]
    return x*(1-mix*.4)+y*mix
def save(p,x,peak=.89):
    x=np.tanh(x/np.abs(x).max()*1.25)/np.tanh(1.25)*peak
    with wave.open(p,'w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
def whoosh(d,seed,lo=300,hi=4000):
    r=np.random.default_rng(seed); n=int(d*SR); x=r.normal(size=(n,2)); t=np.linspace(0,1,n); y=np.zeros_like(x); s=np.zeros(2)
    fc=lo+(hi-lo)*np.sin(np.pi*t)**2; a=1-np.exp(-2*np.pi*fc/SR)
    for i in range(n): s=s+a[i]*(x[i]-s); y[i]=s
    return y*(np.sin(np.pi*t)**2)[:,None]
def tap():
    n=int(.09*SR); t=np.arange(n)/SR; x=np.sin(2*np.pi*(1500*np.exp(-t*30)+500)*t)*np.exp(-t*60); return np.stack([x,x],1)
def ding(f=1318.5):
    n=int(1.1*SR); t=np.arange(n)/SR; x=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t)+.25*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*5); return np.stack([x,x],1)
def add(m,x,t,g):
    i=int(t*SR); n=min(len(x),len(m)-i); m[i:i+n]+=x[:n]*g
def howto():
    D=50.; b=.5; e=[]
    ch=[(48,[60,64,67,71]),(43,[59,62,67,74]),(45,[60,64,69,72]),(41,[57,60,65,72])]
    rng=np.random.default_rng(3)
    for bar in range(25):
        t=bar*2; root,c=ch[bar%4]; full=2<=bar<22; end=bar>=22
        if bar<2:
            for k in range(8): e.append((t+k*.25,.24,0,c[k%4]+12,54+k*3+bar*10))
            continue
        e+=[(t,1.95,1,n,58) for n in c]+[(t,1.95,1,n+12,40) for n in c[:2]]
        if end and bar==24: e+=[(t,2,0,n,70) for n in [48,60,64,67,72]]; continue
        for k in range(8):
            if k in(0,3,6) or bar%2 and k==5: e+=[(t+k*.25,.3,0,n,80-(k>0)*12) for n in c[:3]]
        pat=[0,2,1,3,2,1,3,2]
        for k in range(8): e.append((t+k*.25+.0,.22,2,c[pat[k]]+12,66+int(rng.integers(-6,8))))
        for k,(o,l) in enumerate([(0,.45),(.75,.2),(1,.45),(1.5,.4)]): e.append((t+o,l,3,root-12+(12 if k==1 else 0),92))
        if full:
            for k in range(4): e.append((t+k*b,.1,9,36,104 if k%2==0 else 92))
            for k in(1,3): e.append((t+k*b,.1,9,39,86))
            for k in range(8): e.append((t+k*.25,.05,9,42,48+18*(k%2)))
            if bar%4==1: e+=[(t+1.5+k*.125,.1,9,38,50+k*14) for k in range(4)]
            if bar in(2,6,11,14,17,20): e.append((t,1,9,49,78))
        mel=[(0,76),(.5,79),(.75,81),(1.25,79)] if bar%4==2 else [(0,83),(.75,79),(1.5,78)] if bar%4==3 else [(0,84),(.5,83),(1,79)] if bar%4==0 else [(0,81),(.75,77),(1.25,79)]
        if bar>=6: e+=[(t+o,.42,4,n,72) for o,n in mel]
    s=render(e,D,{0:(0,0),1:(48,0),2:(12,0),3:(33,0),4:(11,0),9:(0,1)})
    m=rev(s[0]*.9+s[1]*.55+s[2]*.8+s[4]*.55,2,.28)+s[3]*.95+s[9]*.85
    m/=np.abs(m).max(); f=np.ones(len(m)); k=int(1.6*SR); f[-k:]=np.linspace(1,0,k)**1.5; m*=f[:,None]
    for t in(6.0,7.1,8.2,13.4,16.6,22.6,24.6,33.5,34.4,35.2,36.0,37.1,38.4,40.7,41.7,42.3,42.9): add(m,tap(),t,.42)
    for i,t in enumerate((3.5,4.4,10.9,17.0,21.9,28.4,32.9,40.4,43.8)): w=whoosh(.75,i); add(m,w/np.abs(w).max(),t-.1,.3)
    for t in(9.5,24.2,39.1,46.7): add(m,ding(),t,.13)
    for i,t in enumerate((41.75,42.35,42.95)): add(m,ding(1046.5*[1,1.122,1.26][i]),t,.11)
    save('/home/claude/film/howto.wav',m)
def promo():
    D=38.; q=60/76; e=[]
    prog=[(45,[57,60,64]),(41,[57,60,65]),(48,[55,60,64]),(43,[55,59,62]),(45,[57,60,64]),(41,[57,60,65]),(48,[60,64,67]),(43,[59,62,67]),(41,[57,60,65]),(43,[59,62,67]),(48,[60,64,67]),(48,[60,64,67])]
    mel={1:[(0,76,2),(2,74,1),(3,72,1)],2:[(0,72,2),(2,69,2)],3:[(0,67,1.5),(1.5,69,.5),(2,71,2)],4:[(0,72,1.5),(1.5,74,.5),(2,76,2)],5:[(0,77,2),(2,76,1),(3,72,1)],6:[(0,79,2.5),(2.5,76,.5),(3,74,1)],7:[(0,74,2),(2,71,1),(3,74,1)],8:[(0,81,2),(2,79,1),(3,77,1)],9:[(0,79,2),(2,83,2)],10:[(0,84,4)]}
    for i,(r,c) in enumerate(prog):
        t=i*4*q; 
        if i<11:
            seq=[r,r+7,c[0]+12-12,c[1],c[2],c[1],c[0],c[1]]
            v=44+min(i,8)*3
            for k,n in enumerate(seq): e.append((t+k*q/2+np.random.default_rng(i*9+k).uniform(0,.012),q*1.6,0,n if n>40 else n+12,v+(8 if k==0 else 0)))
            e+=[(t+o*q,l*q*.98,0,n,62+min(i,8)*3) for o,n,l in mel.get(i,[])]
        else: e+=[(t,3,0,n,50) for n in(48,60,64,67,76)]
        L=4*q*1.02 if i<10 else 6
        if i>=2 and i<11: e+=[(t,L,1,n,30+min(i,9)*5) for n in [r]+[x for x in c]]
        if i>=5 and i<11: e+=[(t,L,2,n+12,26+min(i,9)*5) for n in c[1:]]+[(t+o*q,l*q,3,n,50+i*2) for o,n,l in mel.get(i,[]) if i>=6]
    s=render(e,D,{0:(0,0),1:(48,0),2:(49,0),3:(60,0)})
    m=rev(s[0]*1.15+s[1]*.6+s[2]*.5+s[3]*.28,3.4,.42); f=np.ones(len(m)); k=int(2.6*SR); f[-k:]=np.linspace(1,0,k)**1.4; m*=f[:,None]; m/=np.abs(m).max(); add(m,ding(1046.5),35.0,.05)
    save('/home/claude/promo/promo.wav',m,.84)
howto(); promo()
