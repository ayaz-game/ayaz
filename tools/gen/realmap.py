"""Настоящая карта 1:1 из модели: дома (Blosm) + дороги, вода, тропы (первая модель). Координаты: метры, Байтерек (0,0), x вдоль бульвара на восток, z на юг"""
import pickle,json,numpy as np,os
from shapely.geometry import Polygon,MultiPolygon,LineString,box as sbox
from shapely.ops import unary_union
B_='/home/claude/ayaz3/build/real/';SRC='/home/claude/astana_src/raw.pkl'
A_=-14.25;t_=np.radians(A_);U=np.array([np.cos(t_),np.sin(t_)]);R=np.array([U[1],-U[0]]);KS=np.array([-2690.,860.]);X=np.load(B_+'X.npy');Ai=np.linalg.inv(X[:2])
def gold(p): q=np.asarray(p,float)[...,:2]-KS;return np.stack([q@U-1938.6,q@R-8],-1)
def gnew(p): return gold((np.asarray(p,float)[...,:2]-X[2])@Ai)
def foot(v,f):
    """контур дома: проекция граней, смотрящих вверх или вниз"""
    P=[]
    for q in f:
        a=v[list(q)];n=np.zeros(3)
        for i in range(len(a)): n+=np.cross(a[i-1],a[i])
        l=np.linalg.norm(n)
        if l>1e-3 and abs(n[2])/l>.5:
            p=Polygon(a[:,:2]);p=p if p.is_valid else p.buffer(0)
            if p.area>.5: P.append(p)
    if not P: return None
    return max(P,key=lambda p:p.area) if len(P)<=2 else unary_union([p.buffer(.05) for p in P])
def make():
    d=pickle.load(open(B_+'b.pkl','rb'));o=[]
    for i,b in enumerate(d['B']):
        v=b['v'].astype(float);h=float(v[:,2].max());g=foot(v,b['f'])
        if g is None: continue
        g=max(g.geoms,key=lambda q:q.area) if isinstance(g,MultiPolygon) else g
        if g.geom_type!='Polygon' or g.area<9: continue
        g=g.simplify(.35);P=gnew(np.array(g.exterior.coords)[:-1]);t=b['t'];lo=max(0,float(v[:,2].min()));o.append(dict(i=i,p=np.round(P,2).tolist(),h=round(h,1),y=round(lo,1),n=t.get('name',''),k=t.get('building',''),L=t.get('building:levels',''),t={k:t[k] for k in('amenity','shop','office','addr:street','addr:housenumber','light_rail','roof:shape','name:ru','layer','construction','leisure','tourism') if k in t}))
    S=pickle.load(open(SRC,'rb'));sc=S['map_3.osm_buildings']['scale'][0];O=dict(b=o,roads=[],paths=[],water=[],green=[],rail=[]);R_=(-7600,4600,-6500,13500)
    def inr(P): return P[:,0].max()>R_[0] and P[:,0].min()<R_[1] and P[:,1].max()>R_[2] and P[:,1].min()<R_[3]
    for n,q in S.items():
        if 'osm_' not in n: continue
        k=n.split('osm_')[1]
        if q['k']=='curve':
            for sp in q['sp']:
                P=gold(np.asarray(sp)[:,:2]/sc)
                if inr(P): (O['roads'] if k.startswith('roads') else O['rail'] if k=='railways' else O['paths']).append([k.split('_')[-1],np.round(P,1).tolist()])
        elif k in('water','forest','vegetation'):
            for a,l in zip(q['ls'],q['lt']):
                P=gold(q['v'][q['li'][a:a+l]]/sc)
                if len(P)>2 and inr(P): O['water' if k=='water' else'green'].append(np.round(P,1).tolist())
    json.dump(O,open(B_+'real.json','w'),ensure_ascii=False,separators=(',',':'));print({k:len(v) for k,v in O.items()},os.path.getsize(B_+'real.json')/1e6);return O
import re,math,random
_=None
rx=lambda p:re.compile(p,re.I)
R_SCH=rx('мектеп|школ|балабақша|детский сад|лицей|гимназ|school|kinder|колледж|college|университет|university|академия');R_MED=rx('аурухана|больниц|емхана|диагност|медицин|поликлин|clinic|госпитал|роддом|жедел')
R_SPO=rx('арена|сарайы|теннис|спорт|велотрек|мұз айдыны|алау|бассейн');R_MALL=rx(r'\bтрц\b|\bтц\b|\bmall\b|молл|плаза молл|базар|bazaar');R_HOT=rx('hotel|отель|қонақ')
def sat(P,x0,z0,m=.374,o=(476,496)):
    """точки со спутникового снимка → координаты игры (сетка улиц повёрнута на 14°)"""
    c,s=math.cos(math.radians(14)),math.sin(math.radians(14));return [[round(x0+((a-o[0])*c+(b-o[1])*s)*m*.52,1),round(z0+((b-o[1])*c-(a-o[0])*s)*m*.52,1)] for a,b in P]
CANAL=[[(352,258),(400,268),(520,268),(600,250),(660,235),(800,172),(838,200),(943,300),(940,320),(850,380),(825,455),(700,430),(330,355)],[(-140,160),(0,163),(60,180),(295,235),(300,250),(285,290),(150,265),(130,310),(0,290),(-140,280)]]
def use(b):
    """чем занято здание: жильё, школа, магазин… — чтобы не ставить жилые фасады куда попало"""
    k,n,t=b['k'],b['n'],b['t'];g=Polygon(b['p']);A=g.area;th=2*A/max(1,g.length)
    if t.get('amenity')=='place_of_worship' or k in('mosque','church','chapel'): return 'храм'
    if t.get('shop')=='car': return 'авто'
    if t.get('shop') in('mall','department_store') or R_MALL.search(n) and k!='apartments' or k=='retail' and A>2400: return 'тц'
    if t.get('shop') in('supermarket','furniture','doityourself','hardware') or k in('retail','supermarket'): return 'магазин'
    if k in('school','kindergarten','college','university') or R_SCH.search(n) and k!='apartments': return 'школа'
    if k in('hospital','clinic') or t.get('amenity') in('clinic','hospital') or R_MED.search(n) and k!='apartments': return 'больница'
    if k in('stadium','sports_centre','pavilion') or t.get('leisure') or R_SPO.search(n) and k!='apartments': return 'спорт'
    if k in('apartments','residential','dormitory'): return 'дом' if A>200 else 'малое'
    if k in('office','commercial','public','government','civic','hotel') or t.get('office') or R_HOT.search(n) or t.get('amenity') in('courthouse','townhall','bank','police','theatre','library','events_venue'): return 'офис'
    if k!='yes': return 'иное'
    if A<250: return 'малое'
    return 'дом' if th<24 and A>300 else 'зал'
def storeys(L):
    """этажность: в карте она есть у половины домов, остальным Blosm поставил наугад около пяти этажей"""
    kn=[(np.mean(b['p'],0),int(float(b['L'])),b['n']) for b in L if b['use']=='дом' and b['L'].replace('.','').isdigit() and float(b['L'])>=5];XY=np.array([k[0] for k in kn]);N=0
    for b in L:
        if b['L'] and b['L'].replace('.','').isdigit(): continue
        c=np.mean(b['p'],0);r=random.Random('h%d_%d'%(c[0]//90,c[1]//90));u=b['use'];A=Polygon(b['p']).area;one=random.Random(b['i'])
        if u=='дом' and b['h']<24:
            d=np.hypot(*(XY-c).T);j=np.argsort(d)[:9];j=[q for q in j if d[q]<420]
            f=kn[r.choice(j)][1] if len(j)>=3 else r.choice((9,9,12,12,14,16));g=Polygon(b['p']);sq=A/max(1,g.minimum_rotated_rectangle.area)
            if A<950 and sq>.75: f=max(f,one.choice((12,14,16,18)))      # точечный дом — башня
            f=max(f,7) if A>500 else max(f,5);b['h']=round(f*3.15+1.2+one.random()*.6,1);b['fl']=f;N+=1
        elif u in('тц','магазин','авто') and 11<b['h']<23: b['h']={'тц':14.,'магазин':8.,'авто':9.}[u]
        elif u=='школа' and b['h']<23: b['h']=one.choice((10.4,13.6))
        elif u=='зал' and 11<b['h']<23: b['h']=one.choice((8.,10.,12.))
        elif u=='спорт' and A<4000 and 11<b['h']<23: b['h']=12.
    print('этажность дополнена у',N,'домов')
def cottages(L):
    """Чубары и другие коттеджные районы: высоток, этажность которых в карте не указана, там нет"""
    C=np.array([np.mean(b['p'],0) for b in L])*.52;A=np.array([Polygon(b['p']).area*.27 for b in L]);small=np.array([b['k'] in('detached','house') or a<230 for b,a in zip(L,A)]);N=0
    for q,b in enumerate(L):
        if b['h']<12.5: continue
        x,z=C[q];lv=float(b['L']) if b['L'].replace('.','').isdigit() else 0;chu=-592<x<130 and -1012<z<-482
        if lv>=5 or b['n'] and lv: continue
        if not chu:
            if b['h']<20 or A[q]>420: continue
            d=np.hypot(*(C-C[q]).T);j=np.argsort(d)[1:15];
            if d[j].max()>85 or small[j].mean()<.8: continue
        r=random.Random(b['i']*3+1);N+=1
        if A[q]<330: b['h']=round(r.choice((5.6,6.4,7.2,8.4,9.2))+r.random()*.5,1);b['k']='detached';b['use']='малое'
        else: b['h']=round(r.choice((7.2,9.4,10.2)),1)
    print('в коттеджных районах опущено домов:',N)
# дома, про которые известно точно: Зелёный квартал — башни по 16 этажей, остальное по фото
FIXH={7849:48,7850:45,7854:75,7504:42,7674:42,7703:62,7452:52,7453:56,7454:54,7852:75,7855:75,7860:75,7843:78,7844:48,7846:48,7859:48,7857:45,2562:52,2563:52,2564:49,2565:52,2566:49,2568:55,3184:52,3185:49,3646:52,4090:49,4091:52,2650:29,7045:30,7618:30,1924:30,1921:27,1923:30,1925:30,1919:27,5997:30,3442:30,6395:30,2150:15,554:15,2280:29,2282:29,3900:29,3902:29,4091:118,4090:88,3180:84,4297:84,3182:60,972:18.5,2167:10.5,6142:17.5,1430:22,4444:22,6362:14.5,2159:14,8017:15,1943:37,1944:37,7067:37}
ROADS=[('residential',[(-1714,351),(-1716,400),(-1711,470),(-1709,560),(-1700,632),(-1698,700)]),('residential',[(-1632,352),(-1631,440),(-1629,540),(-1616,632),(-1614,704)]),('residential',[(-1812,453),(-1712,445),(-1631,446)]),('residential',[(-1722,540),(-1709,540)]),('residential',[(-1796,634),(-1700,630),(-1616,632)])]   # улицы Е-35, Е-36, Е-15: в первой модели их нет
K,KH=.52,1.       # масштаб игры: план сжат почти вдвое, высоты настоящие
def load(raw=False):
    global _
    if _ is None:
        _=json.load(open(B_+'real.json')) if os.path.exists(B_+'real.json') else make()
        if not raw:
            q=lambda P:np.round(np.asarray(P,float)*K,2).tolist()
            for b in _['b']: b['use']=use(b)
            storeys(_['b']);cottages(_['b'])
            for b in _['b']:
                b['h']=FIXH.get(b['i'],b['h'])
                b['h0'],b['y0']=b['h'],b['y'];b['p']=q(b['p']);b['h']=round(b['h'] if b['h']<60 else 60+(b['h']-60)*.85,1)
            for k in('roads','paths'): _[k]=[[a,q(P)] for a,P in _[k]]
            for k in('water','green'): _[k]=[q(P) for P in _[k]]
            _['roads']+=[[k,[list(map(float,p)) for p in P]] for k,P in ROADS]
            _['water']+=[sat(W,-1420,320) for W in CANAL]
    return _
if __name__=='__main__':
    O=make()
