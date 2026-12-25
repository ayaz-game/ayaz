"""Третий акт: трасса до аэропорта (z 4000-4900), аэропорт (z 5750-6120), долина Рахмановских ключей (z 8000-8300), Cessna 172.
Файлы: v.bin, air.json"""
import sys,json,math,os,time;sys.path.insert(0,'/home/claude/ayaz3/gen');T0=time.time()
import signs3,numpy as np,mb,kit,city,town,export,world as W,props
from kit import *
from town import wall,band,roof
from skyline import orient,rect
W.samp=lambda k,x,z:np.full(np.shape(x),99.,np.float32)
city.h_ground=lambda x,z:np.zeros(np.shape(x));props.free=lambda x,z,r,road=False,core=True:not any(abs(x-a)<c+r and abs(z-b)<c+r for a,b,c in props.PLACED[-900:])
P_=lambda k,x,z,r=0,s=1,c=(1,1,1),y=0.,rad=1.,col=True:props.P(k,x,z,r,s,c,y,rad,col)
CC=props.CC;RM=[];ITEMS=[];ST_=[];SPAWN=[];LSTAT=[]
def room(k,x0,x1,z0,z1,y0,y1,s): RM.append([k,x0,x1,z0,z1,y0,y1,s,None])
def it(k,x,y,z): ITEMS.append([f'v{len(ITEMS)}',k,round(float(x),2),round(float(y),2),round(float(z),2)])
def stat(x,z,r=None,y=0,act=None): ST_.append([round(float(x),2),round(float(z),2),round(float(rr(0,6.28) if r is None else r),2),len(ST_)%3,act,y])
def lamp_(x,z,h=7,w=240): cyl('steel',(x,0,z),(x,h,z),.07,.05,6,(.4,.42,.44));box('emit',x,h-.1,z,.7,.12,.3,tint=(1.5,1.25,.8));light(x,h-.3,z,(1,.74,.40),w,.2,0,1.4);solid(x,z,.12,.12,0,h)
def suit(x,z,y=0):
    c=RN.choice([(.10,.12,.16),(.36,.08,.07),(.12,.20,.24),(.30,.26,.18),(.05,.05,.055),(.28,.12,.26)]);r=rr(0,6.28);h=rr(.45,.75)
    if RN.random()<.55: box('plain',x,y,z,rr(.38,.5),h,.26,ry=r,tint=c,bev=.03)
    else: box('plain',x,y,z,h,.24,rr(.4,.5),ry=r,tint=c,bev=.03)
# ——————————————— трасса ———————————————
def road():
    area('road');Z0,Z1=3960,4960
    for z in range(Z0-40,Z1+40,40):
        quad('asphalt',(-7,0,z+40),(7,0,z+40),(7,0,z),(-7,0,z),tint=(.8,.8,.82),sub=10)
        for s in(-1,1):
            a,b=sorted((s*7,s*20));quad('snow',(a,.01,z+40),(b,.01,z+40),(b,.01,z),(a,.01,z),tint=(.86,.86,.88),sub=10)
            a,b=(20,20) if s>0 else(-20,-20);h=rr(.6,1.8);q=[(s*20,.01,z+40),(s*46,h,z+40),(s*46,h,z),(s*20,.01,z)];quad('snow',*(q if s>0 else[q[1],q[0],q[3],q[2]]),tint=(.84,.84,.87),sub=14);q=[(s*46,h,z+40),(s*220,3,z+40),(s*220,3,z),(s*46,h,z)];quad('snow',*(q if s>0 else[q[1],q[0],q[3],q[2]]),tint=(.8,.8,.84))
        for k in range(4): box('plain',0,.0,z+k*10+3,.14,.012,3.4,tint=(.75,.75,.74),skip='y-')
        for s in(-1,1):
            for q in range(0,40,4): box('steel',s*8.6,0,z+q,.1,.62,.12,tint=(.5,.52,.54))
            box('steel',s*8.52,.42,z+20,.06,.26,40,tint=(.55,.57,.6));solid(s*8.7,z+20,.2,20,0,2.6)
        if (z//40)%2==0: P_('lamp',9.6*(1 if (z//80)%2 else -1),z+6,0,1)
    # пробка в сторону аэропорта: объезд змейкой
    k=0
    for z in np.arange(4030,4880,6.2):
        t=math.sin(z*.021)*3.6+math.sin(z*.0071)*1.4;L=[x for x in(-5.7,-2.85,0,2.85,5.7) if abs(x-t)>2.7]
        for x in L:
            if RN.random()<.62: k+=1;P_(RN.choice(('car0','car0','car2','car1','car3','low0','low1')) if z<9e9 else'car0',x+rr(-.3,.3),z+rr(-1,1),(0 if RN.random()<.85 else math.pi)+rr(-.22,.22),1,RN.choice(CC),rad=.5)
        if RN.random()<.35: stat(t+RN.choice((-1,1))*rr(5.4,7.4),z,math.pi*0+rr(-.4,.4))
    for z,r in((4240,.3),(4560,-.4),(4730,.2)): P_('busA' if r>0 else'busB',(5.2 if math.sin(z*.021)*3.6<0 else -5.2),z,r,1,rad=3)
    for i,(z,id,w) in enumerate(((4060,'road1',5.4),(4700,'road2',5.4))): 
        for x in(9.9,15.4): cyl('steel',(x,0,z),(x,6.4,z),.12,.12,8,(.5,.52,.54))
        boardb(id,12.6,5.0,z-.15,math.pi,w)
    sign('g_pil',-8.44,.55,4400,math.pi/2,1.6) if 0 else None
    it('pack',-6.6,.05,4300);it('med',6.4,.05,4520)
# ——————————————— самолёты на перроне ———————————————
def loft(mat,secs,n,tint,x=0,z=0,ry=0,y=0,tf=None,close=(1,1)):
    """secs: (z, полуширина, низ, верх, степень)"""
    P=[];N=[];M=R(0,ry,0)
    for k,(zz,w,a,b,e) in enumerate(secs):
        for i in range(n):
            t=2*math.pi*i/n;c,s=math.cos(t),math.sin(t);px=w*math.copysign(abs(c)**(2/e),c);py=(a+b)/2+(b-a)/2*math.copysign(abs(s)**(2/e),s);P.append([px,py,zz])
    P=np.array(P);T=[]
    for k in range(len(secs)-1):
        for i in range(n): a=k*n+i;b=k*n+(i+1)%n;T+=[(a,b,b+n),(a,b+n,a+n)]
    for k,c in((0,close[0]),(len(secs)-1,close[1])):
        if c:
            o=len(P);P=np.vstack([P,P[k*n:(k+1)*n].mean(0)])
            for i in range(n): a,b=k*n+i,k*n+(i+1)%n;T.append((o,b,a) if k==0 else(o,a,b))
    T=np.array(T);q=P[T];nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);cen=np.array([0,np.mean([(s[2]+s[3])/2 for s in secs]),0]);
    m=q.mean(1);out=m.copy();out[:,1]-=np.interp(m[:,2],[s[0] for s in secs],[(s[2]+s[3])/2 for s in secs]);out[:,2]=0;ends=np.abs(out[:,:2]).sum(1)<1e-3
    fl=(nn*out).sum(1)<0;T[fl]=T[fl][:,::-1];q=P[T];nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);N=np.zeros_like(P);[np.add.at(N,T[:,j],nn) for j in range(3)];N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    C=np.tile(np.array(tint,float),(len(P),1)) if tf is None else np.array([tf(*p) for p in P]);P=P@M.T+[x,y,z];raw(mat,P,N@M.T,P[:,[0,2]]*.3,T,C=C)
def flat(mat,pts,y0,y1,tint,M=None,at=(0,0,0),vert=False):
    """плоская деталь (крыло, киль): контур в плоскости xz или zy"""
    P=np.array(pts,float);n=len(P)
    def p3(a,h): v=np.array([h,a[1],a[0]]) if vert else np.array([a[0],h,a[1]]);return (M@v if M is not None else v)+at
    A=[p3(p,y0) for p in P];B=[p3(p,y1) for p in P];c=(np.mean(A,0)+np.mean(B,0))/2
    for i in range(n):
        q=[A[i],A[(i+1)%n],B[(i+1)%n],B[i]];nn=np.cross(q[1]-q[0],q[3]-q[0]);quad(mat,*(q if nn@(np.mean(q,0)-c)>0 else q[::-1]),tint=tint)
    for S in(A,B):
        nn=np.cross(S[1]-S[0],S[2]-S[0]);s=1 if nn@(np.mean(S,0)-c)>0 else -1
        for i in range(1,n-1): t=[S[0],S[i],S[i+1]];t=t if s>0 else t[::-1];m=np.cross(t[1]-t[0],t[2]-t[0]);l=np.linalg.norm(m);l>1e-9 and raw(mat,t,[m/l]*3,None,[(0,1,2)],tint)
def liner(x,z,ry,c):
    """пассажирский самолёт без опознавательных знаков, под снегом"""
    M=R(0,ry,0);w=(.62,.64,.66);at=np.array([x,0,z]);tf=lambda px,py,pz:(.80,.82,.86) if py>5.6 else c if py<3.3 else w
    loft('plain',[(-17.5,.1,3.2,3.6,2),(-16.6,.9,2.6,4.5,2),(-15,1.5,2.2,5.3,2),(-12.5,1.88,1.95,5.75,2),(9,1.88,1.95,5.75,2),(13,1.5,2.7,5.75,2),(17,.7,4.2,5.6,2),(19,.15,5.0,5.4,2)],16,w,x,z,ry,0,tf)
    for s in(-1,1):
        flat('plain',[(s*1.6,-4),(s*16,4.6),(s*16,6.2),(s*1.6,3)],2.5,2.85,(.60,.62,.65),M,at);flat('snow',[(s*2,-3.2),(s*15.6,4.9),(s*15.6,6.0),(s*2,2.8)],2.85,2.98,(.86,.87,.9),M,at)
        flat('plain',[(s*.4,13.5),(s*5.6,17.6),(s*5.6,18.8),(s*.4,17)],5.2,5.4,(.6,.62,.65),M,at)
        q=M@np.array([s*5.2,0,-2.2])+at;loft('plain',[(-2,.86,-.86,.86,2),(1.8,.6,-.6,.6,2)],12,(.5,.52,.55),q[0],q[2],ry,1.65,None,(0,1));loft('dark',[(-1.9,.8,-.8,.8,2),(-1.8,.8,-.8,.8,2)],12,(1,1,1),q[0],q[2],ry,1.65)
        for zz in(1.2,): p=M@np.array([s*2.2,0,zz])+at;cyl('steel',(p[0],.5,p[2]),(p[0],2.4,p[2]),.12,.12,8,(.5,.5,.5));[cyl('plain',tuple(M@np.array([s*2.2+o-.14,.5,zz])+at),tuple(M@np.array([s*2.2+o+.14,.5,zz])+at),.5,.5,12,(.05,.05,.05)) for o in(-.3,.3)]
        for k in range(26): p=M@np.array([s*1.865,4.3,-11+k*.86])+at;box('dark',p[0],p[1],p[2],.05,.34,.24,ry=ry)
        for a,b,h in((-13.2,.8,1.8),(8.2,.8,1.8)): p=M@np.array([s*1.80,2.9,a])+at;box('dark' if RN.random()<.6 else'plain',p[0],p[1]+.1,p[2],.16,h,b,ry=ry,tint=(.45,.46,.48))
    flat('plain',[(11.2,5.5),(16.2,11.2),(18.4,11.2),(17.6,5.2)],-.14,.14,c,M,at,True);p=M@np.array([0,0,-13])+at;cyl('steel',(p[0],.4,p[2]),(p[0],2.3,p[2]),.1,.1,8,(.5,.5,.5));cyl('plain',(p[0]-.2,.4,p[2]),(p[0]+.2,.4,p[2]),.38,.38,12,(.05,.05,.05))
    for s in(-1,1): p=M@np.array([s*.75,4.55,-15.9])+at;box('dark',p[0],p[1],p[2],.7,.42,.5,ry=ry+s*.5)
    for zz in range(-12,12,4): p=M@np.array([0,0,zz])+at;solid(p[0],p[2],1.9,2.1,1.9,6,ry)
    for s in(-1,1): p=M@np.array([s*5.2,0,-2.2])+at;solid(p[0],p[2],.95,2.1,.6,2.6,ry);p=M@np.array([s*2.2,0,1.2])+at;solid(p[0],p[2],.6,.6,0,2.6,ry)
    p=M@np.array([0,0,-13])+at;solid(p[0],p[2],.4,.4,0,2.5,ry)
def ladder(x,z,ry):
    """трап: ступени к двери"""
    M=R(0,ry,0)
    for i in range(14): p=M@np.array([0,0,-i*.3])+[x,0,z];box('steel',p[0],.2*(i+1)-.05,p[2],1.3,.05,.32,ry=ry,tint=(.5,.52,.54))
    for s in(-1,1): a=M@np.array([s*.68,.2,.1])+[x,0,z];b=M@np.array([s*.68,2.9,-4.1])+[x,0,z];tube('steel',[a,b],.05,6,(.55,.42,.1));tube('steel',[a+[0,.95,0],b+[0,.95,0]],.03,5,(.6,.6,.6))
    p=M@np.array([0,0,-2.6])+[x,0,z];box('plain',p[0],.3,p[2],1.5,.8,3,ry=ry,tint=(.6,.42,.05));solid(p[0]-0,p[2],.8,2.0,0,2.4,ry)
# ——————————————— аэропорт ———————————————
AX,AZ=0,5950
def station_e():
    k='E';z=6096.;xp=-150.;city.ST[k]=xp;sg0=kit.sign;R0=dict(signs3.A.RECT);city.sign=lambda id,*a,**q:None;area('air');kit.shifted(lambda:city.lrt_shell(k),z-city.LZ);city.sign=sg0
    c=(.92,.94,.96);A,B=xp-90,xp+110;prof=[(-1.6,5.75),(1.6,5.75),(4.6,6.55),(4.6,6.95),(-4.6,6.95),(-4.6,6.55)]
    for x in np.arange(A,B,20.):
        for i in range(6): a,b=prof[i],prof[(i+1)%6];quad('concrete',(x,a[1],z+a[0]),(x+20,a[1],z+a[0]),(x+20,b[1],z+b[0]),(x,b[1],z+b[0]),tint=c,sub=7)
        for s in(-.75,.75): box('rust',x+10,6.95,z+s,20,.16,.09,tint=(.8,.6,.5))
        for q in np.arange(x,x+20,1.2): box('concrete',q,6.93,z,.3,.08,2.4,tint=(.75,.75,.75))
        st=xp-8<x+10<xp+30
        for s in(-1,1):
            if st and s<0: continue
            for y in(7.35,8.1): box('steel',x+10,y,z+s*4.45,20,.07,.07,tint=(.85,.87,.9))
        solid(x+10,z+4.5,10,.15,6.9,9.5);not st and solid(x+10,z-4.5,10,.15,6.9,9.5)
        if not(xp-5<x<xp+5): box('concrete',x,0,z,1.5,5.8,2.6,tint=c);box('concrete',x,4.6,z,1.5,1.2,4.6,tint=c);solid(x,z,.8,1.35,0,5.8)
    for x in(A,B): solid(x,z,.3,4.6,6.9,11);box('concrete',x,6.9,z,.5,1.5,9.0,tint=c)
    return [xp,z]
def airport():
    area('airg')
    # земля: перрон, полоса, привокзальная площадь, снежное поле
    G=lambda m,x0,x1,z0,z1,y,t,sub=14:quad(m,(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0),tint=t,sub=sub)
    G('snow',-900,900,5200,6700,-.06,(.84,.84,.88),60);G('concrete',-150,170,5842,5954,.0,(.62,.62,.62));G('asphalt',-470,470,5774,5806,.004,(.75,.75,.77),18);G('asphalt',112,126,5806,5892,.006,(.75,.75,.77));G('asphalt',-190,150,6010,6074,.0,(.8,.8,.8));G('pave',-116,90,6000,6010,.02,(.85,.85,.86));G('pave',-170,-120,6074,6090,.01,(.85,.85,.86))
    for x in range(-440,441,24): box('plain',x,.006,5790,9,.01,.5,tint=(.78,.78,.76),skip='y-')
    for x0 in(-452,440): [box('plain',x0+6,.006,5778+i*3.4,22,.01,1.6,tint=(.78,.78,.76),skip='y-') for i in range(8)]
    for x in range(-460,461,40):
        for s in(-1,1): cyl('plain',(x,0,5790+s*17),(x,.34,5790+s*17),.09,.07,6,(.7,.6,.2));sphere('emit',x,.4,5790+s*17,.09,6,5,tint=(.9,.6,.2))
    for i in range(9): box('plain',112+ (i%2)*0+7,.008,5812+i*9,.3,.01,5,tint=(.75,.6,.12),skip='y-')
    # терминал: стеклянный зал с голубым куполом, крылья
    area('air');x0,x1,z0,z1=-96,64,5955,6000;WT=(.70,.72,.73);GL_=(.16,.30,.38)
    for a,b in((x0,-22),(22-18,x1)): wall('fac_dark',[(a,z0),(b,z0),(b,z1),(a,z1)],7.2,11.5,(.16,.24,.28),9);roof([(a,z0),(b,z0),(b,z1),(a,z1)],11.5);band([(a,z0),(b,z0),(b,z1),(a,z1)],11.3,.9,1.6,WT)
    OP=[(-13,-5,0,3.4)];ON=[(26,32,0,3.2)]
    def glassx(z,ops,f):
        for x in np.arange(x0,x1,4):
            o=[q for q in ops if x+4>q[0] and x<q[1]]
            for y in np.arange(0,7.2,2.4):
                if o and y<3: continue
                br=RN.random();
                if br>.24: quad('pane',*([(x+.05,y+.05,z),(x+3.95,y+.05,z),(x+3.95,y+2.35,z),(x+.05,y+2.35,z)][::f]),tint=GL_,two=True)
                elif br>.12: box('wood',x+2,y,z,3.9,2.3,.06,tint=(.6,.5,.38))
            box('steel',x,0,z,.16,7.2,.26,tint=(.62,.65,.68))
        for y in(2.4,4.8,7.1):
            for a,b in ([(x0,x1)] if y>3 else [(x0,ops[0][0]),(ops[0][1],x1)]): box('steel',(a+b)/2,y,z,b-a,.12,.2,tint=(.62,.65,.68))
        for a,b in((x0,ops[0][0]),(ops[0][1],x1)): solid((a+b)/2,z,(b-a)/2,.16,0,7.2)
    glassx(z1,OP,1);glassx(z0,ON,-1)
    for x in(x0,x1): wallz('panel',z0,z1,x,0,7.2,.4,(),WT,3)
    slab('terrazzo',x0,z0,x1,z1,.04,.1,(.80,.80,.78),5,False);slab('plasterw',x0,z0,x1,z1,7.4,.2,(.5,.5,.5),5,False)
    lathe('steel',[(21,7.2),(21,11.6),(20.4,12.0)],-9,0,(z0+z1)/2,28,WT);lathe('teal',[(20.4,12),(18.8,18),(14.2,23.4),(7.6,26.8),(0,28)],-9,0,(z0+z1)/2,28,(.05,.20,.30));[lathe('steel',[(r+.15,y),(r+.15,y+.4)],-9,0,(z0+z1)/2,28,(.6,.63,.66)) for r,y in((18.8,17.8),(14.2,23.2),(7.6,26.6))]
    sign('term',-9,9.6,z1+1.75,0,24);canop=(-30,14);box('steel',-8,4.0,z1+3.4,46,.3,6.8,tint=(.6,.62,.65));[cyl('steel',(x,0,z1+6.2),(x,4,z1+6.2),.16,.16,10,(.6,.62,.65)) or solid(x,z1+6.2,.2,.2,0,4) for x in(-28,-18,2,12)];sign('dep',-9,4.6,z1+6.9,0,5.4)
    # зал
    area('airin');room('term',x0,x1,z0,z1,-.5,7.3,.10)
    for i,x in enumerate(range(-84,60,12)):
        for z in(5966,5990): box('plasterw',x,0,z,.9,7.2,.9,tint=(.72,.72,.70),col=True)
    for k,x in enumerate((-78,-66,-54,-42)):
        for j in range(3): a=x+j*3.0;box('panel',a,0,5978,2.2,1.05,.8,tint=(.42,.50,.56),col=True);box('steel',a+1.35,0,5976.6,1.0,.35,3.4,tint=(.35,.37,.4))
        box('plain',x+3,2.9,5976,9,.6,.3,tint=(.1,.12,.15));sign('chk',x+3,3.2,5976.17,0,2.1);solid(x+3,5975.4,4.6,1.7,0,.6)
    for s in(1,-1): boardb('sched',-9,5.0,5979+s*.2,0 if s>0 else math.pi,5.2)
    [cyl('steel',(-9+q,5,5979),(-9+q,7.2,5979),.04,.04,5) for q in(-2,2)]
    for i,x in enumerate((14,22,30,38,46)):      # досмотр
        if i==2: continue
        box('panel',x,0,5968,1.1,1.0,4.2,tint=(.5,.52,.54),col=True);box('steel',x,1.0,5968,1.2,1.1,1.4,tint=(.25,.28,.32),col=True)
    for x in(27.4,30.6): box('panel',x,0,5968,.3,2.3,.9,tint=(.6,.6,.6),col=True)
    box('panel',29,2.3,5968,3.5,.25,.9,tint=(.6,.6,.6));wallx('panel',10,27.2,5968-2.3,0,2.4,.12,(),(.5,.53,.56),4);wallx('panel',30.8,64,5968-2.3,0,2.4,.12,(),(.5,.53,.56),4);sign('gate',29,2.95,5968.5,0,2.4)
    for a in range(7):                            # кресла зала ожидания
        x=-88+a*5.2+(60 if a>3 else 0)
        for zz in(5960,5963): box('steel',x,.36,zz,3.2,.06,.5,tint=(.3,.32,.35));box('steel',x,.42,zz+.28,3.2,.5,.05,tint=(.3,.32,.35));solid(x,zz,1.6,.3,0,.8)
    RN.seed(77)
    for cx,cz,n,r in((-8,5993,26,6),(-34,5986,22,7),(-60,5983,30,9),(10,5984,18,6),(29,5974,16,4),(44,5988,20,7),(-20,5966,14,6)):
        for i in range(n): a=rr(0,6.28);q=r*math.sqrt(RN.random());suit(cx+math.cos(a)*q,cz+math.sin(a)*q*.7,.04)
    for x,z in((-70,5988),(-46,5992),(-28,5975),(6,5990),(20,5981),(36,5980),(52,5985),(-88,5970)): 
        k=rr(2.2,3.4);box('metal',x,0,z,k,1.3,.5,ry=rr(0,3.1),tint=(.38,.42,.45),col=False);solid(x,z,k/2*.8,k/2*.8,0,1.3)
    sign('g_que',-30,2.5,5979.0-3,0,4.6) if 0 else None;boardb('g_que',40,3.6,z1-.4,math.pi,5.0)if 0 else sign('g_que',29,5.2,5965.55,0,6.4)
    for x,z,w in((-60,5984,90),(-9,5984,120),(29,5972,70),(-86,5962,60)): light(x,4.4,z,(.55,.72,1.),w,.2,0,.8)
    fire(-26,.05,5996.5,1.,'barrel');barrel(-26,5996.5,.04);fire(58,.05,5972,1.,'barrel');barrel(58,5972,.04)
    ST=[(-12,5998,.1),(-7.5,5997,-.2)]
    for i in range(44):
        x,z=rr(-90,60),rr(5970,5997)
        if abs(z-5978)<3.4 and x<-34 or 10<x<64 and z<5972 or abs(x+9)<4 and z>5988: continue
        stat(x,z,math.pi+rr(-.9,.9) if RN.random()<.6 else None,.04,'air' if i%6==0 else None)
    for i in range(12): stat(29+rr(-3.4,3.4),5971+rr(0,5),math.pi+rr(-.3,.3),.04,None)
    it('ammo',-65,1.1,5978);it('pack',-53,1.1,5978);it('med',-41,1.1,5978);it('shells',-77,1.1,5978);it('ammo',22,2.15,5968);it('med',46,2.15,5968);it('pack',57,.1,5970);it('note1',-25,.10,5998);it('note2',52,.85,5960.0);box('wood',52,0,5960,1,.8,.6,tint=(.6,.5,.4))
    SPAWN.extend([['u',-50,5988,.04,1],['u',-72,5968,.04,2],['u',16,5990,.04,3],['u',48,5978,.04,.6],['u',-24,5972,.04,1.4]])
    # площадь: пробка, автобусы, посты
    area('air');RN.seed(78)
    for z in(6018,6026,6034,6046,6054,6062):
        for x in np.arange(-180,142,5.6):
            if abs(x+9)<5 or abs(x+146)<9 and z>6040 or RN.random()<.42: continue
            P_(RN.choice(('car0','car2','car1','car3','low0','low1','low2')),x,z,math.pi/2*RN.choice((1,-1))+rr(-.25,.25),1,RN.choice(CC),rad=1)
    for x,z,r in((-60,6014,1.57),(40,6014,1.5),(90,6040,.9)): P_('busA',x,z,r,1,rad=3)
    for x in(-40,-28,14,26): P_('jersey',x,6008,0,1);sandbags(x+5,6008,0,4,4,0)
    P_('btrp',-120,6040,.6,1,rad=4)
    for x,z in((-100,6010),(-40,6012),(20,6012),(80,6012),(-150,6070)): lamp_(x,z,7)
    fire(-20,.02,6008.5,1.1,'barrel');barrel(-20,6008.5);fire(-142,.02,6070,1.1,'barrel');barrel(-142,6070)
    for i in range(34): x,z=rr(-110,70),rr(6003,6012);abs(x+9)>4 and stat(x,z,math.pi+rr(-.6,.6),0,'air' if i%7==0 else None)
    it('ammo',-24,.05,6006);it('pack',-144,.05,6068)
    # перрон
    liner(-62,5902,.35,(.10,.26,.42));liner(30,5896,-2.8,(.42,.30,.08));liner(-118,5880,1.9,(.35,.37,.4))
    for x,z,r in((-55.5,5921,.35+math.pi),(24,5880,-2.8+math.pi)): pass
    ladder(-64.8,5916.5,.35+math.pi/2+math.pi*0+1.57*0)
    for i in range(40): a=rr(0,6.28);q=rr(2,13);x,z=-70+math.cos(a)*q,5917+math.sin(a)*q*.7;props.free(x,z,1) and z<5950 and stat(x,z,math.atan2(-64.8-x,5914-z)+rr(-.4,.4),0,'air' if i%8==0 else None)
    for i in range(26): a=rr(0,6.28);q=rr(4,16);x,z=38+math.cos(a)*q,5918+math.sin(a)*q*.6;z<5950 and stat(x,z,math.atan2(30-x,5896-z)+rr(-.4,.4),0,'air' if i%6==0 else None)
    for i in range(70): x=rr(-300,100);z=rr(5768,5774) if i%2 else rr(5807,5815);stat(x,z,0 if i%2 else math.pi)
    for x,z in((60,5936),(66,5938),(-20,5940),(-30,5936),(88,5925)): P_('cratep',x,z,rr(0,3),1);suit(x+1.4,z);suit(x+1.9,z+.5)
    P_('cont',76,5928,.2,1,(.3,.2,.12),rad=3);P_('cont',-100,5936,1.2,1,(.15,.25,.3),rad=3);[P_('car0' if i else'low1',10+i*7,5940,rr(0,3),1,(.75,.6,.1)) for i in range(2)]
    for x,z in((-20,5948),(60,5948),(104,5924),(140,5924)): lamp_(x,z,8)
    SPAWN.extend([['u',-40,5925,0,0],['u',52,5918,0,2],['w',-90,5925,0,1],['w',-94,5922,0,1.4],['u',80,5912,0,3],['m',-140,5900,0,1]])
    it('shells',74,.05,5925);it('med',-33,.05,5934);it('ammo',88,.05,5922)
    # ангар
    area('hang');hx0,hx1,hz0,hz1=102,136,5892,5920;room('hang',hx0,hx1,hz0,hz1,-.5,8.4,.10);c=(.46,.52,.56)
    wallz('metal',hz0,hz1,hx0,0,6.4,.25,((5909,5910.6,0,2.4),),c,4);wallz('metal',hz0,hz1,hx1,0,6.4,.25,(),c,4);wallx('metal',hx0,hx1,hz1,0,6.4,.25,(),c,4);wallx('metal',hx0,105.6,hz0,0,6.4,.25,(),c,4);wallx('metal',132.4,hx1,hz0,0,6.4,.25,(),c,4)
    A_=np.linspace(0,math.pi,13);cx,cw=(hx0+hx1)/2,(hx1-hx0)/2+.3
    for a,b in zip(A_,A_[1:]):
        p=lambda t,r=0:(cx+(cw-r)*math.cos(t),6.3+(2.6-r)*math.sin(t))
        (xa,ya),(xb,yb)=p(a),p(b);quad('metal',(xa,ya,hz1+.4),(xa,ya,hz0-.4),(xb,yb,hz0-.4),(xb,yb,hz1+.4),tint=(.5,.54,.57),sub=5);(xa,ya),(xb,yb)=p(a,.12),p(b,.12);quad('metal',(xa,ya,hz0-.4),(xa,ya,hz1+.4),(xb,yb,hz1+.4),(xb,yb,hz0-.4),tint=(.42,.45,.47),sub=5)
        for z,s in((hz0,-1),(hz1,1)): q=[(xa,6.3,z),(xb,6.3,z),(xb,yb,z),(xa,ya,z)];quad('metal',*(q if s<0 else q[::-1]),tint=c,two=True)
    slab('concrete',hx0,hz0,hx1,hz1,.03,.08,(.55,.55,.54),4,False)
    sign('hang',hx0-.16,3.4,5909.8,-math.pi/2,4.2);boardb('g_pil',hx0-.2,1.6,5903,-math.pi/2,3.4) if 0 else sign('g_pil',hx0-.15,1.7,5902,-math.pi/2,4.0);sign('hang',cx,7.6,hz0-.17,math.pi,6)
    for z in(5898,5914): box('wood',134.6,0,z,1.4,.9,4.4,tint=(.55,.42,.3),col=True);box('metal',135.4,1.4,z,.5,2.0,4.4,tint=(.3,.33,.36))
    for i in range(16): box('plain',134.4+rr(-.3,.3),.9,5896+i*1.3 if i<4 else 5912+rr(-1.6,2),rr(.1,.4),rr(.08,.3),rr(.1,.3),ry=rr(0,3),tint=RN.choice([(.4,.06,.05),(.1,.14,.2),(.45,.35,.05),(.2,.2,.2)]))
    # печка-буржуйка и койка механика
    cyl('rust',(105,.1,5917),(105,1.1,5917),.42,.42,12,(.5,.35,.28));tube('steel',[(105,1.1,5917),(105,5.8,5917),(105,6.8,5919.8)],.11,8,(.3,.3,.32));fire(105,.35,5916.6,.8,'stove');solid(105,5917,.5,.5,0,1.3);box('wood',109,.0,5918.6,2.2,.45,.95,tint=(.5,.4,.3),col=True);box('cloth',109,.45,5918.6,2.1,.16,.9,tint=(.28,.12,.09))
    [cyl('rust',(112+i*.75,0,5919),(112+i*.75,.95,5919),.3,.3,12,RN.choice([(.12,.25,.32),(.45,.12,.08),(.4,.36,.1)])) or solid(112+i*.75,5919,.3,.3,0,.95) for i in range(5)]
    for x,z,w in((112,5900,170),(126,5912,170),(105,5915,60)): light(x,5.4,z,(1,.80,.52),w,.2,0,1.);box('emit',x,5.7,z,1.4,.08,.24,tint=(1.4,1.2,.8))
    it('note3',109,.68,5918.5);it('med',134.4,1.0,5899.5);it('pack',134.4,1.0,5914.8);it('shells',134.4,1.0,5897.2)
    area('hgate')
    for i in range(6): box('metal',105.6+2.23+i*4.46,0,hz0,4.4,6.3,.14,tint=(.40,.50,.56) if i%2 else(.44,.54,.6))
    mb.COL.append([119,hz0,13.4,.2,0,0,6.4,60])
# ——————————————— Cessna 172 ———————————————
def cessna():
    area('cess');WH=(.78,.79,.80);RD=(.42,.06,.05);n=14
    tf=lambda x,y,z:RD if y<.98 and z<3.4 else WH
    B1=[(-2.2,.34,.90,1.25,2.4),(-2.05,.46,.80,1.32,2.6),(-1.7,.54,.72,1.37,2.8),(-1.12,.57,.66,1.42,3.2)];loft('shell',B1,n,WH,tf=tf,close=(1,0));loft('shell',[(-1.12,.57,.66,1.42,3.2),(-.5,.575,.62,1.50,3.4),(1.0,.575,.62,1.50,3.4),(1.02,.575,.62,1.50,3.4)],n,WH,tf=tf,close=(0,0))
    loft('shell',[(1.0,.575,.62,2.16,3.4),(1.7,.48,.74,1.94,3),(3.2,.27,.98,1.66,2.4),(5.2,.09,1.22,1.48,2)],n,WH,tf=tf,close=(0,1))
    # остекление и стойки кабины
    def pq(m,*q,t=WH,two=False): quad(m,*q,tint=t,two=two)
    gl=(.10,.14,.17)
    pq('pane',(.52,1.40,-1.10),(-.52,1.40,-1.10),(-.5,2.12,-.52),(.5,2.12,-.52),t=gl,two=True)
    for s in(-1,1):
        for a,b,c_,d_ in((-1.06,-.5,-.02,.02),(.06,.0,.96,.96)): q=[(s*.575,1.5,a),(s*.575,1.5,c_),(s*.55,2.08,d_),(s*.55,2.08,b)];pq('pane',*(q if s<0 else q[::-1]),t=gl,two=True)
        for p,q in(((s*.55,1.40,-1.12),(s*.53,2.14,-.52)),((s*.575,1.48,.02),(s*.55,2.12,.02)),((s*.575,1.48,1.0),(s*.55,2.12,1.0))): tube('shell',[p,q],.028,6,(.60,.61,.62))
        box('shell',s*.565,1.46,-.05,.03,.06,2.1,tint=WH);box('shell',s*.555,2.08,.22,.05,.07,1.55,tint=WH)
        box('cloth',s*.55,.72,-.05,.03,.76,2.1,tint=(.16,.14,.12))
        # крыло
        flat('shell',[(s*.5,-.32),(s*2.6,-.32),(s*5.45,-.20),(s*5.5,.05),(s*5.45,.92),(s*2.6,1.26),(s*.5,1.28)],2.14,2.30,WH);flat('shell',[(s*4.9,-.24),(s*5.52,-.18),(s*5.52,.9),(s*4.9,.98)],2.13,2.32,RD);flat('shell',[(s*.5,.9),(s*4.6,.86),(s*4.6,.98),(s*.5,1.3)],2.11,2.135,(.5,.51,.52))
        tube('shell',[(s*.58,.80,.12),(s*2.75,2.16,.22)],.045,8,WH);sphere('shell',s*5.5,2.22,-.05,.07,8,6,tint=(.5,.03,.03) if s<0 else(.03,.4,.08))
        # шасси
        tube('shell',[(s*.45,.72,.55),(s*.9,.5,.6),(s*1.24,.24,.62)],.05,8,WH);cyl('shell',(s*1.2,.23,.62),(s*1.36,.23,.62),.23,.23,16,(.035,.035,.035));loft('shell',[(.24,.11,.20,.42,2),(.5,.14,.12,.52,2.4),(.85,.13,.14,.5,2.2),(1.15,.04,.26,.36,2)],10,WH,x=s*1.28)
        flat('shell',[(s*.06,4.35),(s*1.65,4.62),(s*1.7,5.28),(s*.06,5.4)],1.42,1.50,WH)
    flat('shell',[(-.4,-.0),(.0,0)],0,0,WH) if 0 else None;box('shell',0,2.12,.45,1.1,.12,1.6,tint=WH);box('cloth',0,2.09,.25,1.04,.02,1.5,tint=(.35,.33,.30))
    flat('shell',[(3.6,1.55),(4.75,2.72),(5.45,2.72),(5.5,1.4),(5.0,1.36)],-.05,.05,WH,vert=True);flat('shell',[(4.5,2.46),(4.75,2.74),(5.47,2.74),(5.48,2.46)],-.056,.056,RD,vert=True)
    tube('shell',[(0,.72,-1.75),(0,.24,-1.85)],.05,8,(.5,.5,.52));cyl('shell',(-.07,.21,-1.85),(.07,.21,-1.85),.20,.20,14,(.035,.035,.035));loft('shell',[(-2.12,.05,.2,.32,2),(-1.95,.13,.10,.46,2.2),(-1.65,.12,.12,.44,2.2),(-1.4,.03,.24,.32,2)],10,WH)
    for s in(-1,1):
        P=[(s*.60,1.12,3.0),(s*.60,1.12,1.2),(s*.60,1.36,1.2),(s*.60,1.36,3.0)]
        sign('reg',s*.42,1.30,2.1,math.pi/2*s-s*.115,1.5,mat='sign')
        for zz in np.arange(-2.0,3.2,.4): box('shell',s*(.585 if zz>-1 and zz<1.2 else .55 if zz<0 else .585-(zz-1.2)*.12),1.02,zz,.012,.05,.4,tint=(.12,.16,.26))
    # кабина: панель, штурвалы, кресла
    box('dark',0,1.02,-.86,1.08,.38,.24,tint=(1.6,1.6,1.7));box('cloth',0,1.385,-.92,1.1,.035,.34,tint=(.05,.05,.05));box('shell',0,.66,-.80,.26,.4,.16,tint=(.12,.12,.13))
    for i,(gx,gy) in enumerate([(-.40,1.325),(-.27,1.325),(-.14,1.325),(-.40,1.20),(-.27,1.20),(-.14,1.20)]): cyl('shell',(gx,gy,-.742),(gx,gy,-.732),.052,.052,16,(.02,.02,.022));cyl('emit',(gx,gy,-.733),(gx,gy,-.730),.043,.043,14,(.05,.055,.05));box('shell',gx,gy,-.727,.006,.036,.004,rz=i*1.1,tint=(.9,.9,.85))
    box('emit',.10,1.24,-.735,.2,.12,.01,tint=(.03,.16,.10));[box('emit',.02+i*.04,1.18,-.735,.022,.022,.01,tint=((.5,.05,.03) if i<2 else(.4,.32,.05))) for i in range(5)];box('shell',.30,1.18,-.735,.16,.2,.01,tint=(.07,.07,.075))
    for sx in(-.27,.27):
        tube('steel',[(sx,1.10,-.74),(sx,1.12,-.52)],.014,6,(.5,.5,.5));tube('shell',[(sx-.15,1.22,-.52),(sx-.14,1.10,-.51),(sx-.05,1.08,-.51),(sx+.05,1.08,-.51),(sx+.14,1.10,-.51),(sx+.15,1.22,-.52)],.017,7,(.04,.04,.04))
        box('cloth',sx,.95,.16,.44,.12,.46,tint=(.20,.16,.13));box('cloth',sx,1.0,.42,.44,.66,.1,rx=.12,tint=(.20,.16,.13))
    box('cloth',0,.95,.78,1.0,.12,.4,tint=(.20,.16,.13));box('shell',.0,.60,.0,1.1,.03,2.1,tint=(.10,.10,.10));cyl('shell',(-.06,1.1,-.735),(-.06,1.1,-.66),.012,.012,6,(.05,.05,.05));sphere('shell',-.06,1.1,-.65,.022,8,6,tint=(.02,.02,.02));cyl('shell',(.02,1.1,-.735),(.02,1.1,-.67),.012,.012,6,(.05,.05,.05));sphere('shell',.02,1.1,-.66,.02,8,6,tint=(.5,.03,.03))
    area('prop');
    for s in(-1,1): flat('shell',[(-.035,s*.08),(.03,s*.08),(.075,s*.45),(.05,s*.93),(-.03,s*.95),(-.055,s*.45)],-.018,.018,(.06,.06,.065),M=R(-math.pi/2+.0,0,0))
    loft('shell',[(-.24,.02,-.02,.02,2),(-.16,.09,-.09,.09,2),(-.04,.14,-.14,.14,2),(.06,.15,-.15,.15,2)],12,(.55,.56,.58))
# ——————————————— долина ———————————————
VZ=8100
def valley():
    area('valg');h=lambda a,r:0
    # кольцо гор: Белуха двумя вершинами на севере
    na,nr=120,20;RD_=np.concatenate([np.linspace(0,92,7),100+np.linspace(0,1,nr-7)**1.7*760]);P=[];C=[]
    A=np.linspace(0,2*math.pi,na,endpoint=False)
    for j,r in enumerate(RD_):
        for a in A:
            x,z=r*math.sin(a),-r*math.cos(a);t=max(0,(r-96)/760);d=math.atan2(math.sin(a),math.cos(a));v=(1-abs(d)/math.pi)
            y=0
            if t>0:
                n1=float(fbm(np.array(x*.9),np.array(z*.9),.010,4));y=(t**.8)*(120+190*n1+60*math.sin(a*3+1))+t*26*math.sin(a*11+r*.02)
                pk=lambda da,w,hh:hh*math.exp(-((d-da)/w)**2)*math.exp(-((r-600)/210)**2);y+=pk(-.10,.13,300)+pk(.13,.10,250)+pk(.6,.22,90)+pk(-.7,.22,110)
                y*=min(1,t*7) if t<.15 else 1
                y*=1-.94*math.exp(-((d+math.pi/2)/.27)**4)
            P.append([x,y-.02 if r<96 else y,z+VZ]);k=np.clip((y-70)/60+.6*(float(fbm(np.array(x),np.array(z),.03,3))-.5),0,1);g=float(fbm(np.array(x),np.array(z),.06,3))
            low=np.array([.185,.195,.088])*(.65+.8*g) if r<120 else np.array([.125,.145,.08])*(.7+.7*g);roc=np.array([.26,.25,.25])*(.8+.4*g);sn=np.array([.92,.94,1.0]);kk=np.clip((y-22)/40,0,1);C.append((low*(1-kk)+roc*kk)*(1-k)+sn*k)
    P=np.array(P);C=np.array(C);T=[]
    for j in range(len(RD_)-1):
        for i in range(na): a=j*na+i;b=j*na+(i+1)%na;T+=[(a,a+na,b+na),(a,b+na,b)]
    T=np.array(T);q=P[T];nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);f=nn[:,1]<0;T[f]=T[f][:,::-1];q=P[T];nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);N=np.zeros_like(P);[np.add.at(N,T[:,j],nn) for j in range(3)];N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;raw('cloth',P,N,P[:,[0,2]]*.1,T,C=C)
    area('val');RN.seed(91)
    # озеро, парящие купели, полоса на лугу
    L=[(46+30*math.cos(a)*(1+.12*math.sin(3*a)),VZ-26+22*math.sin(a)*(1+.1*math.cos(2*a))) for a in np.linspace(0,2*math.pi,33)[:-1]];poly('teal',L,.03,True,(.05,.17,.20));solid(46,VZ-26,26,18,0,.5)
    for i,(x,z,r) in enumerate(((-6,VZ-16,3.2),(-14,VZ-22,2.4),(-2,VZ-26,2.0))):
        lathe('stone',[(r+.7,.0),(r+.6,.34),(r+.05,.36),(r,.1)],x,0,z,18,(.55,.52,.48));poly('teal',[(x+r*math.cos(a),z+r*math.sin(a)) for a in np.linspace(0,6.28,15)[:-1]],.16,True,(.10,.34,.34));solid(x,z,r,r,0,.3);light(x,.9,z,(1,.75,.45),30,.2,0,.0)
    quad('asphalt',(-82,.0,VZ+58),(64,.0,VZ+58),(64,.0,VZ+44),(-82,.0,VZ+44),tint=(1.0,.92,.75),sub=16) if 0 else quad('snow',(-84,.01,VZ+59),(70,.01,VZ+59),(70,.01,VZ+43),(-84,.01,VZ+43),tint=(.42,.40,.24),sub=12)
    for x in range(-80,70,16): [box('plain',x,0,VZ+z,.9,.22,.3,tint=(.8,.8,.76)) for z in(42.4,59.6)]
    def lodge(x,z,w,d,ry,h=2.7):
        M=R(0,ry,0);q=lambda a,b:(M@np.array([a,0,b]))+[x,0,z]
        for k in range(int(h/.27)):
            for a,b,l,rr_ in((0,d/2,w,0),(0,-d/2,w,0),(w/2,0,d,math.pi/2),(-w/2,0,d,math.pi/2)): p=q(a,b);box('wood',p[0],k*.27,p[2],l+.3,.25,.26,ry=ry+rr_,tint=(.62,.40,.22) if k%2 else(.55,.35,.19))
        for s in(-1,1): a,b,c,e=q(-w/2-.5,s*(d/2+.7)),q(w/2+.5,s*(d/2+.7)),q(w/2+.5,0),q(-w/2-.5,0);a[1]=b[1]=h-.2;c[1]=e[1]=h+d*.36;Q=[a,b,c,e];nn=np.cross(Q[1]-Q[0],Q[3]-Q[0]);quad('wood',*(Q if nn[1]>0 else Q[::-1]),tint=(.24,.16,.11),sub=3,two=True)
        for s in(-1,1): a,b,c=q(s*w/2,-d/2),q(s*w/2,d/2),q(s*w/2,0);a[1]=b[1]=h;c[1]=h+d*.34;nn=np.cross(b-a,c-a);raw('wood',[a,b,c],[nn/np.linalg.norm(nn)]*3,None,[(0,1,2)],(.55,.36,.2));raw('wood',[a,c,b],[-nn/np.linalg.norm(nn)]*3,None,[(0,1,2)],(.55,.36,.2))
        for a in np.arange(-w/2+1.4,w/2-.6,2.4): p=q(a,d/2+.14);box('emit',p[0],1.0,p[2],.9,.9,.06,ry=ry,tint=(1.3,.85,.40));box('wood',p[0],.92,p[2],1.1,.08,.14,ry=ry,tint=(.8,.75,.65))
        p=q(w/2-.9,d/2+.15);box('wood',p[0],0,p[2],.95,2.0,.08,ry=ry,tint=(.35,.2,.1));p=q(-w/4,-d/6);box('stone',p[0],h,p[2],.6,d*.36+1.0,.6,ry=ry,tint=(.5,.46,.42));solid(x,z,w/2+.2,d/2+.2,0,h+1,ry);p=q(0,d/2+1.4);light(p[0],1.6,p[2],(1,.7,.36),50,.2,0,.0);return q(-w/4,-d/6)
    CH=[lodge(-30,VZ-34,10,6.4,.25),lodge(-44,VZ-18,8,6,.7),lodge(-14,VZ-44,9,6,.05),lodge(-52,VZ+4,8,6,1.2),lodge(8,VZ-52,8,5.6,-.3)]
    boardb('val',-18,3.4,VZ+34,0,6.4);[cyl('wood',(-18+s*2.9,0,VZ+33.95),(-18+s*2.9,3.4,VZ+33.95),.13,.13,8,(.45,.3,.18)) for s in(-1,1)];boardb('warm',-26.4,2.9,VZ-29.6,.25,2.2)
    # теплица и грядки
    def green(x,z,w,d):
        n=7;A_=np.linspace(0,math.pi,n)
        for a,b in zip(A_,A_[1:]):
            pa,pb=(w/2*math.cos(a),2.6*math.sin(a)),(w/2*math.cos(b),2.6*math.sin(b));quad('pane',(x+pa[0],pa[1],z+d/2),(x+pa[0],pa[1],z-d/2),(x+pb[0],pb[1],z-d/2),(x+pb[0],pb[1],z+d/2),tint=(.55,.65,.6),two=True)
        for k in np.linspace(-d/2,d/2,6): tube('plain',[(x+w/2*math.cos(a),2.6*math.sin(a),z+k) for a in A_],.04,5,(.75,.76,.74))
        for s in(-1,1):
            box('wood',x+s*w*.24,0,z,w*.3,.4,d-1,tint=(.4,.28,.18));
            for k in np.arange(-d/2+.8,d/2-.6,.55): plant(x+s*w*.24+rr(-.4,.4),.4,z+k)
        light(x,2,z,(1,.85,.5),60,.2,0,.8);solid(x-w/2,z,.12,d/2,0,2.4);solid(x+w/2,z,.12,d/2,0,2.4)
    def plant(x,y,z,s=1):
        g=(.13*rr(.8,1.2),.34*rr(.8,1.3),.06)
        for k in range(5): a=rr(0,6.28);h=rr(.25,.6)*s;p=(x+math.cos(a)*h*.5,y+h,z+math.sin(a)*h*.5);tube('plain',[(x,y,z),((x+p[0])/2,y+h*.7,(z+p[2])/2),p],.022,3,g,r1=.05*s)
        if RN.random()<.4: sphere('plain',x+rr(-.15,.15),y+rr(.12,.35),z+rr(-.15,.15),.055,6,5,tint=(.55,.06,.03))
    green(20,VZ+14,5.4,14);green(28,VZ+15,5.4,14)
    for i in range(5):
        x=-6+i*2.6;box('cloth',x,0,VZ+14,1.4,.16,14,tint=(.12,.085,.055));[plant(x+rr(-.3,.3),.16,VZ+8+k*.9,.8) for k in range(14)]
    for i in range(150):
        a=rr(0,6.28);r=rr(70,150);x,z=r*math.sin(a),-r*math.cos(a)
        if -90<x<76 and 36<z<66 or 14<x<80 and -52<z<0: continue
        TREES.append(['fir' if RN.random()<.75 else'birch',x,z+VZ,rr(0,6),rr(.8,1.7)])
    for i in range(260): a=rr(0,6.28);r=rr(8,95);x,z=r*math.sin(a),-r*math.cos(a)+VZ;c=(.20*rr(.8,1.3),.30*rr(.8,1.3),.09);(math.hypot((x-46)/34,(z-VZ+26)/26)>1) and not(VZ+42<z<VZ+60) and [tube('plain',[(x+q*.07,0,z),(x+q*.12+rr(-.1,.1),rr(.18,.42),z+rr(-.1,.1))],.012,3,c,r1=.004) for q in range(3)]
    for x,z,r in((-22,-12,1),(-33,-26,1),(12,8,2)): fire(x,.05,VZ+z,1.1,'camp');[box('stone',x+.8*math.cos(k),0,VZ+z+.8*math.sin(k),.34,.24,.26,ry=k,tint=(.5,.47,.44)) for k in np.arange(0,6.2,.7)]
    return CH
TREES=city.TREES;TREES.clear();kit.PROPS.clear();mb.COL.clear();mb.A.clear();kit.LIGHTS.clear();kit.FIRES.clear();kit.GLOW.clear();props.PLACED.clear()
import signs;signs.RECT,signs.SZ=signs3.RECT,signs3.SZ
RN.seed(601);road();RN.seed(602);SE=station_e();RN.seed(603);airport();RN.seed(604);cessna();RN.seed(605);CH=valley();print('построено',time.time()-T0)
# свет
LG=np.array([l[:7] for l in kit.LIGHTS],float)
def lamps(p,n):
    o=np.zeros((len(p),3));
    for l in LG:
        d=l[:3]-p;r2=(d*d).sum(1);i=r2<900
        if not i.any(): continue
        r=np.sqrt(r2[i]);c=np.clip((d[i]*n[i]).sum(1)/(r+1e-6)*.75+.25,0,1);o[i]+=(l[6]/(12.57*(r2[i]+1.2))*c*np.clip(1-r/30,0,1))[:,None]*l[3:6]
    return o
P=export.Pack();O={};A3={'sign':'sign3','signe':'signe3'};Q0=mb.A
for (a,m),b in Q0.items():
    if not b['p'] or a[:2]=='p_': continue
    p,n,u,c,t=[np.concatenate(b[k]) for k in('p','n','u','c','t')];bn=~(np.linalg.norm(n,axis=1)>.4);n[bn]=[0,1,0];B=np.zeros((len(p),7),np.uint8)
    sk=np.full(len(p),.78)*(.60+.40*np.clip(n[:,1],-.6,1))*np.where((a not in('airg','valg','cess'))&(p[:,1]<1.2),.82+.15*p[:,1],1)
    if a=='air' or a=='hgate': sk=np.where((p[:,2]>5955)&(p[:,2]<6012)&(p[:,1]<4)&(n[:,1]>-.5),sk*.85,sk)
    if a in('val','valg'): sk=.92*(.62+.38*np.clip(n[:,1],-.5,1))
    if a=='cess' or a=='prop': sk=.80*(.62+.38*np.clip(n[:,1],-.5,1));ins=(np.abs(p[:,0])<.56)&(p[:,2]>-.95)&(p[:,2]<1.0)&(p[:,1]>.6)&(p[:,1]<2.1);sk=np.where(ins,.42,sk)
    for k,x0,x1,z0,z1,y0,y1,s,_ in RM:
        i=(p[:,0]>x0-.3)&(p[:,0]<x1+.3)&(p[:,2]>z0-.3)&(p[:,2]<z1+.3)&(p[:,1]>y0)&(p[:,1]<y1)
        if a in('air','hgate'): i&=(np.minimum(p[:,2]-z0,z1-p[:,2])>.35)
        w=np.clip(1-np.minimum(p[:,2]-z0,z1-p[:,2])/14,0,1)*.26 if k=='term' else np.clip(1-(p[:,2]-z0)/12,0,1)*.10
        if a=='hang':
            e=np.minimum(np.minimum(p[:,0]-x0,x1-p[:,0]),np.minimum(p[:,2]-z0,z1-p[:,2]));out=(e<.3)&(((p[:,0]-(x0+x1)/2)*n[:,0]/(x1-x0)+(p[:,2]-(z0+z1)/2)*n[:,2]/(z1-z0))>.05)|(p[:,1]>6.2)&(n[:,1]>.25);i&=~out
        sk=np.where(i,s+w+.05*np.clip(n[:,1],0,1),sk)
    B[:,0]=np.round(np.clip(sk,0,1)*255);B[:,1:4]=np.round(np.sqrt(np.clip(lamps(p,n)/2.,0,1))*255) if a not in('cess','prop') else 0
    if a in('air','airg','hgate'):
        i=(p[:,0]>102.2)&(p[:,0]<135.8)&(p[:,2]>5892.2)&(p[:,2]<5919.8)&(p[:,1]<6);B[~i&(p[:,0]>100)&(p[:,0]<138)&(p[:,2]>5890)&(p[:,2]<5922),1:4]=0
    if m=='emit': B[:,1:]=0;B[:,0]=90
    O[(a,A3.get(m,m))]=dict(P=p,N=n,U=u,C=c,T=t,B=B)
export.STEP.update(airg=.02,valg=.03,road=.008,air=.006,airin=.005,hang=.004,val=.006,cess=.002,prop=.002);cnt={}
for (a,m),d in export.group(O).items():
    for i,T in export.split(d['P'],d['T'],{'road':90,'airg':260,'air':110,'airin':60,'val':120,'valg':700}.get(a,1e6)): P.mesh(a,m,d['P'][i],d['N'][i],d['U'][i],d['C'][i],d['B'][i],T,None,d['R'][i] if 'R' in d else None,file='v');cnt[a]=cnt.get(a,0)+len(T)
WD='/home/claude/ayaz3/site/w/';print(P.save(WD+'%s.bin'),cnt)
r2=lambda v:[round(float(q),3) if not isinstance(q,(str,int,type(None))) else q for q in v]
J=dict(col=[r2(c) for c in mb.COL],trees=[[k,round(x,2),round(z,2),round(r,2),round(s,2),0] for k,x,z,r,s in TREES],props=[[k,round(x,2),round(z,2),round(r,2),round(s,2),round(y,2),*[round(min(1.4,c),2) for c in cc]] for k,x,z,r,s,y,*cc in kit.PROPS],fires=[r2(f) for f in kit.FIRES],glow=[r2(g) for g in kit.GLOW if g[6]>.01],items=ITEMS,stat=ST_,spawn=[r2(s) for s in SPAWN],rooms=[r2(r) for r in RM],st=SE,chim=[r2(c) for c in CH],lights=[r2(l) for l in kit.LIGHTS])
open(WD+'air.json','w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False));print(os.path.getsize(WD+'air.json'),len(ST_),len(kit.PROPS),len(mb.COL),time.time()-T0)
