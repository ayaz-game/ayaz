"""Стилобаты: поднятые дворы с паркингом под ними. Двор — всё, что между домами одного ЖК, если внутрь не заходит дорога"""
import json,os,sys,math
import numpy as np,realmap as RM,places as PL
from shapely.geometry import Polygon,LineString,Point,box as sbox
from shapely.ops import unary_union
from shapely.strtree import STRtree
OUT='/home/claude/ayaz3/build/real/decks.json';H=3.0
HALF=dict(primary=4.9,secondary=4.6,trunk=4.9,tertiary=3.6,residential=2.9,unclassified=2.9,living_street=2.6,service=1.7)
def big(g): return max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g
def make():
    D=RM.load();skip=PL.GONE|PL.QUIET_ID if hasattr(PL,'QUIET_ID') else PL.GONE
    B=[]
    for b in D['b']:
        g=Polygon(b['p']).buffer(0);g=big(g)
        if g.is_empty or b['i'] in skip: continue
        B.append((b,g))
    hs=[(b,g) for b,g in B if b['use'] in('дом','офис') and b['h']>=24 and g.area>120 and math.hypot(*(np.array(g.centroid.coords[0])))>420]
    rd=[LineString(p).buffer(HALF[k]+(3.4 if k!='service' else 1.6)) for k,p in D['roads'] if k in HALF and len(p)>1 and LineString(p).length>5];RT=STRtree(rd);BT=STRtree([g for _,g in B])
    hold=[Polygon(p) for f in('hull','hull2','hull3') for p in json.load(open('/home/claude/ayaz3/build/real/%s.json'%f)) if len(p)>2]
    import lrt
    rail=unary_union([LineString([q[:2] for q in lrt.samples(L,16.)]).buffer(9) for L in lrt.LINES]);stay=unary_union([Polygon(p).buffer(3) for p in PL.HUL]+hold+[rail]+[Point(a,b).buffer(c) for a,b,c in PL.HOLY]+[sbox(a,c,b,d) for a,b,c,d,*_ in PL.PATCH])
    near=unary_union([g.buffer(16.5,join_style=2,mitre_limit=1.6) for _,g in hs]).buffer(-16.4,join_style=2,mitre_limit=1.6);near=list(near.geoms) if hasattr(near,'geoms') else [near];T=STRtree([g for _,g in hs]);O=[]
    for R in near:
        ids=[k for k in T.query(R) if R.contains(hs[k][1].representative_point())]
        if not ids: continue
        U=unary_union([hs[k][1] for k in ids]);X=R.difference(unary_union([rd[k] for k in RT.query(R)])).difference(stay)
        oth=[B[k] for k in BT.query(R) if not any(B[k][0]['i']==hs[q][0]['i'] for q in ids)];X=X.difference(unary_union([g.buffer(1.5) for b,g in oth if b['h']>6 or g.area>90]))
        X=X.buffer(-3.2,join_style=2).buffer(3.2,join_style=2)
        for P in(X.geoms if hasattr(X,'geoms') else [X]):
            if P.is_empty or P.area<420 or P.area>11000: continue
            P=Polygon(P.exterior).simplify(.8).buffer(0);yard=P.difference(U).area;on=[hs[k][0]['i'] for k in ids if hs[k][1].intersection(P).area>.5*hs[k][1].area]
            if yard<330 or not on: continue
            P=big(unary_union([P]+[hs[k][1].buffer(.3,join_style=2) for k in ids if hs[k][0]['i'] in on]));P=Polygon(P.exterior).simplify(.5)
            O.append(dict(p=[[round(a,2),round(b,2)] for a,b in P.exterior.coords[:-1]],b=on,y=round(yard)))
    # большой двор у канала: весь квартал на одном стилобате, под ним торговый центр
    px=[(110,290),(175,205),(480,245),(735,300),(850,420),(930,480),(880,570),(830,602),(695,655),(640,640),(548,622),(455,640),(283,600),(275,560),(215,600),(150,600),(85,585),(20,540),(20,420)];c_,s_=math.cos(math.radians(14)),math.sin(math.radians(14))
    G=Polygon([(-1450+((a-476)*.374*c_+(b-496)*.374*s_)*.52,215+(-(a-476)*.374*s_+(b-496)*.374*c_)*.52) for a,b in px]).buffer(0)
    G=big(G.difference(unary_union([rd[k] for k in RT.query(G) if D['roads'][k][0] not in('service',)] if len(rd)==len(D['roads']) else [rd[k] for k in RT.query(G)])));gi=[k for k in range(len(hs)) if hs[k][1].intersection(G).area>.5*hs[k][1].area];G=big(unary_union([G]+[hs[k][1].buffer(.3,join_style=2) for k in gi]));G=Polygon(G.exterior).simplify(.5)
    O=[o for o in O if not Polygon(o['p']).buffer(0).intersects(G)]+[dict(p=[[round(a,2),round(b,2)] for a,b in G.exterior.coords[:-1]],b=[hs[k][0]['i'] for k in gi],y=9999,h=6.0,g=1)]
    # лестницы и въезды в паркинг: на свободных сторонах, что смотрят на дорогу
    RL_=STRtree([LineString(p) for k,p in D['roads'] if k in HALF and len(p)>1]);LN=[LineString(p) for k,p in D['roads'] if k in HALF and len(p)>1];AB=[g for _,g in B]
    for n,o in enumerate(O):
        P=Polygon(o['p']).buffer(0);o.setdefault('h',H);C=np.array(P.exterior.coords);ccw=P.exterior.is_ccw;need=o['h']*1.12+1.6;K=[]
        for a,b in zip(C,C[1:]):
            l=np.hypot(*(b-a))
            if l<5.2: continue
            u=(b-a)/l;nn=np.array([u[1],-u[0]])*(1 if ccw else -1)
            for t in np.arange(2.7,l-2.5,3.):
                m=a+u*t;Z=Polygon([m-u*2.1+nn*.35,m+u*2.1+nn*.35,m+u*2.1+nn*need,m-u*2.1+nn*need])
                if any(AB[k].intersects(Z) for k in BT.query(Z)) or P.buffer(-.1).intersects(Z) or any(AB[k].distance(Point(m-nn*1.2))<.8 for k in BT.query(Point(m-nn*1.2).buffer(1))) or stay.intersects(Z): continue
                e=Point(m+nn*need);q=RL_.query(e.buffer(40));dr=min((LN[k].distance(e) for k in q),default=60)
                if any(rd[k].buffer(-1.5).intersects(Z) for k in RT.query(Z)): continue
                K.append((dr,m,nn,min(t,l-t)))
        K.sort(key=lambda e:e[0]-min(e[3],6)*.8);S=[];W=[]
        for dr,m,nn,_ in K:
            if len(S)<(5 if o.get('g') else 3) and all(np.hypot(*(m-np.array(q[:2])))>(26 if len(S)<2 else 34) for q in S): S.append([round(float(v),3) for v in(*m,*nn)])
        for dr,m,nn,_ in K:
            if len(W)<2 and all(np.hypot(*(m-np.array(q[:2])))>7 for q in S) and all(np.hypot(*(m-np.array(q[:2])))>30 for q in W): W.append([round(float(v),3) for v in(*m,*nn)])
        o['s']=S;o['w']=W
    O=[o for o in O if o['s']]
    json.dump(O,open(OUT,'w'));return O
if __name__=='__main__':
    O=make();print('стилобатов',len(O),'домов на них',sum(len(o['b']) for o in O),'двор средний',np.mean([o['y'] for o in O]))
