"""Вторая волна по фото: Дом министерств, золотые башни и белые башни парламента, триумфальная арка, две арены, медицинские центры, стеклянный квартал.
Координаты сразу на карте города. Настоящих названий и гербов нет"""
from kit import *
import texts,city,realmap as RM
from skyline import ext,rect,loft,orient
from town import wall,roof,band,wcol,face,grow
from land import fence,jersey,GR,snowp,bare,booth
from shapely.geometry import Polygon,box as sbox
B_={b['i']:b for b in RM.load()['b']}
pol=lambda i:Polygon(B_[i]['p']).buffer(0)
ring_=lambda g:orient(list(g.exterior.coords)[:-1])
big=lambda g:max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g
WS=(.82,.80,.75)
def steps(x,z,ux,uz,w,n,H,t=(.62,.58,.54),st=.42):
    """лестница: верхняя ступень у точки (x,z), спуск вдоль (ux,uz)"""
    ry=math.atan2(ux,uz)
    for i in range(n): y=H*(1-i/n);c=(x+ux*st*(i+.5),z+uz*st*(i+.5));box('granite',c[0],0,c[1],w,y,st,ry=ry,tint=t,skip='y-');solid(c[0],c[1],w/2,st/2,0,y,ry)
# ——— Дом министерств: белая дуга с проездом-аркой ———
def minhouse():
    area('city');g=pol(7978).simplify(.5);H=46.;Z0,Z1=132.,149.;BRN=(.24,.14,.105)
    def body(P):
        ext('fac_kmgb',P,0,8.2,BRN,None);ext('fac_mw',P,8.2,H,WS,rt=(.5,.5,.49));ext('plain',grow(P,.55),7.8,8.7,(.34,.20,.15),'plain',(.34,.20,.15));ext('plain',grow(P,.35),H-3.6,H-3.2,WS,None);ext('plain',grow(P,.7),H-.4,H+.9,WS,'plain',(.52,.52,.50))
        # надстройки на крыше и ряд труб
        q=big(Polygon(P).buffer(-4.2))
        if q.area>40: ext('fac_mw',ring_(q),H+.9,H+4.4,WS,rt=(.48,.48,.47))
    A=big(g.intersection(sbox(0,-500,900,Z0)));C=big(g.intersection(sbox(0,Z1,900,900)));body(ring_(A));body(ring_(C))
    def fx(z): i=g.intersection(sbox(0,z-.05,900,z+.05)).bounds;return i[0],i[2]
    mid=big(g.intersection(sbox(0,Z0-.1,900,Z1+.1)));P=ring_(mid);ext('fac_mw',P,21,H,WS,rt=(.5,.5,.49));ext('plain',grow(P,.7),H-.4,H+.9,WS,'plain',(.52,.52,.50));ext('plain',grow(P,.35),H-3.6,H-3.2,WS,None)
    n=16;zc=(Z0+Z1)/2;r=(Z1-Z0)/2-.2;pt=lambda t:(zc-r*math.cos(t),9.5+r*1.18*math.sin(t))
    for i in range(n):
        (za,ya),(zb,yb)=pt(math.pi*i/n),pt(math.pi*(i+1)/n);a0,a1=fx(za);b0,b1=fx(zb)
        face('plain',[(a0,ya,za),(b0,yb,zb),(b0,21.1,zb),(a0,21.1,za)],WS,None,(-1,0,0));face('plain',[(a1,ya,za),(b1,yb,zb),(b1,21.1,zb),(a1,21.1,za)],WS,None,(1,0,0))
        m=math.pi*(i+.5)/n;face('plain',[(a0,ya,za),(a1,ya,za),(b1,yb,zb),(b0,yb,zb)],(.74,.62,.40),None,(0,-math.sin(m),math.cos(m)))
        for k in range(1,6): t=k/6;p=lambda a,b,s:a+(b-a)*s;face('plain',[(p(a0,a1,t)-.7,ya-.05,za+.35),(p(a0,a1,t)+.7,ya-.05,za+.35),(p(b0,b1,t)+.7,yb-.05,zb-.35),(p(b0,b1,t)-.7,yb-.05,zb-.35)],(.50,.42,.28),None,(0,-math.sin(m),math.cos(m)))
    for z in(Z0+.4,Z1-.4): x0,x1=fx(z);box('plain',(x0+x1)/2,0,z,x1-x0+.4,9.6,.8,tint=WS)
    # подъезды по дуге: гранитные козырьки, стеклянные тамбуры, ступени
    W=[p for p in ring_(g)];E=[(np.array(W[i]),np.array(W[(i+1)%len(W)])) for i in range(len(W))]
    for a,b in E:
        l=float(np.linalg.norm(b-a))
        if l<18: continue
        u=(b-a)/l;nn=np.array([-u[1],u[0]]);
        if nn[0]>-.3: continue
        ry=math.atan2(nn[0],nn[1])
        for k in range(int(l/19)):
            c=a+u*(l*(k+.5)/int(l/19));
            if Z0-5<c[1]<Z1+5: continue
            f=c+nn*2.2;box('granite',f[0],5.0,f[1],8.4,.9,4.6,ry=ry,tint=BRN);f=c+nn*.5;box('fac_dark',f[0],.6,f[1],7,4.4,1.0,ry=ry,tint=(.12,.15,.17))
            for s in(-1,1): f=c+u*s*3.7+nn*3.9;box('granite',f[0],0,f[1],.8,5.0,.8,ry=ry,tint=BRN,col=True)
            f=c+nn*1.;steps(f[0],f[1],nn[0],nn[1],9,5,.75,(.46,.36,.32),.6)
# ——— золотые башни, галереи между ними, белые башни ———
def goldplaza():
    area('city')
    for z in(-37.6,37.6):
        x=338.;s=1 if z>0 else -1;PR=[(13.6,6),(12.9,15),(12.2,26),(11.5,37),(10.9,48),(10.3,58),(9.9,66)]
        lathe('granite',[(20,0),(19,5.4),(14.4,6)],x,0,z,32,(.42,.25,.19));lathe('fac_gd',PR,x,0,z,40,(.62,.43,.09));lathe('goldt',[(9.9,65.6),(10.2,66.2),(10.2,67.4),(9.6,67.6),(9.5,66.4)],x,0,z,40,(.62,.45,.13))
        lathe('dark',[(9.6,66.5),(0,66.6)],x,0,z,24);lathe('goldt',[(4.6,66.4),(4.4,69),(3.0,69.4),(2.7,72),(1.5,72.6),(1.2,76),(.5,77),(.12,88)],x,0,z,16,(.66,.47,.14));sphere('goldt',x,79.2,z,.7,10,7,(.66,.47,.14))
        for k in range(8): a=k/8*6.283;tube('goldt',[(x+9.4*math.cos(a),67.2,z+9.4*math.sin(a)),(x+3*math.cos(a),71.4,z+3*math.sin(a))],.14,4,(.62,.45,.13))
        # тёмная стеклянная лопасть на стороне бульвара
        hs=[24,38,52,66,72];rp=lambda y:float(np.interp(y,[p[1] for p in PR],[p[0] for p in PR]))
        for y0,y1 in zip(hs,hs[1:]):
            a0,a1=x-rp(y0)-.75,x-rp(min(y1,66))-.75
            q=[(a0,y0,z-1.25),(a0,y0,z+1.25),(a1,y1,z+1.25),(a1,y1,z-1.25)];face('fac_dark',q,(.045,.06,.09),[(0,y0),(2.5,y0),(2.5,y1),(0,y1)],(-1,0,0))
            for t in(-1,1): face('plain',[(a0,y0,z+t*1.25),(a0+1.6,y0,z+t*1.25),(a1+1.6,y1,z+t*1.25),(a1,y1,z+t*1.25)],(.05,.055,.07),None,(0,0,t))
        face('plain',[(x-10.65,72,z-1.25),(x-9.05,72,z-1.25),(x-9.05,72,z+1.25),(x-10.65,72,z+1.25)],(.05,.055,.07),None,(0,1,0));face('plain',[(x-9.05,64,z-1.25),(x-9.05,64,z+1.25),(x-9.05,72,z+1.25),(x-9.05,72,z-1.25)],(.05,.055,.07),None,(1,0,0))
        # галерея на колоннах и две лестницы к площади
        gz=s*27.6;box('granite',318,5.0,gz,50,1.1,12.6,tint=(.74,.70,.64));solid(318,gz,25,6.3,4.6,6.1)
        for q in(-6.1,6.1): box('granite',318,6.1,gz+q,50,.95,.35,tint=(.70,.66,.60));solid(318,gz+q,25,.2,6,7.1)
        for k in range(11):
            for q in(-5.2,5.2): cx=294.8+k*4.64;box('granite',cx,0,gz+q,.8,5.0,.8,tint=(.70,.66,.60));solid(cx,gz+q,.42,.42,0,5)
        for i in range(15): y=6.1*(1-i/15);xx=343+.55*(i+.5);box('granite',xx,0,gz,.55,y,8.,tint=(.60,.54,.49),skip='y-');solid(xx,gz,.28,4,0,y)
        for i in range(15): y=6.1*(1-i/15);xx=293-.55*(i+.5);box('granite',xx,0,gz,.55,y,8.,tint=(.60,.54,.49),skip='y-');solid(xx,gz,.28,4,0,y)
    # каскад и низкие белые павильоны между башнями
    for k,(w,d,h) in enumerate(((26,30,1.0),(20,24,1.9),(13,17,2.8))): box('granite',330,0,0,w,h,d,tint=(.78,.75,.70));solid(330,0,w/2,d/2,0,h)
    quad('ice',(324.5,2.86,7.6),(335.5,2.86,7.6),(335.5,2.86,-7.6),(324.5,2.86,-7.6),tint=(.62,.86,.95));lathe('granite',[(3.2,2.8),(3.0,3.6),(1.0,3.8),(.7,6),(2.0,6.5),(2.1,6.8),(.5,7),(.4,9.0),(1.2,9.4),(0,9.6)],330,0,0,20,(.80,.77,.72))
    for s in(-1,1):
        for q in range(12): cyl('steel',(318+q*2.2,1.0,s*13.6),(318+q*2.2,1.5,s*13.6),.05,.04,5,(.5,.5,.52))
        box('fac_dark',372,0,s*16,20,5.2,9,tint=(.20,.23,.25),col=True);box('granite',372,5.2,s*16,21,.8,10.4,tint=(.78,.75,.70))
    wtower(383.,-51.5,19.5,54,math.pi/4,0);wtower(403.5,46.,19,66,0.,1);x,z=412.,-52.
    lathe('fac_mw',[(6.2,0),(6.2,46)],x,0,z,24,(.84,.84,.82));lathe('plain',[(6.8,45.6),(6.8,46.8),(5.6,47)],x,0,z,24,(.80,.80,.78));lathe('fac_dark',[(5.2,47),(5.2,50)],x,0,z,20,(.10,.13,.16));lathe('plain',[(5.8,50),(5.8,50.8),(5.2,53.2),(3.4,55.4),(0,56.6)],x,0,z,20,(.80,.80,.78));solid(x,z,5,5,0,46)
def wtower(x,z,w,h,ry,pyr):
    """белая башня: тёмный витраж на всю высоту в каждой грани, открытая рама наверху"""
    M=R(0,ry,0);T=(.84,.84,.82);DK=(.06,.085,.11);at=lambda u,v:(x+(M@np.array([u,0,v]))[0],z+(M@np.array([u,0,v]))[2])
    ext('fac_kmgb',rect(x,z,w+9,w+9,ry),0,7.4,(.62,.60,.56),rt=(.5,.5,.5));ext('plain',rect(x,z,w+10,w+10,ry),7,8,T,'plain',(.5,.5,.5));ext('fac_mw',rect(x,z,w,w,ry),8,h,T);ext('plain',rect(x,z,w+.9,w+.9,ry),h-.6,h+.5,T,'plain',(.5,.5,.5))
    for k in range(4):
        a=ry+k*math.pi/2;n=R(0,a,0)@np.array([0,0,1.]);f=lambda o:(x+n[0]*(w/2+o),z+n[2]*(w/2+o));u=R(0,a,0)@np.array([1.,0,0])
        for s in((-.21,.21) if not pyr else(0,)):
            ww=w*(.23 if not pyr else .40);p=f(.25);p=(p[0]+u[0]*s*w,p[1]+u[2]*s*w);box('fac_dark',p[0],9,p[1],ww,h-19,.6,ry=a,tint=DK)
            for e in(-1,1): g=(p[0]+u[0]*e*(ww/2+.35)+n[0]*.15,p[1]+u[2]*e*(ww/2+.35)+n[2]*.15);box('plain',g[0],8.5,g[1],.6,h-17.6,1.0,ry=a,tint=T)
        p=f(.2);box('fac_dark',p[0],h-7.6,p[1],w*.72,4.2,.5,ry=a,tint=DK)
        # рама-корона
        p=f(-.6);box('plain',p[0],h+5.2,p[1],w,1.2,1.2,ry=a,tint=T);[box('plain',p[0]+u[0]*e*w*.45,h,p[1]+u[2]*e*w*.45,1.2,5.4,1.2,ry=a,tint=T) for e in(-1,1)]
    c=[at(a*w*.40,b*w*.40) for a,b in((-1,1),(1,1),(1,-1),(-1,-1))];ext('fac_dark',c,h+.4,h+4.6,DK)
    if pyr:
        for i in range(4): a,b=c[i],c[(i+1)%4];q=[(a[0],h+4.6,a[1]),(b[0],h+4.6,b[1]),(x,h+15,z)];nn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]);q=q if nn[1]>0 else[q[1],q[0],q[2]];nn=nn if nn[1]>0 else -nn;raw('metal',q,np.tile(nn/np.linalg.norm(nn),(3,1)),None,[0,1,2],(.10,.20,.21))
        cyl('steel',(x,h+14.6,z),(x,h+21,z),.2,.04,5,(.7,.7,.7))
    else: lathe('plain',[(5.4,h+4.6),(5.4,h+6.4),(5.0,h+8.4),(3.2,h+10),(0,h+10.8)],x,0,z,20,T);cyl('steel',(x,h+10.6,z),(x,h+16,z),.16,.04,5,(.7,.7,.7))
def palace_yard():
    """площадь перед дворцом: чаши сухих фонтанов, клумбы под снегом, ограда, фонари"""
    area('city');z0=-3.
    for s in(-1,1):
        box('granite',570.5,0,z0+s*28,5.,.75,30,tint=(.66,.60,.55),col=True);quad('ice',(568.5,.78,z0+s*28+14),(572.5,.78,z0+s*28+14),(572.5,.78,z0+s*28-14),(568.5,.78,z0+s*28-14),tint=(.62,.86,.95))
        for k in range(11): cyl('steel',(570.5,.75,z0+s*28-13+k*2.6),(570.5,1.35,z0+s*28-13+k*2.6),.05,.04,5,(.5,.5,.52))
        fence(565,z0+s*9,565,z0+s*62,((25,31),))
        for k in range(5): x,z=576,z0+s*(14+k*9);cyl('steel',(x,0,z),(x,4.6,z),.09,.06,7,(.12,.13,.13));[sphere('plain',x,4.7,z+e*.5,.24,9,6,tint=(.75,.74,.70)) for e in(-1,1)];tube('steel',[(x,4.4,z-.5),(x,4.4,z+.5)],.03,4,(.12,.13,.13));solid(x,z,.12,.12,0,4)
    lathe('granite',[(9.5,0),(9.5,.5),(9.0,.5),(9.0,.32),(0,.42)],552,0,z0,40,(.60,.42,.36));lathe('granite',[(3.2,.3),(3.2,1.0),(2.7,1.0),(2.7,.6),(0,.7)],552,0,z0,28,(.72,.68,.62));solid(552,z0,6.6,6.6,0,.5)
    lathe('granite',[(1.3,.6),(.7,1.4),(.45,2.6),(1.5,3.0),(1.55,3.2),(.3,3.4),(.25,4.4),(.8,4.7),(0,4.8)],552,0,z0,18,(.76,.73,.68))
# ——— триумфальная арка на островке посреди проспекта ———
AX,AZ=324.,1350.
def statue(x,z,ry,k):
    BR=(.085,.075,.06);M=R(0,ry,0);P=lambda a,b,c:tuple(M@np.array([a,b,c],float)+[x,0,z]);y=3.4;box('plain',x,2.6,z,1.7,.8,1.1,ry=ry,tint=(.76,.74,.68))
    lathe('steel',[(.62,y),(.52,y+.5),(.40,y+1.6),(.34,y+2.2),(.42,y+2.7),(.30,y+3.05),(.10,y+3.12),(.09,y+3.25)],x,0,z,14,BR);sphere('steel',x,y+3.45,z,.22,12,8,tint=BR,sy=1.15)
    if k%2: lathe('steel',[(.26,y+3.5),(.20,y+3.75),(.03,y+4.3)],x,0,z,10,BR);tube('steel',[P(.36,y+2.7,0),P(.75,y+2.2,.35),P(.55,y+2.5,.55)],.10,6,BR,r1=.06);tube('steel',[P(-.36,y+2.7,0),P(-.72,y+2.0,.2),P(-.4,y+1.7,.45)],.10,6,BR,r1=.06)
    else: lathe('steel',[(.30,y+3.5),(.30,y+3.62),(.12,y+4.0),(.02,y+4.25)],x,0,z,10,BR);tube('steel',[P(.38,y+2.7,0),P(.80,y+2.2,.1),P(.85,y+2.9,.3)],.11,6,BR,r1=.07);cyl('steel',P(.88,y-.6,.3),P(.88,y+4.6,.3),.04,.03,6,BR);cyl('steel',P(-.6,y+1.7,.35),P(-.6,y+1.7,.48),.55,.50,16,BR)
def medal(x,y,z,ry,r=.95,t=(.09,.08,.065)):
    """резной круг вместо герба: кольца и лепестки"""
    n=R(0,ry,0)@np.array([0,0,1.]);P=lambda o:(x+n[0]*o,y,z+n[2]*o);cyl('steel',P(0),P(.18),r,r*.96,24,t);cyl('steel',P(.18),P(.26),r*.72,r*.68,20,t);cyl('steel',P(.26),P(.36),r*.30,r*.2,14,t);u=R(0,ry,0)@np.array([1.,0,0])
    for k in range(12): a=k/12*6.283;c=np.array(P(.24))+u*math.cos(a)*r*.5+np.array([0,math.sin(a)*r*.5,0]);sphere('steel',*c,r*.13,7,5,tint=t)
def triarch():
    area('city');x,z=AX,AZ;W,D,H=8.6,6.6,20.;hw=3.7;sp=8.8;T=(.86,.84,.78);T2=(.78,.75,.68)
    n=16;arc=lambda t:(hw*math.cos(t),sp+hw*1.05*math.sin(t))
    # опоры и верх
    for s in(-1,1):
        P=[(x+min(s*hw,s*W),z-D),(x+max(s*hw,s*W),z-D),(x+max(s*hw,s*W),z+D),(x+min(s*hw,s*W),z+D)];ext('plain',P,1.9,14.2,T,None);ext('granite',grow(orient(P),.35),0,1.9,(.80,.78,.72),'granite',(.80,.78,.72));solid(x+s*(hw+W)/2,z,(W-hw)/2+.35,D+.35,0,14)
        for f in(-1,1): cyl('plain',(x+s*W,1.9,z+f*D),(x+s*W,14.2,z+f*D),.75,.75,16,T,caps=False);[cyl('plain',(x+s*W,y,z+f*D),(x+s*W,y+.28,z+f*D),.86,.86,16,T2) for y in(2.2,5.6,9.2,13.7)]
    for i in range(n):
        (xa,ya),(xb,yb)=arc(math.pi*i/n),arc(math.pi*(i+1)/n);m=math.pi*(i+.5)/n
        for f in(-1,1):
            face('plain',[(x+xa,ya,z+f*D),(x+xa,14.25,z+f*D),(x+xb,14.25,z+f*D),(x+xb,yb,z+f*D)],T,None,(0,0,f));k=1.13;q=lambda X,Y:(x+X*k,sp+(Y-sp)*k);(p0,p1),(p2,p3)=q(xa,ya),q(xb,yb);face('plain',[(x+xa,ya,z+f*(D+.16)),(p0,p1,z+f*(D+.16)),(p2,p3,z+f*(D+.16)),(x+xb,yb,z+f*(D+.16))],(.90,.88,.82),None,(0,0,f))
        face('plain',[(x+xa,ya,z-D),(x+xa,ya,z+D),(x+xb,yb,z+D),(x+xb,yb,z-D)],T2,None,(-math.cos(m),-math.sin(m),0))
        for k in range(6): z0=z-D+.5+k*2.1;kk=.985;face('plain',[(x+(xa*.7+xb*.3)*kk,sp+((ya*.7+yb*.3)-sp)*kk,z0),(x+(xa*.7+xb*.3)*kk,sp+((ya*.7+yb*.3)-sp)*kk,z0+1.6),(x+(xa*.3+xb*.7)*kk,sp+((ya*.3+yb*.7)-sp)*kk,z0+1.6),(x+(xa*.3+xb*.7)*kk,sp+((ya*.3+yb*.7)-sp)*kk,z0)],(.52,.49,.42),None,(-math.cos(m),-math.sin(m),0))
    C=lambda e:[(x-W-e,z-D-e),(x+W+e,z-D-e),(x+W+e,z+D+e),(x-W-e,z+D+e)]
    ext('plain',C(.3),14.2,16.2,T,None);ext('plain',C(.75),14.0,14.45,T,'plain',T);ext('plain',C(.9),16.2,16.8,T,'plain',T);ext('plain',C(1.3),16.8,17.4,T,'plain',T);ext('plain',C(.1),17.4,19.2,T,'plain',(.6,.6,.58));ext('plain',C(.5),19.2,19.7,T,'plain',(.6,.6,.58))
    for f in(-1,1):      # лучковый фронтон по центру
        N_=12
        for i in range(N_):
            u0,u1=-4.6+9.2*i/N_,-4.6+9.2*(i+1)/N_;g=lambda u:19.7+1.7*math.cos(u/4.6*math.pi/2);zz=z+f*(D+.5);face('plain',[(x+u0,19.6,zz),(x+u1,19.6,zz),(x+u1,g(u1),zz),(x+u0,g(u0),zz)],T,None,(0,0,f));face('plain',[(x+u0,g(u0),zz),(x+u1,g(u1),zz),(x+u1,g(u1),zz-f*2),(x+u0,g(u0),zz-f*2)],T,None,(0,1,0));face('plain',[(x+u0,19.6,zz-f*2),(x+u1,19.6,zz-f*2),(x+u1,g(u1),zz-f*2),(x+u0,g(u0),zz-f*2)],T,None,(0,0,-f))
        medal(x,19.7,z+f*(D+.5),0 if f>0 else math.pi,.95,(.70,.66,.56));ry=0 if f>0 else math.pi
        for k in range(17):  # золотой орнамент пояса, часть выпала
            if k in(5,6,13): continue
            u=-6.4+k*.8;box('goldt',x+u,14.95,z+f*(D+.36),.42,.42,.12,rz=math.pi/4,tint=(.70,.50,.16));box('goldt',x+u+.4,15.1,z+f*(D+.34),.12,.12,.1,tint=(.70,.50,.16))
        for s in(-1,1):
            c=x+s*(hw+W)/2+s*.05;medal(c,12.2,z+f*(D+.02),ry,1.1);zz=z+f*(D+.05);r=1.15
            # ниша: тёмный свод и статуя
            face('plain',[(c-r,3.0,zz),(c+r,3.0,zz),(c+r,8.2,zz),(c-r,8.2,zz)],(.44,.42,.36),None,(0,0,f))
            for i in range(10): t0,t1=math.pi*i/10,math.pi*(i+1)/10;V=[(c,8.2,zz),(c+r*math.cos(t0),8.2+r*math.sin(t0),zz),(c+r*math.cos(t1),8.2+r*math.sin(t1),zz)];V=V if f>0 else V[::-1];raw('plain',V,np.tile([0,0,float(f)],(3,1)),None,[0,1,2],(.44,.42,.36));R1=1.42;face('plain',[(c+r*math.cos(t0),8.2+r*math.sin(t0),zz+f*.12),(c+R1*math.cos(t0),8.2+R1*math.sin(t0),zz+f*.12),(c+R1*math.cos(t1),8.2+R1*math.sin(t1),zz+f*.12),(c+r*math.cos(t1),8.2+r*math.sin(t1),zz+f*.12)],(.90,.88,.82),None,(0,0,f))
            for e in(-1,1): box('plain',c+e*(r+.13),2.9,zz,.27,5.3,.26,tint=(.90,.88,.82))
            statue(c,zz+f*.35,ry,(s>0)+(f>0));medal(c,2.55-.6,z+f*(D+.36),ry,.42,(.70,.66,.56))
    for s in(-1,1):      # боковые стороны: ниша с чашей, резные панели
        ry=s*math.pi/2;xx=x+s*(W+.05);face('plain',[(xx,3.0,z-1.3),(xx,3.0,z+1.3),(xx,8.0,z+1.3),(xx,8.0,z-1.3)],(.44,.42,.36),None,(s,0,0))
        for i in range(10): t0,t1=math.pi*i/10,math.pi*(i+1)/10;V=[(xx,8.0,z),(xx,8.0+1.3*math.sin(t0),z+1.3*math.cos(t0)),(xx,8.0+1.3*math.sin(t1),z+1.3*math.cos(t1))];nn=np.cross(np.array(V[1])-V[0],np.array(V[2])-V[0]);V=V if nn[0]*s>0 else V[::-1];raw('plain',V,np.tile([float(s),0,0],(3,1)),None,[0,1,2],(.44,.42,.36))
        lathe('steel',[(.5,3.0),(.35,3.4),(.25,4.2),(1.0,4.8),(1.1,5.2),(.95,5.2),(0,5.0)],xx+s*.45,0,z,18,(.085,.075,.06));medal(xx,12.2,z,ry,1.2,(.70,.66,.56))
        for e in(-1,1):
            for y,h_ in((3.0,2.6),(6.2,2.6),(9.4,1.6)): box('plain',xx,y,z+e*3.7,.16,h_,1.9,tint=T2);[box('plain',xx+s*.06,y+.3+q*.55,z+e*3.7,.16,.22,1.4-(q%2)*.5,tint=(.90,.88,.82)) for q in range(int(h_/.6))]
    # площадь: плиты, гранитные тумбы с цепями, следы стоянки
    P=[(x+12.6*math.cos(a),z+32*math.sin(a)) for a in np.linspace(0,6.2832,49)[:-1]];poly('pave',orient(P),.07,True,(.95,.93,.92));ext('granite',P,-.1,.07,(.6,.56,.52),None);nb=40
    B=[(x+11.8*math.cos(a),z+31*math.sin(a)) for a in np.linspace(0,6.2832,nb+1)[:-1]]
    for i,(a,b) in enumerate(B):
        if i in(9,10,29,30,17): continue
        lathe('granite',[(.34,0),(.26,.75),(.20,.80),(0,.82)],a,0,b,10,(.62,.60,.57));sphere('steel',a,.90,b,.10,7,5,tint=(.1,.1,.1));solid(a,b,.28,.28,0,.9);j=(i+1)%nb
        if j not in(9,10,29,30,17): p=B[j];tube('steel',[(a+(p[0]-a)*t,.78-.30*4*t*(1-t),b+(p[1]-b)*t) for t in np.linspace(0,1,6)],.025,3,(.12,.12,.12))
    for s in(-1,1):
        for zz in(-20,20): cyl('steel',(x+s*8.5,0,z+zz),(x+s*8.5,6,z+zz),.10,.06,7,(.16,.17,.17));sphere('plain',x+s*8.5,6.2,z+zz,.3,10,7,tint=(.75,.74,.7));solid(x+s*8.5,z+zz,.12,.12,0,5)
    sandbags(x-1.6,z-9.6,.1,5,4);fire(x+1.6,.08,z+1.5,1.0,'barrel');barrel(x+1.6,z+1.5);crate(x-2.4,z+2.6,.7,.3);crate(x-2.3,z+1.7,.55,.8);tent(x+6.5,z+16,3.4,3.4,0,(.42,.40,.30),1.6,1.1,.4);boardb('stopz',x-5.5,1.6,z-17,.2,2.2);cyl('steel',(x-5.5,0,z-17),(x-5.5,1.7,z-17),.05,.05,5,(.4,.4,.4))
    for i in range(9): box('plain',x+W+rr(.8,3),.05,z+D+rr(-1,2.4),rr(.3,1.0),rr(.2,.5),rr(.3,.8),ry=rr(0,3),rx=rr(-.3,.3),tint=T)
# ——— ледовая арена: две белые дуги от земли до земли, синий пояс, рядом малая арена ———
def icearena():
    area('city');x0,z0,a,b=-967.,1389.,44.,40.;n=64;E=lambda k,s=1.,cx=x0,cz=z0,A=a,B=b:(cx+A*s*math.cos(k/n*6.28318),cz+B*s*math.sin(k/n*6.28318));WH=(.80,.82,.84);BL=(.035,.12,.50);RM_=15.
    P=[E(k) for k in range(n)];ext('fac_nf',P,0,10.2,(.42,.50,.58),None);ext('plain',[E(k,1.025) for k in range(n)],10.0,RM_,BL,None);ext('plain',[E(k,1.035) for k in range(n)],RM_-.1,RM_+.5,WH,None)
    for k in range(0,n,2): p=E(k,1.012);cyl('plain',(p[0],0,p[1]),(p[0],10.2,p[1]),.22,.22,5,WH,caps=False)
    L=a+9.5;arch=lambda x:31.5*(1-(x/L)**2);hz=b*.46
    def h(x,z):
        w=math.sqrt(max(0,1-(x/a)**2))*b
        if abs(z)<=hz: return max(RM_,arch(x)-.6)
        t=min(1,(abs(z)-hz)/max(.1,w-hz));return RM_+max(0,arch(x)-4.4-RM_)*(1-t**1.5)
    X=np.linspace(-a,a,41)
    def strip(z0f,z1f,m,t,k=5):
        for xa,xb in zip(X,X[1:]):
            wa,wb=[math.sqrt(max(0,1-(q/a)**2))*b for q in(xa,xb)]
            for i in range(k):
                q=[]
                for xx,w in((xa,wa),(xb,wb)):
                    lo,hi=z0f(w),z1f(w);q.append((xx,lo+(hi-lo)*i/k,lo+(hi-lo)*(i+1)/k))
                (u,a0,a1),(v,b0,b1)=q
                if abs(a1-a0)+abs(b1-b0)<.02: continue
                e=1e-3;face(m,[(x0+u,h(u,a0+(e if a0>0 else -e)*(abs(a0)>=hz)),z0+a0),(x0+v,h(v,b0+(e if b0>0 else -e)*(abs(b0)>=hz)),z0+b0),(x0+v,h(v,b1),z0+b1),(x0+u,h(u,a1),z0+a1)],t,None,(0,1,0))
    strip(lambda w:-min(w,hz),lambda w:min(w,hz),'panel',(.66,.70,.74),2)
    strip(lambda w:min(w,hz),lambda w:w,'panel',(.60,.65,.70));strip(lambda w:-w,lambda w:-min(w,hz),'panel',(.60,.65,.70))
    for s in(-1,1):
        for xa,xb in zip(X,X[1:]):    # тёмный остеклённый просвет под дугой
            ya,yb=max(RM_,arch(xa)-.6),max(RM_,arch(xb)-.6);la,lb=RM_+max(0,arch(xa)-4.4-RM_),RM_+max(0,arch(xb)-4.4-RM_)
            if ya-la>.3 or yb-lb>.3: face('fac_dark',[(x0+xa,la,z0+s*hz),(x0+xb,lb,z0+s*hz),(x0+xb,yb,z0+s*hz),(x0+xa,ya,z0+s*hz)],(.05,.07,.10),[(xa,la),(xb,lb),(xb,yb),(xa,ya)],(0,0,s))
        G=np.linspace(-L,L,33);zz=z0+s*(hz+.4);w=1.5;t=2.3
        for xa,xb in zip(G,G[1:]):
            A,B=arch(xa),arch(xb);q=lambda y0,y1,za,zb:None
            face('plain',[(x0+xa,A+1,zz-w),(x0+xb,B+1,zz-w),(x0+xb,B+1,zz+w),(x0+xa,A+1,zz+w)],WH,None,(0,1,0))
            for e in(-1,1): face('plain',[(x0+xa,A+1-t,zz+e*w),(x0+xb,B+1-t,zz+e*w),(x0+xb,B+1,zz+e*w),(x0+xa,A+1,zz+e*w)],WH,None,(0,0,e))
            face('plain',[(x0+xa,A+1-t,zz-w),(x0+xb,B+1-t,zz-w),(x0+xb,B+1-t,zz+w),(x0+xa,A+1-t,zz+w)],(.5,.52,.54),None,(0,-1,0))
        for e in(-1,1): box('granite',x0+e*L,0,zz,4,1.6,4.6,tint=(.6,.6,.6),col=True)
    # малая арена
    cx,cz,A,B=-1043.,1389.,35.,26.;Q=[E(k,1,cx,cz,A,B) for k in range(n)];ext('fac_nf',Q,0,7.5,(.42,.50,.58),None);ext('plain',[E(k,1.03,cx,cz,A,B) for k in range(n)],7.3,11,BL,None);R_=8
    for i in range(R_):
        r0,r1=1.04*(1-i/R_),1.04*(1-(i+1)/R_);y=lambda r:11+9*(1-(r/1.04)**2)
        for k in range(n): p=[E(k,r0,cx,cz,A,B),E(k+1,r0,cx,cz,A,B),E(k+1,r1,cx,cz,A,B),E(k,r1,cx,cz,A,B)];face('panel',[(p[0][0],y(r0),p[0][1]),(p[1][0],y(r0),p[1][1]),(p[2][0],y(r1),p[2][1]),(p[3][0],y(r1),p[3][1])],(.66,.70,.74) if k%4 else(.52,.56,.60),None,(0,1,0))
    ext('fac_nf',rect(-1006,1389,20,24),0,9,(.42,.50,.58));ext('plain',rect(-1006,1389,21,25),8.6,9.6,WH,'plain',(.6,.6,.6))
    # буквы на синем поясе и козырьки входов
    for i,ch in enumerate('ҚАР БАРЫСЫ'):
        if ch==' ': continue
        t=.62-.105*i+.32;p=E(t*n/6.28318,1.04);texts.put(ch,p[0],12.5,p[1],math.pi/2-t,3.1,.25,'plain',(.75,.55,.08))
    for t in(-.55,0,.55,1.57,-1.57): p=(x0+(a+2.4)*math.cos(t),z0+(b+2.4)*math.sin(t));box('plain',p[0],3.6,p[1],7,.35,4.4,ry=math.pi/2-t,tint=(.70,.52,.06));p=(x0+(a+.3)*math.cos(t),z0+(b+.3)*math.sin(t));box('dark',p[0],.1,p[1],5.4,3.3,.5,ry=math.pi/2-t)
# ——— большой стадион: серебристая чаша, сдвинутая крыша, поле и трибуны внутри ———
def stadium():
    area('city');x0,z0,a,b=-695.,1378.,49.,62.;n=72;TT=lambda k:k/n*6.28318;top=lambda t:25.5+6.0*math.sin(t)**2;SV=(.70,.73,.76);GATE=lambda k:min((k+n/8)%(n/4),n)  # для проходов
    gate=lambda k:any(((k-g+.5)%n)<1.0 or ((k-g-.5)%n)>n-1.01 for g in(0,n/4,n/2,3*n/4))
    prof=[(.925,5.4),(.965,8.5),(.992,12.5),(1.0,17),(.995,.86),(.975,1.0)]
    pt=lambda k,s,y:(x0+a*s*math.cos(TT(k)),y,z0+b*s*math.sin(TT(k)))
    Y=lambda y,k:y if y>2 else top(TT(k))*y
    for k in range(n):
        o=(math.cos(TT(k+.5)),0,math.sin(TT(k+.5)))
        for (s0,y0),(s1,y1) in zip(prof,prof[1:]):
            p=[pt(k,s0,Y(y0,k)),pt(k+1,s0,Y(y0,k+1)),pt(k+1,s1,Y(y1,k+1)),pt(k,s1,Y(y1,k))];g=.92+.10*((k*7+int(y0*3))%5)/5;face('steel',p,tuple(v*g for v in SV),None,o)
        # щели между листами: длинными рядами, как на фото
        for r in range(9):
            y=7.5+r*1.75;f=noise_(k*.16+r*.9,r*2.3)
            if f<.50+.02*r or y>top(TT(k))-5: continue
            s=float(np.interp(y,[5.4,8.5,12.5,17,24],[.925,.965,.992,1.0,.995]))+.006;s2=float(np.interp(y+.5,[5.4,8.5,12.5,17,24],[.925,.965,.992,1.0,.995]))+.006;face('fac_dark',[pt(k,s,y),pt(k+1,s,y),pt(k+1,s2,y+.5),pt(k,s2,y+.5)],(.05,.07,.09),None,o)
        # нижний стеклянный этаж
        if not gate(k): face('fac_nf',[pt(k,.90,0),pt(k+1,.90,0),pt(k+1,.90,5.5),pt(k,.90,5.5)],(.30,.36,.40),[(k*5,0),(k*5+5,0),(k*5+5,5.5),(k*5,5.5)],o)
        face('plain',[pt(k,.90,5.45),pt(k+1,.90,5.45),pt(k+1,.93,5.45),pt(k,.93,5.45)],(.4,.41,.42),None,(0,-1,0))
        if k%3==0: p=pt(k,.945,0);cyl('plain',p,(p[0],8,p[2]),.35,.35,7,(.55,.57,.60),caps=False)
        if not gate(k): m=pt(k+.5,.90,0);q0,q1=pt(k,.90,0),pt(k+1,.90,0);l=math.hypot(q1[0]-q0[0],q1[2]-q0[2]);solid(m[0],m[2],l/2+.1,.6,0,22,math.atan2(-(q1[2]-q0[2]),q1[0]-q0[0]))
        # крыша от кромки к проёму
    ox,oz=25.,38.;sq=lambda k,A,B,e=4.:(lambda t:(lambda r:(x0+r*math.cos(t),z0+r*math.sin(t)))((abs(math.cos(t)/A)**e+abs(math.sin(t)/B)**e)**(-1/e)))(TT(k))
    for k in range(n):
        o0,o1=pt(k,.975,top(TT(k))),pt(k+1,.975,top(TT(k+1)));i0,i1=sq(k,ox,oz),sq(k+1,ox,oz);c=(.72,.74,.75);m0=((o0[0]+i0[0])/2,(o0[1]+33)/2+1.6,(o0[2]+i0[1])/2);m1=((o1[0]+i1[0])/2,(o1[1]+33)/2+1.6,(o1[2]+i1[1])/2)
        face('panel',[o0,o1,m1,m0],c,None,(0,1,0));face('panel',[m0,m1,(i1[0],33,i1[1]),(i0[0],33,i0[1])],c,None,(0,1,0));face('dark',[o0,o1,m1,m0],(4,4,4.4),None,(0,-1,0));face('dark',[m0,m1,(i1[0],33,i1[1]),(i0[0],33,i0[1])],(4,4,4.4),None,(0,-1,0));face('steel',[(i0[0],30.6,i0[1]),(i1[0],30.6,i1[1]),(i1[0],33.2,i1[1]),(i0[0],33.2,i0[1])],(.34,.36,.38),None,(x0-i0[0],0,z0-i0[1]))
    # две раздвинутые створки со стеклянным торцом
    for s in(-1,1):
        N_=14;xa,xb=x0+s*11.5,x0+s*33.;V=lambda t:34.2+4.6*(1-t*t)
        for i in range(N_):
            t0,t1=-1+2*i/N_,-1+2*(i+1)/N_;zA,zB=z0+t0*41,z0+t1*41;face('panel',[(xa,V(t0),zA),(xb,V(t0)-2.2,zA),(xb,V(t1)-2.2,zB),(xa,V(t1),zB)],(.78,.80,.81) if i%2 else(.72,.74,.76),None,(0,1,0));face('dark',[(xa,V(t0)-.5,zA),(xb,V(t0)-2.7,zA),(xb,V(t1)-2.7,zB),(xa,V(t1)-.5,zB)],(4,4,4.4),None,(0,-1,0));face('fac_dark',[(xb,33,zA),(xb,33,zB),(xb,V(t1)-2.2,zB),(xb,V(t0)-2.2,zA)],(.10,.16,.24),None,(s,0,0));face('steel',[(xa,V(t0)-1.8,zA),(xa,V(t1)-1.8,zB),(xa,V(t1),zB),(xa,V(t0),zA)],(.5,.52,.54),None,(-s,0,0))
    for q in np.linspace(-34,34,7):   # фермы над полем
        tube('steel',[(x0-25,32,z0+q),(x0+25,32,z0+q)],.22,5,(.30,.32,.34));tube('steel',[(x0-25,29.6,z0+q),(x0+25,29.6,z0+q)],.18,5,(.30,.32,.34));Z=[(x0-25+k*5,29.6 if k%2 else 32,z0+q) for k in range(11)];tube('steel',Z,.10,4,(.30,.32,.34))
    # поле
    quad('cloth',(x0-19,.06,z0+31),(x0+19,.06,z0+31),(x0+19,.06,z0-31),(x0-19,.06,z0-31),tint=(.10,.26,.07),sub=10)
    for p,q in(((-17,-28),(17,-28)),((17,-28),(17,28)),((17,28),(-17,28)),((-17,28),(-17,-28)),((-17,0),(17,0)),((-9,-28),(-9,-20)),((9,-28),(9,-20)),((-9,-20),(9,-20)),((-9,28),(-9,20)),((9,28),(9,20)),((-9,20),(9,20))): l=math.hypot(q[0]-p[0],q[1]-p[1]);box('plain',x0+(p[0]+q[0])/2,.07,z0+(p[1]+q[1])/2,max(.16,abs(q[0]-p[0])),.02,max(.16,abs(q[1]-p[1])),tint=(.85,.85,.85))
    for s in(-1,1): tube('plain',[(x0-2.6,0,z0+s*28),(x0-2.6,2.4,z0+s*28),(x0+2.6,2.4,z0+s*28),(x0+2.6,0,z0+s*28)],.06,6,(.85,.85,.85))
    # трибуны: нижний ярус кругом, верхний по длинным сторонам; ряды синих и серых кресел
    In=lambda k:sq(k,21.5,34.,5.);Out=lambda k:(x0+a*.89*math.cos(TT(k)),z0+b*.89*math.sin(TT(k)));mix=lambda k,t:(In(k)[0]+(Out(k)[0]-In(k)[0])*t,In(k)[1]+(Out(k)[1]-In(k)[1])*t)
    for k in range(n):
        if gate(k):
            continue
        sec=(k//4)%3;up=abs(math.cos(TT(k+.5)))>.35;rows=9;c0=(-math.cos(TT(k+.5)),0,-math.sin(TT(k+.5)))
        def tier(t0,t1,y0,dy,R_):
            for r in range(R_):
                ta,tb=t0+(t1-t0)*r/R_,t0+(t1-t0)*(r+1)/R_;y=y0+dy*r;A,B,C,D=mix(k,ta),mix(k+1,ta),mix(k+1,tb),mix(k,tb);col=(.05,.15,.46) if (sec+r//3)%3 else(.46,.48,.50)
                face('plain',[(A[0],y,A[1]),(B[0],y,B[1]),(B[0],y+dy,B[1]),(A[0],y+dy,A[1])],col,None,c0);face('concrete',[(A[0],y+dy,A[1]),(B[0],y+dy,B[1]),(C[0],y+dy,C[1]),(D[0],y+dy,D[1])],(.5,.51,.52),None,(0,1,0))
        tier(0,.50,.9,.62,rows);p,q=mix(k,0),mix(k+1,0);face('plain',[(p[0],0,p[1]),(q[0],0,q[1]),(q[0],.95,q[1]),(p[0],.95,p[1])],(.75,.76,.77),None,c0)
        l=math.hypot(q[0]-p[0],q[1]-p[1]);ry=math.atan2(-(q[1]-p[1]),q[0]-p[0]);m0=mix(k+.5,.25);dp=math.hypot(mix(k+.5,.5)[0]-mix(k+.5,0)[0],mix(k+.5,.5)[1]-mix(k+.5,0)[1]);solid(m0[0],m0[1],l/2+.6,dp/2,0,2.6,ry)
        p,q=mix(k,.50),mix(k+1,.50);face('plain',[(p[0],6.4,p[1]),(q[0],6.4,q[1]),(q[0],10.2,q[1]),(p[0],10.2,p[1])],(.16,.18,.20),None,c0)
        if up: tier(.46,1.0,10.2,.82,10)
        else: p,q=mix(k,.5),mix(k+1,.5);r,s=mix(k,1),mix(k+1,1);face('concrete',[(p[0],10.2,p[1]),(q[0],10.2,q[1]),(s[0],10.2,s[1]),(r[0],10.2,r[1])],(.5,.51,.52),None,(0,1,0))
    for g in(0,n//4,n//2,3*n//4):    # проходы под трибунами
        for d in(-1,1): e=g+d*1.0;p,q=mix(e,0),(x0+a*.90*math.cos(TT(e)),z0+b*.90*math.sin(TT(e)));face('concrete',[(p[0],0,p[1]),(q[0],0,q[1]),(q[0],10,q[1]),(p[0],2.6,p[1])],(.5,.5,.5),None,(-d*-math.sin(TT(g)),0,-d*math.cos(TT(g))));c=((p[0]+q[0])/2,(p[1]+q[1])/2);l=math.hypot(q[0]-p[0],q[1]-p[1]);solid(c[0],c[1],l/2,.35,0,8,math.atan2(-(q[1]-p[1]),q[0]-p[0]))
    # табло, следы лагеря на поле
    box('dark',x0,15,z0-46,12,6,.6);box('plain',x0,14.6,z0-46.4,13,7,.5,tint=(.2,.21,.22))
    for x,z,r,c in((-8,-12,.3,(.42,.40,.30)),(-3,-15,1.1,(.25,.32,.24)),(6,-10,2.,(.40,.30,.18)),(9,8,.7,(.42,.40,.30)),(-10,9,.2,(.25,.32,.24)),(-4,13,1.4,(.42,.40,.30))): tent(x0+x,z0+z,4.2,4.2,.06,c,1.8,1.2,r)
    fire(x0+1,.08,z0-6,1.2,'barrel');barrel(x0+1,z0-6,.06);[crate(x0+rr(-14,14),z0+rr(-20,20),rr(.5,.9),rr(0,3),.06) for _ in range(14)]
def noise_(x,y): from kit import noise; return float(noise(x,y,1.))
# ——— пристройки медицинских центров: портики, лестницы, сухие фонтаны, ограда. Имён нет, только назначение ———
MED={972:('fac_md',(.82,.80,.75),(.045,.20,.50),18.5),2167:('fac_rb',(.74,.68,.55),None,10.5),6142:('fac_on',(.76,.66,.45),None,17.5),1430:('fac_nf',(.62,.68,.72),None,22.),4444:('fac_nf',(.62,.68,.72),None,22.),6362:('fac_md',(.82,.80,.77),(.045,.16,.36),14.5),2159:('fac_rb',(.76,.74,.67),None,14.),8017:('fac_md',(.78,.79,.79),None,15.)}
def medyards():
    area('city')
    def portico(x,z,ux,uz,w,H,h0,word,gl=(.16,.30,.28),cols=4,slab=1.6,tw=1.1):
        """крыльцо: терраса на h0, витраж, колонны, широкая плита сверху, надпись"""
        ry=math.atan2(ux,uz);at=lambda s,o:(x+ux*o+uz*s,z+uz*o-ux*s);c=at(0,3);box('granite',c[0],0,c[1],w+3,h0,7,ry=ry,tint=(.60,.40,.34),skip='y-');solid(c[0],c[1],(w+3)/2,3.5,0,h0,ry)
        c=at(0,.6);box('fac_md' if 0 else 'fac_lc',c[0],h0,c[1],w-.8,H,1.0,ry=ry,tint=gl)
        for k in range(cols): c=at(-w/2+w*k/(cols-1),4.6);box('plain',c[0],h0,c[1],.9,H,.9,ry=ry,tint=WS,col=True)
        c=at(0,3.1);box('plain',c[0],h0+H,c[1],w+3.4,slab,6.6,ry=ry,tint=WS);c=at(0,6.44);texts.put(word,c[0],h0+H+slab/2,c[1],ry,tw,.12,'plain',(.42,.08,.06));n=max(4,int(h0/.16));c=at(0,6.5);steps(c[0],c[1],ux,uz,w*.8,n,h0,(.56,.44,.40))
        for s in(-1,1):
            c=at(s*(w*.4+.4),6.5+n*.21);box('granite',c[0],0,c[1],.6,h0*.75,n*.42,ry=ry,tint=(.60,.40,.34));solid(c[0],c[1],.3,n*.21,0,h0,ry);p,q=at(s*(w*.4-.2),6.5),at(s*(w*.4-.2),6.5+n*.42);tube('steel',[(p[0],h0+.95,p[1]),(q[0],.95,q[1])],.035,5,(.7,.72,.74))
            c=at(s*1.3,1.15);box('dark',c[0],h0,c[1],1.5,2.7,.1,ry=ry)
    def fount(x,z,r): lathe('granite',[(r,0),(r,.8),(r-.4,.8),(r-.4,.45),(0,.5)],x,0,z,28,(.50,.50,.51));lathe('ice',[(r-.4,.5),(0,.52)],x,0,z,20,(.62,.86,.95));lathe('granite',[(1.0,.45),(.5,1.2),(.35,2.0),(1.3,2.5),(1.35,2.7),(.25,2.8),(.22,3.7),(.7,4.0),(0,4.1)],x,0,z,18,(.74,.62,.52));solid(x,z,r*.8,r*.8,0,.9)
    g=pol(972);c=g.centroid;x=g.intersection(sbox(-2000,c.y-1,0,c.y+1)).bounds[0];portico(x,c.y,-1,0,17,8.5,2.4,'ЖҮРЕК ОРТАЛЫҒЫ',tw=1.3);fence(-884,c.y-38,-884,c.y+38,((31,45),))
    g=pol(6362);c=g.centroid;x=g.intersection(sbox(-2000,c.y-1,0,c.y+1)).bounds[0];portico(x,c.y,-1,0,16,7.2,1.8,'АНА МЕН БАЛА',tw=1.3);fount(x-17,c.y,4.6)
    g=pol(2159);c=g.centroid;x=g.intersection(sbox(-2000,c.y-1,0,c.y+1)).bounds[0];portico(x,c.y,-1,0,12,5.2,1.3,'НЕЙРОХИРУРГИЯ',(.22,.26,.26),2,3.2,1.1);fence(-882,c.y-34,-882,c.y+34,((28,40),))
    g=pol(2167);c=g.centroid;x=g.intersection(sbox(-2000,c.y-1,0,c.y+1)).bounds[0];y=c.y
    P=[(x+.5,y-7),(x-4,y-7),(x-7.5,y-3),(x-7.5,y+3),(x-4,y+7),(x+.5,y+7)];ext('plain',P,3.6,7.4,(.23,.12,.10),None);ext('plain',grow(orient(P),.2),7.2,7.8,(.36,.16,.11),'plain',(.5,.48,.44));poly('plain',orient(P),3.6,False,(.4,.36,.3));[box('granite',px,0,pz,.9,3.6,.9,tint=(.45,.30,.25),col=True) for px,pz in((x-6.8,y-2.6),(x-6.8,y+2.6),(x-3.8,y-6.2),(x-3.8,y+6.2))];box('fac_lc',x-.1,0,y,.5,3.5,11,tint=(.2,.34,.32));box('fac_lc',x-7.6,5,y,.2,1.5,3.8,tint=(.2,.34,.32));texts.put('БАЛАЛАРДЫ ОҢАЛТУ',x-.35,9.1,y,-math.pi/2,1.05,.12,'plain',(.55,.10,.05))
    g=pol(6142);c=g.centroid;b=g.intersection(sbox(c.x-1,-900,c.x+1,2000)).bounds;x,z=c.x,b[3];lathe('fac_lz',[(9,0),(9,18.6)],x,0,z-3,36,(.44,.52,.62));lathe('plain',[(9.4,18.2),(9.4,20.4),(8.6,20.5),(0,21.2)],x,0,z-3,36,(.30,.075,.055))
    for k in range(9): a=.35+k*.306;cyl('plain',(x+9.1*math.cos(a),0,z-3+9.1*math.sin(a)),(x+9.1*math.cos(a),18.4,z-3+9.1*math.sin(a)),.14,.14,4,WS,caps=False)
    for i in range(7): X=x-9+i*3;tube('steel',[(X,0,z+12),(X,4.6,z+12),(X,5.6,z+5)],.16,6,(.55,.57,.6));solid(X,z+12,.2,.2,0,4)
    quad('panel',(x-10.5,4.7,z+13.2),(x+10.5,4.7,z+13.2),(x+10.5,5.9,z+4),(x-10.5,5.9,z+4),tint=(.55,.58,.62));quad('panel',(x-10.5,5.7,z+4),(x+10.5,5.7,z+4),(x+10.5,4.5,z+13.2),(x-10.5,4.5,z+13.2),tint=(.35,.37,.4));texts.put('ОНКОЛОГИЯ ОРТАЛЫҒЫ',x,22.2,z+2,0,1.5,.2,'plain',(.75,.76,.76))
def med(b,P,h,ok,cl,own,RL):
    """корпуса медицинских центров"""
    m,t,rf,_=MED[b['i']];bw,cn=RL.bwall,RL.cornice;YS=RL.YS;i=b['i'];MR=(.30,.075,.055)
    if i in(1430,4444):
        bw(m,P,0,h,t,18,ok,YS);cn(P,h-.2,.5,.12,(.10,.11,.12),ok);RL.rooft(P,h+.3,(.42,.42,.43),cl);area('d');L=0;r=random.Random(i)
        for q in range(len(P)):
            a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=float(np.linalg.norm(c-a))
            if l<3: continue
            u=(c-a)/l;n=np.array([-u[1],u[0]]);ry=math.atan2(-u[1],u[0]);s=.4
            while s<l-.3:
                e=a+u*s+n*.2;w=r.choice((.28,.28,.5,.95))
                if ok(e): box('plain',e[0],1.2,e[1],w,h-1.0,.42,ry=ry,tint=(.84,.85,.85),skip='y-z-')
                s+=r.choice((1.3,1.7,2.4,3.1))
            if l>20:
                for e in(.3,.7): RL.entrance(P,q,b,(.12,.14,.15)) if e<.5 and ok((a+c)/2) else None
        return
    bw('fac_kmgb' if i!=2167 else m,P,0,2.0,(.50,.36,.31),14,ok);bw(m,P,2.0,h,t,20,ok,YS)
    if m=='fac_on':
        for y in np.arange(5.6,h-2,3.9): cn(P,y,.95,.08,(.46,.33,.27),ok)
        cn(P,h-2.0,2.2,.14,MR,ok)
    elif m=='fac_rb': cn(P,h-.35,.7,.12,(.34,.15,.11) if i==2167 else(.62,.60,.55),ok);cn(P,1.7,.35,.1,(.34,.15,.11),ok)
    else: cn(P,h-.5,1.1,1.1,WS,ok)
    RL.rooft(P,h+(.6 if m!='fac_on' else .2),(.46,.46,.46),cl);area('d')
    if rf:
        g=b['g'].buffer(-2.2,join_style=2)
        for q in(g.geoms if hasattr(g,'geoms') else[g]):
            if q.area>25: Q=ring_(q);bw('metal',Q,h+.6,h+2.3,rf,60,ok);RL.rooft(Q,h+2.3,rf,cl,'metal')
    for q in range(len(P)):
        a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=float(np.linalg.norm(c-a))
        if l<7: continue
        u=(c-a)/l;n=np.array([-u[1],u[0]]);ry=math.atan2(-u[1],u[0])
        for k in range(max(1,round(l/9))):
            s=l*(k+.5)/max(1,round(l/9));e=a+u*s
            if not ok(e): continue
            if m=='fac_md': f=e+n*.12;box('fac_lc',f[0],3.0,f[1],1.7,h-6.2,.3,ry=ry,tint=(.14,.27,.25),skip='z-');[box('plain',e[0]+u[0]*d+n[0]*.14,2.2,e[1]+u[1]*d+n[1]*.14,.75,h-3.2,.34,ry=ry,tint=WS,skip='z-') for d in(-1.35,1.35)]
            elif m=='fac_rb' and k%2==0: f=e+n*.1;box('plain',f[0],1.8,f[1],2.0,h-2.2,.24,ry=ry,tint=(.27,.15,.12),skip='z-');f=e+n*.16;box('fac_lc',f[0],3,f[1],1.3,h-5,.24,ry=ry,tint=(.16,.30,.28),skip='z-')
        if l>14 and ok((a+c)/2): RL.entrance(P,q,b,(.72,.72,.70))
# ——— стеклянный квартал: торцы домов целиком из стекла, боковые стены светлые, офисные башни сплошь стеклянные ———
GQT={4091:118.,4090:88.,3180:84.,4297:84.};GQB=3182;GQA={2562,2563,2564,2565,2566,2568,3184,3185,3646}
def gq(b,P,h,ok,cl,own,RL):
    bw,cn=RL.bwall,RL.cornice;i=b['i'];LG=(.72,.72,.70);DG=(.11,.12,.13);area('n')
    def edges():
        for q in range(len(P)):
            a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=float(np.linalg.norm(c-a))
            if l>1.5: u=(c-a)/l;yield q,a,c,l,u,np.array([-u[1],u[0]]),math.atan2(-u[1],u[0])
    if i in GQA:
        cn(P,h-.1,1.5,.25,DG,ok);RL.rooft(P,h+1.4,(.42,.42,.43),cl)
        for q,a,c,l,u,n,ry in edges():
            E=[tuple(a),tuple(c)];gl=abs(n[1])>.7;bw_=lambda m,y0,y1,t:[quad(m,(a[0]+(c[0]-a[0])*k/K,y0,a[1]+(c[1]-a[1])*k/K),(a[0]+(c[0]-a[0])*(k+1)/K,y0,a[1]+(c[1]-a[1])*(k+1)/K),(a[0]+(c[0]-a[0])*(k+1)/K,y1,a[1]+(c[1]-a[1])*(k+1)/K),(a[0]+(c[0]-a[0])*k/K,y1,a[1]+(c[1]-a[1])*k/K),tint=t,uv=[(l*k/K,y0),(l*(k+1)/K,y0),(l*(k+1)/K,y1),(l*k/K,y1)]) for K in[max(1,int(l//9))] for k in range(K) if ok(a+(c-a)*(k+.5)/K)]
            bw_('fac_dark',0,4.6,(.16,.20,.22));bw_('fac_gq' if gl else'fac_gs',4.6,h,(.66,.70,.72) if gl else LG);m=(a+c)/2;area('d')
            if gl and ok(m):
                for s in(-1,1): e=m+u*s*(l/2-.45)+n*.18;box('plain',e[0],4.4,e[1],.95,h-4.2,.5,ry=ry,tint=LG)
                e=m+n*.18;box('plain',e[0],h-1.6,e[1],l,1.7,.5,ry=ry,tint=LG)
                for s in((.5,) if l<16 else(.33,.67)): e=a+u*l*s+n*.1;box('plain',e[0],4.6,e[1],.22,h-6,.3,ry=ry,tint=(.45,.47,.48))
            if l>9 and ok(m): RL.entrance(P,q,b,(.16,.17,.18))
            area('n')
        if own: c_=b['g'].centroid;area('d');box('fac_dark',c_.x,h+1.4,c_.y,6,3,5,tint=(.2,.22,.23))
        return
    gold=i==GQB;m='fac_lc';t=(.50,.60,.66) if not gold else(.40,.50,.56);bw('fac_dark',P,0,6.2,(.14,.20,.24),14,ok);cn(P,6.,.4,.2,DG,ok);bw(m,P,6.2,h,t,20,ok,RL.YS);RL.rooft(P,h-.4,(.42,.42,.43),cl);cn(P,h-.1,.5,.12,(.62,.66,.68),ok);area('d')
    for q,a,c,l,u,n,ry in edges():
        K=max(2,int(round(l/(1.25 if gold else 2.0))))
        for k in range(K+1):
            e=a+u*l*k/K+n*.28
            if not ok(e): continue
            if gold:
                s=k/K;y0,y1=6.8,h+.5
                if abs(n[0])>.7: y1=min(h,h*(.42+.45*(1-math.sqrt(max(0,1-(s-1)**2)) if n[0]<0 else abs(s-.5)))+8);y0=9+(4*s if n[0]<0 else 0)
                elif k%2 and k%5: continue
                box('goldt',e[0],y0,e[1],.20,max(1,y1-y0),.55,ry=ry,tint=(.60,.45,.17),skip='y-z-')
            else: box('plain',e[0],6.4,e[1],.16,h-2.4,.42,ry=ry,tint=(.74,.78,.80),skip='y-z-')
        if not gold and ok((a+c)/2):       # стеклянный гребень над крышей
            e=(a+c)/2+n*.1;box('steel',e[0],h+3.6,e[1],l+.4,.25,.25,ry=ry,tint=(.72,.75,.77));box('steel',e[0],h+1.8,e[1],l+.4,.12,.15,ry=ry,tint=(.72,.75,.77))
        if l>8 and ok((a+c)/2): RL.entrance(P,q,b,(.62,.64,.64))
    if own: c_=b['g'].centroid;box('fac_dark',c_.x,h-.4,c_.y,9,4,7,tint=(.2,.22,.23));[cyl('steel',(c_.x+e,h+3,c_.y),(c_.x+e,h+9,c_.y),.08,.04,4,(.4,.4,.4)) for e in(-2,0,3)]
    if gold and own:            # белый козырёк-крыло на наклонной ноге
        x0_,z1_=min(p[0] for p in P),max(p[1] for p in P);cx=np.mean([p[0] for p in P]);Q=[(cx-8,z1_-.5),(cx+7,z1_-.5),(cx+8.5,z1_+5),(cx+6.5,z1_+8.6),(cx-5,z1_+8.6),(cx-8.6,z1_+4)];ext('plain',Q,6.6,7.8,(.80,.80,.78),'plain',(.7,.7,.7));poly('plain',orient(Q),6.6,False,(.6,.6,.6));cyl('plain',(cx+5,0,z1_+6.8),(cx+4,6.7,z1_+5.4),.55,1.2,10,(.80,.80,.78));solid(cx+5,z1_+6.5,.8,.8,0,6)
# ——— ночной клуб у отеля и деловые корпуса вместо высоток ———
def club():
    area('city');g=pol(5187).simplify(.6);P=ring_(g);x0,z0,x1,z1=g.bounds;cx=(x0+x1)/2;ext('fac_dark',P,0,3.6,(.05,.06,.08),None);ext('panel',grow(P,.25),3.6,9.6,(.70,.78,.84),None);ext('plain',grow(P,.5),9.4,10.2,(.82,.86,.88),'plain',(.6,.6,.6));z=z0-.5
    for i in range(9): h=rr(1.2,5);X=x0+2+(x1-x0-4)*i/8;lathe('ice',[(.9,3.8),(.7,3.8+h*.5),(.02,3.8+h)],X,0,z+.1,5,(.55,.82,.98),flat=True)
    texts.put('ҚЫС',cx,7.0,z-.35,math.pi,3.4,.35,'plain',(.12,.42,.62));box('plain',cx,3.3,z-2.2,9,.4,4.4,tint=(.82,.86,.88));[box('steel',cx+s*4.2,0,z-4,.25,3.3,.25,tint=(.7,.72,.74),col=True) for s in(-1,1)];box('dark',cx,.1,z+.3,3.6,3.0,.4)
    for s in(-1,1): tube('cloth',[(cx+s*2.4,1.,z-1),(cx+s*2.4,.8,z-3),(cx+s*2.4,1.,z-5)],.04,5,(.45,.05,.05));[cyl('goldt',(cx+s*2.4,0,z-q),(cx+s*2.4,1.0,z-q),.04,.04,6,(.7,.5,.2)) for q in(1,3,5)]
# ——— библиотека у архива: тёмный цоколь, большая лестница, вогнутый портал, золотой орнамент ———
def library():
    area('city');X=-93.5;Z0,Z1=72.5,128.5;ZC=(Z0+Z1)/2;XB=-116.;Y0=3.6;TL=(.86,.82,.74);TD=(.74,.70,.63);GR=(.40,.40,.43);BK=(.030,.031,.036);GD=(.70,.50,.16);GLT=(.085,.095,.115)
    D=X-XB;xc=(X+XB)/2
    box('concrete',xc+.6,0,ZC,D+2.6,Y0,Z1-Z0+3.,tint=GR,sub=1.2);solid(xc+.6,ZC,(D+2.6)/2,(Z1-Z0+3.)/2,0,Y0)
    for s in(-1,1):
        for k in range(5): z=ZC+s*(17.2+k*2.7);box('dark',X+1.92,1.35,z,.06,1.0,.8);box('granite',X+1.95,1.25,z,.10,.10,1.0,tint=(.23,.23,.25))
    # утопленные нижние этажи сплошь из стекла, над ними консоль верхних этажей
    box('fac_lc',xc-.6,Y0,ZC,D-4.6,7.7,Z1-Z0-6.,tint=GLT);box('plain',xc-.5,Y0+3.5,ZC,D-4.2,.62,Z1-Z0-5.4,tint=TL)
    box('panel',xc,Y0+7.5,ZC,D,8.7,Z1-Z0,tint=TL);solid(xc,ZC,D/2-2,(Z1-Z0)/2-3,Y0,Y0+17)
    yT=Y0+16.2
    bay=[-25.2,-18.6,-12.3];W=[(-21.9,5.0),(-15.5,4.6)]
    def orn(x,z,y,h,nx=1,al='z'):   # чёрная плита с золотыми завитками
        if al=='z': box('plain',x+nx*.12,y,z,.26,h,.98,tint=BK);P=lambda a,b:(x+nx*.29,y+b,z+a)
        else: box('plain',x,y,z+nx*.12,.98,h,.26,tint=BK);P=lambda a,b:(x+a,y+b,z+nx*.29)
        n=max(1,int(round(h/1.25)));q=h/n
        for i in range(n):
            c=q*(i+.5)
            for s in(-1,1):
                tube('goldt',[P(s*(.04+.26*math.sin(t*3.05)*(1-.12*t)),c-q*.44+q*.88*t) for t in np.linspace(0,1,9)],.034,4,GD)
                tube('goldt',[P(s*(.15+.09*math.cos(t)),c+.10*math.sin(t)) for t in np.linspace(0,5.2,8)],.024,4,GD)
            sphere('goldt',*P(0,c),.055,6,4,GD)
    def win(x,z,y,w,h,nx=1):
        box('fac_lc',x+nx*.02,y,z,.14,h,w,tint=GLT);
        for t in(-.5,-.17,.17,.5): box('plain',x+nx*.10,y,z+t*w,.10,h,.09,tint=BK)
        for t in(0,.32,1): box('plain',x+nx*.10,y+t*h-.04,z,.10,.09,w+.1,tint=BK)
    def sq(x,z,y,nx=1):             # верхние квадратные окна в белой раме, стекло пирамидкой внутрь
        for a,b,w,h in((0,-.95,2.1,.26),(0,.95,2.1,.26),(-.95,0,.26,2.1),(.95,0,.26,2.1)): box('plain',x+nx*.12,y+b-h/2,z+a,.30,h,w,tint=(.83,.82,.78))
        box('plain',x+nx*.02,y-.86,z,.10,1.72,1.72,tint=BK);R_=RN.random();box('carglass' if R_>.25 else'dark',x+nx*.09,y-.42,z,.06,.84,.84,tint=(.12,.16,.22))
        for a in(-1,1):
            for b in(-1,1): tube('plain',[(x+nx*.09,y+b*.42,z+a*.42),(x+nx*.14,y+b*.84,z+a*.84)],.035,4,(.16,.17,.19))
    for s in(-1,1):
        for z in bay: box('panel',X-.55,Y0,ZC+s*z,.95,7.6,.95,tint=TL);solid(X-.55,ZC+s*z,.48,.48,Y0,Y0+7.6);orn(X,ZC+s*z,Y0+7.7,4.5)
        for z,w in W: win(X,ZC+s*z,Y0+8.1,w,3.6);[sq(X,ZC+s*(z+d),Y0+14.2) for d in(-1.45,1.45)];orn(X,ZC+s*(z+(3.1 if z<-18 else 3.0)),Y0+13.2,2.0) if 0 else None
        for z in bay: orn(X,ZC+s*z,Y0+13.1,2.1)
        box('panel',X-.9,Y0,ZC+s*17.15,1.9,7.6,1.9,tint=TL);box('fac_lc',X+.1,Y0+.6,ZC+s*17.15,.12,11.4,1.0,tint=GLT)
        zz=ZC+s*(Z1-Z0)/2                                   # торцы
        for x in(X-4.2,X-10.4,X-16.6): box('fac_lc',x,Y0+8.1,zz+s*.02,4.4,3.6,.14,tint=GLT);box('plain',x,Y0+9.3,zz+s*.08,4.4,.09,.10,tint=BK);orn(x-3.1,zz,Y0+7.7,4.5,s,'x')
        for x in(X-2.6,X-6,X-9.4,X-12.8,X-16.2,X-19.6): box('plain',x,Y0+13.1,zz+s*.10,2.1,2.1,.24,tint=(.83,.82,.78));box('carglass',x,Y0+13.4,zz+s*.2,1.5,1.5,.1,tint=(.12,.16,.22))
        for x in(X-.55,X-11.,X-21.5): box('panel',x,Y0,zz-s*.55,.95,7.6,.95,tint=TL);solid(x,zz-s*.55,.48,.48,Y0,Y0+7.6)
    # задняя сторона проще: лента окон
    for k in range(7): z=Z0+4+k*8.; box('fac_lc',XB-.02,Y0+8.1,z,.14,3.6,5.4,tint=GLT);[box('carglass',XB-.06,Y0+13.4,z+d,.1,1.5,1.5,tint=(.12,.16,.22)) for d in(-1.6,1.6)]
    # карниз раструбом
    for i,(y,o) in enumerate(((0,.15),(.35,.45),(.75,.85),(1.2,1.35))): box('plain',xc,yT+y,ZC,D+2*o,.42 if i<3 else .34,Z1-Z0+2*o,tint=(.86-.02*(i%2),.85-.02*(i%2),.80-.02*(i%2)))
    box('snow',xc,yT+1.54,ZC,D+2.2,.10,Z1-Z0+2.2,tint=(.62,.62,.61))
    for x,z,w,h,d in((xc-3,ZC-17,8,2.6,6),(xc-3,ZC+15,8,2.6,7),(xc-6,ZC,5,1.8,5)): box('panel',x,yT+1.5,z,w,h,d,tint=TD);box('snow',x,yT+1.5+h,z,w+.1,.1,d+.1,tint=(.62,.62,.61))
    cyl('steel',(X-1.,yT+1.5,ZC),(X-1.,yT+9,ZC),.09,.05,8,(.62,.64,.66))          # голый флагшток
    # портал: вогнутая стена, ступенчатый проём, две тёмные колонны
    HP=yT+1.9;f=lambda s:X+.9+2.5*(s/8.2)**2;n=16;S=np.linspace(-8.2,8.2,n+1)
    for a,b in zip(S,S[1:]):
        m=(a+b)/2;am=abs(m);y0=Y0+(9.2 if am<4.1 else 6.6 if am<5.2 else 0 if am<6.7 else 4.6);l=math.hypot(b-a,f(b)-f(a));ry=math.atan2(-(f(b)-f(a)),b-a);xm=(f(a)+f(b))/2-1.1
        box('panel',xm,y0,ZC+m,2.2,HP-y0,l*1.02+.10,ry=-ry,tint=TL);box('plain',xm+.05,HP,ZC+m,2.6,.34,l+.12,ry=-ry,tint=(.86,.85,.80))
        for dy in(Y0+10.3,Y0+13.1): box('plain',(f(a)+f(b))/2+.02,dy,ZC+m,.08,.10,l+.1,ry=-ry,tint=(.48,.45,.40))
        if y0<Y0+1: solid(xm,ZC+m,1.1,l/2,Y0,HP)
    for s in(-1,1): orn(f(7.75)-.05,ZC+s*7.75,Y0+5.2,10.8);box('granite',X+.55,Y0,ZC+s*3.0,.95,9.2,.95,tint=GR);solid(X+.55,ZC+s*3.,.48,.48,Y0,Y0+9)
    box('plain',X+.5,Y0+8.7,ZC,1.2,.7,8.2,tint=(.12,.12,.13));box('fac_lc',X-.9,Y0,ZC,.2,9.2,10.4,tint=GLT);solid(X-.9,ZC,.2,5.3,Y0,Y0+9)
    for k in(-1.05,1.05): box('steel',X-.72,Y0+.05,ZC+k,.10,2.7,1.9,tint=(.20,.21,.23));box('dark',X-.66,Y0+.45,ZC+k,.04,2.0,1.5);box('goldt',X-.60,Y0+1.1,ZC+k*.25,.07,.9,.06,tint=GD)
    for k,(y,z,a) in enumerate(((1.0,-1.1,.35),(1.6,1.0,-.25),(.75,1.2,.12))): box('wood',X-.55,Y0+y,ZC+z,.06,.24,2.3,rx=a,tint=(.40,.31,.22))
    # золотой круг с раскрытой книгой вместо герба
    xe=f(0)+.10;cyl('goldt',(xe-.2,Y0+15.0,ZC),(xe+.12,Y0+15.0,ZC),1.55,1.55,28,GD);cyl('plain',(xe,Y0+15.0,ZC),(xe+.16,Y0+15.0,ZC),1.30,1.30,28,(.10,.20,.26))
    for s in(-1,1): [box('goldt',xe+.22,Y0+14.45+.14*q,ZC+s*(.46+.02*q),.10,.10,.84,rx=s*(-.20+.05*q),tint=GD) for q in range(6)]
    for q in range(9): t=math.pi*(.12+.76*q/8);tube('goldt',[(xe+.2,Y0+15.42+.18*math.sin(t),ZC+.25*math.cos(t)),(xe+.2,Y0+15.42+.68*math.sin(t),ZC+.95*math.cos(t))],.035,4,GD)
    texts.put('КІТАПХАНА',xe+.02,Y0+11.6,ZC,math.pi/2,1.15,.16,'goldt',GD);
    # лестница: книзу шире, перила в четыре ряда
    N=12;st=1.02
    for i in range(N):
        y=Y0*(1-i/N);x=X+3.4+st*(i+.5);w=27+i*1.1;box('concrete',x,0,ZC,st,y,w,tint=(.62,.62,.64) if i%2 else(.54,.54,.56),skip='y-');solid(x,ZC,st/2,w/2,0,y)
    box('concrete',X+2.6,0,ZC,2.4,Y0,27,tint=(.60,.60,.62));solid(X+2.6,ZC,1.2,13.5,0,Y0)
    for i in range(5): z=ZC-11+i*5.5+rr(-1,1);k=rr(2,9);box('snow',X+3.4+st*k,Y0*(1-int(k)/N)-.02,z,st*.9,.10,rr(1.5,4),tint=(.60,.60,.60))
    for z0,z1 in((-13.2,-18.6),(-4.4,-6.2),(4.4,6.2),(13.2,18.6)):
        P=lambda t,h:(X+3.6+st*N*t,Y0*(1-t)+h,ZC+z0+(z1-z0)*t)
        for h in(.95,.55): tube('steel',[P(0,h),P(1,h)],.035,6,(.62,.64,.66))
        for t in np.linspace(0,1,7): a=P(t,0);b=P(t,.95);tube('steel',[a,b],.03,5,(.62,.64,.66))
    # на площадке жгли книги, пока кто-то не написал «нельзя»
    bx,bz=X+2.4,ZC+9.6;cyl('rust',(bx,Y0,bz),(bx,Y0+.9,bz),.33,.33,14,(.34,.25,.20));solid(bx,bz,.33,.33,Y0,Y0+1);fire(bx,Y0+.9,bz,.55) if 'fire' in globals() else light(bx,Y0+1.4,bz,(1,.5,.18),90,.2)
    for i in range(46):
        q=i<26;x,z=(bx+rr(-.9,1.),bz+1.1+rr(0,1.5)) if q else(X+3.4+rr(0,11),ZC+rr(-12,12));k=0 if q else max(0,int((x-X-3.4)/st)+1);y=Y0*(1-k/N) if not q else Y0+rr(0,.30);box('cloth',x,y,z,.24,.05,.17,ry=rr(0,6.3),tint=RN.choice(((.34,.09,.07),(.08,.17,.28),(.30,.24,.12),(.10,.22,.13),(.50,.47,.40))));box('plaster',x,y+.012,z,.22,.026,.18,ry=0,tint=(.70,.67,.58)) if q and i%3==0 else None
    box('wood',X+4.0,Y0+.35,ZC+7.5,.05,.62,1.9,ry=.1,tint=(.50,.40,.28));box('wood',X+4.0,Y0-.1,ZC+7.5,.08,.6,.08,tint=(.4,.3,.2));texts.put('КІТАП ЖАҚПА',X+4.03,Y0+.72,ZC+7.5,math.pi/2+.1,.20,.015,'plain',(.55,.06,.04));texts.put('КНИГИ НЕ ЖЕЧЬ',X+4.03,Y0+.45,ZC+7.5,math.pi/2+.1,.18,.015,'plain',(.12,.10,.09))
    for s in(-1,1): light(X+6,5.2,ZC+s*8.,(1,.78,.52),70,.2,0,.6)
