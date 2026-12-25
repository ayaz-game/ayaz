# Предметы: мебель и машины из готовых моделей, фонари, лавки, ограды и т. д.
import json,math,numpy as np,random
import mb
from mb import *
import signs
AT=json.load(open('/home/claude/ayaz3/build/atlas.json'));G='/home/claude/ayaz3/assets/glb/'
LIGHTS=[];FIRES=[];ITEMS=[];SPAWN=[];TREES=[];PROPS=[];MISC={};GLOW=[]
RN=random.Random(11)
def rr(a,b): return a+(b-a)*RN.random()
def tj(c,a,b): k=rr(a,b);rr(a,b);rr(a,b);return [q*k for q in c] # общий тон, без радуги
_c={}
def _load(n):
    if n in _c: return _c[n]
    d=json.load(open(G+n+'/m.json'));o=[]
    for p in d['prims']:
        M=np.array(p['M']).reshape(4,4).T;P=np.array(p['P']);P=P@M[:3,:3].T+M[:3,3];N=np.array(p['N'])@np.linalg.inv(M[:3,:3]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        T=np.array(p['T']).reshape(-1,3)
        if np.linalg.det(M[:3,:3])<0: T=T[:,::-1]
        o.append(dict(node=p['node'],mat=p['mat'],name=p['mname'],base=p['base'],P=P,N=N,UV=np.array(p['UV']) if p['UV'] else None,T=T))
    _c[n]=o;return o
def furn(n,x,y,z,ry=0,s=1,tint=(1,1,1),rx=0,rz=0,col=True,f=0,nodes=None):
    M=R(rx,ry,rz)*s;Rm=R(rx,ry,rz);mn=np.full(3,9.);mx=-mn
    for p in _load(n):
        if nodes and not nodes(p['node']): continue
        a=AT.get(n+'/'+str(p['mat']))
        if a is None: a=list(AT.values())[0]
        uv=(p['UV']%1.0001)*[a[2],a[3]]+[a[0],a[1]];raw('furn',p['P']@M.T+[x,y,z],p['N']@Rm.T,uv,p['T'],tint);mn=np.minimum(mn,p['P'].min(0));mx=np.maximum(mx,p['P'].max(0))
    if col:
        c=(mn+mx)/2*s;h=(mx-mn)/2*s;q=Rm@c;solid(x+q[0],z+q[2],h[0]*.92,h[2]*.92,y,y+h[1]*2,ry,f)
    return mn,mx
CARH={'street_hatchback_brigadeiro':(1.47,),'street_wagon_rapadura':(1.5,),'street_minivan_pudim':(1.58,),'rally_sedan_candeia':(1.35,),'rally_van_lestada':(1.8,),'rally_suv_borrasca':(1.84,)}
CN=list(CARH)
def car(n,x,z,ry,tint,y=0,burnt=False,rx=0,rz=0,open_=(),noglass=0,col=True):
    """машина; open_ — открытые двери: L,R"""
    n=CN[n] if isinstance(n,int) else n;Rm=R(rx,ry,rz);k=1.0;ps=_load(n);A=AT[n];W=AT[n+'/w']
    # петли дверей
    for p in ps:
        nm=p['name'];P=p['P'].copy();N=p['N'];node=p['node']
        if nm in('Shadow','Lamp','Secondary') or node=='Shadow': continue
        for s in open_:
            if node.startswith('Door_'+s+'_'):
                q=np.concatenate([a['P'] for a in ps if a['node']==node]);hx=q[:,0].max() if s=='L' else q[:,0].min();hz=q[:,2].max();ang=(1.05 if s=='L' else -1.05);D=R(0,-ang,0);P=(P-[hx,0,hz])@D.T+[hx,0,hz];N=N@D.T
        at=np.array([x,y,z]);P=P@Rm.T+at;N=N@Rm.T
        if nm=='Glass':
            if burnt or RN.random()<noglass: continue
            raw('carglass',P,N,np.zeros((len(P),2)),p['T'],(.12,.15,.17))
        elif nm in('Body','Paint'):
            t=(.09,.075,.065) if burnt else tint
            if p['UV'] is not None and nm=='Body': raw('car',P,N,p['UV']*[A[2],A[3]]+[A[0],A[1]],p['T'],t)
            else: raw('plain',P,N,None,p['T'],tuple(q*.8 for q in t))
        elif nm=='Wheel':
            if burnt and RN.random()<.6: continue
            raw('car',P,N,p['UV']*[W[2],W[3]]+[W[0],W[1]],p['T'],(.5,.5,.5) if not burnt else(.12,.1,.09))
        elif nm in('Headlights','Taillights'): raw('plain',P,N,None,p['T'],((.55,.55,.5) if nm[0]=='H' else(.3,.03,.02)) if not burnt else(.05,.05,.05))
        elif nm=='Chrome': raw('steel',P,N,None,p['T'],(.5,.5,.52) if not burnt else(.12,.09,.07))
        elif nm=='Seat': raw('cloth',P,N,None,p['T'],(.22,.2,.18) if not burnt else(.05,.045,.04))
        else: raw('plain',P,N,None,p['T'],(.035,.035,.038))
    if col:
        q=np.concatenate([a['P'] for a in ps if a['node']=='Body']);h=q.max(0);l=q.min(0);h[0]=min(h[0],.95);l[0]=max(l[0],-.95);solid(x,z,h[0],(h[2]-l[2])/2,y,y+h[1],ry);
    # снег на капоте и крыше
def sign(id,x,y,z,ry,w,h=None,mat='sign',tint=(1,1,1),two=False,off=.0,rx=0,rz=0):
    """плоская картинка, центр x,y,z; лицом по ry (0 -> +z)"""
    a=signs.RECT[id];h=h or w*a[3]/a[2];M=R(rx,ry,rz);c=np.array([x,y,z],float)+M@np.array([0,0,off]);P=[M@np.array([sx*w/2,sy*h/2,0])+c for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    quad(mat,*P,tint=tint,uv=signs.uv(id))
    if two: quad(mat,*[M@np.array([sx*w/2,sy*h/2,0])+c for sx,sy in((1,-1),(-1,-1),(-1,1),(1,1))],tint=tint,uv=signs.uv(id))
def boardb(id,x,y,z,ry,w,h=None,d=.12,frame=(.12,.12,.13)):
    a=signs.RECT[id];h=h or w*a[3]/a[2];box('plain',x,y-h/2,z,w+.06,h+.06,d,ry=ry,tint=frame);sign(id,x,y,z,ry,w,h,off=d/2+.006)
def floorsign(id,x,y,z,ry,w,h=None): sign(id,x,y+.012,z,0,w,h,rx=-math.pi/2,rz=ry)
def glow(x,y,z,c,s=1,g=0): GLOW.append([x,y,z,*c,s,g])
def light(x,y,z,c,W,r=.12,g=0,gl=1): 
    LIGHTS.append([x,y,z,*c,W,r,g])
    if gl: glow(x,y,z,c,gl,g)
def fire(x,y,z,s=1,kind='barrel'): FIRES.append([x,y,z,s,kind]);LIGHTS.append([x,y+.9*s,z,1,.42,.12,130*s,.25,0])
def item(id,k,x,y,z,ry=0): ITEMS.append([id,k,x,y,z,ry])
# ——— уличная мебель ———
def disclamp(x,z,h=13,y=0):
    cyl('steel',(x,y,z),(x,y+h,z),.17,.09,10,(.45,.47,.5));lathe('steel',[(0,0),(.5,.02),(1.15,.22),(1.15,.3),(.3,.5),(0,.52)],x,y+h-.1,z,20,(.5,.52,.55));cyl('steel',(x,y,z),(x,y+.35,z),.3,.26,10,(.3,.31,.33));solid(x,z,.2,.2,y,y+4)
def leaflamp(x,z,y=0,ry=0):
    cyl('steel',(x,y,z),(x,y+6.2,z),.07,.05,8,(.35,.36,.38))
    for hh,a in((5.9,0),(4.7,2.2)):
        c,s=math.cos(ry+a),math.sin(ry+a);n=9;P=[];T=[]
        for i in range(n):
            t=i/(n-1);w=.34*math.sin(math.pi*min(1,t*.92+.06))**.8;q=.05+t*1.35;yy=hh+.25*math.sin(t*2.6)
            for e in(-1,1): P.append((x+c*q-s*w*e,y+yy+.05*abs(e),z+s*q+c*w*e))
        for i in range(n-1): a0=i*2;T+=[(a0,a0+1,a0+2),(a0+1,a0+3,a0+2)]
        P=np.array(P);T=np.array(T);meshM('steel',P,T,tint=(.62,.55,.4));meshM('steel',P-[0,.02,0],T[:,::-1],tint=(.4,.36,.28))
    solid(x,z,.12,.12,y,y+3)
def pillar(x,z,i,y=0):
    # световой столб аллеи
    cyl('plain',(x,y,z),(x,y+1.5,z),.11,.11,10,(.05,.05,.055));h=2.3;n=8
    V=[];T=[]
    for q in range(n+1):
        t=q/n;w=.10+.10*math.sin(t*math.pi*.62+.25)*1.0;yy=y+1.5+h*t+( .0)
        for a in range(8): an=a/8*2*math.pi;V.append((x+math.cos(an)*w*(1-.25*t),yy+(.18*math.cos(an) if q==n else 0),z+math.sin(an)*w*(1-.25*t)))
    for q in range(n):
        for a in range(8): a0=q*8+a;a1=q*8+(a+1)%8;T+=[(a0,a0+8,a1),(a1,a0+8,a1+8)]
    V=np.array(V);meshM('emitb',V,np.array(T),tint=(.95,.97,1.),UV=np.full((len(V),2),i/64.));GLOW.append([x,y+2.7,z,.9,.95,1,1.6,3]);solid(x,z,.13,.13,y,y+3)
def bench(x,z,ry,y=0):
    # лавка как на бульваре: гранитные скруглённые боковины, деревянный настил, гранитная урна
    M=R(0,ry,0);q=lambda a,b:(x+a*M[0,0]+b*M[0,2],z+a*M[2,0]+b*M[2,2]);G=(.42,.36,.32)
    for b in(-.17,0,.17): X,Z=q(0,b);box('wood',X,y+.40,Z,1.64,.07,.15,ry=ry,tint=(.78,.46,.24))
    X,Z=q(0,0);box('dark',X,y+.34,Z,1.6,.06,.4,ry=ry)
    for a in(-.93,.93):
        X,Z=q(a,0);box('granite',X,y,Z,.22,.46,.62,ry=ry,tint=G,skip='y-');pr=[(.31*math.cos(t),.46+.22*math.sin(t)) for t in np.linspace(0,math.pi,7)]
        for (b0,h0),(b1,h1) in zip(pr,pr[1:]):
            A=q(a-.11,b0);B=q(a+.11,b0);C=q(a+.11,b1);D=q(a-.11,b1);quad('granite',(B[0],y+h0,B[1]),(A[0],y+h0,A[1]),(D[0],y+h1,D[1]),(C[0],y+h1,C[1]),tint=G,two=True)
            for s_ in(-.11,.11): c=q(a+s_,0);A=q(a+s_,b0);D=q(a+s_,b1);quad('granite',(A[0],y+h0,A[1]),(D[0],y+h1,D[1]),(c[0],y+.46,c[1]),(c[0],y+.46,c[1]),tint=G,two=True)
    X,Z=q(1.38,0);cyl('granite',(X,y,Z),(X,y+.72,Z),.23,.23,10,G);cyl('dark',(X,y+.70,Z),(X,y+.73,Z),.17,.17,8);solid(x,z,1.04,.31,y,y+.52,ry);solid(X,Z,.24,.24,y,y+.73)
def bin_(x,z,y=0): cyl('plain',(x,y+.05,z),(x,y+.85,z),.26,.3,12,(.07,.09,.08));cyl('steel',(x,y+.83,z),(x,y+.88,z),.32,.32,12,(.3,.3,.3));solid(x,z,.27,.27,y,y+.9)
def hedge(x0,z0,x1,z1,h=.95,w=.9,y=0,seed=1):
    # стриженый куст: голые ветки под снегом
    L=math.hypot(x1-x0,z1-z0);ry=math.atan2(-(z1-z0),x1-x0);n=max(1,int(L/2));r=random.Random(seed)
    for i in range(n):
        t=(i+.5)/n;x=x0+(x1-x0)*t;z=z0+(z1-z0)*t;H=h*r.uniform(.88,1.06)
        P=[];M=R(0,ry,0)
        for f in((0,1),(0,-1)): pass
        quad_=[(-L/n/2,w/2),(L/n/2,w/2)]
        for s in(1,-1):
            q=[np.array([-L/n/2*s,0,w/2*s]),np.array([L/n/2*s,0,w/2*s]),np.array([L/n/2*s,H,w/2*s*.86]),np.array([-L/n/2*s,H,w/2*s*.86])];quad('leaf',*[M@v+[x,y,z] for v in q],uv=[(0,1),(1,1),(1,.52),(0,.52)],tint=(.62,.56,.5))
        q=[np.array([-L/n/2,H*.97,w*.43]),np.array([L/n/2,H*.97,w*.43]),np.array([L/n/2,H*.97,-w*.43]),np.array([-L/n/2,H*.97,-w*.43])];quad('leaf',*[M@v+[x,y,z] for v in q],uv=[(0,1),(1,1),(1,.52),(0,.52)],tint=(.7,.65,.6))
        q2=[v*[1,.93,.92] for v in q];quad('snow',*[M@v+[x,y,z] for v in q2],tint=(.9,.9,.9))
    solid((x0+x1)/2,(z0+z1)/2,L/2,w/2,y,y+h,ry)
def fence(x0,z0,x1,z1,y=0,h=1.0,col=True):
    L=math.hypot(x1-x0,z1-z0);ry=math.atan2(-(z1-z0),x1-x0);n=max(1,round(L/2));M=R(0,ry,0)
    for i in range(n):
        t=(i+.5)/n;x=x0+(x1-x0)*t;z=z0+(z1-z0)*t;l=L/n
        if RN.random()<.05: continue
        sign('fence',x,y+.12+h*.4,z,ry,l,h*.8,two=True)
        box('plain',x,y+h*.92,z,l,.07,.07,ry=ry,tint=(.02,.02,.022));box('plain',x,y+.1,z,l,.05,.05,ry=ry,tint=(.02,.02,.022))
    for i in range(n+1):
        t=i/n;x=x0+(x1-x0)*t;z=z0+(z1-z0)*t;box('plain',x,y,z,.1,h*1.02,.1,ry=ry,tint=(.025,.025,.028));sphere('plain',x,y+h*1.1,z,.06,8,5,tint=(.4,.28,.1))
    if col: solid((x0+x1)/2,(z0+z1)/2,L/2,.08,y,y+h,ry)
def jersey(x,z,ry,y=0,L=2.4,tint=(1,1,1)):
    pr=[(-.3,0),(.3,0),(.3,.08),(.13,.36),(.08,.82),(-.08,.82),(-.13,.36),(-.3,.08)];M=R(0,ry,0);n=len(pr)
    for i in range(1,n):
        a=pr[i];b=pr[(i+1)%n];quad('concrete',*[M@np.array(v)+[x,y,z] for v in((-L/2,a[1],a[0]),(L/2,a[1],a[0]),(L/2,b[1],b[0]),(-L/2,b[1],b[0]))][::-1],tint=tint)
    for s in(-1,1):
        P=[M@np.array([s*L/2,p[1],p[0]])+[x,y,z] for p in pr];T=[(0,i,i+1) for i in range(1,n-1)];T=np.array(T);T=T if s<0 else T[:,::-1]
        fn=np.cross(P[T[0][1]]-P[T[0][0]],P[T[0][2]]-P[T[0][0]]);
        if fn@(M@np.array([s,0,0]))<0: T=T[:,::-1]
        raw('concrete',P,np.tile(M@np.array([s,0,0.]),(n,1)),None,T,tint)
    solid(x,z,L/2,.3,y,y+.85,ry)
def coil(x0,z0,x1,z1,y=0,h=.9):
    L=math.hypot(x1-x0,z1-z0);ry=math.atan2(-(z1-z0),x1-x0);n=max(1,round(L/1.1))
    for i in range(n):
        t=(i+.5)/n;x=x0+(x1-x0)*t;z=z0+(z1-z0)*t
        for q in(-.18,.18): sign('wire',x,y+h/2,z,ry+q*.6,L/n*1.05,h,two=True,rx=q)
    solid((x0+x1)/2,(z0+z1)/2,L/2,.3,y,y+h,ry)
def sandbags(x,z,ry,n=5,rows=4,y=0):
    M=R(0,ry,0)
    for j in range(rows):
        for i in range(n-(j%2)):
            a=(i-(n-1-(j%2))/2)*.62;X,_,Z=M@np.array([a,0,rr(-.03,.03)]);P=[];sphere('cloth',x+X,y+.11+j*.19,z+Z,.36,9,6,tint=tj((.42,.36,.25),.8,1.1),sy=.36)
    solid(x,z,n*.31,.3,y,y+rows*.19+.05,ry)
def barrel(x,z,y=0,lit=False,tint=(.5,.32,.22)):
    lathe('rust',[(.0,.02),(.29,.0),(.3,.02),(.29,.3),(.31,.31),(.29,.33),(.29,.6),(.31,.61),(.29,.63),(.29,.88),(.3,.9),(.27,.9),(.26,.62),(0,.6)],x,y,z,16,tint);solid(x,z,.3,.3,y,y+.9)
def crate(x,z,s=.7,ry=0,y=0,tint=(.8,.75,.68)):
    box('wood',x,y,z,s,s,s,ry=ry,tint=tint);
    for a in(-1,1):
        box('wood',x,y+s*(.5+a*.42)-.05*s,z,s*1.05,s*.1,s*1.05,ry=ry,tint=[q*.75 for q in tint])
    solid(x,z,s/2,s/2,y,y+s,ry)
def bag(x,z,ry,y=0):  # мешок с телом
    M=R(0,ry,0)
    for a,r,h in((-.75,.2,.7),(-.35,.27,.75),(.15,.29,.8),(.6,.24,.7),(.95,.15,.7)): X,_,Z=M@np.array([a,0,0]);sphere('plain',x+X,y+r*h*.55,z+Z,r*1.15,10,6,tint=(.035,.04,.045),sy=h*.8)
def scooter(x,z,ry,rz=0,y=0):
    M=R(0,ry,0)@R(0,0,rz);p=lambda *v:tuple(M@np.array(v,float)+[x,y,z]);ye=(.85,.62,.03);bk=(.03,.03,.03)
    tube('plain',[p(-.5,.12,0),p(.35,.12,0),p(.5,.3,0),p(.56,1.15,0)],.028,8,ye)
    P=[p(*v) for v in((-.42,.15,.08),(.3,.15,.08),(.3,.15,-.08),(-.42,.15,-.08))];quad('plain',*P,tint=bk,two=True);tube('plain',[p(.55,1.12,-.24),p(.55,1.12,.24)],.02,6,bk)
    for a in(-.52,.54): 
        q=[p(a+.11*math.cos(t),.12+.11*math.sin(t),0) for t in np.linspace(0,2*math.pi,14)[:-1]];tube('plain',q,.028,6,bk,closed=True)
def roadsign(id,x,z,ry,w=.7,h=None,y=0,H=2.6):
    cyl('steel',(x,y,z),(x,y+H+.3,z),.035,.035,8,(.5,.5,.52));a=signs.RECT[id];hh=h or w*a[3]/a[2];sign(id,x,y+H,z,ry,w,hh,off=.05);sign(id,x,y+H,z,ry+math.pi,w,hh,off=-.045,tint=(.12,.12,.12)) if id not in('noent','yield') else None;solid(x,z,.06,.06,y,y+2)
def trafficlight(x,z,ry,y=0,arm=4.5):
    cyl('steel',(x,y,z),(x,y+5.8,z),.11,.08,8,(.25,.26,.27));M=R(0,ry,0);e=M@np.array([arm,0,0]);tube('steel',[(x,y+5.6,z),(x+e[0]*.5,y+5.9,z+e[2]*.5),(x+e[0],y+5.9,z+e[2])],.05,8,(.25,.26,.27))
    for a,hh in((arm,5.35),(.0,3.2)):
        q=M@np.array([a,0,.2]);box('plain',x+q[0],y+hh,z+q[2],.32,.95,.24,ry=ry,tint=(.03,.03,.03),bev=.03)
        for i,c in enumerate(((.05,.25,.08),(.3,.2,.04),(.3,.04,.03))): w=M@np.array([a,0,.33]);sphere('plain',x+w[0],y+hh+.17+i*.3,z+w[2],.1,8,6,tint=c)
    solid(x,z,.12,.12,y,y+4)
def tent(x,z,w,d,y=0,tint=(.92,.92,.9),h=2.2,peak=2.4,ry=0,open_=True):
    M=R(0,ry,0);p=lambda a,b,c:M@np.array([a,b,c],float)+[x,y,z];n=8
    # провисающий шатёр с острым верхом
    for s in range(4):
        A=R(0,s*math.pi/2,0);hw,hd=(w/2,d/2) if s%2==0 else(d/2,w/2);P=[];T=[]
        for i in range(n+1):
            t=i/n;yy=h+peak*(t**1.9);k=1-t
            for j in range(9): u=j/8*2-1;P.append(p(*(A@np.array([u*hw*k,yy-.12*(1-u*u)*k,hd*k]))))
        for i in range(n):
            for j in range(8): a=i*9+j;T+=[(a,a+1,a+10),(a,a+10,a+9)]
        meshM('cloth',P,np.array(T),tint=tint);meshM('cloth',np.array(P)-[0,.02,0],np.array(T)[:,::-1],tint=[q*.8 for q in tint])
        if not(open_ and s==0):
            q=[A@np.array(v,float) for v in((-hw,0,hd),(hw,0,hd),(hw,h,hd),(-hw,h,hd))];quad('cloth',*[p(*v) for v in q],tint=[c*.92 for c in tint],sub=1.2,two=True);c=A@np.array([0,0,hd]);c=M@c;solid(x+c[0],z+c[2],hw,.08,y,y+h,ry+s*math.pi/2)
    for a in(-1,1):
        for b in(-1,1): q=p(a*w/2,0,b*d/2);cyl('steel',q,q+[0,h,0],.04,.04,6,(.4,.4,.42))
def snowpile(x,z,rx_,rz_,h,ry=0,y=0,seed=0,mat='snow'):
    n=14;m=6;P=[(x,y+h,z)];r=random.Random(seed*7+int(x*3)+int(z*5));ph=[r.uniform(0,6.28) for _ in range(4)];M=R(0,ry,0)
    for i in range(1,m+1):
        t=i/m
        for k in range(n):
            a=k/n*2*math.pi;e=1+.16*math.sin(2*a+ph[0])+.1*math.sin(3*a+ph[1])+.06*math.sin(5*a+ph[2]);hh=h*((1-t*t)**1.3)*(1+.12*math.sin(3*a+ph[3])*t)-(.08 if i==m else 0);v=M@np.array([math.cos(a)*t*e*rx_,0,math.sin(a)*t*e*rz_]);P.append((x+v[0],y+hh,z+v[2]))
    T=[(0,1+(k+1)%n,1+k) for k in range(n)]
    for i in range(m-1):
        for k in range(n): a=1+i*n+k;b=1+i*n+(k+1)%n;T+=[(a,b,a+n),(b,b+n,a+n)]
    meshM(mat,P,np.array(T))
def rubble(x,z,n,s,y=0,mat='concrete',tint=(.8,.8,.8),spread=1.6):
    for i in range(n):
        q=s*rr(.25,1);box(mat,x+rr(-1,1)*s*spread,y-q*.15,z+rr(-1,1)*s*spread,q*rr(.6,1.2),q*rr(.3,.8),q*rr(.5,1.1),ry=rr(0,6),rx=rr(-.5,.5),rz=rr(-.5,.5),tint=tj(tint,.8,1.1))
def icicles(x0,z0,x1,z1,y,n,L=.5):
    for i in range(n):
        t=RN.random();l=L*rr(.25,1)*rr(.5,1);x=x0+(x1-x0)*t;z=z0+(z1-z0)*t;cyl('ice',(x,y,z),(x,y-l,z),.02+l*.05,.003,5,(1.2,1.2,1.2),caps=False)
def wallx(mat,x0,x1,z,y0,y1,t=.2,ops=(),tint=(1,1,1),sub=0,col=True):
    """стена вдоль x; ops: (x0,x1,y0,y1) проёмы"""
    _wall(mat,x0,x1,z,y0,y1,t,ops,tint,sub,col,0)
def wallz(mat,z0,z1,x,y0,y1,t=.2,ops=(),tint=(1,1,1),sub=0,col=True): _wall(mat,z0,z1,x,y0,y1,t,ops,tint,sub,col,1)
def _wall(mat,a0,a1,c,y0,y1,t,ops,tint,sub,col,ax):
    def B(p,q,u,v):
        if q-p<.01 or v-u<.01: return
        if ax==0: box(mat,(p+q)/2,u,c,q-p,v-u,t,tint=tint,sub=sub,col=col)
        else: box(mat,c,u,(p+q)/2,t,v-u,q-p,tint=tint,sub=sub,col=col)
    ops=sorted(ops);p=a0
    for o in ops: B(p,o[0],y0,y1);B(o[0],o[1],y0,o[2]);B(o[0],o[1],o[3],y1);p=o[1]
    B(p,a1,y0,y1)
def slab(mat,x0,z0,x1,z1,y,t=.2,tint=(1,1,1),sub=0,col=True,skip='',f=0): box(mat,(x0+x1)/2,y-t,(z0+z1)/2,x1-x0,t,z1-z0,tint=tint,sub=sub,col=col,skip=skip,f=f)
def stairs(mat,x,z,ry,w,n,rise,run,y=0,tint=(1,1,1),solid_=True):
    """ступени вверх вдоль локальной +z, старт у (x,z)"""
    M=R(0,ry,0)
    for i in range(n):
        c=M@np.array([0,0,(i+.5)*run]);h=rise*(i+1) if solid_ else rise+.06;yy=y if solid_ else y+rise*i-.06;box(mat,x+c[0],yy,z+c[2],w,h,run,ry=ry,tint=tint,skip='y-');solid(x+c[0],z+c[2],w/2,run/2,yy,yy+h,ry)

def lowcar(x,z,ry,tint,y=0,burnt=False,v=None):
    """машина для дальнего плана: ~90 треугольников"""
    v=RN.randrange(3) if v is None else v;M=R(0,ry,0);p=lambda a,b,c:M@np.array([a,b,c],float)+[x,y,z];t=(.075,.06,.052) if burnt else tint
    H=(.92,1.42,1.0)[v];T_=(1.44,1.85,1.62)[v];body=[(-2.15,.35),(-2.2,.75),(-1.95,H*.92),(1.15,H),(2.1,H*.80),(2.2,.55),(2.1,.32)];cab=[(-1.75,H*.92),(-1.35,T_),(.35,T_),(1.1,H*.98)] if v!=1 else[(-2.0,H*.9),(-1.9,T_),(.6,T_),(1.25,H)]
    for pr,w,m,tt in((body,.86,'plain',t),(cab,.74,'carglass' if not burnt else'plain',(.10,.12,.14) if not burnt else(.02,.02,.02))):
        n=len(pr)
        for i in range(n):
            a,b=pr[i],pr[(i+1)%n]
            if m!='plain' and i==1: q=[p(-w,a[1],a[0]),p(w,a[1],a[0]),p(w,b[1],b[0]),p(-w,b[1],b[0])];mm,cc='plain',t
            else: q=[p(-w,a[1],a[0]),p(w,a[1],a[0]),p(w,b[1],b[0]),p(-w,b[1],b[0])];mm,cc=m,tt
            nn=np.cross(q[1]-q[0],q[3]-q[0]);c=sum(q)/4-p(0,(H if pr is cab else .6),-.3)
            quad(mm,*(q if nn@c>0 else q[::-1]),tint=cc)
        for sd in(-1,1):
            P=[p(sd*w,b,a) for a,b in pr];c=sum(P)/n;V=[*P,c];nx=M@np.array([sd,0,0.]);T=[]
            for i in range(n): 
                a,b=P[i],P[(i+1)%n];T.append((n,i,(i+1)%n) if np.cross(a-c,b-c)@nx>0 else(n,(i+1)%n,i))
            raw(m,V,np.tile(nx,(n+1,1)),None,T,tt)
    if not burnt or RN.random()<.5:
        for sd in(-1,1):
            for a in(-1.35,1.35): cyl('plain',tuple(p(sd*.66,.31,a)),tuple(p(sd*.9,.31,a)),.32,.32,9,(.03,.03,.032))
def lowlamp(x,z,h=14):
    """уличный фонарь: серый конический столб, изогнутый кронштейн к дороге (+z)"""
    if x==0 and z==0:
        t=(.45,.47,.5);cyl('steel',(0,0,0),(0,9.2,0),.15,.085,6,t,caps=False);cyl('concrete',(0,0,0),(0,.25,0),.26,.24,8,(.8,.8,.8))
        tube('steel',[(0,9.1,0),(0,9.7,.35),(0,9.95,1.0),(0,10.0,1.7)],.055,5,t);box('plain',0,9.93,2.05,.28,.12,.85,tint=(.52,.54,.56));box('snow',0,10.05,2.05,.27,.07,.83,tint=(.6,.6,.6));return
    cyl('steel',(x,0,z),(x,h,z),.16,.09,5,(.45,.47,.5),caps=False);lathe('steel',[(0,0),(1.15,.2),(.3,.5),(0,.52)],x,h-.1,z,10,(.5,.52,.55))
def lowpillar(x,z): box('plain',x,0,z,.2,1.5,.2,tint=(.05,.05,.055));box('plain',x,1.5,z,.3,2.3,.3,tint=(.7,.72,.75))

def shifted(fn,dz,dx=0):
    """построить что-то на старом месте и сдвинуть вместе со столкновениями и светом"""
    n0={k:len(b['p']) for k,b in mb.A.items()};L=[(l,len(l)) for l in(mb.COL,LIGHTS,GLOW,FIRES,TREES,PROPS)];fn()
    for k,b in mb.A.items():
        for i in range(n0.get(k,0),len(b['p'])): b['p'][i]=b['p'][i]+np.array([dx,0,dz])
    for l,n in L:
        zi=1 if l is mb.COL else 2;xi=1 if l is TREES or l is PROPS else 0
        for i in range(n,len(l)): l[i]=list(l[i]);l[i][zi]+=dz;l[i][xi]+=dx
