# Следы ядерной зимы: мародёрство, очереди, могилы, лагеря, вырубленные деревья
from kit import *
def cart(x,z,ry,tip=0,y=0):
    M=R(0,ry,0)@R(0,0,tip*math.pi/2);yy=y+(.32 if tip else 0);p=lambda *v:tuple(M@np.array(v,float)+[x,yy,z]);c=(.42,.43,.45)
    B=[(-.42,.45,-.22),(.42,.55,-.27),(.42,.55,.27),(-.42,.45,.22)];T=[(-.46,.92,-.27),(.48,.98,-.31),(.48,.98,.31),(-.46,.92,.27)]
    for q in(B,T): tube('steel',[p(*v) for v in q],.012,4,c,closed=True)
    for i in range(4):
        a,b=B[i],B[(i+1)%4];u,v=T[i],T[(i+1)%4]
        for k in range(4): t=k/4;f=lambda m,n:[m[j]+(n[j]-m[j])*t for j in range(3)];cyl('steel',p(*f(a,b)),p(*f(u,v)),.006,.006,3,c,caps=False)
    for s in(-.2,.2): cyl('steel',p(-.4,.1,s),p(-.42,.45,s),.012,.012,4,c,caps=False);cyl('steel',p(.4,.1,s),p(.42,.55,s),.012,.012,4,c,caps=False);sphere('plain',*p(-.4,.06,s),.06,6,4,(.03,.03,.03));sphere('plain',*p(.4,.06,s),.06,6,4,(.03,.03,.03))
    cyl('plain',p(-.52,.98,-.27),p(-.52,.98,.27),.018,.018,5,(.5,.06,.05))
def goods(x0,x1,z0,z1,n,y=0,yf=None):
    for _ in range(n):
        x,z=rr(x0,x1),rr(z0,z1);yy=yf(x,z) if yf else y;k=RN.random();c=RN.choice([(.62,.12,.10),(.75,.6,.18),(.14,.3,.5),(.7,.68,.62),(.16,.4,.24),(.45,.32,.2)])
        if k<.45: s=rr(.10,.26);box('plain',x,yy,z,s*1.5,s*rr(.3,.8),s,ry=rr(0,6),rz=rr(-.1,.1),tint=tj(c,.5,.9))
        elif k<.75: a=rr(0,6);cyl('steel',(x,yy+.045,z),(x+.13*math.cos(a),yy+.045,z+.13*math.sin(a)),.042,.042,8,[q*.8 for q in c])
        else: box('wood',x,yy,z,rr(.35,.55),rr(.05,.3),rr(.3,.4),ry=rr(0,6),tint=(.75,.62,.44))
def canister(x,z,ry,y=0,c=(.10,.22,.42)): box('plain',x,y,z,.26,.42,.17,ry=ry,tint=c,bev=.03);box('plain',x,y+.42,z,.12,.04,.05,ry=ry,tint=[q*.6 for q in c])
def tvset(x,z,ry,y=0): box('plain',x,y,z,.95,.58,.06,ry=ry,rx=rr(-.5,-.2),tint=(.02,.02,.022),bev=.01)
def suitcase(x,z,ry,c,y=0): box('plain',x,y,z,.62,.22,.42,ry=ry,tint=c,bev=.04);box('plain',x+rr(-.5,.5),y,z+rr(.3,.6),.62,.05,.42,ry=ry+.3,tint=[q*.6 for q in c])
def tyre(x,z,y=0,flat=True): lathe('plain',[(.17,-.09),(.30,-.10),(.34,-.04),(.34,.04),(.30,.10),(.17,.09)],x,y+.1,z,14,(.028,.028,.03),M=None if flat else R(math.pi/2,rr(0,3),0))
def stump(x,z,y=.3): r=rr(.14,.24);h=rr(.25,.6);cyl('bark',(x,y-.1,z),(x,y+h,z),r*1.2,r,9,(.30,.22,.17));cyl('wood',(x,y+h-.01,z),(x,y+h+.006,z),r*.97,r*.97,9,(.95,.78,.52))
def logs(x,z,ry,n=4,L=1.3,y=0):
    M=R(0,ry,0)
    for r_ in range(n):
        for i in range(n-r_): a=(i-(n-r_-1)/2)*.27;q=M@np.array([0,0,a]);d=M@np.array([L/2,0,0]);yy=y+.13+r_*.23;cyl('bark',(x+q[0]-d[0],yy,z+q[2]-d[2]),(x+q[0]+d[0],yy,z+q[2]+d[2]),.125,.12,8,(.34,.25,.19))
    solid(x,z,L/2,n*.14,y,y+n*.23,ry)
def sled(x,z,ry,y=0):
    M=R(0,ry,0);p=lambda *v:tuple(M@np.array(v,float)+[x,y,z])
    for s in(-.22,.22): tube('steel',[p(-.6,.02,s),p(.5,.02,s),p(.68,.12,s),p(.66,.26,s)],.018,5,(.4,.1,.08))
    for i in range(4): box('wood',*p(-.42+i*.28,.2,0),.2,.025,.52,ry=ry,tint=(.7,.5,.3))
def grave(x,z,ry,y=.3):
    snowpile(x,z,.95,.42,.30,ry,y-.02,int(x*5+z*3));M=R(0,ry,0);q=M@np.array([-.95,0,0]);cyl('wood',(x+q[0],y-.1,z+q[2]),(x+q[0]+rr(-.05,.05),y+.95,z+q[2]+rr(-.05,.05)),.03,.03,5,(.55,.42,.3));box('wood',x+q[0],y+.62,z+q[2],.05,.26,.42,ry=ry,rx=rr(-.12,.12),tint=(.72,.58,.42));sign('name%d'%RN.randrange(1,4),x+q[0]+.03*math.cos(ry),y+.75,z+q[2]-.03*math.sin(ry),ry+math.pi/2,.38)
def shelter(x,z,ry,y=0,c=(.10,.18,.30),L=2.1):
    M=R(0,ry,0);p=lambda *v:tuple(M@np.array(v,float)+[x,y,z]);W=.85;H=1.15
    for s in(-1,1):
        P=[];T=[]
        for i in range(5):
            for j in range(4): u=i/4*2-1;v=j/3;P.append(p(u*L/2,H*v-.06*math.sin(v*math.pi)*(1-u*u),s*W*(1-v)))
        for i in range(4):
            for j in range(3): a=i*4+j;T+=[(a,a+4,a+1),(a+1,a+4,a+5)]
        T=np.array(T);meshM('cloth',P,T if s>0 else T[:,::-1],tint=c);meshM('cloth',P,T[:,::-1] if s>0 else T,tint=[q*.7 for q in c])
    cyl('steel',p(-L/2-.1,H,0),p(L/2+.1,H,0),.018,.018,5,(.4,.4,.42));box('cloth',*p(0,.02,.0),L*.85,.10,.62,ry=ry,tint=(.34,.30,.26),bev=.04);box('cloth',*p(L*.18,.12,.02),L*.5,.09,.6,ry=ry,tint=(.30,.12,.10),bev=.04);solid(x,z,L/2,W,y,y+H*.8,ry)
def campfire(x,z,y=0):
    for k in range(8): a=k/8*6.28;sphere('concrete',x+.34*math.cos(a),y+.04,z+.34*math.sin(a),rr(.08,.13),7,5,(.4,.4,.4))
    for k in range(5): a=rr(0,6);cyl('plain',(x-.2*math.cos(a),y+.05,z-.2*math.sin(a)),(x+.22*math.cos(a),y+.12,z+.22*math.sin(a)),.03,.025,5,(.03,.028,.027))
    for a in(0,2.1,4.2): cyl('steel',(x+.45*math.cos(a),y,z+.45*math.sin(a)),(x,y+.95,z),.012,.012,4,(.25,.25,.26),caps=False)
    lathe('steel',[(0,.3),(.13,.3),(.16,.38),(.16,.5),(.15,.5)],x,y,z,12,(.16,.16,.17))
def pile(x,z,ry,w,y=0,h=1.3):
    """баррикада из мебели, досок и шин"""
    M=R(0,ry,0);N=['cabinet.wood-modern','chair.dining','table.cafe-round','sofa.two-seat','shelf.steel-frame','chair.dining'];a=-w/2+.5
    while a<w/2: q=M@np.array([a,0,rr(-.25,.25)]);furn(RN.choice(N),x+q[0],y+rr(0,.35),z+q[2],rr(0,6),.95,(.6,.58,.56),rx=rr(-1.4,1.4),rz=rr(-1.2,1.2),col=False);a+=rr(.8,1.1)
    for k in range(int(w*2)): q=M@np.array([rr(-w/2,w/2),0,rr(-.5,.5)]);box('wood',x+q[0],y+rr(.2,h),z+q[2],rr(1.2,2.2),.03,.16,ry=ry+rr(-.7,.7),rz=rr(-.8,.8),tint=(.62,.54,.44))
    for k in range(int(w)): q=M@np.array([rr(-w/2,w/2),0,rr(-.7,.7)]);tyre(x+q[0],z+q[2],y+rr(0,.5),RN.random()<.5)
    solid(x,z,w/2,.55,y,y+h,ry)
def build():
    area('out')
    # кладбище на газоне у эвакопункта
    for i in range(6):
        for j in range(3):
            if RN.random()<.88: grave(42.5+i*1.75+rr(-.15,.15),24+j*3+rr(-.2,.2),math.pi/2+rr(-.08,.08))
    boardb('loot',62.6,1.5,-6.9,math.pi/2,2.2);cyl('steel',(62.5,0,-7.8),(62.5,2,-7.8),.04,.04,6,(.3,.3,.3));cyl('steel',(62.5,0,-6.0),(62.5,2,-6.0),.04,.04,6,(.3,.3,.3))
    boardb('ration',61.4,1.7,16.4,.1,1.9)
    # вырубленная роща и вывоз дров
    for i in range(26): stump(rr(41,84),-rr(17,38))
    for x,z,r,n in((58,-19.5,.3,4),(62.5,-22,1.2,3),(74,-18.5,.1,4)): logs(x,z,r,n,1.4,.3)
    sled(55.4,-18.2,.5,.3);sled(70.6,-17.6,2.2,.3);canister(54.6,-17.4,.2,.3)
    # очередь за водой у станции
    lathe('metal',[(0,-1.9),(.85,-1.9),(1.0,-1.7),(1.0,1.7),(.85,1.9),(0,1.9)],48,1.45,59.6,18,(.30,.40,.46),M=R(0,0,math.pi/2));box('steel',48,.45,59.6,3.6,.12,1.2,tint=(.2,.2,.2));solid(48,59.6,1.95,1,0,2.4)
    for a in(-1.1,1.1):
        for s in(-.7,.7): tyre(48+a,59.6+s,.22,False)
    boardb('water',48,2.8,58.5,math.pi,2.0)
    for i in range(15): canister(50.4+i*.52+rr(-.08,.08),58.6+.35*math.sin(i*.7),rr(-.4,.4),0,RN.choice([(.10,.22,.42),(.5,.5,.48),(.42,.10,.08),(.12,.3,.2)]))
    # разграбленные магазины
    for a in((-93.2,-32.6,.6,1),(-103.4,-31.2,2.2,0),(-110.4,-33.0,1.1,1),(-126,-32,.3,0),(-60.8,20.4,1.0,1),(12.5,16,2.0,1),(-86.4,-24.6,.4,0)): cart(*a)
    goods(-103,-90,-35.4,-31.6,46);goods(-114,-103,-35.2,-31.8,46);goods(-92.5,-87.6,-11.4,-8.4,22);goods(-111.6,-106.4,-12,-8.2,18);goods(-70.5,-60,17,24,14)
    for a in((-105.2,-32.2,.7),(-92.2,-9.6,1.9),(-88.4,-33.6,.2)): tvset(*a)
    for x,z,r,c in((-54.8,19.8,.4,(.32,.08,.07)),(-50.6,-9.4,1.4,(.08,.14,.22)),(40.6,8.8,.9,(.24,.18,.10)),(71.5,8.4,2.2,(.10,.10,.11)),(-31,-13.6,.7,(.30,.24,.12))): suitcase(x,z,r,c)
    sign('g_nofood',-104.6,1.7,-36.02,0,2.4);sign('g_loot',-131,1.6,-36.0,0,3.2);sign('g_cold',-79.7,1.5,33.86,math.pi/2,2.4) if False else None
    pile(-93.4,-34.6,.12,4.6);pile(-105.4,-34.9,-.1,3.0,h=1.0);pile(-50.5,-3.4,1.4,4.4)
    for x,z in((-61.4,2.6),(-62,1.8),(-61,1.6),(-54.4,-8.2),(-48.6,20.4),(-120,10.6),(-119.3,11.2)): tyre(x,z,rr(0,.1));tyre(x+.1,z+.08,.2)
    # стоянка выживших у башни
    shelter(-26.6,-21.5,.6,0,(.20,.22,.16));shelter(-23.4,-24.0,1.1,0,(.10,.18,.30));campfire(-22.6,-20.6);logs(-19.6,-21.8,.4,3,1.1);sled(-28.6,-18.6,2.0);goods(-27,-20,-24,-18,12);bag(-30.4,-23.4,.4)
    # площадь: зимние партеры — скрученные живые изгороди
    for cx,cz,s in((19,21.5,1),(27.5,13.5,-1),(26,-22.5,-1),(-5,-28,1),(6,-28.5,-1),(7,29,1),(-29.5,25.5,-1)):
        P=[(cx+(2.7-a*.30)*math.cos(a*s),(cz+(2.7-a*.30)*math.sin(a*s))) for a in np.linspace(0,7.4,24)]
        for (a,b),(c,d) in zip(P,P[1:]): L=math.hypot(c-a,d-b);box('cloth',(a+c)/2,0,(b+d)/2,L+.12,.34,.42,ry=math.atan2(-(d-b),c-a),tint=tj((.17,.13,.09),.8,1.15))
    # ——— переход: здесь жили ———
    area('under');y=-4.5
    shelter(-49.6,9.3,0,y,(.10,.20,.30));shelter(-52.8,9.2,.1,y,(.26,.22,.14),1.9);shelter(-66.4,9.1,-.05,y,(.22,.10,.09));campfire(-56.0,10.2,y);goods(-68,-48,8.8,10.6,26,y);cart(-63.2,13.2,.5,1,y);suitcase(-47.6,9.2,.3,(.30,.10,.08),y);canister(-57,9.0,.2,y);canister(-57.4,9.0,-.2,y,(.5,.5,.48))
    cyl('steel',(-51.3,y+2.3,8.05),(-51.3,y+2.3,11.0),.008,.008,3,(.5,.5,.5),caps=False)
    for i,c in enumerate(((.30,.10,.10),(.12,.16,.26),(.4,.38,.34),(.2,.24,.18))): quad('cloth',(-51.3,y+1.5+.1*(i%2),8.4+i*.62),(-51.3,y+1.5+.1*(i%2),8.9+i*.62),(-51.3,y+2.3,8.9+i*.62),(-51.3,y+2.3,8.4+i*.62),tint=c,two=True)
    sign('g_ration',-60.6,y+1.55,8.02,0,2.2) if False else None
    area('out')
