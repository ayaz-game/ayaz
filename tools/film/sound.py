# звук мультика целиком из синтеза: домбра, кобыз, сирена, мороз, дверь
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,sosfiltfilt
SR=48000;DUR=64.2;N=int(SR*DUR);rng=np.random.default_rng(5);M=np.zeros((2,N));WET=np.zeros((2,N))
T=lambda d:np.arange(int(SR*d))/SR
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2): return sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
def nz(d): return rng.standard_normal(int(SR*d))
def env(n,a,r,p=1.): t=np.arange(n)/SR;d=n/SR;return np.clip(t/max(a,1e-4),0,1)**p*np.clip((d-t)/max(r,1e-4),0,1)
def seg(t,pts): x,y=zip(*pts);return np.interp(t,x,y)
def put(x,at,g=1,pan=0,wet=.2):
    i=int(at*SR);x=x[:max(0,N-i)]*g;l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)
    M[0,i:i+len(x)]+=x*l;M[1,i:i+len(x)]+=x*r;WET[0,i:i+len(x)]+=x*l*wet;WET[1,i:i+len(x)]+=x*r*wet
def pluck(f,d=1.6,br=.5):   # домбра: Карплус — Стронг
    n=int(SR*d);p=int(SR/f);b=lp(rng.standard_normal(p),5200)*1.;y=np.zeros(n);buf=b.copy();a=.996
    for i in range(0,n,p):
        k=min(p,n-i);y[i:i+k]=buf[:k];buf=a*(br*buf+(1-br)*np.roll(buf,1))
    return hp(y/np.abs(y).max(),90)*env(n,.001,.25)
def kobyz(f,d,v=.012,rough=.35,gl=None):   # смычковый голос с хрипом
    t=T(d);fr=np.full(len(t),f) if gl is None else np.interp(t/d,[0,1],[f,gl]);ph=2*np.pi*np.cumsum(fr*(1+v*np.sin(2*np.pi*(4.6+.4*np.sin(t))*t)*np.clip(t/.8,0,1)))/SR;x=np.zeros(len(t))
    for k in range(1,15): x+=np.sin(k*ph+k*.7)/k**.95*(1.5 if k in(3,4,5) else 1)*(1+.25*np.sin(2*np.pi*(1.3+k*.31)*t+k))
    x=x+rough*bp(nz(d),f*2,f*7)[:len(t)]*(1+.6*np.sin(ph));return bp(x,110,3600)*env(len(t),.35,.6)*.25
def drone(f,d,a=1.5,r=1.5,dt=.35):
    t=T(d);x=sum(np.sin(2*np.pi*f*k*t+i*1.7)*g+np.sin(2*np.pi*(f*k+dt)*t+i)*g for i,(k,g) in enumerate(((1,1),(2,.45),(3,.18),(1.5,.25))));return x*env(len(t),a,r)*.22
def wind(d,c=500,g=1.): t=T(d);x=nz(d);y=np.zeros(len(t));m=.5+.5*np.sin(2*np.pi*.13*t+1)*np.sin(2*np.pi*.31*t);lo=bp(x,c*.4,c);hi=bp(x,c,c*2.6);return (lo*(1-m*.5)+hi*m*.7)*g
def boom(d=4.,f=46,dr=1.4): t=T(d);return (np.sin(2*np.pi*np.cumsum(f*(.55+.6*np.exp(-t*5)))/SR)*np.exp(-t/dr)+lp(nz(d),240)*1.6*np.exp(-t/(dr*.7))*np.clip(t/.02,0,1))*.9
def crack(n,d,lo=1800,hi=9000,p=1.):
    y=np.zeros(int(SR*d))
    for i in range(n):
        a=int(rng.random()**p*(len(y)-2400));k=int(rng.uniform(60,900));y[a:a+k]+=rng.standard_normal(k)*np.exp(-np.arange(k)/k*6)*rng.uniform(.2,1)
    return bp(y,lo,hi)
def clang(d=3.5,f=92,g=1.): t=T(d);return sum(np.sin(2*np.pi*f*k*t+k)*np.exp(-t*(1.1+k*.55))/(1+k*.25) for k in(1,1.51,2.27,2.93,3.77,4.61,6.13,8.4))*.35*g+lp(nz(d),900)*np.exp(-t*16)*1.3*g
def creak(d,f0,f1): t=T(d);f=np.interp(t/d,[0,.3,.7,1],[f0,f1,f0*.8,f1*1.15])*(1+.05*np.sin(2*np.pi*7*t));x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.5;return (bp(x,300,2600)*(.5+.5*np.sin(2*np.pi*23*t)**2)+bp(nz(d),600,3000)*.15)*env(len(t),.1,.15)
def puff(): t=T(.35);return bp(nz(.35),300,2600)*np.exp(-t*11)*np.clip(t/.02,0,1)
def growl(d,f=52): t=T(d);ph=2*np.pi*np.cumsum(f*(1+.10*np.sin(2*np.pi*2.1*t)+.03*lp(nz(d),30)*8))/SR;p=np.sign(np.sin(ph))*.4+np.sin(ph);return bp(p*(1+.5*np.sin(2*np.pi*27*t))+.5*nz(d),70,900)*env(len(t),.4,.6)*.6
def swell(d,f): t=T(d);return (sum(np.sin(2*np.pi*f*r*t*(1+.004*t)+i) for i,r in enumerate((1,1.06,1.42,1.5,2.12)))*.12+bp(nz(d),f*2,f*8)*.25)*(t/d)**2.4
def heart(d,bpm=58):
    y=np.zeros(int(SR*d));p=60/bpm
    for i in range(int(d/p)+1):
        for o,g in((0,1),(.24,.6)):
            a=int((i*p+o)*SR);t=T(.22);h=np.sin(2*np.pi*46*t)*np.exp(-t*20)*g;k=min(len(h),len(y)-a)
            if k>0: y[a:a+k]+=h[:k]
    return y
D=146.83 # ре
# 1. вечер: домбра, город, потом звонят телефоны
for i,(t,n,g) in enumerate(((.5,0,.8),(.5,-12,.6),(1.0,3,.6),(1.25,5,.6),(1.5,7,.8),(2.25,5,.5),(2.5,3,.6),(2.75,2,.5),(3.0,0,.8),(3.0,-12,.6),(3.75,-2,.5),(4.0,3,.7),(4.5,2,.6),(5.0,0,.8),(5.0,-5,.5))): put(pluck(D*2**(n/12)*(1 if n>-10 else 1)),t,g*.34,-.15+.3*(i%2),.35)
put(drone(D/2,7.5,1.,1.2),0,.35,0,.3);put(lp(wind(7.5,700),900)*env(int(7.5*SR),1,1),0,.05,.2);put(bp(nz(7.5),90,420)*env(int(7.5*SR),1.5,1.2),0,.09)
for i in range(9):
    a=3.7+i*.27+rng.random()*.1;f=[880,1175,988,1319,784,1568,1047,1397,932][i];d=6.75-a;t=T(d);gate=((t*(2.2+i*.23))%1<.55)*((t*(.45+i*.03))%1<.8);x=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.26*t)*((t*11)%1<.5))*gate;put(lp(x,3800)*env(len(t),.02,.04),a,.040+.006*i,rng.uniform(-.9,.9),.35)
for i in range(4): t=T(2.2);put(np.sign(np.sin(2*np.pi*155*t))*((t*2.1+i*.2)%1<.6)*.05,4.3+i*.1,.35,[-.7,.6,-.2,.3][i],.1)
# 2. вспышки: тишина, потом удар
def siren(d,g=1): t=T(d);f=300+310*(.5-.5*np.cos(2*np.pi*t/5.2));ph=2*np.pi*np.cumsum(f)/SR;return bp(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph),250,1700)*env(len(t),1.2,2.)*g
put(siren(12.5),6.4,.095,-.35,.9);put(siren(11),7.6,.05,.6,.9)
for a,g,f in((7.5,1,46),(9.1,.8,40),(10.2,.6,36)): put(bp(nz(.5),1500,9000)*np.exp(-T(.5)*9),a,.10*g,0,.6);put(boom(4.5,f,1.7),a+.55,.62*g,(-.3,.35,.1)[(a>8)+(a>10)],.35)
put(drone(D/4*1.06,8,.2,2),7.5,.8,0,.2)
# 3. сажа, гаснут окна
put(wind(8,420)*env(8*SR,1.5,1.5),11.6,.20,-.2,.2);put(kobyz(D/2,3.4,rough=.5),12.4,.55,-.1,.5);put(kobyz(D/2*2**(3/12),2.6,rough=.5,gl=D/2*2**(2/12)),15.4,.5,.15,.5)
for i in range(10): t=T(.5);f=np.exp(-t*3)*(240-i*8);put(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7)+lp(nz(.5),2000)*np.exp(-t*60)*.6,13.6+i*.30+rng.random()*.1,.14,rng.uniform(-.8,.8),.5)
t=T(3.4);put(bp(np.sign(np.sin(2*np.pi*np.cumsum(np.interp(t,[0,3.4],[118,26]))/SR)),60,900)*env(len(t),.5,.4),14.2,.10,0,.3)
# 4. самолёт
def prop(d,f=82): t=T(d);fr=f*(1+.012*np.sin(2*np.pi*.7*t));ph=2*np.pi*np.cumsum(fr)/SR;return (np.sign(np.sin(ph))*.3+np.sin(ph*2)*.4+np.sin(ph*3)*.25+np.sin(ph*4.02)*.2+lp(nz(d),900)*.35)*(1+.25*np.sin(ph/2))
p=lp(prop(4.7),1500)*env(int(4.7*SR),.25,.12);put(p,18.45,.30,-.1,.1);p=lp(prop(3.7,74),620)*env(int(3.7*SR),.1,.8);put(p,23.1,.30,.1,.1);put(wind(4.2,900)*env(int(4.2*SR),.1,1),23.0,.24,.2,.1)
put(kobyz(D,2.3,.014),18.9,.42,.1,.6);put(kobyz(D*2**(3/12),1.9,.014),20.9,.42,.1,.6);put(kobyz(D*2**(2/12),3.0,.016,gl=D*2**(-2/12)),23.0,.45,-.1,.6);put(drone(D/2,8.5,.6,1.),18.4,.45,0,.3)
# 5. очередь и мороз
mur=np.zeros(int(4.6*SR));tt=T(4.6)
for i in range(12):
    f=rng.uniform(95,210);sy=np.clip(np.sin(2*np.pi*rng.uniform(2.2,4.2)*tt+rng.random()*6),0,1)*np.clip(np.sin(2*np.pi*.31*tt+rng.random()*6)+.5,0,1);x=np.sign(np.sin(2*np.pi*f*tt*(1+.02*np.sin(3*tt))));mur+=bp(x,rng.uniform(350,600),rng.uniform(900,1700))*sy
fz=30.2;put(mur*env(len(mur),.4,.03),26.7,.055,-.1,.4);put(lp(prop(4.4,34),420)*env(int(4.4*SR),.3,.5),26.7,.22,-.35,.15);put(wind(3.6,500)*env(int(3.6*SR),.5,.1),26.7,.15)
put(swell(3.4,98),fz-3.4,.55,0,.4);t=T(2.6);put(wind(2.6,1500)*env(len(t),.18,2.0,2),fz-.12,.95,0,.4);put(boom(2.6,38,.9),fz,.7,0,.3)
put(crack(900,3.0,2200,11000,.8)*env(3*SR,.02,.9),fz+.05,1.5,-.4,.45);put(crack(700,3.2,1500,8000)*env(int(3.2*SR),.25,.8),fz+.35,1.3,.45,.45)
for i in range(16): t=T(1.4);f=rng.uniform(1900,6200);put(np.sin(2*np.pi*f*t)*np.exp(-t*5),fz+.15+i*.13,.028,rng.uniform(-.9,.9),.9)
put(wind(4.4,330)*env(int(4.4*SR),1.,.5),fz+1.4,.20,.1,.3);put(kobyz(D/2,2.7,.01,.6,gl=D/2*2**(-1/12)),fz+2.0,.5,0,.7)
# 6. тень
f6=35.1;fire=crack(150,6.6,500,5000)*1.1+lp(nz(6.6),260)*.22;put(fire*env(len(fire),.1,.1),f6,.55,.45,.25);put(drone(D/4,6.4,.6,.3,.6),f6,.75,0,.2)
for i in range(3): t=T(.12);put(np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.12],[620,1150]))/SR)*np.exp(-t*30),f6+[.7,1.5,2.2][i],.12,.2,.7)
put(swell(3.0,73),f6+2.2,.85,-.1,.5)
for i in range(22): x=crack(3,.10,700,4200);put(x,f6+2.4+2.5*(i/22)**.9+rng.random()*.06,1.5,rng.uniform(-.5,.2),.5)
put(growl(2.2,46),f6+4.1,.30,-.3,.5);t=T(1.2);put(sum(np.sin(2*np.pi*f*t*(1+.01*t)) for f in(311,330,466,622))*.12*env(len(t),.02,.9),f6+4.75,.5,0,.8)
# 7. собаки
f7=41.5;put(wind(5.4,380)*env(int(5.4*SR),.2,.3),f7,.17,0,.2)
for i in range(16): t=T(.07);put(bp(nz(.07),700,3200)*np.exp(-t*40)+np.sin(2*np.pi*np.interp(t,[0,.07],[420,760])*t)*np.exp(-t*50)*.5,f7+.1+i*.092+rng.random()*.02,.34*(i<15),rng.uniform(-.6,.6),.35)
for i,(a,g) in enumerate(((1.7,.30),(2.2,.36),(2.7,.42))): put(growl(2.6-i*.2,44+i*9),f7+a,g,(-.5,.5,0)[i],.35)
for i in range(6): t=T(1.6);put(np.sin(2*np.pi*(1240+i*173)*t)*np.exp(-t*3.2)*env(len(t),.004,.5),f7+2.35+i*.17,.05,(-.6,-.3,0,.2,.5,.7)[i],.9)
put(swell(1.9,110),f7+3.25,.7,0,.4)
# 8. дверь
f8=46.7;put(wind(3.5,420)*env(int(3.5*SR),.1,1.6),f8,.22);put(creak(1.75,150,235),f8+.5,.34,-.25,.8);put(lp(nz(1.75),180)*env(int(1.75*SR),.2,.1),f8+.5,.8,-.1,.3);put(clang(4,74,1.),f8+2.22,.95,0,.8);put(boom(2.5,42,.7),f8+2.22,.7,0,.4)
for i in range(5): put(clang(.5,310+i*7,.5)*np.exp(-T(.5)*14),f8+2.5+i*.13,.35,.1,.7)
put(creak(.7,420,610),f8+2.4,.10,.1,.7)
# 9. зарубки
f9=50.1;put(drone(D/4,4.4,.3,.3),f9,.7,0,.2);k=0;a=.05
while a<2.45:
    d=.11;x=bp(nz(d),1500,6500)*env(int(d*SR),.01,.05)*(1+.5*np.sin(2*np.pi*70*T(d)));put(x,f9+a,.30,rng.uniform(-.4,.4),.5);a+=max(.055,.26-k*.012);k+=1
for i in range(14): d=.10;put(bp(nz(d),700,4200)*env(int(d*SR),.008,.03),f9+2.52+i*.062,.62,0,.5)
put(heart(4.2,66),f9,.8,0,.1);put(clang(2.2,58,.5),f9+3.4,.35,0,.8)
# 10. жребий
f10=54.3;put(drone(D/4,7.4,.8,.4,.22),f10,.55,0,.2);fire=crack(60,7.1,1500,7000)*.4;put(fire,f10,.35,0,.3);hb=heart(8.0,60);put(hb*np.linspace(.35,1,len(hb)),f10+.4,.8,0,.1)
put(kobyz(D/2,2.6,.012,.5),f10+.4,.34,-.1,.7);put(kobyz(D/2*2**(1/12),2.4,.012,.5),f10+2.8,.34,.1,.7)
for a,pn in((5.0,0),(6.3,.6),(6.5,-.3),(6.75,.5),(7.05,.2)): put(puff(),f10+a-.05,.55 if a==5 else .42,pn,.6)
put(swell(2.0,98),f10+3.05,.35,0,.5)
for i in range(9): put(crack(2,.08,600,3500),f10+5.55+i*.13+rng.random()*.05,.8,.25,.6)
def breath(d,o=0): t=T(d);return bp(nz(d),380+o,1900+o)*np.sin(np.pi*np.clip(t/d,0,1))**1.5
put(breath(.8),f10+7.35,.16,.25,.4);put(breath(.9,-120)+growl(.9,40)*.5,f10+8.15,.36,.25,.4);t=T(.9);put(sum(np.sin(2*np.pi*f*t) for f in(1480,1570,2217))*.1*env(len(t),.003,.7),f10+8.05,.42,0,.8)
put(growl(1.15,58)*np.linspace(.4,1.6,int(1.15*SR)),f10+8.62,.75,.1,.3);put(boom(.9,60,.5),f10+9.42,.9,0,.1);
# зал и мастер
t=T(2.8);ir=np.stack([lp(rng.standard_normal(len(t)),5200)*np.exp(-t*2.3) for _ in(0,1)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True));W=np.stack([fftconvolve(WET[i],ir[i])[:N] for i in(0,1)])
X=M+W*.75;X=np.stack([hp(x,28) for x in X]);cut=int((f10+9.62)*SR);X[:,cut:]*=np.exp(-np.arange(N-cut)/SR*16)
X=X+np.stack([bp(np.tanh(lp(x,170)*5),170,1100)*.30 for x in X])   # чтобы низ было слышно и в динамике телефона
X=np.tanh(X/np.percentile(np.abs(X),99.7)*.85)
import soundfile as sf
sf.write('/tmp/snd/film.wav',(X*.8).T,SR,subtype='PCM_16');e=[float(np.sqrt((X[:,int(i*SR):int((i+1)*SR)]**2).mean())) for i in range(64)];print(' '.join(f'{v:.2f}' for v in e))
