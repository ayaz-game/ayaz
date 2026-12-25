# 2. Девять дней: ночная сторона Земли, огни городов гаснут. Без границ и надписей.
# Берега — Natural Earth (public domain), города — GeoNames (CC BY 4.0)
import json,math,numpy as np,cv2
W,H=1440,664;D='/tmp/np/'
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
_=None
def load():
    global _
    if _: return _
    j=json.load(open(D+'world-atlas-2.0.2/package/land-50m.json'));sx,sy=j['transform']['scale'];tx,ty=j['transform']['translate'];A=[]
    for a in j['arcs']: p=np.cumsum(np.array(a,np.float64),0);A.append(np.stack([p[:,0]*sx+tx,p[:,1]*sy+ty],1))
    ring=lambda r:np.concatenate([A[i] if i>=0 else A[~i][::-1] for i in r])
    SW,SH=5400,2700;M=np.zeros((SH,SW),np.uint8);polys=[]
    for g in j['objects']['land']['geometries']:
        for P in(g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):
            R=[]
            for r in P: x=ring(r).copy();x[:,0]=np.degrees(np.unwrap(np.radians(x[:,0])));R.append(x)
            if R[0][:,1].min()<-80: continue
            a_,b_=R[0][:,0].min(),R[0][:,0].max()
            for x in R[1:]:
                while x[:,0].min()<a_-1: x[:,0]+=360
                while x[:,0].max()>b_+1: x[:,0]-=360
            for sh in(-360,0,360):
                q=[((x+[180+sh,0])*[SW/360,-SH/180]+[0,SH/2]) for x in R]
                if q[0][:,0].max()<0 or q[0][:,0].min()>SW: continue
                cv2.fillPoly(M,[np.round(x*16).astype(np.int32) for x in q],255,cv2.LINE_AA,4)
    C=np.array(json.load(open(D+'cities.json')));C=C[C[:,2]>=5000];r=np.random.default_rng(3);C=C[np.argsort(C[:,2])]
    lo,la,p=C.T;w=np.clip((p/2e4)**.42,.35,7);n=len(C)
    # время, когда город гаснет: сначала вокруг ударов, потом всё остальное
    S=[]  # lon,lat,t
    def hit(t0,t1,L):
        for i,(a,b) in enumerate(L): S.append((a+r.normal()*.8,b+r.normal()*.6,t0+(t1-t0)*i/max(1,len(L)-1)+r.random()*.12))
    hit(1.35,4.3,[(37,56),(2,49),(30,60),(13,51),(60,57),(-1,53),(44,56),(21,52),(50,53),(9,48),(40,47),(26,45),(82,55),(12,43),(33,69),(-4,40)])
    hit(5.0,6.3,[(77,28),(73,33),(73,19),(67,25),(80,17),(71,30)])
    hit(6.9,8.1,[(35,32),(51,35),(52,32),(35,31),(48,31)])
    S=np.array(S);T=np.full(n,99.)
    for a,b,t in S: d=np.hypot((lo-a)*np.cos(np.radians(b)),la-b);T=np.minimum(T,np.where(d<11,t+.10+d*.085+r.random(n)*.25,99.))
    ka=np.hypot((lo-71.4)*.62,la-51.2);rest=8.4+2.1*r.random(n)**.8;T=np.minimum(T,np.where(ka<9,10.4+(9-ka)*.06+r.random(n)*.3,rest));ast=int(np.argmin(ka+(p<5e5)*9));T[ast]=11.9
    G=[cv2.GaussianBlur(cv2.resize(r.random((max(3,H//k),max(3,W//k)),np.float32),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),.6) for k in(3,3,3,3)];N=cv2.resize(r.random((68,135),np.float32),(SW,SH),interpolation=cv2.INTER_CUBIC)
    N=N*.5+cv2.resize(r.random((200,400),np.float32),(SW,SH),interpolation=cv2.INTER_CUBIC)*.3+cv2.resize(r.random((900,1800),np.float32),(SW,SH),interpolation=cv2.INTER_CUBIC)*.2
    _=dict(M=M,N=N,lo=np.radians(lo),la=np.radians(la),w=w,T=T,S=S,G=G,ast=ast,ph=r.random(n)*6.28,SW=SW,SH=SH);return _
KEY=[(0,33,43,560),(4.4,36,47,600),(6.2,62,31,690),(8.0,53,34,690),(10.2,66,44,760),(12.6,71.4,50.6,1500)]
def cam(t):
    for a,b in zip(KEY,KEY[1:]):
        if t<=b[0]: k=float(sm(a[0],b[0],t));return [a[i]+(b[i]-a[i])*k for i in(1,2)]+[a[3]*(b[3]/a[3])**k]
    return list(KEY[-1][1:])
def draw(M_,t):
    Q=load();lo0,la0,R=cam(t);l0,p0=math.radians(lo0),math.radians(la0);cx,cy=W/2,H/2+6
    xx,yy=np.meshgrid((np.arange(W,dtype=np.float32)-cx)/R,(cy-np.arange(H,dtype=np.float32))/R);r2=xx*xx+yy*yy;ins=r2<1;z=np.sqrt(np.clip(1-r2,0,1))
    la=np.arcsin(np.clip(z*math.sin(p0)+yy*math.cos(p0),-1,1));lo=l0+np.arctan2(xx,z*math.cos(p0)-yy*math.sin(p0));u=((np.degrees(lo)+180)%360)*Q['SW']/360;v=(90-np.degrees(la))*Q['SH']/180
    u=u.astype(np.float32);v=v.astype(np.float32);m=cv2.remap(Q['M'],u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)/255*ins;n=cv2.remap(Q['N'],u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);g=Q['G'][int(t*8)%4]
    sh=np.clip(z*1.15,0,1)
    # суша тушью: два тона с сухой кистью
    tone=(n*.55+g*.30+sh*.42)-.30;hi=np.clip((tone-.36)*16,0,1)*.9;O=np.empty((H,W,3),np.float32);sea=np.array([15,19,29],np.float32);l1=np.array([34,41,56],np.float32);l2=np.array([58,67,86],np.float32)
    seaT=np.clip((sh*.6+g*.35+n*.2-.70)*14,0,1)[...,None];O[:]=sea+seaT*np.array([7,9,13],np.float32);L=l1+(l2-l1)*hi[...,None];O=O*(1-m[...,None])+L*m[...,None]
    e=np.abs(cv2.Sobel(m,cv2.CV_32F,1,0,ksize=3))+np.abs(cv2.Sobel(m,cv2.CV_32F,0,1,ksize=3));e=np.clip(cv2.GaussianBlur(e,(0,0),.9)*.8-.12*g,0,1)[...,None];O=O*(1-e*.85)+np.array([4,5,9],np.float32)*e*.85
    # огни
    a,b=Q['lo'],Q['la'];cc=math.sin(p0)*np.sin(b)+math.cos(p0)*np.cos(b)*np.cos(a-l0);X=cx+R*np.cos(b)*np.sin(a-l0);Y=cy-R*(math.cos(p0)*np.sin(b)-math.sin(p0)*np.cos(b)*np.cos(a-l0))
    d=t-Q['T'];on=np.where(d<0,1,np.where(d<.35,(np.sin(d*70+Q['ph'])>0)*.8,0));on[Q['ast']]*=1 if t<11.2 else (.6+.4*math.sin(t*23))
    k=(cc>.02)&(X>2)&(X<W-3)&(Y>2)&(Y<H-3)&(on>0);I=np.zeros((H,W),np.float32);xi,yi=X[k],Y[k];w=(Q['w']*on)[k]*np.clip(cc[k]*3,0,1);x0,y0=np.floor(xi).astype(int),np.floor(yi).astype(int);fx,fy=xi-x0,yi-y0
    for i in(0,1):
        for j in(0,1): np.add.at(I,(y0+j,x0+i),w*(fx if i else 1-fx)*(fy if j else 1-fy))
    s=R/600;c1=cv2.GaussianBlur(I,(0,0),.75*s**.5);q=cv2.resize(I,(W//4,H//4),interpolation=cv2.INTER_AREA);c2=cv2.resize(cv2.GaussianBlur(q,(0,0),2.2*s),(W,H));al=np.clip(c1*1.15,0,1)[...,None];O=O+np.array([255,150,62],np.float32)*(np.clip(c2*1.5,0,.55)[...,None]);O=O*(1-al)+np.array([255,214,140],np.float32)*al
    # вспышки: круг света и расходящееся кольцо
    for a,b,t0 in Q['S']:
        q=t-t0
        if q<0 or q>2.6: continue
        a,b=math.radians(a),math.radians(b);c=math.sin(p0)*math.sin(b)+math.cos(p0)*math.cos(b)*math.cos(a-l0)
        if c<.05: continue
        x=cx+R*math.cos(b)*math.sin(a-l0);y=cy-R*(math.cos(p0)*math.sin(b)-math.sin(p0)*math.cos(b)*math.cos(a-l0));dd=np.hypot(np.arange(W,dtype=np.float32)[None]-x,(np.arange(H,dtype=np.float32)[:,None]-y)/max(.55,c))/s
        f=math.exp(-q*3.2);O+=np.array([255,205,150],np.float32)*(np.exp(-(dd/(20+34*q))**2)*f*1.25)[...,None];core=np.clip((9*f+1-dd)*.8,0,1)*min(1,f*2);O=O*(1-core[...,None])+np.array([255,248,232],np.float32)*core[...,None]
        rr=6+q*30;ring=np.exp(-((dd-rr)/1.5)**2)*math.exp(-q*1.5)*.55*(g>.38);O=O*(1-ring[...,None])+np.array([232,150,96],np.float32)*ring[...,None]
        em=np.exp(-(dd/(9+q*4))**2)*math.exp(-q*.5)*.35;O+=np.array([170,48,18],np.float32)*em[...,None]
    # сажа тянется следом
    so=float(sm(5,12,t))
    if so>0: nn=np.clip((cv2.remap(Q['N'],u+t*22,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*.7+cv2.GaussianBlur(n,(0,0),6)*.5-.78+so*.62)*3,0,1);O=O*(1-(nn*.72*so)[...,None])+np.array([10,10,13],np.float32)*(nn*.72*so)[...,None]
    if t>10.8: # последний огонёк
        i=Q['ast'];f=(.75+.25*math.sin(t*21))*(1-float(sm(12.0,12.25,t)));dd=np.hypot(np.arange(W)[None]-X[i],np.arange(H)[:,None]-Y[i]);O+=np.array([255,160,70],np.float32)*(np.exp(-(dd/34)**2)*.55*f*float(sm(10.8,11.6,t)))[...,None];c=np.clip(4.2-dd,0,1)*f;O=O*(1-c[...,None])+np.array([255,226,170],np.float32)*c[...,None]
    at=np.exp(-np.abs(np.sqrt(r2)-1)*R/9)*.5;O+=np.array([60,74,104],np.float32)*(at*(1-so*.7))[...,None];O=O*np.where(ins,1,.55+.0*z)[...,None]
    vg=1-.45*np.clip(((xx*R/W*2)**2+(yy*R/H*2)**2)-.35,0,1.4);O*=vg[...,None]
    fl=max([math.exp(-(t-t0)*7)*.05 for _,_,t0 in Q['S'] if t>=t0] or [0]);O=O*(1-fl)+255*fl;dk=float(1-sm(0,.5,t))+float(sm(12.2,12.5,t));O*=max(0,1-dk)
    return np.clip(O,0,255).astype(np.uint8)
if __name__=='__main__':
    import sys,time
    im=[]
    for t in map(float,sys.argv[1].split('/')): T0=time.time();im.append(cv2.resize(draw(None,t),(960,443),interpolation=cv2.INTER_AREA));print(t,round(time.time()-T0,2))
    n=(len(im)+1)//2;A=np.zeros((443*n,1920,3),np.uint8)
    for i,o in enumerate(im): A[i//2*443:i//2*443+443,i%2*960:i%2*960+960]=o
    cv2.imwrite('/tmp/map.jpg',A[:,:,::-1])
