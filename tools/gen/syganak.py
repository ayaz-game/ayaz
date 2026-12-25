# Улица Сыганак: министерство буквой «П», эстакада ЛРТ, большой комплекс
from kit import *
import city,texts
from skyline import ext,rect,orient
ZN,ZS=98.,122.                    # кромки проезжей части
def adp_tower(x,z,w,d,h,bands,crown=True,base=0,fins=()):
    """стеклянная пластина: тёмно-бирюзовое стекло, пояса жалюзи, открытая рама наверху"""
    G=(.10,.20,.23);LV=(.30,.33,.34)
    if base: ext('fac_adp',rect(x,z,w+3,d+3),0,base,G,rt=(.4,.42,.42));ext('plain',rect(x,z,w+3.4,d+3.4),base,base+1,LV,'plain',LV)
    ext('fac_adp',rect(x,z,w,d),base,h,G)
    for f in bands:
        y=h*f;ext('fac_side',rect(x,z,w+.5,d+.5),y,y+4.4,(.26,.30,.31),None)
        for q in(y,y+4.4): ext('plain',rect(x,z,w+.9,d+.9),q-.25,q+.25,LV,'plain',LV)
    for sx in(-1,1):
        for sz in(-1,1): cyl('plain',(x+sx*(w/2+.15),0,z+sz*(d/2+.15)),(x+sx*(w/2+.15),h+(8 if crown else 1),z+sz*(d/2+.15)),.55,.55,4,(.42,.47,.48),caps=False)
    for t in fins:
        for sz in(-1,1): box('plain',x+t*w,0,z+sz*(d/2+.45),.5,h+.5,.9,tint=(.42,.47,.48))
        for sx in(-1,1): box('plain',x+sx*(w/2+.45),0,z+t*d,.9,h+.5,.5,tint=(.42,.47,.48))
    if crown:
        ext('dark',rect(x,z,w-4,d-4),h,h+6,(1,1,1),'roof',(.2,.2,.2));y=h+8
        for a,b,ww,dd in((x,z-d/2,w+1,1.2),(x,z+d/2,w+1,1.2),(x-w/2,z,1.2,d+1),(x+w/2,z,1.2,d+1)): box('plain',a,y-1.6,b,ww,1.6,dd,tint=(.42,.47,.48))
        for i in range(1,5): t=-.5+i/5;cyl('plain',(x+t*w,h,z-d/2),(x+t*w,y,z-d/2),.25,.25,4,(.36,.40,.41),caps=False)
def far():
    # главная башня стоит точно за Байтереком, если смотреть с севера; рядом офисные и жилые башни
    adp_tower(2,163,23,30,214,(.27,.585,.93),base=54);city.crane(2,150,222,.7) if False else None
    adp_tower(50,164,25,34,66,(.86,),False,fins=(-.25,0,.25));adp_tower(-33,166,18,42,30,(),False,fins=(-.3,-.1,.1,.3));adp_tower(40,216,34,17,70,(.88,),False,fins=(-.2,.2));adp_tower(-32,214,32,18,40,(),False,fins=(-.2,.2))
    ext('fac_adp',rect(16,180,108,86),0,13,(.16,.24,.26),rt=(.46,.46,.45))
    for a,b,h,t in((-20,150,18,(.5,.48,.44)),(26,192,17,(.6,.6,.58))): box('plain',a,13,b,20,h-13,14,tint=t)
def ministry():
    """белое здание с крыльями между парком и Сыганаком: портик, тёмное остекление, медный шатёр"""
    W=(.78,.77,.73);D=(.86,.85,.81);cx=-4;z0,z1=68.,81.;H=12.4
    def bar(x,z,w,d,h=H):
        ext('fac_mfa',rect(x,z,w,d),1.2,h,W,rt=(.62,.62,.62));ext('granite',rect(x,z,w+.5,d+.5),0,1.3,(.72,.70,.66),None);ext('plain',rect(x,z,w+1.0,d+1.0),h-.2,h+.55,D,'plain',(.55,.55,.55));ext('plain',rect(x,z,w+.5,d+.5),h*.52,h*.52+.35,D,None);solid(x,z,w/2+.25,d/2+.25,0,h)
    bar(cx,(z0+z1)/2,66,z1-z0)
    for s in(-1,1): bar(cx+s*30.5,79,13,26,H+.9);[box('plain',cx+s*30.5+q,1.3,65.85,.55,H-1,.5,tint=D) for q in np.linspace(-5.6,5.6,6)]
    for f,z in((-1,z0),(1,z1)):
        # портик с колоннами и тёмным стеклом
        ext('fac_dark',rect(cx,z+f*.35,20,.7),1.2,H+1.4,(.10,.16,.20),None)
        for i in range(8): cyl('plain',(cx-10.5+i*3,1.2,z+f*3),(cx-10.5+i*3,H-.4,z+f*3),.52,.46,14,D);solid(cx-10.5+i*3,z+f*3,.5,.5,0,H)
        box('plain',cx,H-.4,z+f*1.9,24,2.2,4.4,tint=D);box('plain',cx,H+1.8,z+f*1.9,25,.4,5,tint=W)
        for i in range(4): box('granite',cx,.3*i,z+f*(5.6-i*.55)-f*.0,24-i*.6,.3,.0+1.1*(4-i),tint=(.8,.78,.74)) if False else None
        for i in range(4): y=.3*(i+1);zz=z+f*(1.9+(3-i)*.45);box('granite',cx,y-.3,z+f*(2.2+(3-i)*.45)/1,24,.3,4.4,tint=(.82,.80,.76));solid(cx,z+f*(2.2+(3-i)*.45),12,2.2,y-.3,y)
        for q in range(5): box('dark',cx-6+q*3,1.2,z+f*.78,1.9,3.2,.06,tint=(1,1,1))
    lathe('plain',[(9.6,H+2.2),(9.6,H+2.9),(8.8,H+3.0),(4.4,H+6.2),(1.2,H+8.6),(0,H+9.0)],cx,0,(z0+z1)/2,16,(.23,.12,.08));ext('fac_mfa',rect(cx,(z0+z1)/2,21,11),H,H+2.6,W)
    # следы обороны и мародёрства
    for x in(-13,-7,-1,5): sandbags(cx+x+3,64.6,rr(-.08,.08),5,3)
    for x,z,r in((-20,63.6,.1),(16,63.4,-.2),(-24,90,.4),(8,88.5,1.3)): barrel(x,z)
    for i in range(16): crate(rr(-22,14),rr(86.5,90.5),rr(.35,.75),rr(0,3))
    papers_(-26,18,83.5,94,34)
    boardb('evak',cx,6.0,z1+4.3,0,6.5)
def papers_(x0,x1,z0,z1,n):
    for _ in range(n): x,z=rr(x0,x1),rr(z0,z1);box('plain',x,.012,z,.21,.004,.30,ry=rr(0,3),tint=tj((.72,.70,.64),.6,1))
def shopback(x0,x1,z,h=3.6):
    """разграбленные витрины вдоль улицы, лицом на юг"""
    x=x0;ids=['azyk','dari','obmen','phone','salon','gul'];k=0
    while x<x1-4:
        w=min(rr(6.5,8.5),x1-x);id=ids[k%len(ids)];k+=1;id=id if id in signs.RECT else'azyk'
        box('plain',x,0,z+.25,.7,h+1.2,.6,tint=(.70,.66,.58));n=3;d=(w-.8)/n
        for i in range(n):
            a=x+.4+i*d;c=a+d/2;u=RN.random()
            if u<.4: quad('dark',(a,.35,z+.03),(a+d,.35,z+.03),(a+d,h-.5,z+.03),(a,h-.5,z+.03));[box('wood',c+rr(-.1,.1),.5+q*.62,z+.12,d+rr(0,.3),.24,.04,rz=rr(-.12,.12),tint=tj((.75,.68,.6),.55,.95)) for q in range(4)]
            elif u<.7:
                for q in range(9): box('metal',c,.3+q*.33,z+.10,d-.08,.30,.05,rx=.22,tint=(.42,.44,.47))
            else: quad('dark',(a,.35,z+.03),(a+d,.35,z+.03),(a+d,h-.5,z+.03),(a,h-.5,z+.03));quad('pane',(a+.04,.35,z+.14),(a+d-.04,.35,z+.14),(a+d-.04,1.2+rr(0,1),z+.14),(a+.04,1.4+rr(0,1.4),z+.14),tint=(.3,.36,.38))
            box('steel',a,0,z+.12,.07,h-.4,.12,tint=(.6,.62,.64))
        boardb(id,x+w/2,h+.35,z+.32,0,min(w-1.2,5.6),.8);x+=w
def street():
    ye=(.62,.44,.10);wt=(.6,.6,.58);L=lambda x,z,l,w,t:quad('paint',(x,.012,z+w/2),(x+l,.012,z+w/2),(x+l,.012,z-w/2),(x,.012,z-w/2),tint=t)
    for x in np.arange(-98,116,6.):
        for z in(102.2,117.8):
            if RN.random()<.75: L(x,z,3,.13,wt)
    for x in np.arange(-98,116,4.): 
        for z in(ZN+.4,ZS-.4):
            if RN.random()<.8: L(x,z,3.9,.12,wt)
    for z in(ZN-.12,ZS+.12):
        for x in np.arange(-100,118,3.):
            if -69<x<-46 or(z<100 and(55<x<70 or -82<x<-68)): continue
            box('granite',x+1.5,-.04,z,2.98,.16,.22,tint=(.8,.8,.8))
    # заснеженные затворы: восток — контейнеры и автобус, запад — баррикада
    for i,(x,z,c) in enumerate(((106,91.5,(.35,.10,.07)),(101,118.4,(.10,.20,.30)),(100.6,125.6,(.30,.28,.12)))): box('metal',x,0,z,6.1,2.6,2.5,ry=rr(-.12,.12),tint=c,col=True)
    bus_(-100.6,104,.36,(.07,.25,.15));bus_(-104.4,119,1.25,(.55,.57,.6))
    for z in(96,111.8,124): jersey(-99.6,z,math.pi/2+rr(-.3,.3))
    # карантинная стена делит улицу: пройти на запад можно только поездом
    boardb('kara',-44.7,2.2,94.4,0,3);[cyl('steel',(-44.7+q,0,94.3),(-44.7+q,2.2,94.3),.05,.05,6,(.3,.3,.3)) for q in(-1.2,1.2)]
    # машины, застрявшие под эстакадой
    CL=[(.75,.75,.77),(.12,.13,.15),(.42,.43,.45),(.50,.12,.10),(.10,.13,.28),(.82,.82,.80),(.36,.30,.20)]
    for n,x,z,r in((0,-33,101.5,1.55),(3,-24,101.2,1.6),(1,-20,105,1.45),(4,-8,118.6,-1.5),(2,2,102.2,1.9),(5,11,101.4,1.6),(0,22,118.8,-1.6),(3,30,118,-1.35),(1,48,119,-1.6),(2,95,102,1.5),(4,103,118.7,-1.62),(0,108,102.4,1.7),(5,-90,102.6,1.6),(1,-84,118.4,-1.5),(3,-91,111.5,.5)): car(n,x,z,r,CL[RN.randrange(7)],0,noglass=.4,open_=('L',) if RN.random()<.35 else())
    car(2,38,102.6,1.2,(1,1,1),0,burnt=True);car(0,-12,102.4,2.0,(1,1,1),0,burnt=True);fire(37.0,.45,101.4,1.0,'wreck');btr_(80,119,1.9)
    # остановка, лампы, деревья
    city.busstop(31,95.2,0);boardb('syg_st',26,3.4,95.4,0,2.2) if False else roadsign('syg_st',52.6,95.6,0,1.9,H=3);roadsign('syg_st',-70.4,96.0,0,1.9,H=3)
    for x in(-90,-40,-14,16,46,98): disclamp(x,96.4 if x!=46 else 95.2,12)
    for x in(-88,-34,-2,26,58,92): disclamp(x,123.6,12)
    for x in(-36,-28,14,22): TREES.append(['birch',x+rr(-1,1),87+rr(-1.5,1.5),rr(0,6),rr(.75,1.0)])
    for x in(-32,-22,18,34,64,76,96,106): TREES.append(['fir' if x%4 else'birch',x,125.4,rr(0,6),rr(.6,.85)]);box('granite',x,0,125.4,1.5,.45,1.5,tint=(.8,.8,.8),col=True)
    for x,z,a,b,h in((-38,94,3,1.6,.9),(6,96.5,3,1.2,.7),(44,126.6,3,1.4,.8),(88,96.2,3.4,1.3,.9),(112,124,3,2,1.2),(-94,97,3,1.5,1.0),(-72,125.6,3,1.5,.9)): snowpile(x,z,a,b,h)
    for x,z in((-6,95),(-4.9,95.4),(20,126),(21,125.6),(73,95.6)): barrel(x,z,tint=(.42,.30,.2))
    for x,z,r in((12,124.6,.6),(-20,95.4,1.4),(67,124.8,.3)): bag(x,z,r)
    for x,z,r in((-25,123.8,.4),(88,95.0,2)): city_cart(x,z,r)
def city_cart(x,z,r): import decay;decay.cart(x,z,r,1 if r>1 else 0);decay.goods(x-3,x+3,z-1.2,z+1.4,9)
def bus_(x,z,r,c): city.bus(x,z,r,c,y=0)
def btr_(x,z,r): city.btr(x,z,r)
def alley():
    """южный вход в парк: брошенный пост и забор с надписью"""
    for n,x,z,r in((3,71,68,.1),(1,74.5,80,3.0)): car(n,x,z,r,(.4,.41,.43),float(city.h_ground(x,z)),noglass=.5)
    box('concrete',79.9,-.1,75,.30,2.7,5.4,tint=(.8,.8,.78),col=True)
    jersey(52,66,.2);jersey(55,66.4,-.1);sandbags(48.6,66.4,.1,5,4);barrel(58.6,67.2)
    for x,z in((46,80),(68,79)): disclamp(x,z,12)
def adp_front():
    """первые этажи большого комплекса вдоль Сыганака"""
    z=128.8;G=(.10,.17,.20);LV=(.42,.47,.48)
    ext('fac_adp',[(-42,z),(78,z),(78,z+8),(-42,z+8)],4.6,13.2,(.14,.22,.25),rt=(.5,.5,.5));box('plain',18,4.3,z-.5,120.4,.5,1.6,tint=LV);box('plain',18,13,z-.2,120.4,.7,.9,tint=LV);box('dark',18,0,z+2.4,119,4.4,.1);box('concrete',18,4.35,z+1.2,119,.1,2.6,tint=(.4,.4,.4))
    for i in range(41):
        x=-42+i*3
        box('plain',x,0,z-.1,.45,4.4,.5,tint=LV)
        if i<40:
            u=RN.random();en=17<=i<=20
            if en: continue
            if u<.6: quad('pane',(x+2.8,.1,z),(x+.2,.1,z),(x+.2,4.3,z),(x+2.8,4.3,z),tint=(.12,.2,.22),two=True)
            elif u<.85: [box('wood',x+1.5+rr(-.1,.1),.3+q*.55,z-.1,2.9,.26,.05,rz=rr(-.1,.1),tint=tj((.72,.64,.55),.6,1)) for q in range(5)]
            else: quad('pane',(x+2.8,.1,z),(x+.2,.1,z),(x+.2,1.4,z),(x+2.8,2.6,z),tint=(.12,.2,.22),two=True);[box('pane',x+rr(.2,2.8),.01,z-rr(.2,1.4),rr(.1,.4),.015,rr(.1,.3),ry=rr(0,3),tint=(.7,.8,.82)) for _ in range(8)]
    # вход: тёмный проём, завал изнутри, козырёк
    box('plain',15,4.7,z-3,13,.35,6,tint=LV);[cyl('plain',(q,0,z-5.6),(q,4.7,z-5.6),.18,.18,8,LV) for q in(9.4,20.6)];[solid(q,z-5.6,.2,.2,0,4.7) for q in(9.4,20.6)]
    rubble(15,z+1.6,34,.8,0,'concrete',(.6,.6,.6),3.6)
    for i in range(9): crate(10+i*1.2+rr(-.2,.2),z+rr(.2,1.2),rr(.6,1.0),rr(0,2));
    texts.put('АБУ-ДАБИ ПЛАЗА',15,5.5,z-5.98,math.pi,1.1,.18,'plain',(.75,.78,.78)) if True else None
    solid(18,z+.9,60.5,.95,0,14)
    # соседние кварталы на той же линии
    ext('fac_beige',rect(100,141,40,24),0,26,(.68,.62,.52));ext('plain',rect(100,141,41,25),25.6,26.6,(.74,.70,.62),'plain',(.4,.4,.4));solid(99,z+.9,20,.95,0,8);ext('fac_beige',rect(-86,142,33,26),0,31,(.70,.64,.54));ext('plain',rect(-86,142,34,27),30.6,31.6,(.74,.70,.62),'plain',(.4,.4,.4));solid(-85.5,z+.9,17,.95,0,8);solid(-57,z+.6,12,.6,0,4);solid(-43.6,z+.5,2,.7,0,4)
    for i in range(8): x=82+i*5;box('plain',x,0,z-.05,.8,26,.7,tint=(.76,.71,.62))
    for i in range(7): x=-101+i*5.2;box('plain',x,0,z-.05,.8,31,.7,tint=(.76,.71,.62))
DM=160.                               # министерство: на своём месте по карте, между парком и Сыганаком
def build():
    area('out');RN.seed(301);shifted(ministry,DM);RN.seed(302);shifted(street,city.DS);RN.seed(303);alley();RN.seed(304);shifted(adp_front,city.DS)
