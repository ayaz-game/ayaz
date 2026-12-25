"""Начало игры. Настоящий двор на Сауране, у башни: тот же двор вечером три года назад (для вспышек памяти) и паркинг под ним.
зоны: yd — вход в паркинг, спуск в убежище, площадки (всегда), ya — живой вечер, yb — зима, yc — башня и дальние дома вечера, yg — паркинг, ys — штора, yh — дверь насосной. Координаты города; в паркинге z идёт навстречу: x=LX+u, z=LZ-v"""
import sys,json,math,time;sys.path.insert(0,'/home/claude/ayaz3/gen');T0=time.time()
import numpy as np,mb,kit,export,city,signs,texts,random
from kit import *
from PIL import Image
import real as R_
GY=0;G=-3.6;LX,LZ=-95.7,190.3;PX_,PZ_=-152.,167.1       # паркинг; дно спуска в убежище
PROPA,PROPB,PROPG,TREEB=[],[],[],[]
ROW={'tul':0,'grd':1,'nur':2,'high':3,'g1':4,'g2':5}
def fq(row,p,r,y0,y1,u0,u1,t=(1,1,1)):
    quad('fac_t%d'%ROW[row],(p[0],y0,p[1]),(r[0],y0,r[1]),(r[0],y1,r[1]),(p[0],y1,p[1]),tint=t,uv=[(u0,y0),(u1,y0),(u1,y1),(u0,y1)],sub=0)
def pavilion():
    area('yd')
    for x in(16.35,20.05): box('carglass',x,.35,-6.7,.08,2.0,4.9,tint=(.10,.14,.16));box('concrete',x,0,-6.7,.24,.35,4.9,tint=(.6,.6,.6));solid(x,-6.7,.13,2.5,-.4,2.7);[box('steel',x,.3,z,.12,2.2,.10,tint=(.30,.31,.33)) for z in(-9.1,-7.5,-5.9,-4.3)]
    box('concrete',18.2,0,-9.2,3.9,2.5,.2,tint=(.6,.6,.6),col=True);box('plain',18.2,2.5,-6.6,4.6,.26,5.6,tint=(.16,.18,.20));box('plain',18.2,2.05,-4.12,3.6,.46,.10,tint=(.05,.18,.52))
    for i in range(12): z=-4.6-.17-.34*i;y=-.3*(i+1);box('concrete',18.2,G,z,3.2,y-G if y>G else .02,.35,tint=(.62,.61,.58),skip='y-');solid(18.2,z,1.6,.18,G-.4,max(y,G))
    box('granite',18.2,-.12,-4.2,3.5,.15,.9,tint=(.6,.6,.58))
def flip():
    """паркинг строили в своих осях: разворачиваем в город (z навстречу)"""
    for k,b in mb.A.items():
        b['p']=[np.asarray(p,float)*[1,1,-1]+[LX,0,LZ] for p in b['p']];b['n']=[np.asarray(n,float)*[1,1,-1] for n in b['n']];b['t']=[np.asarray(t)[:,::-1] for t in b['t']]
    for c in mb.COL: c[0]+=LX;c[1]=LZ-c[1];c[4]=-c[4]
    for i,l in enumerate(kit.LIGHTS): l=list(l);l[0]+=LX;l[2]=LZ-l[2];kit.LIGHTS[i]=tuple(l)
    for r in PROPG: r[1]+=LX;r[2]=LZ-r[2];r[3]=math.pi-r[3]
def signs_():
    area('yd');texts.put('ПАРКИНГ',LX+18.2,2.17,LZ+4.05,math.pi,.24,.02,'plain',(.75,.75,.75))
    area('yg');texts.put('ШЫҒУ · ВЫХОД',LX+18.2,G+2.48,LZ+10.43,0,.18,.02,'plain',(.10,.55,.22));texts.put('СОРҒЫ · НАСОСНАЯ',LX-20.26,G+2.24,LZ-17.6,math.pi/2,.17,.02,'plain',(.60,.05,.03));texts.put('СУ 3000 л',LX-26.86,G+1.75,LZ-21,math.pi/2,.26,.02,'plain',(.72,.74,.74))
CT=(-143.5,183.,10.,14.)
PG=(-164.,177.6)
BEN=[(-157.6,181.6,math.pi/2),(-157.6,174.6,-math.pi/2),(-88.6,190.9,0),(-132,176,math.pi/2),(-170.6,184,math.pi/2)]
LP=[(-137.4,190.6),(-155.6,190.6),(-172.8,190.6),(-120,190.6),(-101,190.6),(-128.5,172.2),(-158.4,172.2),(-108,172.2),(-83.4,193.),(-172.6,172.2)]
TR=[(-134.6,175.4,1.),(-131.4,186.6,.9),(-134.8,187.6,1.05),(-170.4,175.4,1.),(-169.6,181,.85),(-122,174.6,1.),(-114,175.6,.9),(-104,175,1.05),(-155.4,187.6,.95),(-129.6,178.6,.8)]
def common():
    """спуск в убежище, площадки, лавки, фонари"""
    area('yd');RN.seed(31);YB=-4.5;x=PX_;CN=(.55,.56,.55)
    for i in range(15): z=172.6-.18-.36*i;y=-.3*(i+1);box('concrete',x,YB-.05,z,2.4,max(.05,y-YB+.05),.37,tint=(.62,.61,.58),skip='y-');solid(x,z,1.2,.19,YB-.5,y)
    quad('concrete',(x-1.2,YB,167.4),(x+1.2,YB,167.4),(x+1.2,YB,166.8),(x-1.2,YB,166.8),tint=CN);solid(x,167.0,1.3,.4,YB-.5,YB)
    for s in(-1,1): box('concrete',x+s*1.33,YB,169.85,.26,5.35,5.7,tint=CN,sub=1.4);solid(x+s*1.33,169.85,.13,2.86,YB,.9);box('steel',x+s*1.33,.85,169.85,.32,.07,5.8,tint=(.45,.30,.04));tube('steel',[(x+s*1.12,.95,172.6),(x+s*1.12,-3.55,167.3)],.025,5,(.62,.64,.66))
    box('concrete',x,-2.3,166.95,2.4,2.32,.12,tint=CN,sub=1.2)
    for s in(-1,1): box('steel',x+s*1.33,.9,170.,.08,1.65,.08,tint=(.30,.31,.33));box('steel',x+s*1.33,.9,167.4,.08,1.65,.08,tint=(.30,.31,.33));
    box('metal',x,2.55,169.1,3.1,.07,4.2,tint=(.34,.38,.38));box('plain',x,2.05,171.2,2.9,.46,.07,tint=(.16,.05,.04))
    # баскетбольная площадка за зелёной сеткой
    cx,cz,w,d=CT;GR=(.05,.30,.12);quad('plain',(cx-w/2,.02,cz+d/2),(cx+w/2,.02,cz+d/2),(cx+w/2,.02,cz-d/2),(cx-w/2,.02,cz-d/2),tint=(.055,.12,.09),sub=2)
    for z in(cz-d/2+2.2,cz+d/2-2.2): quad('plain',(cx-2,.03,z+2.2),(cx+2,.03,z+2.2),(cx+2,.03,z-2.2),(cx-2,.03,z-2.2),tint=(.26,.07,.045))
    for x0,z0,x1,z1 in((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):
        a=np.array([cx+x0*w/2,cz+z0*d/2]);b=np.array([cx+x1*w/2,cz+z1*d/2]);n=round(np.linalg.norm(b-a)/2.5);gate=z0==1 and z1==1
        for i in range(n+1): p=a+(b-a)*i/n;box('plain',p[0],0,p[1],.07,3.2,.07,tint=GR,skip='y-')
        for y in((.12,1.1,2.1,3.15)):
            if gate and y<2.1:
                c=a+(b-a)*.62;box('plain',(c[0]+b[0])/2,y,b[1],abs(c[0]-b[0]),.05,.04,tint=GR);c=a+(b-a)*.38;box('plain',(c[0]+a[0])/2,y,b[1],abs(c[0]-a[0]),.05,.04,tint=GR)
            else: m=(a+b)/2;box('plain',m[0],y,m[1],abs(b[0]-a[0])+.05 or .05,.05,abs(b[1]-a[1])+.05,tint=GR)
        l=np.linalg.norm(b-a);k=int(l/.5)
        for i in range(k):
            p=a+(b-a)*(i+.5)/k
            if gate and .38<(i+.5)/k<.62: continue
            box('plain',p[0],.12,p[1],.018,3.0,.018,tint=GR,skip='y+y-')
        if gate:
            for f0,f1 in((0,.38),(.62,1)): m=a+(b-a)*(f0+f1)/2;solid(m[0],m[1],l*(f1-f0)/2,.06,0,3.2)
        else: m=(a+b)/2;solid(m[0],m[1],abs(b[0]-a[0])/2+.06,abs(b[1]-a[1])/2+.06,0,3.2)
    for z,s in((cz-d/2+.7,1),(cz+d/2-.7,-1)): cyl('steel',(cx,0,z),(cx,3.3,z),.07,.07,7,(.6,.6,.6));box('plain',cx,2.55,z+s*.35,1.5,.95,.05,tint=(.62,.62,.60));box('plain',cx,2.72,z+s*.385,.5,.36,.01,tint=(.4,.06,.04));a=np.linspace(0,6.283,13);tube('plain',[(cx+.22*math.cos(t),2.62,z+s*.62+.22*math.sin(t)) for t in a],.014,4,(.55,.10,.03))
    # детская площадка
    px,pz=PG;disc=lambda x,z,r,t,y: mb.poly('plain',[(x+r*math.cos(a),z+r*math.sin(a)) for a in np.linspace(0,6.2832,25)[:-1]][::-1],y,True,t)
    disc(px,pz,4.9,(.36,.115,.06),.02);disc(px,pz,3.2,(.09,.22,.31),.03);disc(px+2,pz-2.2,1.3,(.52,.35,.07),.035)
    for x,z,r in BEN: bench(x,z,r)
    for x,z in LP: leaflamp(x,z)
    for x,z,s in TR: TREEB.append(['birch',x,z,RN.random()*6,s*.95,0]);solid(x,z,.2,.2,0,4)
    kit.bin_(-157.4,178.4);kit.scooter(-130.4,173.4,.8)
def garage():
    area('yg');RN.seed(13);X0,X1,Z0,Z1=-33,33,-25.4,25.4;CN=(.50,.51,.51)
    slab('concrete',X0,Z0,X1,Z1,G,.3,(.34,.35,.35),2.2);HX0,HX1,HZ0,HZ1=16.6,19.8,-8.9,-4.6
    for x0,x1,z0,z1 in((X0,HX0,Z0,Z1),(HX1,X1,Z0,Z1),(HX0,HX1,Z0,HZ0),(HX0,HX1,HZ1,Z1)): quad('concrete',(x0,-.4,z0),(x1,-.4,z0),(x1,-.4,z1),(x0,-.4,z1),tint=(.42,.43,.43),sub=2.6)
    for ax,a,b,c,ops in(('x',X0,X1,Z0,[(-14.5,-9.5,G,G+2.7)]),('x',X0,X1,Z1,()),('z',Z0,Z1,X0,()),('z',Z0,Z1,X1,())): (wallx if ax=='x' else wallz)('concrete',a,b,c,G,-.4,.3,ops=ops,tint=CN,sub=2.4)
    # полоса по стенам, номера мест
    for x,z,w,d in((0,Z0+.17,66,.02),(0,Z1-.17,66,.02),(X0+.17,0,.02,50),(X1-.17,0,.02,50)): box('paint',x,G+.5,z,w,.35,d,tint=(.45,.30,.04))
    # ворота: смятая рольставня, из щелей свет
    for k in range(9): box('steel',-12,G+.02+k*.30,Z0-.05,5.0,.26,.06,rz=.02*(k%3-1)+(.10 if k==2 else 0),tint=(.34,.36,.37))
    box('emitb' if 0 else 'plain',-12,G,Z0-.35,5,2.7,.05,tint=(.7,.8,.95));solid(-12,Z0,2.6,.3,G,-.4)
    for x in np.arange(-28,30,8.): 
        for z in(-20,-11.2,-2.4,6.4,15.2,22):
            if abs(x-18)<3.2 and -12<z<-2 or x<-21 and z>13: continue
            box('concrete',x,G,z,.6,3.2,.6,tint=(.56,.57,.56),sub=1.1,col=True);box('paint',x,G+.02,z,.63,.9,.63,tint=(.45,.30,.04),skip='y-')
    for z in(-20,-2.4,15.2): box('concrete',0,-.8,z,66,.4,.5,tint=(.46,.47,.47),sub=3)
    for x in np.arange(-30,32,2.7):
        for z0,z1 in((-25,-20),(1.5,6.5)): box('plain',x,G+.004,(z0+z1)/2,.10,.006,z1-z0,tint=(.5,.5,.48),skip='y-x+x-z+z-')
    # трубы под потолком, сосульки, наледь
    for z,r,c in((-23.6,.14,(.42,.12,.08)),(-23.2,.08,(.4,.42,.42)),(-14.2,.12,(.42,.12,.08)),(9.8,.16,(.45,.47,.48))): tube('rust',[(X0+.3,-.95,z),(X1-.3,-.95,z)],r,7,c);icicles(X0+2,z,X1-2,z,-.95-r,26,.55)
    for x,z,a,b in((-4,-14.5,2.4,1.2),(9,-10,1.6,1.1),(-17,2,1.4,2.2),(-12,12,2,1.2),(14,3,1.8,1.4)): poly_=[(x+a*math.cos(t)*(1+.15*math.sin(3*t)),z+b*math.sin(t)*(1+.12*math.cos(2*t))) for t in np.linspace(0,6.28,15)[:-1]][::-1];mb.poly('ice',poly_,G+.012,True,(.30,.36,.42))
    # шахта лестницы: стены вокруг, проём на север со шторой
    for x in(16.35,20.05): box('concrete',x,G,-7.3,.22,3.2,5.8,tint=CN,sub=1.2,col=True)
    box('concrete',18.2,G,-4.4,3.9,3.2,.2,tint=CN);solid(18.2,-4.3,1.95,.1,G,-.4)
    for x in(16.62,19.78): box('steel',x,G,-10.2,.16,2.6,.26,tint=(.45,.30,.04),col=True)
    box('steel',18.2,G+2.35,-10.2,3.5,.45,.42,tint=(.22,.23,.24));solid(18.2,-10.2,1.8,.2,G+2.3,-.4);box('concrete',18.2,-.95,-10.2,3.9,.6,.3,tint=CN)
    0
    # насосная
    PX,PZ=-20.4,13.6;wallz('concrete',PZ,Z1,PX,G,-.4,.24,ops=[(16.9,18.3,G,G+2.1)],tint=(.50,.55,.54),sub=1.4);wallx('concrete',X0,PX,PZ,G,-.4,.24,tint=(.50,.55,.54),sub=1.4)
    area('yh');box('metal',-20.4,G+.02,17.6,.07,2.06,1.36,tint=(.34,.40,.38));box('steel',-20.34,G+1.0,17.15,.05,.10,.26,tint=(.6,.6,.6));box('paint',-20.355,G+1.5,17.6,.01,.10,1.2,tint=(.45,.30,.04));area('yg');0
    cyl('metal',(-28.6,G+.2,21.),(-28.6,G+2.7,21.),1.75,1.75,26,(.20,.33,.42));cyl('steel',(-28.6,G+2.7,21.),(-28.6,G+2.8,21.),1.78,1.78,26,(.3,.32,.33));solid(-28.6,21,1.5,1.5,G,G+2.8)
    0
    tube('steel',[(-26.9,G+.7,21.),(-25.6,G+.7,21.),(-25.6,G+1.05,21.),(-24.7,G+1.05,21.),(-24.7,G+.85,21.)],.05,7,(.55,.40,.16))
    for i in range(12): t=i/12*6.2832;t2=(i+1)/12*6.2832;tube('plain',[(-25.6+.17*math.cos(t),G+1.24,21+.17*math.sin(t)),(-25.6+.17*math.cos(t2),G+1.24,21+.17*math.sin(t2))],.018,5,(.55,.05,.03))
    cyl('steel',(-25.6,G+1.05,21),(-25.6,G+1.24,21),.02,.02,5,(.5,.5,.5))
    for x in(-24.4,-22.9): cyl('metal',(x,G+.35,24.2),(x+.9,G+.35,24.2),.24,.24,14,(.10,.24,.38));cyl('steel',(x+.45,G+.5,24.2),(x+.45,-.95,24.2),.06,.06,7,(.45,.46,.46));box('concrete',x+.45,G,24.2,1.2,.14,.7,tint=(.5,.5,.5));solid(x+.45,24.2,.6,.4,G,G+.7)
    box('metal',-32.6,G+.9,16.8,.3,1.5,1.0,tint=(.40,.42,.42));crate(-31.8,14.6,.7,.2,G);crate(-30.9,14.4,.5,.8,G)
    # холодный свет из решёток, со двора и от ворот
    for x,z,W in((-12,-23.4,60),(-2,-8,34),(-27,-2,30),(6,18,26),(27,8,26),(-24,18.4,20)): light(x,-.7 if W<60 else G+1.6,z,(.42,.56,.80),W,.1,0,0);box('dark',x,-.43,z,1.6,.04,1.0) if W<60 else None
    light(18.2,-1.4,-7.6,(.50,.62,.82),34,.1,0,0)
    CARS=[('car0',-29,-22.6,0),('car2',-20.6,-22.4,3.14),('car1',-6.6,-22.6,0),('car0',9.4,-22.4,3.14),('car2',23,-22.5,0),('car3',-24.6,3.8,0),('car0',-9.6,3.8,3.14),('car2',4,4,0),('car1',12.3,3.8,0),('car0',26,4,3.14),('car2',1.6,-8,1.4),('car3',-3,20,.5),('car0',22,19,1.2)]
    CL=[(.30,.31,.33),(.42,.07,.05),(.55,.55,.53),(.07,.12,.22),(.10,.10,.11),(.45,.38,.22)]
    for i,(k,x,z,r) in enumerate(CARS): PROPG.append([k,x,z,r,1,G,*CL[i%6]]);solid(x,z,.95,2.15,G,G+1.4,r)
    for x,z,r in((14.5,-22.5,.4),(-15.4,20.6,1),(30,-14,.2)): crate(x,z,.8,r,G)
def shutter():
    area('ys')
    for k in range(9): box('steel',18.2,G+.02+k*.262,-10.2,3.02,.24,.07,tint=(.15,.16,.165) if k%2 else(.12,.13,.135),bev=.0)
    box('plain',18.2,G,-10.2,3.02,.10,.12,tint=(.45,.30,.04))
def tree_live(x,z,s,seed):
    r=random.Random(seed);H=8.6*s*.95;P=[];N=[];C=[];T=[];gold=r.random();c0=np.array([.40,.27,.04]) if gold<.55 else np.array([.16,.22,.05])
    for i in range(760):
        a=r.uniform(0,6.2832);t=r.random();h=H*(.36+.68*t);R_=(1.9*s)*math.sin(math.pi*min(1,.12+.86*t))**.7*r.uniform(.55,1.05);p=np.array([x+R_*math.cos(a),h,z+R_*math.sin(a)]);n=np.array([math.cos(a),.5+r.uniform(-.3,.5),math.sin(a)]);n/=np.linalg.norm(n)
        d=np.array([r.uniform(-1,1),r.uniform(-1,.4),r.uniform(-1,1)]);e1=np.cross(n,d);e1/=np.linalg.norm(e1)+1e-6;e2=np.cross(n,e1);w=.23*s*r.uniform(.7,1.35);k=len(P);P+=[p-e1*w,p-e2*w*.6,p+e1*w,p+e2*w*.6];N+=[n]*4;C+=[np.clip(c0*r.uniform(.55,1.35)*(.55+.6*t),.005,1)]*4;T+=[(k,k+1,k+2),(k,k+2,k+3),(k,k+2,k+1),(k,k+3,k+2)]
    raw('plain',P,N,None,T,C=np.array(C));cyl('birch' if seed%2 else'bark',(x,0,z),(x+.1,H*.8,z),.13*s,.05*s,8,(1,1,1) if seed%2 else(.30,.22,.17),caps=False)
    for k in range(7): a=k*2.4+seed;y=H*(.32+.06*k);tube('bark',[(x,y,z),(x+math.cos(a)*1.1*s,y+1.0*s,z+math.sin(a)*1.1*s)],.035,4,(.25,.18,.14),r1=.01)
def poplar(x,z,H,seed):
    r=random.Random(seed);P=[];N=[];C=[];T=[];c0=np.array([.27,.24,.045]) if r.random()<.4 else np.array([.10,.17,.045])
    for i in range(420):
        t=r.random();h=H*(.13+.87*t);R0=H*.105*math.sin(math.pi*min(1,.16+.84*t))**.6*r.uniform(.5,1.05);a=r.uniform(0,6.283);p=np.array([x+R0*math.cos(a),h,z+R0*math.sin(a)]);n=np.array([math.cos(a),.45,math.sin(a)]);n/=np.linalg.norm(n);d=np.array([r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1)]);e1=np.cross(n,d);e1/=np.linalg.norm(e1)+1e-6;e2=np.cross(n,e1);w=.40*r.uniform(.7,1.3);k=len(P);P+=[p-e1*w,p-e2*w*.8,p+e1*w,p+e2*w*.8];N+=[n]*4;C+=[np.clip(c0*r.uniform(.55,1.3)*(.6+.5*t),.005,1)]*4;T+=[(k,k+1,k+2),(k,k+2,k+3),(k,k+2,k+1),(k,k+3,k+2)]
    raw('plain',P,N,None,T,C=np.array(C));cyl('bark',(x,0,z),(x,H*.3,z),.16,.12,7,(.42,.40,.34),caps=False)
def rect(m,x0,x1,z0,z1,t,y=0.,s=2.): quad(m,(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0),tint=t,sub=s)
NRB=[7909,378,389,7706,7715,1927,1928];SL=[]
def houses():
    """те же дома, что в городе, но окна целые: берём строителя города и меняем материал"""
    W_=R_.Win(-2,1);k0=set(mb.A);keep={k:mb.A[k] for k in k0};mb.A.clear();c0=len(mb.COL)
    for b in R_.B:
        if b['i'] in NRB: RN.seed(b['i']);b=dict(b);R_.house(b,W_,lambda p:True,R_.sbox(-900,-900,900,900),-2,1)
    new=dict(mb.A);mb.A.clear();mb.A.update(keep);del mb.COL[c0:]
    MP={'fac_t18':0,'fac_t19':1,'fac_g1':4,'fac_g2':5,'fac_t5':3}
    for (a,m),b in new.items():
        if m in('snow','ice') or not b['p']: continue
        m='fac_t%d'%MP.get(m,2) if m[:5] in('fac_t','fac_g') else m;q=mb.A.get(('ya',m))
        if q is None: q=mb.A[('ya',m)]={k:[] if isinstance(v,list) else 0 for k,v in b.items()}
        n0=sum(len(p) for p in q['p'])
        for k in b:
            if k=='t': q['t']+=[np.array(v)+n0 for v in b['t']]
            elif isinstance(b[k],list): q[k]+=[np.array(v,float) for v in b[k]]
            else: q[k]+=b[k]
def alive():
    area('ya');RN.seed(77);AS=(.62,.62,.62);PV=(.80,.74,.66);GRS=(.085,.115,.035)
    # земля вечера: асфальт, плитка, газоны
    rect('asphalt',-200,-56,146,250,AS,-.02,4);rect('asphalt',-420,300,-60,146,AS,-.06,16);rect('asphalt',-420,300,-330,-60,AS,-.06,40);rect('asphalt',-420,-200,146,330,AS,-.06,30);rect('asphalt',-56,300,146,330,AS,-.06,20)
    for q in((-176,-93,166,168.6),(-176,-173.4,168.6,190.5),(-95.5,-92.6,168.6,190.5),(-81.2,-78.8,146,192),(-81.2,-78.8,203,245),(-176,-99,171.8,190.8),(-81.2,-73.6,192.2,203),(-60.6,-57.4,20,250),(-188,-60,146,149.6),(-122,-92,201,203)): rect('pave',*q,PV,.015,2.2)
    def lawn(x0,x1,z0,z1):
        rect('cloth',x0,x1,z0,z1,GRS,.12,1.2)
        for x,z,w,d in(((x0+x1)/2,z0,x1-x0+.14,.14),((x0+x1)/2,z1,x1-x0+.14,.14),(x0,(z0+z1)/2,.14,z1-z0),(x1,(z0+z1)/2,.14,z1-z0)): box('granite',x,0,z,w,.19,d,tint=(.8,.78,.74),skip='y-')
    for q in((-136.4,-128.6,173.4,180.4),(-136.4,-128.6,184.2,189.4),(-172.4,-167.6,173.4,186.4),(-125,-100,173.4,177.6),(-157,-153.8,184,189.6),(-188,-83,150.2,153.6),(-56.8,-14,20,128),(14,56,20,128),(-56,-12,150,175)): lawn(*q)
    rect('asphalt',-126,-99,179.6,190.8,(.58,.58,.58),.02,2.5)
    for x in np.arange(-126,-98.9,2.7): box('plain',x,.022,187.6,.09,.006,5.,tint=(.55,.55,.52),skip='y-x+x-z+z-')
    for z in np.arange(150,250,5.2): box('plain',-67.2,-.01,z,.12,.006,2.2,tint=(.55,.55,.52),skip='y-x+x-z+z-')
    CC=[(.50,.50,.52),(.40,.05,.04),(.08,.10,.16),(.60,.60,.58),(.10,.10,.11),(.30,.32,.34),(.42,.33,.18)]
    for i,x in enumerate(np.arange(-124.6,-99,2.7)):
        if i in(2,7): continue
        lowcar(x,187.4,(0,math.pi)[i%2],CC[i%7],0)
    for i,z in enumerate((206.5,212.4,218.6,225,170.5,164.6)): lowcar(-75.6,z,(0,math.pi)[i%2],CC[(i+3)%7],0)
    for x,z,q in((-70.4,150,1),(-70.4,176,1),(-70.4,232,1),(-64.2,126,-1),(-64.2,160,-1),(-64.2,214,-1),(-64.2,60,-1),(-70.4,84,1)):
        lowcar(x,z,0 if q>0 else math.pi,CC[int(z)%7],0);[box('emit',x+e*.6,.62,z+q*2.25,.3,.16,.08,tint=(1.7,1.6,1.3)) for e in(-1,1)];[box('emit',x+e*.6,.7,z-q*2.25,.3,.14,.08,tint=(1.5,.08,.04)) for e in(-1,1)]
    for i,(x,z,s) in enumerate(TR): tree_live(x,z,s,40+i)
    for i,z in enumerate(np.arange(24,250,7.5)):
        if 112<z<182: continue
        poplar(-59+RN.random()*.8,z,9.5+RN.random()*4,i)
    for i in range(34): x,z=rr(-52,50),rr(24,124);tree_live(x,z,rr(.9,1.4),100+i) if abs(x)>13 else None
    for x,z in LP: box('emit',x+.25,5.62,z,.5,.10,.5,tint=(1.7,1.2,.6));light(x+.4,5.0,z,(1,.70,.36),150,.1,0,2.2)
    for x in np.arange(-170,-95,9.): light(x,2.2,168.6,(1,.66,.34),40,.1,0,0)
    for z in np.arange(150,200,9.): light(-79.6,2.2,z,(1,.66,.34),40,.1,0,0)
    # гирлянды над детской площадкой
    px,pz=PG
    for a,b in(((-172.6,5.6,172.2),(-158.4,5.6,172.2)),((-172.6,5.6,172.2),(-155.6,5.6,190.6)),((-158.4,5.6,172.2),(-172.8,5.6,190.6)),((-158.4,5.6,172.2),(-137.4,5.6,190.6))):
        a,b=np.array(a),np.array(b);n=int(np.linalg.norm(b-a)/.9);Q=[a+(b-a)*t-np.array([0,1.1*math.sin(math.pi*t),0]) for t in np.linspace(0,1,n+1)];tube('plain',Q,.012,3,(.03,.03,.03))
        for k,q in enumerate(Q[1:-1]): box('emit',q[0],q[1]-.12,q[2],.07,.10,.07,tint=[(1.6,1.0,.4),(1.6,1.3,.8)][k%2])
        m=(a+b)/2;light(m[0],4.2,m[2],(1,.72,.40),50,.1,0,0)
    for i in range(9): a=i*.8;tube('plain',[(-150+math.cos(a+k*.4)*(.3+.16*i),.025,187+math.sin(a+k*.4)*(.3+.16*i)*.7) for k in range(5)],.02,3,[(.6,.6,.55),(.6,.35,.4),(.3,.45,.6)][i%3])
    sphere('plain',-160.6,.19,181.2,.17,12,8,tint=(.62,.12,.06))
    for x0,x1,z in((-125,-100,173.9),(-136.4,-128.6,173.9),(-136.4,-128.6,188.9)):
        box('cloth',(x0+x1)/2,.14,z,x1-x0-.6,.16,.34,tint=(.06,.13,.035))
        for i in range(int((x1-x0)*6)): x=x0+.4+(x1-x0-.8)*RN.random();c=RN.choice([(.62,.12,.05),(.60,.36,.04),(.45,.12,.38),(.62,.58,.50)]);sphere('plain',x,rr(.28,.46),z+rr(-.2,.2),rr(.035,.06),5,3,tint=c)
    # спуск в убежище три года назад: просто подвал под навесом
    texts.put('ЖЕРТӨЛЕ · ПОДВАЛ',PX_,2.16,171.25,0,.20,.02,'plain',(.75,.72,.60))
    px,pz=PG;PROPA.extend([['slide',px-1.6,pz-1.8,.6,1,0,1,1,1],['swing',px+1.2,pz+2.4,0,1,0,1,1,1],['karus',px+2.2,pz-2.0,0,1,0,1,1,1]])
def dead():
    area('yb');RN.seed(91);x=PX_
    texts.put('ПАНА · УБЕЖИЩЕ № 7',x,2.16,171.25,0,.20,.02,'plain',(.75,.72,.60))
    for a in((-1.0,.0),(1.0,.1)): pass
    sandbags(x-2.9,172.2,.1,5,4);solid(x-2.9,172.2,1.6,.4,0,1.);sandbags(x+2.9,172.4,-.1,5,4);solid(x+2.9,172.4,1.6,.4,0,1.)
    for sx,sz,a,b,h,r in((-171,170,3,2,1.,.3),(-146,170.4,2.6,1.4,.7,1),(-118,189,3.4,1.8,1.1,0),(-101,172,3,2,.9,.7),(-84.6,187.2,2.0,1.6,.8,0),(-128,192.6,2.4,1.2,.5,0),(-160,188.6,2.6,1.6,.8,.4),(-139.8,186,1.4,2.6,.6,0),(-109,182,3,1.8,.8,.5),(-90.4,196.4,1.8,1.2,.5,.2)): snowpile(sx,sz,a,b,h,ry=r,seed=int(sx*3+sz))
    # очередь за водой, которая так и осталась стоять
    for i in range(15): px,pz=x+1.9+i*.60+rr(-.1,.1),174.2+rr(-.4,.4)+.05*i;cyl('plain',(px,.0,pz),(px+rr(-.05,.05),.30,pz),.11,.10,8,RN.choice([(.10,.22,.42),(.45,.46,.44),(.40,.08,.05),(.12,.25,.14)]));cyl('dark',(px,.29,pz),(px,.31,pz),.085,.085,8)
    for e in(-1.6,1.6): box('wood',-146+e,.0,173.3,.08,2.1,.08,tint=(.45,.33,.22))
    box('wood',-146,1.15,173.35,3.6,.95,.05,tint=(.58,.44,.30));texts.put('СУ ЖОҚ',-146,1.70,173.40,0,.30,.015,'plain',(.42,.03,.02));texts.put('ВОДЫ НЕТ',-146,1.27,173.40,0,.24,.015,'plain',(.42,.03,.02))
    tent(-124,185.4,3.6,3.2,0,(.34,.38,.28),1.7,1.1,ry=.2);solid(-124,185.4,1.7,1.5,0,2);barrel(-119.4,183.2);barrel(-88.4,199.4);fire(-155.8,0,174.8,.8,'dead') if 0 else None
    for q in((-131,190.4,.1),(-128,190.7,-.1),(-125,190.3,.15)): jersey(q[0],q[1],q[2])
    solid(-128,190.5,4.4,.35,0,.85);rubble(-97,168.6,10,.7,0,'concrete',(.7,.7,.7),1.6);rubble(-174,187,10,.7,0,'concrete',(.7,.7,.7),1.6)
    box('metal',-133,.5,171,1.0,.06,.6,rz=.5,tint=(.4,.4,.4));crate(-155.4,170.6,.8,.3);crate(-155.0,171.6,.6,.9);bag(-148.4,170,1.4);bag(-149.6,169.4,1.7)
    # качели на одной цепи
    cx,cz=PG[0]+1.2,PG[1]+2.4
    for s in(-1.6,1.6): q=lambda a,b,c:(cx+a,b,cz+c);tube('plain',[q(s,0,-.8),q(s,2.3,0),q(s,0,.8)],.05,4,(.07,.30,.14))
    tube('plain',[q(-1.6,2.3,0),q(1.6,2.3,0)],.05,4,(.07,.30,.14));tube('plain',[q(.8,2.3,0),q(.95,.5,.1)],.015,3,(.4,.4,.4));p=q(.95,.22,.1);box('plain',p[0],p[1],p[2],.5,.05,.25,ry=1.2,rz=1.2,tint=(.5,.08,.05))
    px,pz=PG;PROPB.extend([['slide',px-1.6,pz-1.8,.6,1,0,.6,.6,.6],['karus',px+2.2,pz-2.0,0,1,0,.6,.6,.6],['car1',-114.6,187.4,.05,1,0,.35,.36,.38],['car0',-104.2,186.8,3.0,1,0,.42,.10,.07],['car2',-89.4,193.4,1.9,1,0,.5,.5,.48],['car3',-75.6,212,0.05,1,0,.12,.16,.24]])
    for q in PROPB[2:]: solid(q[1],q[2],.95,2.15,0,1.4,q[3])
    icicles(PX_-1.5,171.2,PX_+1.5,171.2,2.55,14,.5)
def backdrop():
    area('yc');RN.seed(5);import city as C
    c0=len(mb.COL);C.baiterek();del mb.COL[c0:]
    sphere('gold',0,88,0,10.9,20,14,tint=(.95,.70,.28));rnd=random.Random(3)
    for b in R_.D['b']:
        if b['i'] in NRB or b['h']<6: continue
        P=[p for p in b['p']];x=sum(p[0] for p in P)/len(P);z=sum(p[1] for p in P)/len(P);d=math.hypot(x+80,z-190)
        if d>430 or z>300 or math.hypot(x,z)<30: continue
        P=R_.orient([tuple(p) for p in P]);n=max(1,round((b['h']-4.2)/6.4));H=4.2+6.4*n;row=['nur','high','tul','grd'][rnd.randrange(4)]
        for q in range(len(P)):
            a,c=P[q],P[(q+1)%len(P)];l=math.hypot(c[0]-a[0],c[1]-a[1])
            if l<2.5: continue
            nx,nz=-(c[1]-a[1]),c[0]-a[0]
            if (nx*(-80-a[0])+nz*(190-a[1]))<0: continue
            M=max(1,round(l/12.8)) if l>7 else l/12.8;fq('g2',a,c,0,4.2,0,M*12.8);fq(row,a,c,4.2,H,0,M*12.8)
        mb.poly('roof',P,H,True,(.4,.4,.4)) if d<260 else None
    for z in[q for q in np.arange(16,250,17) if not 145<q<195]: SL.append((-71.4,z,1.));cyl('steel',(-72.2,0,z),(-72.2,8,z),.10,.07,5,(.4,.42,.45),caps=False);box('emit',-71.4,7.9,z,1.5,.16,.4,tint=(1.7,1.25,.7))
    for x in np.arange(-190,190,18):
        for z in(132,147): SL.append((x,z,1.));cyl('steel',(x,0,z),(x,8,z),.10,.07,5,(.4,.42,.45),caps=False);box('emit',x,7.9,z,.4,.16,1.2,tint=(1.7,1.25,.7))
    for z in range(20,125,11):
        for x in(-13,13): cyl('steel',(x,0,z),(x,6,z),.09,.06,5,(.4,.42,.45),caps=False);box('emit',x,5.9,z,.8,.16,.8,tint=(1.6,1.2,.75));SL.append((x,z,.9))
for L in(kit.PROPS,mb.COL,kit.LIGHTS,kit.FIRES,kit.GLOW): L.clear()
mb.A.clear();pavilion();garage();shutter();flip();signs_();nP=len(kit.LIGHTS);common();cC=len(mb.COL);alive();houses();nA=len(kit.LIGHTS);gA=len(kit.GLOW);cD0=len(mb.COL);dead();cD1=len(mb.COL);backdrop();kit.LIGHTS[nA:]=[];kit.GLOW[gA:]=[]
HM=(PX_,169.);print('построено',round(time.time()-T0,1),flush=True)
LA=np.array([l[:7] for l in kit.LIGHTS[nP:nA]],float);LGG=np.array([l[:7] for l in kit.LIGHTS[:nP]],float)
def lamps(p,n,LL,R_,BX=None):
    o=np.zeros((len(p),3))
    for l in LL:
        d=l[:3]-p;r2=(d*d).sum(1);i=np.where(r2<R_*R_)[0]
        if not len(i): continue
        r=np.sqrt(r2[i]);c=np.clip((d[i]*n[i]).sum(1)/(r+1e-6)*.75+.25,0,1);w=l[6]/(12.57*(r2[i]+1.2))*c*np.clip(1-r/R_,0,1)
        if BX is not None:
            q=p[i]+n[i]*.03;D=l[:3]-q;v=np.ones(len(i))
            for x,z,hx,hz,a,y0,y1,f in BX:
                Q=q-np.array([x,(y0+y1)/2,z]);h=np.array([hx,(y1-y0)/2,hz])-.012;t0=np.zeros(len(i));t1=np.ones(len(i))*.985
                for k in range(3): dk=np.where(np.abs(D[:,k])<1e-6,1e-6,D[:,k]);a_=(-h[k]-Q[:,k])/dk;b_=(h[k]-Q[:,k])/dk;t0=np.maximum(t0,np.minimum(a_,b_));t1=np.minimum(t1,np.maximum(a_,b_))
                v[(t1-t0>.004)&(t1>.02)]=.10
            w=w*v
        o[i]+=w[:,None]*l[3:6]
    return o
GB=[c for c in mb.COL if c[5]<=G+.05 and c[6]-c[5]>.9 and abs(c[4])<.01]
P=export.Pack();O={};cnt={}
for (a,m),b in mb.A.items():
    if not b['p']: continue
    p,n,u,c,t=[np.concatenate(b[k]) for k in('p','n','u','c','t')];bn=~(np.linalg.norm(n,axis=1)>.4);n[bn]=[0,1,0];B=np.zeros((len(p),7),np.uint8)
    if a in('yg','ys','yh'):
        sh=(p[:,0]>LX+16.3)&(p[:,0]<LX+20.1)&(p[:,2]<LZ+10.1)&(p[:,2]>LZ+4.3);sk=np.where(sh,np.clip((p[:,1]-G)/3.4,0,1)*.45+.05,.030+.012*n[:,1]);L=lamps(p,n,LGG,20,GB)*1.0
    else:
        sk=np.full(len(p),.80)*(.60+.40*np.clip(n[:,1],-.6,1))*np.where(p[:,1]<1.2,.84+.13*np.clip(p[:,1],0,1.2),1);ins=(p[:,0]>LX+16.4)&(p[:,0]<LX+20)&(p[:,2]<LZ+9.1)&(p[:,2]>LZ+4.6)&(p[:,1]<.1)|(np.abs(p[:,0]-PX_)<1.5)&(p[:,2]>166)&(p[:,2]<172.7)&(p[:,1]<.1);sk=np.where(ins,.45*np.clip(1+p[:,1]/5.2,.12,1),sk)
        L=lamps(p,n,LA,17) if a in('yd','ya') else np.zeros((len(p),3))
        if a=='ya':
            for x,z,w in SL+[(-71.4,160,1.),(-71.4,184,1.)]: r2=(p[:,0]-x)**2+(p[:,2]-z)**2+30+np.clip(p[:,1],0,60)**2*.9;L=L+(w*13/r2*np.clip(1.25-np.sqrt(r2)/60,0,1)*np.clip(.55+.45*n[:,1],.2,1))[:,None]*np.array([1,.74,.42])
        if a=='yc' and m in('steel','gold'): h=np.clip(p[:,1]/100,0,1);L=np.array([.95,.78,.55])*(.34*(1-h*.55))[:,None]*(.6+.4*np.abs(n[:,2]))[:,None]
        if a=='yc' and m not in('steel','gold'):
            L=np.zeros((len(p),3))
            for x,z,w in SL: r2=(p[:,0]-x)**2+(p[:,2]-z)**2+30+np.clip(p[:,1],0,60)**2*.9;L+=(w*11/r2*np.clip(1.25-np.sqrt(r2)/60,0,1))[:,None]*np.array([1,.74,.42])
        if m=='gold': L=np.tile([.80,.52,.18],(len(p),1))
        if a=='ya' and m=='plain' : L=np.maximum(L,lamps(p,np.zeros_like(n)+[0,1,0],LA,14)*.6)
    B[:,0]=np.round(np.clip(sk,0,1)*255);B[:,1:4]=np.round(np.sqrt(np.clip(L/2.,0,1))*255)
    if m[:4]=='emit': B[:,1:]=0;B[:,0]=90
    p=p+[0,GY,0];O[(a,m)]=dict(P=p,N=n,U=u,C=c,T=t,B=B)
export.ALIAS.clear();export.STEP.update(yd=.004,ya=.006,yb=.004,yc=.02,yg=.004,ys=.002,yh=.002)
for (a,m),d in export.group(O).items():
    for i,T in export.split(d['P'],d['T'],{'yd':34,'yg':34,'ya':60,'yc':200}.get(a,1e6)): P.mesh(a,m,d['P'][i],d['N'][i],d['U'][i],d['C'][i],d['B'][i],T,None,d['R'][i] if 'R' in d else None,file='y');cnt[a]=cnt.get(a,0)+len(T)
WD='/home/claude/ayaz3/site/w/';print(P.save(WD+'%s.bin'),cnt)
r2=lambda v:[round(float(q),3) if not isinstance(q,(str,int,type(None))) else q for q in v]
def up(L,i): return [[*q[:i],q[i]+GY,*q[i+1:]] for q in L]
col=[r2([*c[:5],c[5]+GY,c[6]+GY,int(c[7])]) for c in mb.COL];J=dict(col=col[:cC],colb=col[cD0:cD1],trees=up(TREEB,5),pa=up(PROPA,5),pb=up(PROPB,5),pg=up(PROPG,5),glow=[r2([g[0],g[1]+GY,*g[2:]]) for g in kit.GLOW[:gA] if g[6]>.01],home=[float(HM[0]),float(HM[1])])
open(WD+'yard.json','w').write(json.dumps(J,separators=(',',':')));print('столкновений',len(col),'огней',len(J['glow']),J['home'],round(time.time()-T0,1),'с')
# ленты фасадов: чистая и мёртвая
import cv2,os
S='/home/claude/ayaz3/site/';D='/home/claude/ayaz3/build/facy/';N=['tul','grd','nur','high','g1','g2'];Q=[]
for n in N:
    c=np.clip(cv2.imread(D+n+'_c.png',-1).astype(np.float32)/65535,0,1)[...,::-1];m=cv2.imread(D+n+'_m.png',0).astype(np.float32)/255;c=cv2.resize(c,(1024,512),interpolation=cv2.INTER_AREA);m=cv2.resize(m,(1024,512),interpolation=cv2.INTER_AREA);Q.append(np.dstack([np.clip(c,0,1)**(1/2.2)*255,(1-.5*m)*255]).round().astype(np.uint8))
ALL=['nur','high','clk','pan','old','blu','trav','red','g0','g1','g2','g3','shy','vgl','vgv','cro','gvw','buq','esi','pro','oli','ory','tul','grd','cas','rom','grq','bjr','hvr','gld'];F=np.array(Image.open(S+'t/facade.webp').convert('RGBA'));Z=np.concatenate([F[ALL.index(n)*512:ALL.index(n)*512+512] for n in N])
for k,A in(('a',np.concatenate(Q)),('b',Z)):
    A=Image.fromarray(A,'RGBA');A.save(S+f't/facy_{k}.webp',quality=86,method=6,exact=True,alpha_quality=80);A.resize((512,A.height//2),Image.LANCZOS).save(S+f'tm/facy_{k}.webp',quality=82,method=6,exact=True,alpha_quality=75)
print([os.path.getsize(S+f'{d}/facy_{k}.webp') for d in('t','tm') for k in'ab'])
