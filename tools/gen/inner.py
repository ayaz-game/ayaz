# Помещения: переход, кафе, аптека, подъезд, квартира, архив, вестибюль, шар, станции ЛРТ, поезд, лифт
from kit import *
import city
WARM=(1,.55,.25);COLDL=(.80,.92,1);RED=(1,.08,.05);WHT=(1,.93,.82)
def tubelamp(x,y,z,L=1.2,ax=0,c=COLDL,W=26,g=1,on=True):
    w,d=(L,.12) if ax==0 else(.12,L);box('steel',x,y,z,w+.08,.05,d+.08,tint=(.5,.5,.5));m=('emitp' if g else'emit') if on else'plain'
    quad(m,(x-w/2,y-.005,z-d/2),(x+w/2,y-.005,z-d/2),(x+w/2,y-.005,z+d/2),(x-w/2,y-.005,z+d/2),tint=c if on else(.2,.2,.2))
    if on: light(x,y-.12,z,c,W,.2,g,.9)
def redlamp(x,y,z,W=9,g=0): sphere('emit',x,y,z,.07,8,6,tint=RED);light(x,y-.05,z,RED,W,.1,g,.8)
def papers(x0,x1,z0,z1,y,n):
    for i in range(n): floorsign('paper',rr(x0,x1),y+.002+i*.0004,rr(z0,z1),rr(0,6.28),.21,.29)
def shopshelf(x,z,ry,w,y,h=2.1,fill=.5,cols=((.5,.1,.08),(.1,.25,.4),(.6,.5,.2),(.2,.35,.2),(.7,.7,.66))):
    M=R(0,ry,0);p=lambda a,b,c:M@np.array([a,b,c],float)+[x,y,z];q=p(0,0,-.18);box('metal',q[0],y,q[2],w,h,.03,ry=ry,tint=(.7,.7,.72))
    for s in(-1,1): q=p(s*w/2,0,0);box('metal',q[0],y,q[2],.04,h,.4,ry=ry,tint=(.6,.6,.62))
    for k in range(5):
        yy=.12+k*(h-.2)/5;q=p(0,yy,0);box('metal',q[0],y+yy,q[2],w,.03,.4,ry=ry,tint=(.75,.75,.77));a=-w/2+.1
        while a<w/2-.12:
            bw=rr(.07,.16)
            if RN.random()<fill: q=p(a+bw/2,0,rr(-.05,.06));hh=rr(.1,.3);c=RN.choice(cols);box('plain',q[0],y+yy+.03,q[2],bw*.9,hh,rr(.06,.14),ry=ry+rr(-.3,.3),tint=tj(c,.7,1.1))
            a+=bw+rr(0,.05)
    solid(x,z,w/2,.22,y,y+h,ry)
def under():
    area('under');y=-4.5;x0,x1,z0,z1=-72,-42,8,16;c=-1.5
    slab('terrazzo',x0,z0,x1,z1,y,.3,(.75,.78,.82),sub=1.5);slab('concrete',x0,z0,x1,z1,c+.3,.3,(.75,.75,.75),sub=1.5,col=False)
    wallx('tile',x0,x1,z0-.1,y,c,.2,ops=[(-58.6,-57.4,y,y+2.1)],tint=(.9,.95,1),sub=1.5);wallx('tile',x0,x1,z1+.1,y,c,.2,tint=(.9,.95,1),sub=1.5)
    for x,s in((x0,-1),(x1,1)):
        for a,b in((z0,10),(14,z1)): wallz('tile',a,b,x+.1*s,y,c,.2,tint=(.9,.95,1),sub=1)
        wallz('concrete',10,14,x+.1*s,c-.35,.2,.2,tint=(.8,.8,.8),sub=1,col=False)
    for z,s in((10,-1),(14,1)):
        for a,b in((-42,-31.6),(-82.4,-72)): wallx('tile',a,b,z+.1*s,y-.1,.0,.2,tint=(.9,.95,1),sub=1.2)
        for a,b,ya,yb in((-41.6,-32.2,y+.9,.9),(-81.8,-72.4,.9,y+.9)): tube('steel',[(a,ya,z-.12*s),(b,yb,z-.12*s)],.03,6,(.55,.56,.58))
    stairs('granite',-41.6,12,math.pi/2,4,26,4.5/26,.36,y,(1,1,1));stairs('granite',-72.4,12,-math.pi/2,4,26,4.5/26,.36,y,(1,1,1))
    slab('terrazzo',-42,10,-41.6,14,y,.3);slab('terrazzo',-72.4,10,-72,14,y,.3)
    for x in(-66,-60,-54,-48): 
        lathe('stone',[(.38,0),(.38,.1),(.32,.14),(.32,2.9),(.42,3.0)],x,y,11.2,16,(1,1,1));solid(x,11.2,.34,.34,y,c)
    # ларьки
    K=[(-70.5,-66.2,'azyk'),(-65.6,-61.4,'phone'),(-60.8,-56.6,'gul'),(-56,-51.8,'shash'),(-51.2,-47,'obmen')]
    for a,b,id in K:
        m=(a+b)/2;w=b-a;box('panel',m,y+2.35,14.25,w,.62,.1,tint=(.6,.62,.65),col=False);boardb(id,m,y+2.66,14.18,math.pi,w*.86,.46,.06);box('panel',m,y,14.25,w,.8,.1,tint=(.55,.57,.6));solid(m,14.25,w/2,.08,y,y+3)
        for x in(a,b): box('panel',x,y,15.1,.1,3,1.8,tint=(.6,.62,.65),col=True)
        n=3
        for i in range(n):
            xa=a+w*i/n;xb=a+w*(i+1)/n
            if RN.random()<.45: quad('pane',(xb-.04,y+.8,14.25),(xa+.04,y+.8,14.25),(xa+.04,y+2.35,14.25),(xb-.04,y+2.35,14.25),tint=(.4,.45,.46),two=True)
            box('steel',xb,y+.8,14.25,.05,1.55,.06,tint=(.6,.6,.62))
        shopshelf(m,15.7,math.pi,w-.3,y,2.2,.4)
    # техническая комната
    slab('concrete',-61,3.8,-54,7.8,y,.3,(.7,.7,.7),sub=1.2);slab('concrete',-61,3.8,-54,7.8,c+.3,.3,(.6,.6,.6),sub=1.5,col=False);wallx('plaster',-61,-54,3.7,y,c,.2,sub=1);wallz('plaster',3.8,7.8,-61.1,y,c,.2,sub=1);wallz('plaster',3.8,7.8,-53.9,y,c,.2,sub=1)
    box('steel',-58.62,y,7.9,.08,2.12,.26,tint=(.3,.3,.32));box('steel',-57.38,y,7.9,.08,2.12,.26,tint=(.3,.3,.32));box('metal',-56.75,y,7.45,1.2,2.08,.05,ry=.5,tint=(.4,.45,.42))
    for i in range(3): box('metal',-60.4,y,4.6+i*.95,.5,1.9,.85,tint=(.42,.48,.44),col=True,bev=.02);sign('gen',-60.14,y+1.5,4.6+i*.95,math.pi/2,.4)
    furn('table.coffee-rect',-55.2,y,4.6,1.57);furn('chair.dining',-56.2,y,5.6,2.2);furn('shelf.steel-frame',-54.4,y,6.6,math.pi/2)
    tube('rust',[(-72,c-.25,8.5),(-42,c-.25,8.5)],.11,8,(.7,.7,.7));tube('rust',[(-72,c-.2,8.95),(-42,c-.2,8.95)],.06,6,(.6,.6,.6))
    # следы
    sign('g_look',-52,y+1.6,8.02,0,3.4);sign('g_warm',-68,y+1.5,8.02,0,2.6);sign('linemap',-63.5,y+1.9,8.02,0,2.6)
    for i,p in enumerate(('p1','p4','p3','p2','p4')): sign(p,-49.4+i*.95,y+1.45,8.02,0,.62) if i<2 else sign(p,-48.9-i*7.2,y+1.45,8.02,0,.62)
    for x,z in((-50,12.6),(-62,10.2),(-69,12.8)): floorsign('blood',x,y+.002,z,rr(0,6),rr(1.2,2))
    papers(-71,-43,8.6,13.8,y,26);crate(-44.2,9.2,.7,.2,y);crate(-45.1,8.9,.6,.5,y);rubble(-64,9,9,.5,y,'tile');bag(-46.5,13.2,.2,y);bag(-47.4,12.9,.5,y);bench_in(-55,9.2,0,y)
    snowpile(-41,12,3,1.9,.5,0,y);snowpile(-73,12,2.6,1.9,.45,0,y)
    icicles(-42,10.2,-42,13.8,c-.35,14,.6);icicles(-72,10.2,-72,13.8,c-.35,14,.6)
    redlamp(-43,c-.35,15.4,10);redlamp(-71,c-.35,8.6,10);redlamp(-57.5,c-.5,7.5,4)
    for x in(-68,-62,-56,-50,-45): tubelamp(x,c-.02,12.2,1.4,0,COLDL,36,1)
    light(-42.4,-3.2,12,(.4,.55,1),22,.5,0,0)
def bench_in(x,z,ry,y): furn('bench.painted',x,y,z,ry,1.2)
def room(mat,x0,x1,z0,z1,y,h,ops={},fl='parq',cl='plaster',tint=(1,1,1),ft=(1,1,1),t=.18,sub=1.1,ct=(.85,.85,.85)):
    slab(fl,x0,z0,x1,z1,y,.25,ft,sub=sub);box(cl,(x0+x1)/2,y+h,(z0+z1)/2,x1-x0,.2,z1-z0,tint=ct,sub=sub)
    wallx(mat,x0-t,x1+t,z0-t/2,y,y+h,t,ops.get('n',()),tint,sub);wallx(mat,x0-t,x1+t,z1+t/2,y,y+h,t,ops.get('s',()),tint,sub);wallz(mat,z0,z1,x0-t/2,y,y+h,t,ops.get('w',()),tint,sub);wallz(mat,z0,z1,x1+t/2,y,y+h,t,ops.get('e',()),tint,sub)
def cafe():
    area('cafe');y=.15;x0,x1,z0,z1=-101.3,-88.3,-47.5,-36.5
    room('brick',x0,x1,z0,z1,y,3.5,{'s':[(-99,-97,y,y+2.4)]},fl='wood',tint=(1.1,1.05,1),ft=(.75,.7,.65))
    slab('granite',-99.4,-36.5,-96.6,-35.2,y,.3)
    # печка-буржуйка
    sx,sz=-93.2,-42;lathe('rust',[(0,.25),(.38,.25),(.4,.3),(.4,1.05),(.36,1.1),(0,1.12)],sx,y,sz,16,(.35,.33,.32));tube('rust',[(sx,y+1.1,sz),(sx,y+2.9,sz),(sx,y+3.1,sz-.3),(sx,y+3.1,-47.4)],.09,8,(.4,.38,.36));quad('emit',(sx-.16,y+.42,sz+.405),(sx+.16,y+.42,sz+.405),(sx+.16,y+.66,sz+.405),(sx-.16,y+.66,sz+.405),tint=(1.2,.42,.10))
    for a in(0,2.1,4.2): cyl('rust',(sx+.28*math.cos(a),y,sz+.28*math.sin(a)),(sx+.3*math.cos(a),y+.3,sz+.3*math.sin(a)),.03,.03,5,(.3,.3,.3))
    solid(sx,sz,.42,.42,y,y+1.2);LIGHTS.append([sx,y+.62,sz+.75,1,.42,.12,62,.18,0]);FIRES.append([sx,y+.45,sz+.32,.35,'stove']);glow(sx,y+.55,sz+.45,(1,.45,.15),.8)
    furn('chair.arm-classic',-94.7,y,-42.6,math.pi/2+.5,tint=(.8,.75,.7));furn('sofa.two-seat',-91,y,-40.2,-2.4,tint=(.75,.75,.75));furn('table.coffee-rect',-93.1,y,-40.1,.4)
    for i,(x,z) in enumerate(((-90.2,-44.8),(-96.8,-45.2),(-99.4,-42.2))): furn('table.cafe-round',x,y,z,i);furn('chair.dining',x+.72,y,z+.1,-math.pi/2+rr(-.3,.3));furn('chair.dining',x-.7,y,z-.2,math.pi/2+rr(-.3,.3)) if i else None
    # стойка
    box('wood',-95.5,y,-46.2,5.2,1.05,.55,tint=(.6,.52,.45),col=True,bev=.02);box('stone',-95.5,y+1.05,-46.2,5.4,.05,.68);shopshelf(-95.5,-47.2,0,5,y,2.4,.45)
    for i in range(3): furn('stool.bar-metal',-97+i*1.3,y,-45.4,rr(0,6),.95)
    sign('kilem',x1-.012,y+1.75,-41.5,-math.pi/2,1.6,2.4);furn('art.frame-landscape',-88.36,y+1.7,-44.8,-math.pi/2,1.2,col=False);sign('kid',x0+.012,y+1.45,-39.6,math.pi/2,.5);sign('g_day',x0+.012,y+1.7,-44.4,math.pi/2,2);sign('p1',-90.6,y+1.7,z1-.012,math.pi,.7);sign('p4',-92,y+1.6,z1-.012,math.pi,.55)
    for i,(x,z,s) in enumerate(((-89,-37.2,.7),(-89.1,-38,.6),(-89.0,-37.3,.5))): crate(x,z,s,rr(-.2,.2),y+(.7 if i==2 else 0))
    furn('plant.floor-02',-100.6,y,-37.2,.3,.9,(.6,.5,.35),nodes=lambda n:'leaves' not in n)
    for x,z in((-90.2,-44.8),(-99.4,-42.2),(-93.1,-40.1)):
        h=.75 if z<-42 else .40;cyl('plasterw',(x+.12,y+h,z),(x+.12,y+h+.07,z),.022,.022,8,(.9,.88,.8));sphere('emit',x+.12,y+h+.09,z,.012,6,5,tint=(1.3,.75,.3),sy=1.8);light(x+.12,y+h+.16,z,(1,.6,.28),5,.03,0,.5)
    lathe('steel',[(0,0),(.09,0),(.11,.06),(.08,.12),(0,.13)],-93.3,y+.40,-40.3,12,(.6,.6,.6))
    box('wood',-96.0,y,-36.72,.9,2.3,.07,ry=.0,tint=(.5,.4,.32))
    light(-98,2.0,-35.4,(.35,.5,1),22,.6,0,0)
    furn('light.pendant-industrial',-93.2,y+2.1,-44.6,0,1,col=False)
def pharm():
    area('pharm');y=.15;x0,x1,z0,z1=-114.6,-101.9,-47,-36.5
    room('plasterw',x0,x1,z0,z1,y,3.5,{'s':[(-109.2,-107.2,y,y+2.4)]},fl='terrazzo',ft=(1.3,1.3,1.35),tint=(1,1.02,1))
    slab('granite',-109.6,-36.5,-106.8,-35.2,y,.3)
    for x in(-112.6,-110.2,-105.6): shopshelf(x,-41.8,math.pi/2,3.4,y,2.0,.38,((.8,.8,.78),(.1,.35,.5),(.6,.15,.12),(.2,.45,.3)))
    furn('shelf.steel-frame',-103,y,-38.5,-math.pi/2,1,rz=0);shopshelf(-108.3,-46.8,0,8,y,2.3,.3,((.8,.8,.78),(.1,.35,.5),(.2,.45,.3)))
    box('panel',-108.2,y,-45,5,1.05,.6,tint=(1,1,1),col=True,bev=.02);box('pane',-109.4,y+1.05,-44.9,2.2,.8,.03,tint=(.5,.55,.55))
    M=[(-104,-43.5,.4,1.35)];furn('shelf.steel-frame',-104.2,y+.25,-43.8,.4,1,rx=1.42)
    papers(x0+.5,x1-.5,z0+1.5,z1-.5,y,22);floorsign('blood',-107,y+.002,-43,1,1.9);floorsign('blood',-108.2,y+.003,-39.4,2,1.1);sign('g_stand',x0+.012,y+1.8,-41.5,math.pi/2,2.6);rubble(-111,-38,8,.4,y,'plaster');snowpile(-108.2,-37.2,1.7,1.4,.3,0,y)
    tubelamp(-108,y+3.45,-41.5,1.3,0,COLDL,20,1);redlamp(-103,y+3.2,-46.5,12);light(-107,1.7,-44.4,(1,.62,.3),12,.08,0,.8);light(-108.2,2.1,-36.9,(.38,.52,1),34,.6,0,0)
def stair():
    area('stair');y0=.15;x0,x1,z0,z1=-121.5,-115.5,-45,-36.5;H=10.7
    slab('terrazzo',x0,z0,x1,z1,y0,.3,(.8,.82,.85),sub=1.2);slab('granite',-119.8,-36.5,-117.4,-35.2,y0,.3)
    wallx('plaster',x0-.2,x1+.2,z0-.1,y0,y0+H,.2,sub=1.2);wallx('plaster',x0-.2,x1+.2,z1+.1,y0,y0+H,.2,ops=[(-119.5,-117.7,y0,y0+2.3)],sub=1.2)
    wallz('plaster',z0,z1,x0-.1,y0,y0+H,.2,sub=1.2);wallz('plaster',z0,z1,x1+.1,y0,y0+H,.2,ops=[(-38.7,-37.5,7.35,9.5)],sub=1.2);box('plaster',(x0+x1)/2,y0+H,(z0+z1)/2,6,.2,8.5,tint=(.8,.8,.8),sub=1.2)
    # крашеная нижняя полоса, как в старых подъездах
    for k in range(3):
        yb=y0+3.6*k
        for a in(0,1):
            box('plain',x0+.012,yb,(z0+z1)/2,.012,1.35,z1-z0,tint=(.13,.26,.30)) if a==0 else box('plain',x1-.012,yb,(z0+z1)/2-(.0 if k<2 else 1.35),.012,1.35,z1-z0-(0 if k<2 else 2.7),tint=(.13,.26,.30))
    for k in range(2):
        y=y0+3.6*k;stairs('concrete',-120.1,-39.6,math.pi,2.7,10,.18,.3,y,(.9,.9,.9),solid_=False);slab('concrete',x0,z0,x1,-42.6,y+1.8,.2,(.85,.85,.85),sub=1.2);stairs('concrete',-116.9,-42.6,0,2.7,10,.18,.3,y+1.8,(.9,.9,.9),solid_=False);slab('terrazzo',x0,-39.6,x1,z1,y+3.6,.22,(.8,.82,.85),sub=1.2)
        for x,ya,yb,za,zb in((-118.72,y+.95,y+2.75,-39.6,-42.6),(-118.28,y+4.55,y+2.75,-39.6,-42.6)):
            tube('wood',[(x,ya,za),(x,yb,zb)],.03,6,(.6,.3,.2));
            for i in range(9): t=(i+.5)/9;zz=za+(zb-za)*t;yy=ya+(yb-ya)*t;cyl('steel',(x,yy-.95,zz),(x,yy,zz),.011,.011,4,(.3,.3,.32),caps=False)
        solid(-118.5,-41.1,.2,1.5,y,y+4.4)
        # двери квартир
        for x,s in((x0,1),(x1,-1)):
            for z in(-38.1,):
                if k==1 and s<0: continue
                yy=y+(3.6);box('rust',x+.03*s,yy,z,.08,2.08,1.0,tint=(.55,.35,.25));sphere('steel',x+.1*s,yy+1,z+.36,.035,6,5,(.6,.55,.4))
    # выше завал
    for i in range(7): furn(RN.choice(['cabinet.wood-modern','chair.dining','table.cafe-round','chair.dining']),rr(-120.8,-119.4),7.4+i*.28,rr(-41,-39.9),rr(0,6),1,rx=rr(-1.3,1.3),rz=rr(-1.3,1.3),col=False)
    solid(-120.1,-40.8,1.4,1.4,7.35,10.5);stairs('concrete',-120.1,-39.6,math.pi,2.7,10,.18,.3,7.35,(.9,.9,.9),solid_=False)
    slab('concrete',-118.6,-42.6,x1,-39.6,7.35,.2,(.8,.8,.8),sub=1,col=False) if False else None
    for i,z in enumerate((-37.2,-37.2)): box('metal',-116.2+i*.0,y0+1.2,-36.66,1.2,.9,.12,tint=(.35,.45,.5)) if i==0 else None
    sign('p2',-117.0,5.2,-36.52,math.pi,.6);sign('g_up',x0+.012,2.2,-41,math.pi/2,1.8);sign('g_look',-118.5,4.0,z0+.012,0,2.8);sign('entr',-118.6,3.0,-36.52,math.pi,1.4);floorsign('blood',-117,3.752,-38.4,1,1.3);papers(x0+.4,x1-.4,-39.3,-36.8,y0,10);papers(x0+.4,x1-.4,-39.3,-36.8,3.75,6);furn('chair.dining',-121,3.75,-37.1,.5);bag(-116.7,-37.6,1.6,7.35)
    redlamp(-118.5,3.3,-37,12);redlamp(-118.5,10.2,-38,14);light(-116.6,6.0,-42.5,(.38,.52,1),18,.4,0,0);light(-113.2,9.6,-38.2,(1,.62,.3),14,.2,0,0);light(-118.6,2.2,-36.9,(.38,.52,1),26,.6,0,0);tubelamp(-118.5,3.45,-38.4,1.1,0,WHT,16,1);tubelamp(-118.5,7.05,-38.4,1.1,0,WHT,16,1)
def flat():
    area('flat');y=7.35;h=2.95;x0,x1,z0,z1=-115.2,-102.4,-46.5,-37.2
    slab('parq',x0,z0,x1,z1,y,.2,(.9,.9,.9),sub=1);box('plasterw',(x0+x1)/2,y+h,(z0+z1)/2,x1-x0,.2,z1-z0,tint=(.8,.8,.8),sub=1)
    WP=(.55,.62,.52)
    wallx('plaster',x0,x1,z0-.1,y,y+h,.2,tint=WP,sub=1);wallz('plaster',z0,z1,x1+.1,y,y+h,.2,tint=WP,sub=1)
    # фасадная стена с проёмом окна-балкона
    wallx('plaster',x0,x1,z1+.1,y,y+h,.2,ops=[(-111.6,-104.8,y+.55,y+2.6)],tint=WP,sub=1);solid(-108.2,z1+.1,3.4,.1,y,y+3)
    for i in range(5): box('panel',-111.6+i*1.7,y+.55,z1+.08,.09,2.05,.1,tint=(1,1,1))
    for i in(0,3): quad('pane',(-109.9+i*1.7,y+.6,z1+.08),(-111.5+i*1.7,y+.6,z1+.08),(-111.5+i*1.7,y+2.55,z1+.08),(-109.9+i*1.7,y+2.55,z1+.08),tint=(.5,.55,.6),two=True)
    # перегородки: прихожая | гостиная | детская
    wallz('plaster',-41.5,z1,-112.2,y,y+h,.12,ops=[(-40.4,-39.3,y,y+2.1)],tint=WP,sub=1);wallx('plaster',x0,-107,-41.5,y,y+h,.12,ops=[(-114.6,-113.5,y,y+2.1)],tint=WP,sub=1);wallz('plaster',z0,-41.5,-107,y,y+h,.12,ops=[(-43.2,-42.1,y,y+2.1)],tint=WP,sub=1)
    # гостиная: стол и застывшая семья (фигуры ставит игра)
    furn('table.cafe-round',-107.8,y,-39.6,0,1.25);
    for a in(0,1.6,3.2,4.7): furn('chair.dining',-107.8+math.sin(a)*.95,y,-39.6+math.cos(a)*.95,a+math.pi)
    furn('sofa.two-seat',-103.2,y,-39.4,-math.pi/2,tint=(.7,.6,.55));furn('cabinet.wood-modern',-104.9,y,-46.1,0,.9);furn('shelf.display-oak',-103,y,-43.6,-math.pi/2) if 'shelf.display-oak/0' in AT else shopshelf(-102.7,-43.6,-math.pi/2,1.6,y,1.9,.7)
    box('plain',-104.9,y+.62,-46.1,1.0,.6,.08,tint=(.03,.03,.035));sign('kilem',-109.6,y+1.6,-41.43,0,1.5,2.2);sign('kilem',-102.41,y+1.65,-40.8,-math.pi/2,1.3,1.9);floorsign('kilem',-107.8,y+.004,-39.6,0,2.4,3.4);furn('art.frame-landscape',-105.6,y+1.5,-46.4,0,1.1,col=False);furn('decor.books',-104.4,y+.62,-46,0,1,col=False)
    # детская
    furn('sofa.two-seat',-114.4,y,-45.2,math.pi/2,.95,tint=(.5,.55,.7));sign('kid',-114.0,y+1.5,z0+.012,0,.6);sign('kid',-113.0,y+1.35,z0+.012,0,.5);sign('kid',-112.1,y+1.6,z0+.012,0,.55);furn('table.coffee-rect',-110,y,-45.8,1.57);furn('chair.dining',-110,y,-45,3.1,.8);sign('g_day',-109,y+1.7,z0+.012,0,2.2)
    for i in range(9): box('plain',-111.5+rr(-.6,.6),y,-43.4+rr(-.6,.6),.09,.09,.09,ry=rr(0,6),tint=RN.choice([(.6,.1,.08),(.1,.3,.6),(.7,.5,.08),(.1,.45,.2)]))
    crate(-112.75,-38.3,.55,.1,y);slab('granite',-115.55,-38.7,-115.15,-37.5,y,.22,(.7,.7,.7));papers(-111.5,-103,-41,-37.6,y,9);snowpile(-107,-37.7,2.6,1.0,.28,0,y);snowpile(-110.6,-37.6,1.2,.8,.2,0,y)
    light(-107.8,y+1.0,-39.6,(1,.6,.28),7,.04,0,.6);cyl('plasterw',(-107.8,y+.93,-39.6),(-107.8,y+1.0,-39.6),.03,.03,8,(.9,.88,.8));sphere('emit',-107.8,y+1.03,-39.6,.013,6,5,tint=(1.3,.75,.3),sy=1.8);light(-108.2,y+1.6,z1-.4,(.35,.5,1),14,1.0,0,0)
def arcshelf(cx,cz,r,a0,a1,y,h=2.5,t=.46):
    n=max(2,int((a1-a0)*r/1.02));d=(a1-a0)/n
    for i in range(n):
        a=a0+d*(i+.5);x=cx+r*math.cos(a);z=cz+r*math.sin(a);ry=-a+math.pi/2;w=d*r
        M=R(0,ry,0);box('metal',x,y,z,w,.08,t,ry=ry,tint=(.4,.45,.45));box('metal',x,y+h,z,w,.05,t,ry=ry,tint=(.4,.45,.45))
        for s in(-1,1): q=M@np.array([s*w/2,0,0]);box('metal',x+q[0],y,z+q[2],.05,h,t,ry=ry,tint=(.4,.45,.45))
        for s in(-1,1):
            for k in range(2):
                hh=(h-.12)/2;q=M@np.array([0,0,s*(t/2-.03)]);yy=y+.09+hh*(k+.5);
                if RN.random()<.12: 
                    quad('dark',*[(M@np.array([u*w/2*s,0,s*(t/2-.2)])+[x,y+.09+hh*(k+v),z]) for u,v in((-1,0),(1,0),(1,1),(-1,1))])
                else: sign('files' if RN.random()<.5 else'boxes',x+q[0],yy,z+q[2],ry+(0 if s>0 else math.pi),w*.95,hh*.97)
                q=M@np.array([0,0,0]);box('metal',x,y+.09+hh*(k+.5)-.015,z,w,.03,t,ry=ry,tint=(.45,.5,.5)) if s>0 else None
        solid(x,z,w/2,t/2,y,y+h,ry)
AC=(-116,47)
def arch():
    area('arch');y=1.5;x0,x1,z0,z1=-97.7,-80.0,38,56;h=6.2
    slab('stone',x0,z0,x1,z1,y,.4,(1,1,1),sub=1.4);box('plasterw',(x0+x1)/2,y+h,(z0+z1)/2,x1-x0,.25,z1-z0,tint=(.85,.83,.8),sub=1.5)
    slab('stone',-80,45.6,-79.4,48.4,y,.4);
    wallx('lime',x0,x1,z0-.12,y,y+h,.24,sub=1.4,tint=(1,1,1));wallx('lime',x0,x1,z1+.12,y,y+h,.24,sub=1.4)
    wallz('lime',z0,z1,x0-.12,y,y+h,.24,ops=[(45.2,48.8,y,y+3.2)],sub=1.4);wallz('lime',z0,z1,x1+.16,y,y+h,.2,ops=[(43.8,50.2,y,y+h)],sub=1.4)
    for x in(-93,-86):
        for z in(41.6,52.4): lathe('stone',[(.6,0),(.6,.2),(.45,.3),(.42,5.7),(.6,5.95),(.62,6.2)],x,y,z,20,(1.1,1.05,1));solid(x,z,.48,.48,y,y+h)
    box('wood',-90.5,y,53.4,6,1.1,.7,tint=(.6,.45,.35),col=True,bev=.02);box('stone',-90.5,y+1.1,53.4,6.2,.05,.85);boardb('reg',-90.5,y+3.2,55.9,math.pi,4,.9);furn('chair.dining',-89.6,y,54.6,math.pi+.4);furn('shelf.steel-frame',-95.6,y,55.4,0);furn('shelf.steel-frame',-94.9,y,55.4,0)
    furn('sofa.two-seat',-84,y,38.8,0,tint=(.6,.55,.5));furn('sofa.two-seat',-87,y,38.8,0,tint=(.6,.55,.5));furn('plant.floor-02',-81.2,y,39,0,1.3,(.5,.45,.3))
    sign('g_quiet',x0+.02,y+2.1,42,math.pi/2,3.4);sign('p4',-82.2,y+1.6,z0+.02,0,.8);sign('p1',-90,y+1.7,z0+.02,0,.9)
    papers(x0+1,x1-1,z0+1,z1-1,y,34);floorsign('blood',-92,y+.003,47.4,0,2.2);floorsign('blood',-96,y+.003,46.7,2,1.7);snowpile(-81.2,47.4,2.2,1.6,.35,0,y);rubble(-88,44,10,.5,y,'plaster')
    # коридор
    slab('stone',-103.8,45.2,x0,48.8,y,.4,sub=1.2);box('plasterw',-100.7,y+3.2,47,6.2,.2,3.6,tint=(.8,.8,.8),sub=1.2);wallx('lime',-103.8,x0,45.1,y,y+3.2,.2,sub=1.2);wallx('lime',-103.8,x0,48.9,y,y+3.2,.2,sub=1.2)
    # зал-яйцо
    cx,cz=AC;R0=12.55
    n=48;P=[(cx,y,cz)];T=[]
    for i in range(1,11):
        for k in range(n): P.append((cx+R0*i/10*math.cos(k/n*2*math.pi),y,cz+R0*i/10*math.sin(k/n*2*math.pi)))
    T=[(0,1+(k+1)%n,1+k) for k in range(n)]
    for i in range(9):
        for k in range(n): a=1+i*n+k;b=1+i*n+(k+1)%n;T+=[(a,b,a+n),(b,b+n,a+n)]
    meshM('stone',P,np.array(T));
    for k in range(6): solid(cx,cz,R0*math.cos(k*math.pi/12)*.999,R0*math.sin(k*math.pi/12)+.6,y-.4,y)
    # внутренняя оболочка: рёбра и обшивка до верха
    pr=[]
    for i in range(19): t=i/18;yy=y+t*27.5;r=12.6*(1-max(0,(yy-9.5)/22.)**2)**.5 if yy>9.5 else 12.6;pr.append((max(.1,r-.0),yy))
    m=48
    for i in range(18):
        for k in range(m):
            a0,a1=k/m*2*math.pi,(k+1)/m*2*math.pi;am=(a0+a1)/2;(r0,ya),(r1,yb)=pr[i],pr[i+1]
            if (am<.15 or am>2*math.pi-.15) and ya<4.5: continue
            K=(am/(2*math.pi)*44-34+22)%44-22
            if yb>27.6 or(19.5<(ya+yb)/2<27.6 and abs(K)<4.2): continue
            p=lambda r,yy,a:np.array([cx+r*math.cos(a),yy,cz+r*math.sin(a)]);quad('conc2',p(r0,ya,a0),p(r0,ya,a1),p(r1,yb,a1),p(r1,yb,a0),tint=(.85,.85,.85))
    for k in range(16):
        a=(k+.5)/16*2*math.pi;tube('steel',[(cx+(r-.12)*math.cos(a),yy,cz+(r-.12)*math.sin(a)) for r,yy in pr[:17]],.10,5,(.3,.32,.34))
    for yy in(6.2,11,16,21): r=float(np.interp(yy,[q[1] for q in pr],[q[0] for q in pr]))-.14;tube('steel',[(cx+r*math.cos(a),yy,cz+r*math.sin(a)) for a in np.linspace(0,2*math.pi,41)[:-1]],.07,5,(.3,.32,.34),closed=True)
    # дверной косяк в зал
    for s in(-1,1): solid(cx+12.7,cz+s*2.55,.4,.75,y,y+5)
    box('lime',cx+12.6,y+3.2,cz,.5,1.6,4.2);[box('lime',cx+12.6,y,cz+s*2.0,.5,3.3,.35) for s in(-1,1)]
    # стеллажи тремя кольцами
    D=math.radians
    for r,gaps in((5.4,((20,62),(170,205))),(7.9,((-14,14),(108,134),(232,262))),(10.4,((-16,16),(60,84),(188,210),(292,316)))):
        g=sorted(gaps)
        for i in range(len(g)):
            a0=g[i][1];a1=g[(i+1)%len(g)][0]+(360 if i==len(g)-1 else 0);arcshelf(cx,cz,r,D(a0),D(a1),y)
    # центр: помост с генератором
    lathe('concrete',[(2.6,0),(2.6,.28),(2.5,.3),(0,.3)],cx,y,cz,28,(.9,.9,.9));solid(cx,cz,1.85,1.85,y,y+.3);solid(cx,cz,2.4,1.0,y,y+.3);solid(cx,cz,1.0,2.4,y,y+.3)
    gx,gz=cx-.3,cz;box('rust',gx,y+.3,gz,2.4,.25,1.1,tint=(.4,.4,.4));box('metal',gx+.1,y+.55,gz,1.9,.95,.95,tint=(.62,.5,.1),bev=.05);cyl('metal',(gx-1.0,y+1.0,gz),(gx-1.35,y+1.0,gz),.38,.38,18,(.3,.32,.34));tube('rust',[(gx+.6,y+1.5,gz+.2),(gx+.6,y+2.4,gz+.2),(gx+.6,y+2.5,gz+.9)],.06,8,(.5,.45,.4));solid(gx,gz,1.35,.55,y+.3,y+1.6)
    for i in range(6): box('plain',gx+.1-.6+i*.24,y+.7,gz+.48,.14,.6,.02,tint=(.02,.02,.02))
    box('metal',cx+1.55,y+.3,cz-1.3,.65,1.7,.35,ry=-.7,tint=(.38,.45,.42),bev=.02);solid(cx+1.55,cz-1.3,.35,.25,y+.3,y+2,-.7);sign('gen',cx+1.67,y+1.65,cz-1.16,-.7+0,.45,off=.0) if False else None
    tube('plain',[(cx+1.4,y+.5,cz-1.2),(cx+.7,y+.34,cz-.8),(cx+.2,y+.45,cz-.5)],.03,6,(.02,.02,.02));tube('plain',[(cx+1.7,y+.4,cz-1.5),(cx+2.6,y+.05,cz-2.4),(cx+4,y+.03,cz-1.6),(cx+8,y+.03,cz-.6),(cx+13,y+.03,cz-1.2),(-88,y+.03,46)],.03,6,(.02,.02,.02))
    snowpile(cx-2.9,cz+3.2,2.0,1.8,.8,0,y);snowpile(cx+3,cz+3,1.4,1.2,.4,1,y);papers(cx-9,cx+9,cz-9,cz+9,y,60);floorsign('blood',cx+3.6,y+.003,cz-.4,0,2);floorsign('blood',cx-6.6,y+.003,cz+1.4,1,1.7)
    for a in(40,120,200,300): a=D(a);furn('chair.dining',cx+6.6*math.cos(a),y,cz+6.6*math.sin(a),rr(0,6),rx=1.5 if RN.random()<.5 else 0)
    bag(cx-3,cz-3.4,.8,y);bag(cx-4.2,cz-2.6,1.4,y)
    # свет: луч из пролома, аварийка, после пуска — лампы
    redlamp(cx+11.9,y+3.9,cz-2.2,14);redlamp(cx-11.8,y+3.6,cz+2,12);light(cx-1,y+20,cz-2,(.42,.60,1),900,1.6,0,0);light(-82,3.4,47,(.4,.52,1),60,.8,0,0);redlamp(-96.8,y+4.4,40,9)
    for k in range(6): a=k/6*2*math.pi+.4;tubelamp(cx+6.6*math.cos(a),y+4.6,cz+6.6*math.sin(a),1.4,0,WHT,60,1);cyl('steel',(cx+6.6*math.cos(a),y+4.64,cz+6.6*math.sin(a)),(cx+6.6*math.cos(a),y+16,cz+6.6*math.sin(a)),.015,.015,4,(.2,.2,.2),caps=False)
    for x,z in((-93,47),(-85,47),(-89,41)): tubelamp(x,y+h-.03,z,1.6,0,WHT,60,1)
    tubelamp(-100.7,y+3.15,47,1.2,0,WHT,22,1)
def lobby():
    area('lobby');y=.9;Rr=8.4;h=4.2
    lathe('stone',[(Rr,y),(3.1,y)],0,0,0,48,(.95,.95,.98));lathe('panel',[(3.1,y+h),(Rr+.2,y+h)],0,0,0,48,(1,1,1));lathe('concrete',[(Rr+.3,y+h+.35),(2.9,y+h+.35)],0,0,0,40,(.8,.8,.8));lathe('steel',[(Rr+.25,y+h-.02),(Rr+.25,y+h+.36)],0,0,0,48,(.5,.52,.55))
    n=26
    for k in range(n):
        a=(k)/n*2*math.pi;a1=(k+1)/n*2*math.pi;am=(a+a1)/2;c,s=math.cos,math.sin
        box('steel',Rr*c(a),y,Rr*s(a),.12,h,.12,ry=-a,tint=(.75,.77,.8))
        if k in(0,n-1): continue   # двери: отдельная зона
        P=[(Rr*c(a1),y,Rr*s(a1)),(Rr*c(a),y,Rr*s(a)),(Rr*c(a),y+h,Rr*s(a)),(Rr*c(a1),y+h,Rr*s(a1))];b={7:1,12:2,19:3}.get(k)
        if b: area('d_b%d'%b)
        quad('pane',*P,tint=(.42,.50,.55),two=True);solid(Rr*c(am),Rr*s(am),.06,Rr*math.pi/n,y,y+h,-am,f=20+b if b else 0);area('lobby')
        tube('steel',[P[1]+np.array([0,1.1,0]),P[0]+np.array([0,1.1,0])],.03,5,(.7,.72,.75))
    # шахта лифта
    for k in range(24):
        a=k/24*2*math.pi;a1=(k+1)/24*2*math.pi
        if k in(0,23): 
            quad('metal',*[(3.1*math.cos(q),yy,3.1*math.sin(q)) for q,yy in((a,y+2.5),(a1,y+2.5),(a1,y+h),(a,y+h))][::-1],tint=(.6,.62,.65));continue
        quad('stone',*[(3.1*math.cos(q),yy,3.1*math.sin(q)) for q,yy in((a,y),(a1,y),(a1,y+h),(a,y+h))][::-1],tint=(.75,.78,.85),sub=1);am=(a+a1)/2;solid(3.0*math.cos(am),3.0*math.sin(am),.12,.42,y,y+h,-am);solid(2.2*math.cos(am),2.2*math.sin(am),.3,.35,y,96,-am)
    sign('lift',3.13,y+2.95,0,math.pi/2,.9)
    for a in(1.25,2.1,3.14,4.15,5.0):
        x,z=5.3*math.cos(a),5.3*math.sin(a);yy=y;r0=.40
        for k in range(4): r1=(.27,.44,.29,.5)[k];lathe('plasterw',[(r0,yy-y),(r1,yy-y+h/4)],x,y,z,6,(1.25,1.25,1.27),a0=a+k*.5,a1=a+k*.5+2*math.pi,flat=True);yy+=h/4;r0=r1
        solid(x,z,.36,.36,y,y+h)
    for s_ in(-1,1):
        a=s_*.40;box('goldt',3.16*math.cos(a),y,3.16*math.sin(a),.06,2.5,.5,ry=-a,tint=(.80,.58,.20));a=s_*.66;box('goldt',3.16*math.cos(a),y+.3,3.16*math.sin(a),.05,2.1,.7,ry=-a,tint=(.7,.5,.18))
    rs=random.Random(6);V=[(rr_*math.cos(t),rr_*math.sin(t)) for rr_,n_,o in((3.9,9,0),(5.9,13,.2),(7.9,17,.1)) for t in[o+q/n_*6.283 for q in range(n_)]]
    for i_,(a,b) in enumerate(V):
        for c_,d_ in sorted(V[i_+1:],key=lambda q:(q[0]-a)**2+(q[1]-b)**2)[:2]:
            L_=math.hypot(c_-a,d_-b)
            if L_<3.2: box('emitp',(a+c_)/2,y+h-.05,(b+d_)/2,L_,.02,.028,ry=math.atan2(-(d_-b),c_-a),tint=(.34,.36,.40))
    # стойка, турникеты, скамьи
    box('panel',4.6,y,5.4,3.6,1.05,.7,ry=.86,tint=(.9,.9,.95),col=True,bev=.03);box('stone',4.6,y+1.05,5.4,3.8,.05,.85,ry=.86);boardb('tick',5.3,y+2.6,6.2,.86+math.pi,2.0,.6)
    for a in(1.9,2.7,3.6,4.4): x,z=6.9*math.cos(a),6.9*math.sin(a);bench(x,z,-a+math.pi/2,y)
    for z in(-1.9,1.9): box('steel',6.2,y,z,1.1,1.0,.28,tint=(.7,.72,.75),col=True,bev=.03)
    sandbags(5.6,-4.4,-.7,4,3,y);crate(-4.6,-4.2,.7,.4,y);crate(-5.3,-3.6,.6,.1,y);crate(-4.7,4.9,.7,.8,y);papers(-7,7,-7,-3.4,y,14);papers(-7,7,3.4,7,y,10);floorsign('blood',5,y+.002,-1,0,1.6);floorsign('blood',-5.6,y+.002,1.5,1,1.9)
    sign('g_up',3.13,y+1.6,1.55,math.pi/2-.42,1.0);sign('p1',-3.14,y+1.7,0,-math.pi/2,.8)
    redlamp(4.2,y+3.9,-3,9);redlamp(-5,y+3.9,2,9)
    for k in range(8): a=(k+.5)/8*2*math.pi;x,z=5.7*math.cos(a),5.7*math.sin(a);tubelamp(x,y+h-.03,z,1.2,0,WHT,26,1)
    light(7.4,3.0,3,(.4,.52,1),40,.8,0,0);light(-9.6,2.6,0,(1,.5,.25),9,.8,0,0)
    # створки входа
    for i,s in((0,1),(1,-1)):
        area('d_door%d'%i);z0=0;z1=s*Rr*math.sin(2*math.pi/n)*.98;q=[(Rr*.985,y,max(z0,z1)),(Rr*.985,y,min(z0,z1)),(Rr*.985,y+2.6,min(z0,z1)),(Rr*.985,y+2.6,max(z0,z1))];quad('pane',*q,tint=(.42,.5,.55),two=True);box('steel',Rr*.985,y,z1*.02,.06,2.6,.06,tint=(.75,.77,.8));box('steel',Rr*.985,y+2.6,z1/2,.08,.08,abs(z1),tint=(.75,.77,.8));box('steel',Rr*.985,y+1.0,z1*.12,.1,.5,.03,tint=(.8,.7,.4))
    solid(Rr*.985,0,.1,2.0,y,y+2.7,0,f=20);area('lobby')
    quad('pane',(Rr*.985,y+2.7,2.0),(Rr*.985,y+2.7,-2.0),(Rr*.985,y+h,-2.0),(Rr*.985,y+h,2.0),tint=(.42,.5,.55),two=True)
def sph():
    area('sph');y=84.;Rr=9.9
    [lathe('stone' if i%2==0 else'granite',[(b,y),(a,y)],0,0,0,48,(1.25,1.22,1.18) if i%2==0 else(.32,.32,.34)) for i,(a,b) in enumerate(((2.0,3.5),(3.5,3.95),(3.95,5.9),(5.9,6.3),(6.3,8.4),(8.4,8.7),(8.7,Rr)))];lathe('steel',[(1.9,y-.35),(Rr,y-.35)],0,0,0,40,(.3,.3,.32));lathe('gold',[(Rr,y),(Rr+.25,y+.12),(Rr+.3,y+.4)],0,0,0,40,(.7,.5,.2),flat=True)
    for k in range(8): a=k*math.pi/16;solid(0,0,Rr*math.cos(a),Rr*math.sin(a)+.3,y-.5,y)
    for k in range(32): a=k/32*2*math.pi;solid((Rr+.1)*math.cos(a),(Rr+.1)*math.sin(a),.25,1.1,y,y+4,-a)
    # рёбра изнутри
    for k in range(20): a=k/20*2*math.pi;tube('gold',[(10.75*math.sin(t)*math.cos(a),88+10.75*math.cos(t),10.75*math.sin(t)*math.sin(a)) for t in np.linspace(.12,1.98,16)],.10,5,(.75,.52,.2))
    for t in(.45,.8,1.12,1.42,1.72): tube('gold',[(10.75*math.sin(t)*math.cos(a),88+10.75*math.cos(t),10.75*math.sin(t)*math.sin(a)) for a in np.linspace(0,2*math.pi,41)[:-1]],.07,5,(.75,.52,.2),closed=True)
    tube('steel',[(9.3*math.cos(a),y+1.05,9.3*math.sin(a)) for a in np.linspace(0,2*math.pi,49)[:-1]],.035,6,(.75,.6,.3),closed=True)
    for k in range(30): a=k/30*2*math.pi;cyl('steel',(9.3*math.cos(a),y,9.3*math.sin(a)),(9.3*math.cos(a),y+1.05,9.3*math.sin(a)),.022,.022,5,(.7,.56,.28),caps=False)
    # шахта в центре
    for k in range(20):
        a=k/20*2*math.pi;a1=(k+1)/20*2*math.pi
        if k in(0,19): continue
        quad('stone',*[(2.05*math.cos(q),yy,2.05*math.sin(q)) for q,yy in((a,y),(a1,y),(a1,y+3.2),(a,y+3.2))][::-1],tint=(.5,.5,.55),sub=1.2);am=(a+a1)/2;solid(1.95*math.cos(am),1.95*math.sin(am),.12,.34,y,y+3.3,-am)
    lathe('gold',[(2.3,y+3.2),(2.1,y+3.5),(0,y+3.6)],0,0,0,20,(.8,.55,.22));quad('metal',(2.06,y+2.4,.62),(2.06,y+2.4,-.62),(2.06,y+3.2,-.62),(2.06,y+3.2,.62),tint=(.6,.5,.3))
    # постамент с ладонью
    px,pz=-6.3,0.;lathe('stone',[(1.5,0),(1.5,.10),(1.42,.12),(0,.12)],px,y,pz,32,(1.3,1.28,1.25));box('granite',px,y+.12,pz,.62,.85,.62,tint=(.06,.30,.20),bev=.03);[cyl('gold',(px+a*.27,y+.14,pz+b*.27),(px+a*.27,y+.95,pz+b*.27),.05,.05,8,(.85,.6,.2)) for a in(-1,1) for b in(-1,1)];lathe('granite',[(.40,.95),(.86,1.06),(.90,1.10),(.72,1.13),(0,1.13)],px,y,pz,28,(.06,.30,.20));lathe('gold',[(.88,1.05),(.915,1.08),(.90,1.12),(.86,1.13)],px,y,pz,28,(.9,.65,.22));lathe('gold',[(.42,1.13),(.36,1.155),(0,1.16)],px,y,pz,24,(.9,.66,.25));solid(px,pz,.5,.5,y,y+1.2);solid(px,pz,1.2,1.2,y,y+.25);floorsign('palm',px,y+1.163,pz,-math.pi/2,.78)
    # лагерь Аружан
    furn('table.coffee-rect',2.2,y,6.6,1.9);box('plain',2.0,y+.39,6.6,.42,.26,.2,ry=.4,tint=(.10,.12,.10),bev=.02);box('emit',2.06,y+.52,6.70,.1,.05,.02,ry=.4,tint=(.3,1.1,.4));cyl('steel',(1.86,y+.6,6.56),(1.80,y+1.9,6.5),.006,.003,4,(.6,.6,.6))
    lathe('cloth',[(0,.1),(.5,.12),(.62,.05),(.65,0)],4.4,y,5.9,14,(.35,.10,.09));box('cloth',4.5,y,5.8,1.9,.12,.8,ry=.7,tint=(.16,.24,.36),bev=.05);crate(.6,7.8,.5,.3,y);crate(6.4,4.2,.5,.8,y);furn('decor.books',6.4,y+.5,4.2,.4,1,col=False)
    for i in range(6): floorsign('kid',rr(1,5.5),y+.004+i*.0005,rr(4,7.6),rr(0,6),.32)
    for x,z,h in((3.0,7.2,0),(1.3,5.6,0),(5.6,5.2,0),(2.5,6.4,.39)): cyl('plasterw',(x,y+h,z),(x,y+h+.09,z),.024,.024,8,(.9,.88,.8));sphere('emit',x,y+h+.11,z,.013,6,5,tint=(1.3,.75,.3),sy=1.8);light(x,y+h+.2,z,(1,.6,.28),6,.04,0,.5)
    bench(6.4,-4.6,.6,y);bench(-2,7.6,0,y)
    for k in range(10): a=k/10*2*math.pi;x,z=8.6*math.cos(a),8.6*math.sin(a);tubelamp(x,y+.06,z,.8,0,(1,.72,.32),40,1) if False else None;light(x*.9,y+3.6,z*.9,(1,.72,.32),60,.3,1,0)
    light(0,y+7,0,(1,.75,.35),420,.6,1,0);light(4,y+5,-4,(.35,.55,.7),40,2,0,0)
def lift():
    """кабина: стеклянный цилиндр, в покое на нижнем этаже (y=0 — пол)"""
    area('lift');r=1.62
    lathe('terrazzo',[(r,0),(0,0)],0,0,0,24,(.9,.9,.95));lathe('steel',[(0,-.12),(r+.05,-.12),(r+.05,0),(r,0)],0,0,0,24,(.6,.62,.65));lathe('steel',[(0,2.5),(r,2.5)],0,0,0,24,(.7,.7,.72));lathe('steel',[(r+.05,2.5),(r+.05,2.75),(0,2.85)],0,0,0,24,(.6,.62,.65))
    for k in range(12): 
        a=(k+.5)/12*2*math.pi
        if k in(0,11): continue
        cyl('steel',(r*math.cos(a),0,r*math.sin(a)),(r*math.cos(a),2.5,r*math.sin(a)),.03,.03,6,(.75,.77,.8))
    tube('steel',[(1.5*math.cos(a),1.0,1.5*math.sin(a)) for a in np.linspace(.6,5.68,24)],.028,6,(.8,.75,.5))
    lathe('emitp',[(0,2.49),(.5,2.49)],0,0,0,16,(1,.9,.7));box('metal',1.2,.95,-.95,.22,.4,.08,ry=-.8,tint=(.5,.5,.52));sphere('emitp',1.13,1.2,-.92,.03,8,6,tint=(.3,1.2,.4))
def lrt(k): shifted(lambda:lrt_(k),city.LZ-76.)
def lrt_(k):
    area('lrt'+k);xp=city.ST[k];LZ=76.;y=8.0;x0,x1=xp-7,xp+27;zA,zB=66.75,74.4
    W_=(1,1.02,1.04)
    # нижний зал
    slab('terrazzo',xp-3.5,66.6,xp+3.6,69.4,.12,.3,(1.2,1.25,1.3),sub=1);slab('terrazzo',xp-4.9,63.4,xp+4.9,66.6,.12,.3,(1.2,1.25,1.3),sub=1);wallx('panel',xp-5.2,xp-3.5,66.65,0,6.0,.2,tint=W_,sub=1.3);wallx('panel',xp-3.5,xp+19,69.5,0,6.0,.2,tint=W_,sub=1.3);wallz('panel',66.6,69.4,xp-3.6,0,6.0,.2,tint=W_,sub=1.3);wallx('panel',xp+3.6,xp+19,66.65,0,7.4,.2,tint=W_,sub=1.3);wallz('panel',66.6,69.5,xp+19.1,0,7.2,.2,tint=W_,sub=1.3)
    box('panel',xp,4.6,68.1,7.2,.2,3,tint=(.95,.95,.95),sub=1.2);wallx('panel',xp-3.6,xp+3.6,66.65,3.0,6.0,.2,tint=(.10,.12,.14),sub=1.3);box('dark',xp,2.55,65.9,9.0,.04,1.2)
    for s in(-1,1): wallx('panel',*((xp-3.6,xp-3.0) if s<0 else(xp+3.0,xp+3.6)),66.65,0,3.0,.2,tint=W_)
    slab('terrazzo',xp+3.6,66.75,xp+4.2,69.4,.12,.3)
    # лестница двумя маршами
    a=xp+4.0;st=(8.0-.12)/44;stairs('granite',a,68.08,math.pi/2,2.6,22,st,.3,.12,(1.1,1.12,1.15));b=a+6.6;slab('granite',b,66.75,b+1.4,69.4,.12+22*st,.12+22*st,(1.1,1.12,1.15),sub=1);stairs('granite',b+1.4,68.08,math.pi/2,2.6,22,st,.3,.12+22*st,(1.1,1.12,1.15));xt=b+1.4+6.6
    for z in(66.9,69.28): tube('steel',[(a,1.0,z),(b,.12+22*st+.95,z),(b+1.4,.12+22*st+.95,z),(xt,8.95,z)],.03,6,(.7,.72,.75))
    # платформа с проёмом под лестницу
    slab('terrazzo',x0,69.4,x1,zB,y,.8,(1.15,1.2,1.25),sub=1.3);slab('terrazzo',xt,zA,x1,69.4,y,.8,(1.15,1.2,1.25),sub=1.3);slab('terrazzo',x0,zA,xp+3.4,69.4,y,.8,(1.15,1.2,1.25),sub=1.3)
    for i in range(int((x1-x0)/.6)): box('plain',x0+.3+i*.6,y,zB-.35,.5,.012,.3,tint=(.75,.5,.05))
    for zz,xa,xb in((69.45,xp+3.4,xt-.0),): 
        for i in range(int((xb-xa)/1.5)+1): cyl('steel',(xa+i*1.5,y,zz),(xa+i*1.5,y+1.05,zz),.03,.03,6,(.75,.77,.8))
        box('pane',(xa+xb)/2,y+.1,zz,xb-xa,.85,.02,tint=(.4,.5,.52));tube('steel',[(xa,y+1.05,zz),(xb,y+1.05,zz)],.035,6,(.75,.77,.8));solid((xa+xb)/2,zz,(xb-xa)/2,.08,y,y+1.1)
    box('steel',xp+3.4,y,68,.05,1.05,2.6,tint=(.7,.72,.75),col=True)
    # края и торцы
    solid((x0+x1)/2,66.6,(x1-x0)/2,.15,y,y+4)
    for x in(x0-.05,x1+.05): solid(x,70.5,.15,4.2,y,y+4);box('panel',x,y,69.6,.1,1.2,6.0,tint=W_);quad('pane',*([(x,y+1.2,72.6),(x,y+1.2,66.8),(x,y+4,67.5),(x,y+4,72.6)]),tint=(.4,.5,.52),two=True)
    solid((x0+x1)/2,zB+.05,(x1-x0)/2,.1,y,y+1.6,0,f=30 if k=='A' else 31)   # край: открывается у дверей поезда
    # мебель, схемы, свет
    for q in(xp-3,xp+7,xp+22): bench_in(q,70.2,0,y)
    for q in(xp-5.5,xp+12.4,xp+25.6): box('plain',q,y,70.1,.7,2.6,.16,tint=(.12,.13,.14),col=True);sign('tot_bai' if k=='A' else'tot_syg',q,y+1.3,70.19,0,.62,2.4)
    box('steel',xp+10,y+3.35,72.6,3.6,.7,.12,tint=(.15,.16,.17));sign('led',xp+10,y+3.7,72.53,math.pi,3.3,.55,mat='signe');sign('led',xp+10,y+3.7,72.67,0,3.3,.55,mat='signe')
    for q in(xp+2,xp+18): sign('lrt_bai' if k=='A' else'lrt_syg',q,y+3.0,72.6,0,3.0);sign('lrt_bai' if k=='A' else'lrt_syg',q,y+3.0,72.58,math.pi,3.0)
    sign('linemap',xp-3,y+2.0,69.62,0,3) if False else None;box('steel',xp-1,y+1.2,69.55,3.2,.9,.05,tint=(.2,.2,.21));sign('linemap',xp-1,y+1.65,69.585,0,3.0,.7);sign('g_lrt',xp+11,2.2,69.39,math.pi,3.2);sign('p4',xp-2.2,1.6,69.39,math.pi,.7);sign('p1',xp-1.2,1.65,69.39,math.pi,.75)
    for q in(-1.4,0,1.4): box('steel',xp+q,.12,66.9,.24,1.0,.9,tint=(.6,.62,.65),col=True,bev=.03);sphere('emit',xp+q,1.16,66.6,.03,6,5,tint=(.2,1,.3) if q else RED)
    floorsign('blood',xp+20,y+.002,72,1,2);floorsign('blood',xp-1,.123,68,1,1.6);papers(x0+1,x1-1,69.8,74,y,18);papers(xp-3,xp+3,64,69,.12,8);bag(xp+24,68.4,.3,y);snowpile(x0+2,73.2,2.0,.8,.3,0,y);snowpile(xp,64.2,2.4,1.0,.25,0,.1)
    # потолок по фото: продольные синие рейки над платформой, светильники между ними, белые откосы
    BL=(.07,.24,.46);yc=y+3.75
    quad('dark',(x0,yc+.42,68.2),(x1,yc+.42,68.2),(x1,yc+.42,73.6),(x0,yc+.42,73.6))
    for i in range(13):
        z=68.35+i*.42
        if i in(4,9): continue
        a=x0+.2
        while a<x1-.3:
            L=min(rr(5,9),x1-.2-a);u=RN.random()
            if u<.10: pass
            elif u<.17: box('plain',a+L/2,yc-.55,z,L,.24,.09,rz=.13*(1 if RN.random()<.5 else -1),tint=BL)
            else: box('plain',a+L/2,yc,z,L,.26,.09,tint=tj(BL,.85,1.1),sub=2.2)
            a+=L+.02
    for z in(67.6,74.0): box('panel',(x0+x1)/2,yc-.02,z,x1-x0-.3,.06,1.0,tint=(1.05,1.08,1.1),sub=2)
    for i,q in enumerate(np.arange(x0+2.6,x1,4.2)):
        for zz in(70.03,72.13): on=(i*3+(zz>71))%4!=1;tubelamp(q,yc+.02,zz,1.6,0,COLDL,30 if on else 1,0,on=on)
    # тактильная дорожка, жёлтые указатели, белые кашпо с засохшими ветками
    box('plain',(x0+x1)/2,y,71.35,x1-x0-1,.008,.42,tint=(.13,.135,.15))
    for j in range(3): box('plain',(x0+x1)/2,y+.008,71.23+j*.12,x1-x0-1,.006,.04,tint=(.07,.07,.08))
    for q in(xp+1.5,xp+15): boardb('exity',q,y+3.05,71.3,math.pi/2,2.6,.30,d=.10,frame=(.55,.38,.02));boardb('exity',q,y+3.05,71.3,-math.pi/2,2.6,.30,d=.10,frame=(.55,.38,.02))
    for q,z,t in((xp+4.6,69.9,0),(xp+9.2,69.9,0),(xp+13.8,69.95,.9),(xp-6.3,67.4,0)):
        if t: box('panel',q,y+.05,z+.4,.42,.42,1.0,rx=0,tint=(1.1,1.1,1.1),bev=.02,col=True);sphere('bark',q,y+.12,z+1.2,.24,8,5,(.10,.08,.06),sy=.4)
        else:
            box('panel',q,y,z,.42,1.0,.42,tint=(1.1,1.1,1.1),bev=.02,col=True)
            for _ in range(9): cyl('bark',(q+rr(-.1,.1),y+.98,z+rr(-.1,.1)),(q+rr(-.4,.4),y+rr(1.4,1.95),z+rr(-.4,.4)),.012,.005,3,(.20,.15,.09),caps=False)
    for _ in range(26): box('pane' if RN.random()<.5 else'panel',rr(x0+1,x1-1),y+.004,rr(69.8,74.1),rr(.08,.3),.012,rr(.06,.22),ry=rr(0,3),tint=(.7,.8,.82))
    tubelamp(xp,4.56,68,1.6,0,COLDL,30,0);tubelamp(xp+11.2,7.1,68,1.4,0,COLDL,24,0);redlamp(xp+18.6,7.6,68,7)
def train():
    """вагон ЛРТ: центр x=0, пол y=8.0, ось z=LZ"""
    area('train');LZ=city.LZ;y=8.0;L=30.;W2=1.42;gr=(.17,.19,.20);DO=(-11.2,-3.8,3.8,11.2);dw=.72
    slab('terrazzo',-L/2,LZ-W2,L/2,LZ+W2,y,.12,(.55,.6,.62),sub=1.2);box('plain',0,7.12,LZ,L-1.5,.78,2.3,tint=(.03,.03,.034))
    def side(s):
        z=LZ+s*W2;o=1 if s>0 else -1
        def ext(xa,xb,ya,yb,m,t,uv=None,off=.0):
            zz=z+o*(.08+off);P=[(xa,ya,zz),(xb,ya,zz),(xb,yb,zz),(xa,yb,zz)];U=uv
            if s<0: P=[P[1],P[0],P[3],P[2]]
            quad(m,*P,tint=t,uv=U)
        def inn(xa,xb,ya,yb,m,t):
            P=[(xb,ya,z),(xa,ya,z),(xa,yb,z),(xb,yb,z)];P=P if s>0 else[P[1],P[0],P[3],P[2]];quad(m,*P,tint=t,sub=1.2)
        ed=[-L/2+1.6]
        for d in DO: ed+=[d-dw,d+dw]
        ed.append(L/2-1.6);u=signs.RECT['livery'];uv=signs.uv('livery')
        for i in range(0,len(ed),2):
            xa,xb=ed[i],ed[i+1]
            # ливрея кусками по 5 м
            n=max(1,round((xb-xa)/4.4))
            for q in range(n): a=xa+(xb-xa)*q/n;b=xa+(xb-xa)*(q+1)/n;f=(b-a)/4.6;q0=RN.random()*(1-min(1,f));U=[(uv[0][0]+(uv[1][0]-uv[0][0])*k,v) for k,v in((q0,uv[0][1]),(q0+min(1,f),uv[0][1]),(q0+min(1,f),uv[2][1]),(q0,uv[2][1]))];ext(a,b,7.55,8.85,'sign',(1,1,1),U)
            ext(xa,xb,8.85,8.95,'plain',gr);ext(xa,xb,10.05,10.35,'plain',gr);ext(xa,xb,10.35,10.75,'plain',(.05,.42,.50));inn(xa,xb,y,8.95,'panel',(.75,.8,.82));inn(xa,xb,10.05,10.5,'panel',(.9,.92,.94))
            m=max(1,round((xb-xa)/1.7));w=(xb-xa)/m
            for q in range(m):
                a=xa+q*w;ext(a,a+.14,8.95,10.05,'plain',gr);ext(a+w-.14,a+w,8.95,10.05,'plain',gr);inn(a,a+.14,8.95,10.05,'panel',(.7,.75,.77));inn(a+w-.14,a+w,8.95,10.05,'panel',(.7,.75,.77))
                if RN.random()>.14: quad('pane',(a+.14,8.95,z+o*.04),(a+w-.14,8.95,z+o*.04),(a+w-.14,10.05,z+o*.04),(a+.14,10.05,z+o*.04),tint=(.3,.38,.42),two=True)
            solid((xa+xb)/2,z+o*.04,(xb-xa)/2,.08,y,y+2.6,0,f=40)
        for d in DO:
            ext(d-dw,d+dw,10.05,10.75,'plain',gr);inn(d-dw,d+dw,10.05,10.5,'panel',(.9,.92,.94));ext(d-dw,d+dw,7.55,8.0,'plain',gr)
            if s>0:   # глухие двери с дальней стороны
                for e in(-1,1): leaf(d+e*dw/2,z,o,e)
                solid(d,z+.04,dw,.08,y,y+2.6,0,f=40)
    def leaf(x,z,o,e):
        w=dw;zz=z+o*.05
        for f in(1,-1):
            zc=zz+f*.02;P=lambda xa,xb,ya,yb:([(xa,ya,zc),(xb,ya,zc),(xb,yb,zc),(xa,yb,zc)] if f>0 else[(xb,ya,zc),(xa,ya,zc),(xa,yb,zc),(xb,yb,zc)])
            t=(.05,.42,.50) if f==o else(.7,.74,.76)
            quad('plain',*P(x-w/2,x+w/2,y,8.9),tint=t);quad('plain',*P(x-w/2,x+w/2,9.95,10.05),tint=t);quad('plain',*P(x-w/2,x-w/2+.16,8.9,9.95),tint=gr);quad('plain',*P(x+w/2-.16,x+w/2,8.9,9.95),tint=gr)
        quad('pane',(x-w/2+.16,8.9,zz),(x+w/2-.16,8.9,zz),(x+w/2-.16,9.95,zz),(x-w/2+.16,9.95,zz),tint=(.3,.38,.42),two=True)
    side(1);side(-1)
    # потолок, крыша
    pr=[(-1.5,10.75),(-1.3,11.05),(-.7,11.25),(.7,11.25),(1.3,11.05),(1.5,10.75)]
    for i in range(5): a,b=pr[i],pr[i+1];quad('plain',(-L/2+1.6,b[1],LZ+b[0]),(L/2-1.6,b[1],LZ+b[0]),(L/2-1.6,a[1],LZ+a[0]),(-L/2+1.6,a[1],LZ+a[0]),tint=(.34,.36,.38))
    quad('panel',(-L/2+1.6,10.5,LZ-W2),(L/2-1.6,10.5,LZ-W2),(L/2-1.6,10.5,LZ+W2),(-L/2+1.6,10.5,LZ+W2),tint=(.95,.97,1),sub=1.5)
    for x in(-8,8): box('plain',x,11.2,LZ,5.5,.3,1.6,tint=(.25,.27,.28),bev=.06)
    # носы
    for e in(-1,1):
        X=lambda t:e*(L/2-1.6+t);S=[(0,1.5,7.5,11.2),(.8,1.46,7.45,11.0),(1.5,1.3,7.45,10.4),(2.1,1.05,7.5,9.4),(2.35,.8,7.6,8.6)]
        for i in range(4):
            (t0,w0,b0,h0),(t1,w1,b1,h1)=S[i],S[i+1];m=9
            def rg(w,b,h): return [(-w,b),(-w,b+(h-b)*.42),(-w*.97,b+(h-b)*.75),(-w*.72,h-.06),(-w*.3,h),(w*.3,h),(w*.72,h-.06),(w*.97,b+(h-b)*.75),(w,b+(h-b)*.42),(w,b)]
            A_,B_=rg(w0,b0,h0),rg(w1,b1,h1)
            for j in range(9):
                Q=[(X(t0),A_[j][1],LZ+A_[j][0]),(X(t0),A_[j+1][1],LZ+A_[j+1][0]),(X(t1),B_[j+1][1],LZ+B_[j+1][0]),(X(t1),B_[j][1],LZ+B_[j][0])];Q=Q[::-1] if e>0 else Q;gl=i in(1,2) and 2<=j<=6;quad('carglass' if gl else'plain',*Q,tint=(.08,.1,.11) if gl else((.05,.42,.50) if j in(0,1,7,8) else gr))
        w,b,h=.8,7.6,8.6;P=[(X(2.35),b,LZ+w),(X(2.35),b,LZ-w),(X(2.35),h,LZ-w*.7),(X(2.35),h,LZ+w*.7)];quad('plain',*(P if e>0 else[P[1],P[0],P[3],P[2]]),tint=(.05,.05,.055))
        for s in(-1,1): sphere('emit',X(2.0),8.35,LZ+s*.92,.10,8,6,tint=(1.2,1.2,1.1) if e>0 else(1,.06,.04))
        # перегородка кабины
        x=e*(L/2-1.65);box('panel',x,y,LZ,.08,2.5,2*W2,tint=(.6,.64,.66));sign('led',x-e*.05,y+2.2,LZ,-e*math.pi/2,1.5,.25,mat='signe');sign('p2' if e>0 else'p4',x-e*.05,y+1.4,LZ-.7,-e*math.pi/2,.5);sign('g_look',x-e*.05,y+1.35,LZ+.45,-e*math.pi/2,1.2);solid(x,LZ,.1,W2,y,y+2.6,0,f=40)
    # сиденья, поручни, свет
    E=[-L/2+1.7]+[v for d in DO for v in(d-dw-.12,d+dw+.12)]+[L/2-1.7]
    for i in range(0,len(E),2):
        a,b=E[i],E[i+1];n=int((b-a)/.52)
        if n<1: continue
        for s in(-1,1):
            for q in range(n):
                xx=(a+b)/2+(q-(n-1)/2)*.52;t=(.05,.30,.36) if RN.random()>.1 else(.10,.14,.15);box('plain',xx,y+.38,LZ+s*(W2-.26),.47,.07,.46,tint=t,bev=.02);box('plain',xx,y+.45,LZ+s*(W2-.05),.47,.5,.06,tint=t,bev=.02)
            box('steel',(a+b)/2,y+.2,LZ+s*(W2-.12),n*.52,.18,.1,tint=(.4,.42,.44));solid((a+b)/2,LZ+s*(W2-.26),n*.26,.24,y,y+.8,0,f=40)
            for xx in((a+b)/2-n*.26-.03,(a+b)/2+n*.26+.03): cyl('steel',(xx,y,LZ+s*(W2-.5)),(xx,10.5,LZ+s*(W2-.5)),.018,.018,6,(.85,.62,.08),caps=False)
    for s in(-1,1): tube('steel',[(-L/2+1.8,y+1.95,LZ+s*.62),(L/2-1.8,y+1.95,LZ+s*.62)],.018,6,(.85,.62,.08))
    for i,x in enumerate(np.arange(-12.4,12.6,2.05)):
        on=(i*7)%5!=1
        for s in(-1,1): quad('emit' if on else'plain',(x-.8,10.485,LZ+s*.62-.07),(x+.8,10.485,LZ+s*.62-.07),(x+.8,10.485,LZ+s*.62+.07),(x-.8,10.485,LZ+s*.62+.07),tint=(.75,.88,1) if on else(.2,.2,.2))
    for x in(-7.6,7.6): sign('linemap',x,y+2.28,LZ-W2+.012,0,2.4,.3);sign('linemap',x,y+2.28,LZ+W2-.012,math.pi,2.4,.3)
    floorsign('blood',-6.2,y+.002,LZ+.2,0,1.5);floorsign('blood',8.4,y+.002,LZ-.3,1,1.2);papers(-13,13,LZ-.8,LZ+.8,y,10);bag(12.2,LZ+.9,0,y)
    # створки со стороны платформы
    for nm,e in(('tdl',-1),('tdr',1)):
        area(nm)
        for d in DO: leaf(d+e*dw/2,LZ-W2,-1,e)
    area('train')
    for d in DO: solid(d,LZ-W2-.04,dw,.08,y,y+2.6,0,f=41)
def gate():
    area('d_gate')
    for s,z0,z1 in((1,-9.4,-7.03),(-1,-6.97,-4.6)):
        m=(z0+z1)/2;w=z1-z0
        for y in(.15,1.2,2.4): box('steel',-45,y,m,.07,.07,w,tint=(.3,.31,.32))
        for z in(z0+.04,m,z1-.04): box('steel',-45,.12,z,.07,2.4,.07,tint=(.3,.31,.32))
        box('metal',-45.02,.2,m,.03,2.2,w-.06,tint=(.5,.52,.5))
    boardb('kara',-44.92,1.5,-7,math.pi/2,2.6);solid(-45,-7,.15,2.45,0,3,0,f=10)
def build():
    for i,(f,a) in enumerate(((under,()),(cafe,()),(pharm,()),(stair,()),(flat,()),(arch,()),(lobby,()),(sph,()),(lift,()),(lrt,('A',)),(lrt,('B',)),(train,()),(gate,()))): RN.seed(200+i);f(*a)
    area('out')

def lrt_extra(k):
    """то, что добавлено к станции после расчёта света: закрытые щели между стенами и перроном, щит над входом"""
    area('xlrt'+k);xp=city.ST[k];d=city.LZ-76.;W_=(1,1.02,1.04);z0,z1=66.65+d,69.5+d
    wallx('panel',xp-3.5,xp+19.1,z1,5.98,7.22,.2,tint=W_,sub=1.3);wallz('panel',z0,z1,xp-3.6,5.98,7.22,.2,tint=W_,sub=1.3);wallz('panel',z0+.1,z1-.1,xp+3.55,4.78,7.22,.14,tint=W_,sub=1.3)
    wallx('panel',xp-3.6,xp+3.6,z0,5.98,7.22,.2,tint=(.10,.12,.14),sub=1.3)
    box('panel',xp+19.1,0,(z0+z1)/2,.2,7.22,z1-z0,tint=W_,sub=1.3)
    box('plain',xp+3.65,5.62,(z0+z1)/2,.06,.66,2.6,tint=(.03,.16,.20));sign('lrt_bai' if k=='A' else'lrt_syg',xp+3.69,5.95,(z0+z1)/2,math.pi/2,2.3,.42)
    for q in(-.02,): box('plain',xp+3.63,4.62,(z0+z1)/2,.06,.14,z1-z0-.2,tint=(.75,.52,.05))
def train_extra():
    """нос вагона: табло, дворники, буфер, сцепка"""
    area('xtrain');LZ=city.LZ;L=30.
    for e in(-1,1):
        X=lambda t:e*(L/2-1.6+t)
        box('plain',X(1.95),7.28,LZ,.9,.34,2.1,tint=(.05,.055,.06),bev=.06);cyl('dark',(X(2.3),7.5,LZ),(X(2.75),7.5,LZ),.10,.10,8,(.12,.12,.13));box('dark',X(2.78),7.36,LZ,.14,.28,.34)
        sign('led',X(1.02),10.62,LZ,e*math.pi/2,1.5,.24,mat='signe',rx=-.45)
        for s in(-1,1): tube('dark',[(X(2.16),9.36,LZ+s*.55),(X(1.86),9.92,LZ+s*.16)],.018,4,(.05,.05,.05));box('dark',X(2.27),8.02,LZ+s*.86,.26,.34,.46,ry=e*s*.55,tint=(.04,.045,.05),bev=.03);box('emit',X(2.36),8.12,LZ+s*.90,.12,.13,.30,ry=e*s*.55,tint=(1.5,1.5,1.35) if e>0 else(1.3,.07,.05))
        box('plain',X(2.40),8.62,LZ,.05,.10,1.3,tint=(.05,.42,.50))
