# Музыка игры: всё сыграно здесь же, без чужих записей. python3 gen/music.py [имя…] -> build/mus/*.wav -> site/snd/m_*.mp3
import numpy as np,sys,subprocess,os
from scipy.signal import fftconvolve,butter,sosfiltfilt,sosfilt
from scipy.ndimage import uniform_filter1d
SR=44100;RN=np.random.default_rng(7);O='/home/claude/ayaz3/'
def T(d): return np.arange(int(d*SR))/SR
def lp(x,f,o=2): return sosfilt(butter(o,min(f,SR*.45),'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0)
def hz(n): return 440*2**((n-69)/12)
def noise(n): return RN.standard_normal(n)
def slow(n,per,lo=0,hi=1):   # плавная случайная кривая
    k=int(n/SR/per)+4;p=RN.uniform(lo,hi,k);x=np.linspace(0,k-1.001,n);i=x.astype(int);f=x-i;f=f*f*(3-2*f);return p[i]*(1-f)+p[np.minimum(i+1,k-1)]*f
def env(n,a,r,s=1.): 
    e=np.ones(n);A=min(int(a*SR),n//2);Rr=min(int(r*SR),n-A);e[:A]=np.sin(np.linspace(0,np.pi/2,A))**2;e[n-Rr:]*=np.cos(np.linspace(0,np.pi/2,Rr))**2;return e*s
class Mix:
    def __init__(s,d): s.d=d;s.n=int(d*SR);s.b=np.zeros((s.n,2));s.w=np.zeros((s.n,2))
    def add(s,x,t,g=1,pan=0,wet=.3):
        if x.ndim==1: a=(pan+1)*np.pi/4;x=np.stack([x*np.cos(a),x*np.sin(a)],1)*1.2
        i=int(t*SR);
        if i<0: x=x[-i:];i=0
        m=min(len(x),s.n-i)
        if m>0: s.b[i:i+m]+=x[:m]*g;s.w[i:i+m]+=x[:m]*g*wet
    def out(s,name,rt=4.2,damp=3800,gain=.8,edge=4.,sub=24):
        n=int(rt*1.3*SR);t=np.arange(n)/SR;ir=np.stack([noise(n),noise(n)],1)*np.exp(-6.9*t/rt)[:,None];a=lp(ir,damp);b=lp(ir,900);k=np.clip(t/rt*1.6,0,1)[:,None];ir=a*(1-k)+b*k;ir[:int(.018*SR)]*=.0;ir/=np.sqrt((ir**2).sum(0))
        w=np.stack([fftconvolve(s.w[:,c],ir[:,c])[:s.n] for c in(0,1)],1);x=hp(s.b+w*1.5,sub)
        x*=env(s.n,edge,edge)[:,None]      # края тихие: дорожки сменяют друг друга внахлёст
        x/=np.percentile(np.abs(x),99.7)/.62;x=np.tanh(x*gain*1.1)/1.05
        import wave;f=O+f'build/mus/{name}.wav';h=wave.open(f,'wb');h.setnchannels(2);h.setsampwidth(2);h.setframerate(SR);h.writeframes((np.clip(x,-1,1)*32000).astype('<i2').tobytes());h.close()
        for sfx,ar in(('',['-ac','2','-b:a','112k']),('_p',['-ac','1','-b:a','64k'])): subprocess.run(['ffmpeg','-y','-v','error','-i',f,*ar,'-ar','44100',O+f'site/snd/m_{name}{sfx}.mp3'],check=True)
        rms=np.sqrt((x**2).mean());print(name,round(s.d,1),'с, rms',round(20*np.log10(rms),1),'дБ',os.path.getsize(O+f'site/snd/m_{name}.mp3')//1024,'КБ')
# ——— инструменты ———
def pad(n,d,cut=900,a=2.5,r=3.,det=.10,v=5):        # струнная подушка: расстроенные пилы под фильтром
    t=T(d);L=[np.zeros(len(t)),np.zeros(len(t))];f=hz(n)
    for i in range(v):
        q=f*2**((RN.uniform(-1,1)*det+.03*np.sin(6.283*RN.uniform(.07,.22)*t+RN.uniform(0,6)))/12);ph=np.cumsum(q)/SR+RN.random();x=np.zeros(len(t))
        for h in range(1,14):
            if f*h>7000: break
            x+=np.sin(6.2832*h*ph)/h**1.25
        p=RN.uniform(.15,.85);L[0]+=x*p;L[1]+=x*(1-p)
    x=np.stack(L,1)/v;return lp(x,cut)*env(len(t),a,r)[:,None]
def cello(n,d,a=.5,r=.7,cut=1800,vib=.18,slide=None,br=.02):   # смычок (қобыз): вибрато, шум волоса, резонансы корпуса
    t=T(d);p=np.full(len(t),float(n))
    if slide is not None: k=np.clip(t/.22,0,1);p=slide+(n-slide)*k*k*(3-2*k)
    p=p+vib*np.clip((t-.45)/.7,0,1)*np.sin(6.283*(4.9+.5*np.sin(t*1.1))*t)+.02*slow(len(t),.25,-1,1);ph=np.cumsum(hz(p))/SR;x=np.zeros(len(t));f=hz(n)
    for h in range(1,26):
        if f*h>8000: break
        x+=np.sin(6.2832*h*ph+h*.7)/h**.95*(1+.35*np.sin(t*2.1+h))
    x=x+hp(noise(len(t)),1500)*br*6*(.6+.4*slow(len(t),.12));y=lp(x,cut)*.5+bp(x,240,420)*.7+bp(x,560,820)*.55+bp(x,1300,1900)*.25
    return y*env(len(t),a,r)*(.82+.18*slow(len(t),.5))
def piano(n,d=5.,v=.6,soft=1.):                        # приглушённое пианино
    t=T(d);f=hz(n);x=np.zeros(len(t));B=.00035
    for h in range(1,15):
        q=f*h*np.sqrt(1+B*h*h)
        if q>9000: break
        A=np.exp(-(h-1)*(.52+.32*soft-.25*v))/h**.35
        for dt in(-.35,.4): x+=A*np.sin(6.2832*(q+dt*h**.4*.35)*t+RN.uniform(0,6))*np.exp(-t*(.55+.28*h)*(f/220)**.45)
    k=int(.03*SR);x[:int(.004*SR)]*=np.linspace(0,1,int(.004*SR));th=lp(noise(len(t)),420)*np.exp(-t*55)*1.6;return (x*.5+th*.22)*v*env(len(t),.001,.6)
def dom(n,d=2.6,v=.6,br=.55):                          # домбра: щипок струны и деревянный корпус
    f=hz(n);N=int(d*SR);p=SR/f-.5;m=int(p);fr=p-m;b=lp(noise(m+2),1200+4200*br);b-=b.mean();y=np.zeros(N+m+2);y[:m+2]=b
    g=.9965 if f<200 else .9945
    for i in range(m+1,N,m):         # блоками по периоду
        j=min(i+m,N);k=np.arange(i,j);y[k]+=g*(.5*((1-fr)*y[k-m]+fr*y[k-m-1])+.5*((1-fr)*y[np.maximum(k-m-1,0)]+fr*y[np.maximum(k-m-2,0)]))
    y=y[:N];t=T(d)[:N];z=y*.6+bp(y,180,340)*.9+bp(y,420,700)*.6;z+=lp(noise(N),900)*np.exp(-t*90)*.25;return z*env(N,.001,.5)*v
def flute(n,d,a=.18,r=.5,slide=None,v=.6):              # сыбызғы: мягкая флейта с дыханием
    t=T(d);p=np.full(len(t),float(n))
    if slide is not None: k=np.clip(t/.16,0,1);p=slide+(n-slide)*k*k*(3-2*k)
    p=p+.12*np.clip((t-.5)/.8,0,1)*np.sin(6.283*4.6*t);ph=np.cumsum(hz(p))/SR;q=.75+.25*slow(len(t),.3);f=hz(n)
    x=np.sin(6.2832*ph)+.28*q*np.sin(6.2832*2*ph+.4)+.10*np.sin(6.2832*3*ph)+bp(noise(len(t)),f*.8,min(f*3.2,9000))*.30*(.5+.5*slow(len(t),.1));return x*q*env(len(t),a,r)*v*.6
def bell(f,d=5.,v=.4):
    t=T(d);x=sum(A*np.sin(6.2832*f*k*t+RN.uniform(0,6))*np.exp(-t*q) for k,A,q in((1,1,.7),(2.01,.45,1.3),(2.76,.30,1.9),(5.4,.12,3.4)));return x*v*env(len(t),.004,1.)
def subd(f,d,a=3,r=3,beat=.17):
    t=T(d);return (np.sin(6.2832*f*t)+np.sin(6.2832*(f+beat)*t+1)+.35*np.sin(6.2832*2*f*t))*.4*env(len(t),a,r)*(.7+.3*slow(len(t),3))
def scrape(f,d,v=.3):                                   # скрежет железа вдали
    t=T(d);fm=1+.012*slow(len(t),.4,-1,1)+.05*np.linspace(0,-1,len(t));ph=np.cumsum(f*fm)/SR;x=sum(np.sin(6.2832*ph*k+RN.uniform(0,6))*A*(.3+.7*slow(len(t),.09)) for k,A in((1,1),(1.483,.7),(2.217,.6),(3.09,.4),(4.71,.25)));return bp(x,f*.8,5200)*np.sin(np.linspace(0,np.pi,len(t)))**1.6*v
def swell(L,d,v=.4,cut=1500):                           # наползающий аккорд, обрывается в тишину
    x=sum(pad(n,d,cut,.05,.05,.16,4) for n in L)/len(L)**.7;k=np.linspace(0,1,len(x))[:,None];return x*k**2.6*env(len(x),.05,.09)[:,None]*v
def thump(v=1.,f=52,d=1.4): t=T(d);return (np.sin(6.2832*(f*t+f*.09*(1-np.exp(-t*18))*1.8))*np.exp(-t*4.2)+lp(noise(len(t)),160)*np.exp(-t*9)*1.4)*v
def air(M,g,a,b,per=4): 
    for c in(-.8,.8): M.add(bp(noise(M.n),a,b)*slow(M.n,per,.25,1),0,g,c,.1)
D3,F3,G3,A3,C4,D4,E4,F4,G4,A4,B4,C5,D5=50,53,55,57,60,62,64,65,67,69,71,72,74
def mel(M,f,L,t0,b,g,pan,wet,**k):                      # L: [нота, доли]; None это пауза
    t=t0;pv=None
    for n,q in L:
        if n is not None: M.add(f(n,q*b+.55,slide=pv if pv is not None and abs(pv-n)<6 else None,**k),t,g,pan,wet);pv=n
        else: pv=None
        t+=q*b
    return t
THEME=[(D4,2),(F4,1),(G4,1),(A4,3),(G4,1),(F4,1.5),(G4,.5),(E4,1),(D4,3),(None,2),(C4,1),(D4,1),(F4,3),(E4,1),(D4,1),(C4,1),(D4,4),(None,3)]
def menu():
    M=Mix(84);b=60/58
    for i,ch in enumerate(((38,50,57,65),(34,53,58,65),(36,48,55,64),(38,50,57,62),(38,50,57,65),(34,53,58,62),(43,50,55,58),(38,45,50,57))):
        for n in ch: M.add(pad(n,13.5,700 if n<48 else 1000,3.4,3.6),i*10.1-.4,.20 if n<48 else .15,0,.45)
    e=mel(M,cello,THEME,8,b*1.0,.20,-.12,.55);mel(M,cello,[(a if a is None else a-12,q) for a,q in THEME],e+1,b,.20,.15,.5)
    for i in range(20): t=6+i*3.9+RN.uniform(-.1,.1);M.add(dom((38,45,50,45)[i%4]+12*(i%5==4),3.2,.5,.35),t,.62,.35,.35)
    for t,n in((3,D5),(4.1,A4),(28,C5),(41,D5),(42.4,F4+12),(58,A4),(70,D5)): M.add(piano(n,6,.4),t,.34,-.4,.7)
    for t in(0.2,40.2): M.add(thump(1,46,2.2),t,.5,0,.6)
    air(M,.035,250,900);M.out('menu',5,4200)
def calm():         # тихие места города: свет, тишина, никаких угроз
    M=Mix(88)
    P=((41,53,60,69),(43,55,62,67),(45,52,60,64),(41,48,57,65),(36,55,60,64),(43,50,59,62),(41,53,57,60),(36,52,55,60))
    for i,ch in enumerate(P):
        for n in ch: M.add(pad(n+(0 if n>44 else 0),14.5,520 if n<48 else 780,4,4.4,.07),i*10.4-.6,.17,0,.5)
        for k,(dt,n) in enumerate(((1.2,ch[3]+12),(3.4,ch[2]+12),(5.0,ch[1]+12),(7.6,ch[3]+(7 if i%2 else 12)))):
            if RN.random()<.82: M.add(piano(n,6.5,.34+.1*RN.random(),1.25),i*10.4+dt+RN.uniform(-.08,.08),.42,RN.uniform(-.5,.5),.75)
    mel(M,flute,[(A4,2),(C5,1),(D5,3),(C5,1),(A4,1),(G4,4),(None,3),(G4,1),(A4,1),(C5,2),(A4,1),(G4,1),(E4,1),(G4,5)],23,.95,.16,.25,.9)
    mel(M,flute,[(E4+12,3),(D5,1),(C5,1),(A4,3),(None,2),(G4,1),(A4,1),(C5,4)],61,.95,.13,-.25,.9)
    for t in(2,18.5,39,55.5,74): M.add(bell(hz(RN.choice([84,88,91])),6,.16),t,.30,RN.uniform(-.7,.7),.9)
    air(M,.02,300,1200,6);M.out('calm',5.5,5200,.62)
def warm():         # убежище и Шар: огонь, люди, домбра
    M=Mix(80);b=60/76;R=((38,50,53,57),(36,48,52,55),(34,46,50,53),(38,50,53,57),(43,50,55,58),(41,48,53,57),(36,48,52,55),(38,50,53,57))
    for i,ch in enumerate(R):
        for n in ch: M.add(pad(n,12.6,480,3.2,3.6,.07),i*9.5-.6,.085,0,.4)
        t=i*9.5+.3
        for k in range(11):
            n=(ch[0]+12,ch[2]+12,ch[3]+12,ch[2]+12,ch[1]+24,ch[3]+12)[k%6]
            if k in(5,10): continue
            M.add(dom(n if n<74 else n-12,2.8,.44+.12*(k%3==0),.42),t+k*b*1.0+RN.uniform(-.015,.015),.95,-.15+.3*(k%2),.28)
        if i%2: M.add(dom(ch[3]+24,2.4,.4,.5),t+5.5*b,.75,.3,.4);M.add(dom(ch[2]+24,2.4,.36,.5),t+6*b,.70,.3,.4)
    mel(M,cello,[(D4,2),(F4,2),(E4,1),(D4,1),(C4,4),(None,2),(D4,2),(E4,1),(G4,1),(F4,3),(D4,4)],33,b,.075,.2,.5,cut=1300);M.out('warm',2.8,3600,.66)
def street():       # пустой город: далёкие звуки, медленный пульс
    M=Mix(92);M.add(subd(36.7,92,5,5),0,.20,0,.1);M.add(subd(73.4,92,6,6,.13),0,.13,0,.2)
    for t,L in((2,(50,57)),(20,(50,56)),(38,(48,55)),(56,(50,57,60)),(74,(49,56))):
        for n in L: M.add(pad(n,19,520,6,7,.22,4),t,.15,0,.55)
    for t,n in((6,62),(7.6,61),(16,57),(27,65),(28.5,64),(30.6,57),(44,62),(46,61),(49,53),(60,68),(61.4,65),(63.4,62),(78,57),(80,56)): M.add(piano(n,7,.42,1.1),t,.42,RN.uniform(-.6,.6),.85)
    for t,f,d in((11,410,5),(24,620,4),(36,350,6),(53,520,5),(69,760,4),(82,300,6)): M.add(scrape(f,d,.25),t,.34,RN.uniform(-.9,.9),.9)
    for i in range(22): M.add(thump(.8,43,1.6),3+i*4.0,.30 if i%2 else .42,0,.35)
    mel(M,cello,[(D3,5),(F3,2),(E4-12,4),(None,6),(D3,3),(C4-12,5)],34,1.,.15,-.4,.7,vib=.25,br=.06);air(M,.05,180,700,3);M.out('street',5.5,3200,.7)
def dark():         # подвалы, паркинг, архив, поликлиника
    M=Mix(84);M.add(subd(32.7,84,5,5,.23),0,.24,0,.1);M.add(subd(65.4,84,6,6,.31),0,.15,0,.2);M.add(lp(noise(M.n),190)*slow(M.n,2.5,.3,1),0,.5,0,.3)
    for t,L in((3,(47,48,53)),(19,(46,52)),(33,(48,49,54,55)),(50,(45,51)),(64,(47,53,54))):
        for n in L: M.add(pad(n,16,620,6,5,.35,4)*(.55+.45*np.sin(6.283*RN.uniform(2.6,4.2)*T(16)))[:,None],t,.17,0,.7)
    for t,d,L in((12,3.4,(59,60,65)),(29,4.2,(56,62,63)),(46,3.2,(58,59,64)),(61,4.4,(53,59,60)),(76,3,(60,61))): M.add(swell(L,d,.55),t,.50,0,.6);M.add(thump(1,38,2.2),t+d+.03,.50,0,.7)
    for t,f,d in((7,980,3),(22,1330,2.4),(27,700,5),(41,1120,3),(55,840,4),(71,1500,2.5)): M.add(scrape(f,d,.3),t,.30,RN.uniform(-.9,.9),1.)
    for i in range(17): t=4+i*4.6;M.add(thump(.8,40,1.2),t,.40,0,.4);M.add(thump(.6,37,1.2),t+.42,.30,0,.4)
    for t in(9,17.5,26,38.5,47,59,68,79): M.add(bell(RN.uniform(1500,2600),1.6,.2),t,.20,RN.uniform(-.8,.8),1.);
    M.out('dark',6,2400,.72)
def hope():         # башня, полёт, финал: та же тема, но в свету
    M=Mix(86);b=60/66
    for i,ch in enumerate(((34,53,58,62),(41,53,57,60),(36,55,60,64),(38,53,57,62),(34,50,58,65),(41,53,60,69),(36,52,60,67),(41,53,60,65))):
        for n in ch: M.add(pad(n,13.6,900 if n<48 else 1900,2.6,3.2,.09,6),i*10.4-.4,.17 if n<48 else .15,0,.5)
        for k in range(16): M.add(piano(ch[1+k%3]+12*(1+(k%6>2)),3.4,.30+.10*(k%4==0),1.),i*10.4+k*.65+RN.uniform(-.01,.01),.22,.45*np.sin(k*1.3),.6)
        M.add(thump(1,49,2.),i*10.4+.2,.42,0,.5)
    e=mel(M,cello,THEME,10.4,b,.19,-.1,.6,cut=2800);mel(M,cello,[(a if a is None else a+5 if a in(C4,D4) else a+3,q) for a,q in THEME],e+.6,b,.14,.2,.6,cut=2600)
    mel(M,flute,[(a if a is None else a+12,q) for a,q in THEME[:12]],e+.6,b,.10,.35,.9);M.out('hope',4.6,5600,.8)
def fight():        # бой: 132 удара, 16 тактов по кругу; такт до и такт после круга нужны, чтобы шов не был слышен
    B=60/132;bar=4*B;N=16;M=Mix(bar*(N+2)+.2)
    def taiko(f,d,v,n=1.): t=T(d);return (np.sin(6.2832*(f*t+f*.16*(1-np.exp(-t*26))))*np.exp(-t*6.5)+lp(noise(len(t)),900)*np.exp(-t*34)*.55*n+bp(noise(len(t)),1500,4200)*np.exp(-t*90)*.5*n)*v
    def hat(v,d=.05): t=T(d);return hp(noise(len(t)),5200)*np.exp(-t*70)*v
    def clang(v): t=T(.7);return sum(np.sin(6.2832*q*t+q)*np.exp(-t*k) for q,k in((523,9),(811,12),(1277,15),(1980,20)))*v
    def saw(n,d,v,c): t=T(d);x=sum(np.sin(6.2832*hz(n)*h*t+h)/h for h in range(1,18));return lp(np.tanh(x*1.4),c)*env(len(t),.006,.05)*v
    R0=[38,38,41,37,38,38,34,37,38,38,41,43,41,38,34,37]
    def one(b,t0):
        r=R0[b%N];big=b%8>=4
        for q,v in((0,1.),(1.5,.62),(2,.82),(3.5,.7))+(((2.75,.5),) if big else ()): M.add(taiko(54,.62,v),t0+q*B,.95,0,.16)
        for q,v in((1,.8),(3,.95))+(((3.75,.45),(3.25,.4)) if b%4==3 else ()): M.add(taiko(98,.36,v),t0+q*B,.62,.18,.26)
        for q in range(8): M.add(hat(.5 if q%2 else .28),t0+q*B/2,.30,-.35 if q%2 else .3,.08)
        for q in range(16):
            if (q%4==0) or q in(3,6,10,11,14): M.add(saw(r+(3 if q==11 and big else 0),B/4*.92,.8,520 if not big else 820),t0+q*B/4,.30,0,.05)
        if b%4==0: M.add(clang(.5),t0,.22,-.5,.9)
        if b%8==7: M.add(swell((r+12,r+18,r+24),bar*.96,.5,1700),t0,.34,0,.4)
        if big:
            for n,q in(((r+24),0),((r+27),1),((r+25),2),((r+24),3)): M.add(cello(n,B*1.1,.03,.12,2600,.08,br=.05),t0+q*B,.13,.35,.4)
        else: M.add(cello(r+12,bar*.98,.05,.25,1500,.12,br=.05),t0,.16,-.3,.35)
    # чтобы круг был бесшовным, рисуем такты −1…N+1 с запасом хвостов: берём музыку периодической
    W=Mix(bar*(3*N));K=M;M=W
    for b in range(3*N): one(b,b*bar)
    a=int((N-1)*bar*SR);K.b=W.b[a:a+K.n].copy();K.w=W.w[a:a+K.n].copy();M=K
    M.out('fight',1.1,3000,1.15,.004,34)
if __name__=='__main__':
    for k in sys.argv[1:] or['menu','calm','warm','street','dark','hope','fight']: RN=np.random.default_rng(sum(map(ord,k)));globals()[k]()
