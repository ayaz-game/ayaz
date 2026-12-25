# звук нового мультика: python3 sound2.py → /tmp/snd/bed.wav (музыка и шумы без голоса)
import re,sys;sys.path.insert(0,'/home/claude/ayaz3/film')
from order import AT,TOTAL
src=open('/home/claude/ayaz3/film/sound.py').read();src=src[:src.index("# 1. вечер")];src=re.sub(r'DUR=[\d.]+',f'DUR={TOTAL+.4}',src);exec(src)
from scipy.signal import lfilter
def prop(d,f=82): t=T(d);fr=f*(1+.012*np.sin(2*np.pi*.7*t));ph=2*np.pi*np.cumsum(fr)/SR;return (np.sign(np.sin(ph))*.3+np.sin(ph*2)*.4+np.sin(ph*3)*.25+np.sin(ph*4.02)*.2+lp(nz(d),900)*.35)*(1+.25*np.sin(ph/2))
def siren(d,g=1): t=T(d);f=300+310*(.5-.5*np.cos(2*np.pi*t/5.2));ph=2*np.pi*np.cumsum(f)/SR;return bp(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph),250,1700)*env(len(t),1.2,2.)*g
def step(snow=1): t=T(.22);return (bp(nz(.22),500,3400)*np.exp(-t*20)+lp(nz(.22),160)*np.exp(-t*26)*1.2)*np.clip(t/.006,0,1)
def drip(f=1500): t=T(.12);return np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.12],[f*.55,f]))/SR)*np.exp(-t*34)
def breath(d,o=0): t=T(d);return bp(nz(d),380+o,1900+o)*np.sin(np.pi*np.clip(t/d,0,1))**1.5
def static(d): x=bp(nz(d),700,3300);t=T(d);m=np.interp(t,np.arange(0,d+.2,.11),rng.random(len(np.arange(0,d+.2,.11)))**2);return x*(.25+.75*m)
def fire(d,g=.5): return (crack(int(22*d),d,500,5000)*1.1+lp(nz(d),260)*.22)*env(int(d*SR),.2,.2)*g
def N_(n): return D*2**(n/12)
D=146.83
def dom(L,t0,g=.34):
    for i,(t,n,k) in enumerate(L): put(pluck(N_(n)),t0+t,k*g,-.15+.3*(i%2),.35)
def kob(L,t0,g=.45,v=.013):
    for i,(t,n,d,n2) in enumerate(L): put(kobyz(N_(n),d,v,gl=N_(n2)),t0+t,g,-.1+.2*(i%2),.65)
# 1. последний вечер
a=AT['A1'];dom([(.5,0,.8),(.5,-12,.6),(1.0,3,.6),(1.25,5,.6),(1.5,7,.8),(2.25,5,.5),(2.5,3,.6),(2.75,2,.5),(3.2,0,.8),(3.2,-12,.6),(4.0,3,.6),(5.0,0,.6),(5.0,-5,.5)],a)
put(drone(D/2,8.5,1.,1.5),a,.32,0,.3);put(lp(wind(11,700),900)*env(int(11*SR),1,1),a,.05,.2);put(bp(nz(9),90,420)*env(int(9*SR),1.5,3),a,.09)
for i in range(4): t=T(.5);put(np.sin(2*np.pi*(3900+i*90)*t)*(np.sin(2*np.pi*22*t)>0)*np.sin(np.pi*t/.5),a+.6+i*1.1,.012,(-.7,.6,-.4,.8)[i],.3)
for i in range(10):
    s=a+2.7+i*.22+rng.random()*.1;f=[880,1175,988,1319,784,1568,1047,1397,932,1245][i];d=AT['A2']+3.6-s;t=T(d);gate=((t*(2.2+i*.23))%1<.55)*((t*(.45+i*.03))%1<.8);x=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.26*t)*((t*11)%1<.5))*gate;put(lp(x,3800)*env(len(t),.02,1.2),s,.034+.005*(i%4),rng.uniform(-.9,.9),.35)
b=AT['A2'];put(siren(8.4),b+.4,.085,-.35,.9);put(siren(7.4),b+1.5,.045,.6,.9)
for i in range(12): t=T(.5);f=np.exp(-t*3)*(240-i*8);put(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7)+lp(nz(.5),2000)*np.exp(-t*60)*.6,b+1.1+i*.23+rng.random()*.1,.15,rng.uniform(-.8,.8),.5)
t=T(3.4);put(bp(np.sign(np.sin(2*np.pi*np.cumsum(np.interp(t,[0,3.4],[118,26]))/SR)),60,900)*env(len(t),.5,.4),b+1.4,.10,0,.3);put(boom(3,40,1.1),b+4.35,.5,0,.4);put(drone(D/4,4.5,1,1.5),b+2,.5,0,.2)
# 2. девять дней
import worldmap
c=AT['B1'];put(drone(D/4,12.5,1.2,1.5,.6),c,.72,0,.25);put(drone(D/4*2**(1/12),7,3,2,.4),c+4,.35,.2,.25)
for x,y,t0 in worldmap.load()['S']:
    g=.42 if t0<4.9 else .5;p=float(np.clip((x-45)/60,-.8,.8));put(boom(3.4,rng.uniform(34,48),1.1),c+t0,g,p,.55);put(bp(nz(.35),1200,8000)*np.exp(-T(.35)*12),c+t0,.05,p,.7)
for i in range(26): t=T(.3);put(np.sin(2*np.pi*np.cumsum(np.exp(-t*4)*rng.uniform(300,900))/SR)*np.exp(-t*12),c+7.9+i*.115+rng.random()*.08,.05,rng.uniform(-.9,.9),.7)
kob([(8.2,-12,2.4,-11),(10.3,-12,2.0,-14)],c,.36);put(wind(5,420)*env(5*SR,2,.6),c+7.6,.16)
for i in range(3): t=T(1.4);put(np.sin(2*np.pi*1046*t)*np.exp(-t*4),c+10.9+i*.5,.035,0,.9)
# 3. полёт
d=AT['C1'];put(lp(prop(4.9),1500)*env(int(4.9*SR),.3,.12),d,.27,-.1,.1);put(lp(prop(5.2,86),1300)*env(int(5.2*SR),.05,3.2),AT['C2'],.24,.1,.35);put(wind(10,900)*env(10*SR,.3,1),d,.12,.2,.1)
kob([(.4,0,2.4,0),(2.5,3,2.1,3),(4.4,2,2.6,0),(6.8,-2,2.8,0)],d,.42);put(drone(D/2,10.2,.8,1.2),d,.42,0,.3);dom([(4.9,0,.7),(5.3,3,.6),(5.7,7,.7),(6.5,5,.5),(6.9,3,.6),(7.7,0,.8),(7.7,-12,.6)],d,.30)
for i in range(6): t=T(.18);put(np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.09,.18],[2600,3400,2700]))/SR)*np.sin(np.pi*t/.18),AT['C2']+1.0+i*.55+rng.random()*.3,.014,rng.uniform(-.8,.8),.7)
# 4. сажа
e=AT['D1'];put(lp(prop(5.5,74),900)*env(int(5.5*SR),.1,.3),e,.24,.1,.1);w=lp(wind(10.4,260),700)*env(int(10.4*SR),2.2,.5);put(w,e,.75,0,.3);put(lp(nz(10),90)*env(10*SR,3,.6),e,.95,0,.2);put(drone(D/4*1.06,10,2.5,1.2,.7),e,.62,0,.2);put(swell(4.6,82),e+1.0,.5,0,.5)
kob([(.6,-12,2.6,-11),(3.0,-9,2.6,-10)],e,.36);f=AT['D2'];put(creak(3.2,120,190),f+1.3,.24,-.2,.8);put(lp(nz(3.2),200)*env(int(3.2*SR),.3,.1),f+1.3,.7,-.1,.3)
for i in range(16): put(clang(.3,240+i%3*22,.4)*np.exp(-T(.3)*18),f+1.35+i*.195,.13,rng.uniform(-.3,.3),.6)
put(clang(3.2,70,1.),f+4.5,.85,0,.8);put(boom(2.4,40,.8),f+4.5,.7,0,.4)
# 5. убежище
g=AT['E1'];put(wind(6.4,430)*env(int(6.4*SR),.2,.9),g,.26,-.1,.2);put(drone(D/4,10,1,1),g,.45,0,.2)
for i in range(46): put(step(),g+.1+i*.118+rng.random()*.05,.17+.12*rng.random(),rng.uniform(-.7,.7),.25)
for i in range(5): put(breath(.5),g+.5+i*1.0,.05,rng.uniform(-.5,.5),.3)
kob([(.3,0,2.2,3),(2.4,5,1.6,3),(3.8,2,2.2,0)],g,.34);h=AT['E2'];put(wind(4.2,380)*env(int(4.2*SR),.1,1.8),h,.20);put(creak(2.3,150,235),h+1.6,.28,-.25,.8);put(lp(nz(2.3),180)*env(int(2.3*SR),.2,.1),h+1.6,.7,-.1,.3);put(clang(4,74,1.),h+3.92,.95,0,.85);put(boom(2.5,42,.7),h+3.92,.7,0,.4);put(fire(4.6),h,.35,-.3,.2)
# 6. первая зима
i6=AT['F1'];put(wind(13,360)*env(13*SR,.8,1),i6,.27,.1,.25)
mur=np.zeros(int(4.4*SR));tt=T(4.4)
for i in range(12):
    q=rng.uniform(95,210);sy=np.clip(np.sin(2*np.pi*rng.uniform(2.2,4.2)*tt+rng.random()*6),0,1)*np.clip(np.sin(2*np.pi*.31*tt+rng.random()*6)+.5,0,1);mur+=bp(np.sign(np.sin(2*np.pi*q*tt*(1+.02*np.sin(3*tt)))),rng.uniform(350,600),rng.uniform(900,1700))*sy
put(mur*env(len(mur),.5,.6),i6,.035,-.1,.45)
for i in range(5): put(clang(.6,410+i*37,.4)*np.exp(-T(.6)*10),i6+.6+i*.77,.07,rng.uniform(-.5,.4),.5)
j=AT['F2'];put(crack(26,2.6,2600,11000)*env(int(2.6*SR),.01,.6),j+.2,.5,.3,.8)
for i in range(5): t=T(1.3);put(np.sin(2*np.pi*rng.uniform(2200,5200)*t)*np.exp(-t*6),j+.3+i*.5,.026,rng.uniform(-.8,.8),.9)
k=AT['F3'];put(creak(1.4,180,120),k+.3,.22,.2,.6);put(clang(1.4,150,.6)*np.exp(-T(1.4)*3),k+1.75,.35,.2,.7)
for i in range(16): put(step(),k+.2+i*.28+rng.random()*.04,.26*(1-i/19),-.1+.02*i,.3)
put(drone(D/4,12.4,1.5,1.5),i6,.42,0,.2);kob([(.8,-5,2.8,-5),(3.9,-4,2.6,-5),(6.8,-7,2.6,-5),(9.4,-12,3.0,-12)],i6,.36)
# 7. кто пил снег
m=AT['G1'];put(fire(10),m,.55,.45,.25);put(drone(D/4,14.6,.8,.4,.6),m,.66,0,.2)
for i in range(4): put(drip(1100+i*90),m+[.5,1.2,1.9,2.3][i],.13,.2,.7)
put(swell(3.0,73),m+2.5,.75,-.1,.5)
for i in range(22): x=crack(3,.10,700,4200);put(x,m+2.7+2.6*(i/22)**.9+rng.random()*.06,1.4,rng.uniform(-.5,.2),.5)
n=AT['G2'];put(growl(2.0,46),n+.2,.22,-.2,.5);put(heart(3.0,74),n,.75,0,.1);put(breath(.8),n+.5,.13,.1,.4);t=T(1.6);put(sum(np.sin(2*np.pi*f_*t*(1+.01*t)) for f_ in(311,330,466,622))*.12*env(len(t),.01,1.2),n+1.55,.55,0,.8);put(boom(1.6,56,.6),n+1.55,.5,0,.4)
o=AT['G3'];put(wind(5.0,380)*env(5*SR,.2,.6),o,.18,0,.2)
for i in range(16): t=T(.07);put(bp(nz(.07),700,3200)*np.exp(-t*40)+np.sin(2*np.pi*np.interp(t,[0,.07],[420,760])*t)*np.exp(-t*50)*.5,o+.1+i*.092+rng.random()*.02,.32*(i<15),rng.uniform(-.6,.6),.35)
for i,(a_,g_) in enumerate(((1.7,.30),(2.2,.34),(2.7,.38))): put(growl(2.1-i*.3,44+i*9),o+a_,g_,(-.5,.5,0)[i],.35)
for i in range(6): t=T(1.6);put(np.sin(2*np.pi*(1240+i*173)*t)*np.exp(-t*3.2)*env(len(t),.004,.5),o+2.35+i*.17,.05,(-.6,-.3,0,.2,.5,.7)[i],.9)
# 8. три года
p=AT['H1'];put(drone(D/4,13.4,.5,1.2),p,.5,0,.2);z=0;a=.05
while a<2.45:
    dd=.11;x=bp(nz(dd),1500,6500)*env(int(dd*SR),.01,.05)*(1+.5*np.sin(2*np.pi*70*T(dd)));put(x,p+a,.26,rng.uniform(-.4,.4),.5);a+=max(.055,.26-z*.012);z+=1
for i in range(14): put(bp(nz(.10),700,4200)*env(int(.10*SR),.008,.03),p+2.52+i*.062,.5,0,.5)
q=AT['H2']
for i in range(4): put(drip(1500+i%2*260),q+.44+i*.8,.24,.05,.8)
r=AT['H3'];put(fire(3.4),q,.2,.2,.2);put(bp(nz(.06),400,3000)*np.exp(-T(.06)*60)+np.sin(2*np.pi*310*T(.06))*np.exp(-T(.06)*70),r+1.9,.55,0,.5)
s=AT['H4']
for i in range(10): t=T(.35);put(np.sin(2*np.pi*np.cumsum(np.exp(-t*3)*170)/SR)*np.exp(-t*9)+bp(nz(.35),300,1500)*np.exp(-t*14)*.5,s+.45+i*.27,.26,-.6+i*.12,.6)
dom([(.3,-12,.6),(3.7,-5,.6),(4.4,-9,.5),(5.2,-10,.6),(6.6,-12,.7),(7.4,-5,.5),(8.2,-9,.5),(9.0,-7,.5),(10.0,-12,.8)],p,.32);kob([(10.2,-12,2.8,-14)],p,.34)
# 9. рация
u=AT['I1'];put(static(8.6)*env(int(8.6*SR),.4,.5),u,.10,.1,.15);put(drone(D/4,8.8,.5,1),u,.40,0,.2)
for i in range(5):
    put(clang(.2,900,.3)*np.exp(-T(.2)*40),u+i*1.76,.16,0,.3);t=T(1.3);put(np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.6,1.3],[1900+i*130,640,1200-i*90]))/SR)*env(len(t),.2,.4),u+i*1.76+.3,.020,.1,.4)
kob([(1.2,0,2.2,-2),(4.8,-4,2.6,-5)],u,.24)
# 10. сегодня
v=AT['J1'];put(static(1.9)*env(int(1.9*SR),.1,.3),v,.06,.1,.15);t=T(.6);put(crack(8,.6,900,6000),v+1.5,.6,-.3,.4);put(heart(3.0,58),v+.4,.55,0,.1);put(clang(.25,1200,.4)*np.exp(-T(.25)*36),v+2.72,.4,.1,.5)
put(static(4.2)*env(int(4.2*SR),.02,.5),v+2.75,.17,.1,.3);put(drone(D/2,4.4,1.2,1.2),v+2.8,.5,0,.4);kob([(3.6,0,3.2,3)],v,.42);dom([(5.4,0,.8),(5.4,-12,.7)],v,.36)
t=T(2.8);ir=np.stack([lp(rng.standard_normal(len(t)),5200)*np.exp(-t*2.3) for _ in(0,1)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True));W=np.stack([fftconvolve(WET[i],ir[i])[:N] for i in(0,1)])
X=M+W*.75;X=np.stack([hp(x,28) for x in X]);X=X+np.stack([bp(np.tanh(lp(x,170)*5),170,1100)*.26 for x in X]);X=np.tanh(X/np.percentile(np.abs(X),99.7)*.8);X[:,-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))
import soundfile as sf
sf.write('/tmp/snd/bed.wav',(X*.8).T,SR,subtype='PCM_16');e=[float(np.sqrt((X[:,int(i*SR):int((i+1)*SR)]**2).mean())) for i in range(int(TOTAL))];print(TOTAL,' '.join(f'{v_:.2f}' for v_ in e))
