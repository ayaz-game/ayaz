"""Повторяющиеся предметы: фонари, машины, автобусы, сугробы, заслоны, деревья. В игре — экземпляры, поэтому почти ничего не весят"""
from kit import *
import mb,city,world as W,mapdata as MD,kit
EXT={'car0':(.9,2.1,1.4),'car1':(.9,2.2,1.4),'car2':(.9,2.2,1.5),'car3':(.9,2.2,1.4),'lamp':(.2,.2,4),'lamps':(.12,.12,3),'jersey':(1.2,.3,.85),'bench':(.86,.26,.5),'busA':(1.25,5.8,3),'busB':(1.25,5.8,3),'tentA':(2.3,2.3,1.5),'cont':(3.05,1.25,2.6),'stop':(2.1,.12,2.4),'barrelp':(.3,.3,.9),'cratep':(.5,.5,.9),'sandb':(1.5,.3,.8),'pil':(.13,.13,3),'kio':(1.4,1,2.5),'btrp':(1.4,3.6,2.1),'hedgp':(2,.45,.9),'slide':(.7,.8,2.8),'swing':(1.7,.5,2),'gazeb':(2.2,2.2,2.6),'karus':(1.,1.,.8),'fencb':(1.5,.07,1.0),'cubt':(.25,.25,2),'tlig':(.12,.12,3),'bilb':(.3,.3,3),'urn':(.2,.2,.8),'profn':(3.,.08,2.2)}
def templates():
    """каждый шаблон — своя зона p_*; стоит в нуле, смотрит вдоль +z"""
    def T(n,f): 
        area('p_'+n);RN.seed(700+len(n)*7+sum(map(ord,n)));c=len(mb.COL);l=[len(q) for q in(kit.LIGHTS,kit.GLOW,kit.FIRES)];f();del mb.COL[c:]
        for q,k in zip((kit.LIGHTS,kit.GLOW,kit.FIRES),l): del q[k:]
    W1=(1,1,1)
    T('car0',lambda:car(0,0,0,0,W1,0,noglass=.3));T('car1',lambda:car(3,0,0,0,W1,0,noglass=.4,open_=('L',)));T('car2',lambda:car(1,0,0,0,W1,0));T('car3',lambda:car(5,0,0,0,W1,0,burnt=True))
    for v in range(3): T('low%d'%v,lambda:lowcar(0,0,0,W1,0,v==2,v))
    T('lamp',lambda:lowlamp(0,0,12));T('lamps',lambda:leaflamp(0,0));T('jersey',lambda:jersey(0,0,0));T('bench',lambda:bench(0,0,0));T('busA',lambda:city.bus(0,0,0,(.07,.25,.15),y=0));T('busB',lambda:city.bus(0,0,0,(.55,.57,.6),y=0))
    T('tentA',lambda:tent(0,0,4.6,4.6,0,(.34,.38,.28),1.8,1.3));T('cont',lambda:[box('metal',0,0,0,6.1,2.6,2.5,tint=(.9,.9,.9)),box('plain',0,.1,1.27,5.8,2.35,.03,tint=(.5,.5,.5))]);T('stop',lambda:city.busstop(0,0,0))
    T('barrelp',lambda:barrel(0,0));T('cratep',lambda:[crate(0,0,.8,.2),crate(.7,.3,.5,1.0),crate(.1,.05,.45,.6,.8)]);T('sandb',lambda:sandbags(0,0,0,5,4));T('pil',lambda:lowpillar(0,0));T('kio',lambda:city.kiosk(0,0,0,'azyk',(.4,.42,.45)))
    T('btrp',lambda:city.btr(0,0,0));T('drift',lambda:snowpile(0,0,3.2,1.5,.9,seed=3));T('hedgp',lambda:hedge(-2,0,2,0));T('stumpp',lambda:__import__('decay').stump(0,0,0))
    T('rub',lambda:rubble(0,0,16,.9,0,'concrete',(.7,.7,.7),2.0));T('tyrep',lambda:[__import__('decay').tyre(0,0),__import__('decay').tyre(.1,.05,.2)])
    BL,RD,YE,GN=(.08,.24,.46),(.50,.08,.05),(.56,.38,.05),(.07,.30,.14)
    def slide():      # детская горка с крышей
        box('plain',0,1.5,0,1.3,.12,1.3,tint=(.5,.27,.07),skip='y-');[box('plain',a,0,b,.12,2.9,.12,tint=BL,skip='y+y-') for a in(-.6,.6) for b in(-.6,.6)]
        c=[(-.9,2.85,-.9),(.9,2.85,-.9),(.9,2.85,.9),(-.9,2.85,.9)]
        for i in range(4): quad('plain',c[(i+1)%4],c[i],(0,3.7,0),(0,3.7,0),tint=RD if i%2 else YE)
        A=[(-.45,1.6,.65),(.45,1.6,.65),(.45,.12,3.2),(-.45,.12,3.2)];quad('plain',*A[::-1],tint=YE);quad('plain',*A,tint=YE)
        for i in range(5): box('plain',0,.25+i*.28,-.75-(4-i)*.2,.8,.08,.2,tint=RD)
    def swing():
        for s in(-1.6,1.6): tube('plain',[(s,0,-.8),(s,2.3,0),(s,0,.8)],.05,4,GN)
        tube('plain',[(-1.6,2.3,0),(1.6,2.3,0)],.05,4,GN);box('plain',-.7,.55,.1,.5,.05,.25,rz=.2,tint=RD);box('plain',.8,.3,0,.5,.05,.25,rz=1.0,tint=RD);[box('steel',t,.58,.05,.02,1.7,.02,tint=(.5,.5,.5)) for t in(-.92,-.48,.7)]
    def gazeb():
        [box('wood',a,.05,b,.18,2.6,.18,tint=(.7,.5,.32),skip='y+y-') for a in(-2,2) for b in(-2,2)];[box('wood',x,.15,z,w,.9,d,tint=(.65,.45,.28)) for x,z,w,d in((0,-2,4,.08),(2,0,.08,4),(-2,0,.08,4))]
        c=[(-2.7,2.6,-2.7),(2.7,2.6,-2.7),(2.7,2.6,2.7),(-2.7,2.6,2.7)]
        for i in range(4): quad('snow',c[(i+1)%4],c[i],(0,4.1,0),(0,4.1,0),tint=(.6,.6,.59));quad('wood',c[i],c[(i+1)%4],(0,4.0,0),(0,4.0,0),tint=(.5,.35,.22))
        box('wood',0,.45,-1.6,3.4,.08,.5,tint=(.7,.5,.32));box('wood',0,.75,0,1.5,.08,.8,tint=(.7,.5,.32));box('wood',0,.05,0,.2,.7,.2,tint=(.6,.4,.3))
    def karus():
        cyl('plain',(0,.3,0),(0,.42,0),1.1,1.1,12,YE);cyl('steel',(0,0,0),(0,1.0,0),.07,.07,6,(.5,.5,.5))
        for k in range(4): t=k*1.571;tube('plain',[(1.05*math.cos(t),.4,1.05*math.sin(t)),(1.05*math.cos(t),1.0,1.05*math.sin(t)),(0,1.0,0)],.035,4,RD if k%2 else BL)
    BK,GD=(.022,.022,.024),(.42,.28,.06)
    def fencb():      # чугунная ограда с золотыми шарами
        for a in(-1.5,): box('plain',a,0,0,.13,1.05,.13,tint=BK,skip='y-');box('gold',a,1.05,0,.12,.12,.12,tint=(.7,.48,.12))
        for y in(.16,.80): box('plain',0,y,0,2.9,.06,.05,tint=BK,skip='x+x-')
        for k in range(9): box('plain',-1.28+k*.32,.2,0,.035,.62,.035,tint=BK,skip='y+y-')
        for k in range(4): a=-1.12+k*.64;[box('gold',a+u,.47+v,0,.16,.035,.03,rz=r,tint=(.55,.38,.09),skip='x+x-') for u,v,r in((-.06,.05,.8),(.06,.05,-.8),(-.06,-.05,-.8),(.06,-.05,.8))]
    def cubt():       # дерево, стриженное кубом; ствол побелён
        cyl('plain',(0,0,0),(0,.8,0),.09,.08,6,(.68,.68,.66),caps=False);cyl('bark',(0,.8,0),(0,1.3,0),.08,.08,6,(.5,.4,.3),caps=False)
        for a,b,c,d,h,t in((0,1.15,0,1.45,1.35,(.035,.05,.028)),(.05,1.3,-.04,1.6,1.0,(.05,.062,.035)),(-.04,1.08,.05,1.3,1.5,(.028,.042,.022))): box('plain',a,b,c,d,h,d*.94,ry=a*3,tint=t)
        box('snow',0,2.5,0,1.4,.12,1.35,ry=.05,tint=(.6,.6,.6))
    def tlig():       # светофор, не горит
        cyl('steel',(0,0,0),(0,3.4,0),.07,.06,6,(.55,.56,.57));box('plain',0,2.5,.16,.34,.98,.2,tint=BK)
        for k,c in enumerate(((.10,.015,.01),(.10,.06,.01),(.012,.06,.02))): cyl('plain',(0,3.28-k*.3,.26),(0,3.28-k*.3,.29),.11,.11,8,c)
        box('plain',0,1.5,.1,.5,.5,.04,tint=(.05,.16,.45))
    def bilb():       # погасший рекламный экран
        box('plain',0,0,0,.55,2.6,.4,tint=(.10,.10,.11));box('plain',0,2.6,0,3.9,2.5,.35,tint=(.13,.13,.14));box('dark',0,2.75,.19,3.6,2.2,.03);box('plain',-.7,3.1,.215,1.7,1.5,.02,rz=.03,tint=(.16,.15,.13));box('snow',0,5.1,0,3.9,.14,.36,tint=(.6,.6,.6))
    def urn(): cyl('plain',(0,.12,0),(0,.8,0),.2,.24,8,(.50,.13,.03));cyl('steel',(0,0,0),(0,.12,0),.06,.06,5,(.4,.4,.4))
    def profn():      # забор стройки из профнастила
        for k in range(20): a=-2.85+k*.3;box('metal',a,.05,.03*(k%2),.3,2.15,.05,tint=(.52,.54,.55) if k%2 else (.44,.46,.47),skip='y-')
    for n_,f_ in(('fencb',fencb),('cubt',cubt),('tlig',tlig),('bilb',bilb),('urn',urn),('profn',profn)): T(n_,f_)
    T('slide',slide);T('swing',swing);T('gazeb',gazeb);T('karus',karus)
    area('out')
PLACED=[]
def free(x,z,r,road=False,core=True):
    if not(W.WX0-60<x<W.WX1+80 and W.WZ0-40<z<W.WZ1+20): return False
    if core and -156<x<116 and -68<z<86: return False
    if -60<z-300<34 and -108<x<120: return False         # участок Сыганака собран вручную
    if -42<x<36 and 218<z<256 or abs(x+520-10)<26 and 284<z<304: return False
    if W.samp('db',x,z)<r+.6: return False
    if math.hypot(x+1026,(z-3)*1.15)<118 and x<-908: return False
    if any((x-a)**2+(z-b)**2<(r+c)**2 for a,b,c in kit.MISC.get('poi',[])): return False
    if any(abs(x-a)<c+r and abs(z-b)<c+r for a,b,c in PLACED[-400:]): return False
    return True
def P(k,x,z,ry,s=1,c=(1,1,1),y=None,r=1.,col=True):
    y=float(city.h_ground(np.array(x),np.array(z))) if y is None else y;PROPS.append([k,float(x),float(z),float(ry),float(s),y,*c]);PLACED.append((x,z,r))
    if col and k in EXT: a,b,h=EXT[k];solid(x,z,a*s,b*s,y,y+h*s,ry)
CC=[(.80,.80,.82),(.10,.11,.13),(.42,.43,.45),(.50,.12,.10),(.10,.14,.28),(.82,.82,.80),(.36,.30,.20),(.55,.56,.58),(.16,.24,.18)]
def roads():
    for k,Q in MD.load()['roads']:
        k=k[6:]
        if k not in('primary','secondary','tertiary','trunk'): continue
        q=np.array(Q);q=np.stack([MD.fx(q[:,0]),MD.fz(q[:,1])],1);d=np.hypot(*np.diff(q,axis=0).T);L=np.concatenate([[0],np.cumsum(d)])
        if L[-1]<6: continue
        at=lambda s:np.array([np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]);w=W.HALF[k]
        for s in np.arange(rr(2,12),L[-1],26.):
            p=at(s);t=at(min(L[-1],s+1))-at(max(0,s-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]])
            for sg in(-1,1):
                e=p+n*sg*(w+1.3)
                if W.samp('dr',e[0],e[1])>.6 and free(e[0],e[1],.3) and all((e[0]-a[1])**2+(e[1]-a[2])**2>300 for a in PROPS if a[0]=='lamp'): P('lamp',e[0],e[1],0,1,r=.3)
        # осевая и полосы
        for s in np.arange(0,L[-1]-3,7.):
            p,u=at(s),at(s+3)
            if W.WX0<p[0]<W.WX1 and W.WZ0<p[1]<W.WZ1 and RN.random()<.7 and not(-58-11<p[0]<-46 and abs(p[1])<62):
                t=(u-p)/(np.linalg.norm(u-p)+1e-9);n=np.array([-t[1],t[0]])*.07;y=[float(city.h_ground(np.array(a),np.array(b)))+.035 for a,b in(p,u)];v=[(p[0]-n[0],y[0],p[1]-n[1]),(u[0]-n[0],y[1],u[1]-n[1]),(u[0]+n[0],y[1],u[1]+n[1]),(p[0]+n[0],y[0],p[1]+n[1])];nn=np.cross(np.array(v[1])-v[0],np.array(v[3])-v[0]);quad('paint',*(v if nn[1]>0 else v[::-1]),tint=(.6,.6,.58))
        # машины: где-то пробка, где-то одна брошенная
        s=rr(0,14)
        while s<L[-1]:
            p=at(s);t=at(min(L[-1],s+1))-at(max(0,s-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]]);jam=noise(p[0],p[1],.021)
            if RN.random()<(.85 if jam>.62 else .22):
                e=p+n*rr(-1,1)*(w-1.6);a=math.atan2(t[0],t[1])+rr(-.16,.16)+(math.pi if RN.random()<.12 else 0)+(rr(-.8,.8) if RN.random()<.15 else 0)
                if free(e[0],e[1],1.6): 
                    u=RN.random();b=u<.12
                    if u>.965: P('busA' if RN.random()<.5 else'busB',e[0],e[1],a,1,r=4)
                    else: P('car3' if b else 'car%d'%RN.choice((0,0,1,2)),e[0],e[1],a,1,(1,1,1) if b else tj(RN.choice(CC),.8,1.1),r=2)
            s+=rr(6.5,9) if jam>.62 else rr(13,24)
def greens():
    r=np.random.default_rng(5);n=0;N=15000;X=r.uniform(W.WX0-40,W.WX1+60,N);Z=r.uniform(W.WZ0-30,W.WZ1+10,N);D=W.lawn(X,Z);F=fbm(X,Z,.021,3)
    for x,z,d,f in zip(X,Z,D,F):
        core=-150<x<112 and -62<z<62
        if core or d<1.4: continue
        park=-52<x<112 and 60<abs(z)<130;bul=-505<x<-150 and abs(z)<24
        if RN.random()>(.86 if park else .34 if bul else np.clip((f-.40)*2.6,.03,.62)): continue
        if not free(x,z,1.3,core=False) or not all((x-a[1])**2+(z-a[2])**2>7 for a in TREES[-260:]): continue
        if RN.random()<.10: P('stumpp',x,z,rr(0,6),1,col=False,r=.4);continue
        TREES.append(['fir' if f>.5 and RN.random()<.75 or RN.random()<.3 else'birch',float(x),float(z),rr(0,6.28),rr(.7,1.3)])
    # бульвар: аллея фонариков, лавки, изгороди
    for x in np.arange(-498,-156,13.):
        for s in(-1,1):
            e=s*(6.6+rr(-.2,.2))
            if free(x,e,.4,core=False): P('pil',x,e,0,1,r=.3)
            if free(x+6,s*9.4,1,core=False): P('bench',x+6,s*9.4,0 if s>0 else math.pi,1,r=1)
            if RN.random()<.5 and free(x+3,s*13.4,1.6,core=False): P('hedgp',x+3,s*13.4,0,1,r=2)
    for x in np.arange(145,330,13.):
        for s in(-1,1):
            if free(x,s*5.4,.4,core=False): P('pil',x,s*5.4,0,1,r=.3)
            if free(x+6,s*12,1,core=False): P('bench',x+6,s*12,0 if s>0 else math.pi,1,r=1)
def drifts():
    """сугробы у стен, где не ходят"""
    r=np.random.default_rng(9);X=r.uniform(W.WX0,W.WX1,9000);Z=r.uniform(W.WZ0,W.WZ1,9000);B=W.samp('db',X,Z);e=1.;n=0
    for x,z,b in zip(X,Z,B):
        if not .8<b<1.8 or -156<x<116 and -68<z<66 or not W.samp('dr',x,z)>2 or abs(x+520-10)<30 and 280<z<310: continue
        gx=float(W.samp('db',x+e,z)-W.samp('db',x-e,z));gz=float(W.samp('db',x,z+e)-W.samp('db',x,z-e))
        if math.hypot(gx,gz)<.6 or any((x-a)**2+(z-b_)**2<90 for a,b_,c in PLACED[-300:]): continue
        P('drift',x,z,math.atan2(gx,gz),rr(.7,1.3),r=2,col=False);n+=1
        if n>240: break
def camps():
    """заслоны на перекрёстках, лагеря, техника"""
    for x,z,a in((123,-118,0),(123,122,.1),(345,-40,1.5),(345,60,1.6),(-225,150,0),(-225,270,.1),(-505,60,0),(-505,-60,.1),(-600,150,.4),(-600,250,.1),(-57,150,0),(-57,-120,.1),(-140,137,1.6),(230,137,1.5),(-380,137,1.6),(-760,137,1.5),(-760,-135,1.6),(230,-135,1.5),(-330,-135,1.6)):
        M=R(0,a,0)
        for i in range(-3,4):
            q=M@np.array([i*2.7+rr(-.3,.3),0,rr(-1.2,1.2)])
            if i not in(0,1) and free(x+q[0],z+q[2],.6): P('jersey',x+q[0],z+q[2],a+rr(-.35,.35),1,r=.8)
        for i in range(2):
            q=M@np.array([rr(-9,9),0,3+i*2])
            if free(x+q[0],z+q[2],1.2): P(RN.choice(['sandb','barrelp','cratep','tyrep']),x+q[0],z+q[2],rr(0,6),1,(.8,.8,.8),r=1.2)
    for x,z in((-20,-100),(40,-92),(70,106),(-26,112),(-560,20),(-250,-14),(240,14),(-430,-60),(-180,40),(300,-14),(-860,60),(-850,-50),(-350,205),(-480,215),(262,215)):
        for i in range(RN.randrange(2,5)):
            a,b=x+rr(-9,9),z+rr(-8,8)
            if free(a,b,2.6,core=False): P('tentA',a,b,rr(0,6),1,tj(RN.choice([(1,1,1),(.6,.8,1.1),(1.2,1.0,.8)]),.7,1.1),r=3)
        for i in range(4):
            a,b=x+rr(-10,10),z+rr(-9,9)
            if free(a,b,1,core=False): P(RN.choice(['cratep','barrelp','cratep','tyrep']),a,b,rr(0,6),1,(.8,.8,.8),r=1)
    for x,z,a in((405,-14,1.2),(368,10,-1.4),(-690,-40,.6),(-930,14,1.4),(-905,-20,.2),(140,140,1.5)):
        if free(x,z,3): P('btrp',x,z,a,1,r=4)
    # парковка у делового центра
    for j,z in enumerate((148.4,)):
        for i in range(16):
            x=218+i*3.1
            if RN.random()<.8 and free(x,z,.9): P('car%d'%RN.choice((0,1,2,0)),x,z,rr(-.05,.05)+(math.pi if RN.random()<.3 else 0),1,tj(RN.choice(CC),.8,1.1),r=1)
    for i in range(26):
        x,z=rr(W.WX0+20,W.WX1-10),rr(W.WZ0+10,W.WZ1-10)
        if W.samp('dr',x,z)>1 and free(x,z,3): P('cont',x,z,rr(0,3),1,tj(RN.choice([(.45,.14,.09),(.14,.26,.40),(.38,.34,.16),(.2,.32,.22)]),.8,1.1),r=3)
    for x,z,a in((118-14,-126,0),(-150,-127,0),(160,127,math.pi),(-280,127,math.pi),(-420,-127,0),(134,60,-1.57),(-215,100,-1.57)):
        if free(x,z,2): P('stop',x,z,a,1,r=2)
def far_cars():
    pass
def build(): 
    templates();RN.seed(900);area('cityd');roads();camps();greens();drifts();area('out')
