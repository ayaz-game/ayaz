"""Модель человека целиком: python3 build.py имя... → build/rp/имя.npz, имя_c.png, имя_n.png"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from atlas import *
import bpy
OUT='/home/claude/ayaz3/build/rp/';os.makedirs(OUT,exist_ok=True)
hexc=lambda c:np.array(c,np.float32)
def comps(F_,n):
    p=np.arange(n)
    def fd(i):
        while p[i]!=i: p[i]=p[p[i]];i=p[i]
        return i
    for f in F_:
        a=fd(f[0])
        for j in f[1:]: p[fd(j)]=a
    r=np.array([fd(i) for i in range(n)]);u,q=np.unique(r,return_inverse=True);return q,len(u)
def headshell(p,off,ymin,front,flap=0,back=None,seed=1,rough=.0,scale=1.):
    """оболочка вокруг головы: шапка, ушанка, платок. ymin(x,z)->низ края"""
    b=[f for f,g in zip(F,FG) if g=='helper-hair'];P=p.Pose;return b
def ring(p,r0,h0,n=72,m=16,turns=2,seed=3,thick=.030,tilt=.12,drop=.0,z0=0.):
    """шарф: два витка толстой вязки вокруг шеи, со складками"""
    c=p.J['neck']*.5+p.J['head']*.5;rn=np.random.default_rng(seed);ph=rn.random(8)*6.28;V_=[];U_=[];F_=[];N_=n*turns
    for i in range(N_+1):
        a=i/n*2*np.pi;t=i/N_;R=r0*(1+.05*np.sin(a*3+ph[0])+.05*np.sin(a*2+ph[1]))+.010*np.sin(t*9);y=c[1]+h0-.020+.050*(t-.5)*2+.012*np.sin(a*2+ph[2])-tilt*r0*np.cos(a);cx,cz=np.sin(a)*R*1.02,np.cos(a)*R*1.12+z0;w=thick*(1+.16*np.sin(a*5+ph[3])+.10*np.sin(a*11+ph[4]))
        for j in range(m+1):
            b=j/m*2*np.pi;k=1+.10*np.sin(b*5+a*3+ph[5])+.06*np.sin(b*9-a*4);rr=w*k;V_.append([c[0]+cx+np.sin(a)*np.cos(b)*rr*.75,y+np.sin(b)*rr*1.25,c[2]+cz+np.cos(a)*np.cos(b)*rr*.75]);U_.append([i/n*2.0%1.0001 if 0 else i/N_,j/m])
    for i in range(N_):
        for j in range(m): q=i*(m+1)+j;F_.append([q,q+1,q+m+2,q+m+1])
    P=np.array(V_);W=np.zeros((len(P),18));t=sm(c[1]-.05,c[1]+.05,P[:,1]);W[:,3]=t;W[:,2]=1-t;return dict(P=P,W=W,U=np.array(U_),F=[f[::-1] for f in F_])
def hatmesh(p,k,seed=2):
    """шапка: точки вокруг черепа по лучам, край по высоте"""
    b=np.array(sorted(GV['body']));P=p.Pose;hc=p.J['head'];top=P[b,1].max();el=P[sorted(GV['helper-l-eye'])].mean(0);er=P[sorted(GV['helper-r-eye'])].mean(0);ec=(el+er)/2;H=top-ec[1]
    hb=b[(P[b,1]>ec[1]-.10)&(np.abs(P[b,0])<.12)];Q=P[hb];c=np.array([0,ec[1]+H*.20,(Q[:,2].max()+Q[:,2].min())/2-.004]);d=Q-c;L=np.linalg.norm(d,axis=1);D=d/L[:,None];n,m=64,26
    earY=ec[1]-.018;rn=np.random.default_rng(seed)
    def rad(v): q=D@v;o=np.argsort(-q)[:10];w=np.maximum(q[o],0)**60;return (L[o]*w).sum()/w.sum()
    V_=[];U_=[];F_=[];st=k=='ush'
    for i in range(n+1):
        a=i/n*2*np.pi;f=max(0,np.cos(a))
        lo=(ec[1]+.034 if k!='ush' else ec[1]+.036)*f+(earY-.004)*(1-f)-.020*max(0,-np.cos(a))
        if k in('shawl','hood'): lo=(ec[1]+.046)*sm(.50,.80,np.cos(a))+(ec[1]-.150*p.k/.1)*(1-sm(.50,.80,np.cos(a)))-.02*max(0,-np.cos(a))
        if k=='ush': s_=abs(np.sin(a));lo=lo-.105*sm(.55,.80,s_)*sm(-.55,-.1,np.cos(a)+.0)*sm(.62,.25,np.cos(a))
        for j in range(m+1):
            t=j/m;el0=np.arctan2(lo-c[1],.09);e=el0+(np.pi/2-el0)*t;v=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]);r=rad(v);o={'ush':.020,'shawl':.011,'hood':.024}.get(k,.0085);r=max(r,.074*p.k/.1) if k in('shawl','hood') and v[1]<.1 else r
            if k=='knit': o+=.0055*sm(.30,.24,t)+.004*sm(.75,1,t)
            if k=='ush': o+=.012*sm(.36,.28,t)+.012*sm(.6,1,t)
            if k in('shawl','hood'): o+=.0035*np.sin(a*9+t*7)*sm(.0,.3,t)*sm(1,.7,t)+(.010*sm(.06,.0,t) if k=='hood' else .004*sm(.05,0,t))+(.030*max(0,-np.cos(a))*sm(.95,.6,t)*sm(.1,.4,t) if k=='hood' else 0)
            if t<.02: o*=.35
            V_.append(c+v*(r+o));U_.append([i/n,t])
    for i in range(n):
        for j in range(m): q=i*(m+1)+j;F_.append([q,q+m+1,q+m+2,q+1])
    P_=np.array(V_);W=np.zeros((len(P_),18));W[:,4]=1;return dict(P=P_,W=W,U=np.array(U_),F=F_)
def knit(n,c,rib=1,c2=None,seed=1):
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n;k=44;m=60;h=np.abs(np.sin(x*k*np.pi))**.6*(.55+.45*np.abs(np.sin((y*m+np.abs(((x*k)%1)-.5)*1.2)*np.pi)));r=np.random.default_rng(seed).random((n,n),np.float32);h=h*.9+cv2.GaussianBlur(r,(0,0),1.1)*.5;b=np.array(c)[None,None]*(.38+.80*h[...,None]);
    if c2 is not None: q=((y*n/64).astype(int)%4==0)[...,None];b=np.where(q,np.array(c2)[None,None]*(.38+.80*h[...,None]),b)
    return np.clip(b,0,255),h
def cloth(n,c,seed=1):
    r=np.random.default_rng(seed).random((n,n),np.float32);a=cv2.GaussianBlur(r,(0,0),sigmaX=5,sigmaY=26);b=cv2.GaussianBlur(r[::-1],(0,0),1.);h=np.clip((a-a.mean())/a.std()*.14+(b-b.mean())/b.std()*.05+.55,0,1);return np.clip(np.array(c)[None,None]*(.42+1.02*h[...,None]),0,255),h
def fur(n,c,seed=1):
    r=np.random.default_rng(seed).random((n,n),np.float32);a=cv2.GaussianBlur(r,(0,0),sigmaX=.9,sigmaY=7);b=cv2.GaussianBlur(r[::-1],(0,0),sigmaX=2.4,sigmaY=13);h=(a-a.mean())/a.std()*.20+(b-b.mean())/b.std()*.16+.55;h=np.clip(h,0,1);return np.clip(np.array(c)[None,None]*(.30+1.15*h[...,None]),0,255),h
def n_from_h(h,k):
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*k;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*k;return np.stack([-gx,gy],2)
def recolor(im,rules,ids,part_id):
    return im
def make(nm,s):
    p=Person(s['tg'],H=s.get('H'),curl=s.get('curl',.38),arm=s.get('arm',((.615,-1,.075),(.46,-1,.115))));C=np.zeros((S,S,4),np.uint8);C[...,3]=255;Nm=np.zeros((S,S,2),np.float32);Ro=np.full((S,S),.8,np.float32)
    if s.get('sculpt'): s['sculpt'](p)
    parts=[];dl=set()
    def add(k,q,uv,rough=.8,al=0): parts.append(dict(k=k,P=q['P'],W=q['W'],uv=uv,F=q['F'],r=rough,al=al))
    # одежда
    for i,(n,*o) in enumerate(s['clo']):
        o=o[0] if o else {};t='shoe' if n.startswith('shoes') else 'clo';c=Clo(A+f'clothes/{n}/{n}.mhclo');dl|=c.dl if not o.get('nodl') and not s.get('holes') else set();Q,W=p.clo(c);q=part(Q,W,c.UV,c.F,c.FU);im=rd(c.tex['diffuseTexture']);
        if 'cut' in o: q=dict(q,F=[f for f in q['F'] if o['cut'](p,q['P'][f].mean(0))])
        if 'fn' in o: im=o['fn'](im,c,q)
        q=dict(q,F=list(q['F']));put(C,im,t);add('shoe' if t=='shoe' else 'clo',q,uvto(q['U'],t),.55 if t=='shoe' else .86)
        if 'normalmapTexture' in c.tex: a=rd(c.tex['normalmapTexture']).astype(np.float32)/127.5-1;x,y,w,h=TI[t];Nm[y:y+h,x:x+w]=cv2.resize(np.stack([a[...,2],a[...,1]],2),(w,h),interpolation=cv2.INTER_AREA)
    # кожа
    sk=rd(A+'skins/'+s['skin']).astype(np.float32);sk[...,:3]=np.clip(sk[...,:3]*np.array(s.get('st',(1,1,1)))[None,None],0,255)
    if 'skfn' in s: sk=s['skfn'](sk,p)
    sk8=sk.astype(np.uint8);put(C,crop(sk8,HC),'head');put(C,sk8,'body');put(C,crop(sk8,HN),'hand')
    L=cv2.GaussianBlur(sk[...,:3].mean(2),(0,0),.8);hp=(L-cv2.GaussianBlur(L,(0,0),5))/255
    ns=n_from_h(hp,s.get('skn',2.2))
    for t,r in(('head',HC),('hand',HN),('body',(0,0,1,1))): x,y,w,h=TI[t];Nm[y:y+h,x:x+w]=cv2.resize(crop(ns,r),(w,h),interpolation=cv2.INTER_AREA)
    keep=[(f,u) for f,u,g in zip(F,FU,FG) if g=='body' and not all(j in dl for j in f)]
    if 'cutf' in s: keep=[(f,u) for f,u in keep if not s['cutf'](p,f)]
    q=part(p.Pose,p.W,UV,[a for a,_ in keep],[b for _,b in keep]);U=q['U'];v=1-U[:,1];face=np.zeros(len(U),int)
    grp=[]
    for f in q['F']: u=U[f].mean(0);y=1-u[1];grp.append(0 if HC[0]<u[0]<HC[2] and HC[1]<y<HC[3] else 1 if y>HN[1] else 2)
    for g,t,r in((0,'head',HC),(1,'hand',HN),(2,'body',(0,0,1,1))):
        ff=[f for f,h in zip(q['F'],grp) if h==g]
        if not ff: continue
        ix=sorted({i for f in ff for i in f});m={i:j for j,i in enumerate(ix)};add('skin_'+t,dict(P=q['P'][ix],W=q['W'][ix],F=[[m[i] for i in f] for f in ff]),uvto(U[ix],t,r),.52)
    # глаза, брови, ресницы, зубы, волосы
    eye=Clo(A+'eyes/high-poly/high-poly.mhclo');Q,W=p.clo(eye);W=np.zeros_like(W);W[:,4]=1;e=part(Q,W,eye.UV,eye.F,eye.FU);im=rd(A+'eyes/materials/brown_eye.png');im=s['eyefn'](im) if 'eyefn' in s else im;im[...,3]=255;put(C,im,'eye')
    # прозрачная роговица не нужна: оставляем глазное яблоко
    cq,nc=comps(e['F'],len(e['P']))
    al=cv2.resize(rd(A+'eyes/materials/brown_eye.png')[...,3],(256,256));keepc=[]
    for c_ in range(nc):
        i=np.where(cq==c_)[0];a=[al[min(255,int((1-y)*256)),min(255,int(x*256))] for x,y in e['U'][i]];keepc.append(np.mean(a)>200)
    ff=[f for f in e['F'] if keepc[cq[f[0]]]]
    if not ff: ff=e['F']
    ix=sorted({i for f in ff for i in f});m={i:j for j,i in enumerate(ix)};s.get('noeye') or add('eye',dict(P=e['P'][ix],W=e['W'][ix],F=[[m[i] for i in f] for f in ff]),uvto(e['U'][ix],'eye'),.10)
    for k,key,t in(('eyebrows/','brow','brow'),('eyelashes/','lash','lash'),('hair/','hair','hair')):
        if not s.get(key): continue
        n,tint=s[key][:2];c=Clo(A+f'{k}{n}/{n}.mhclo');Q,W=p.clo(c)
        if key!='hair': W=np.zeros_like(W);W[:,4]=1
        ec_=p.Pose[sorted(GV['helper-l-eye'])].mean(0);k_=p.k/.1;hk=s.get('hat',(None,))[0];kp=None
        if key=='hair' and hk: kp=(Q[:,1]<ec_[1]+(.030 if hk=='knit' else .036)*k_)&~((Q[:,2]>ec_[2]-.022*k_)&(np.abs(Q[:,0])<.044*k_)&(Q[:,1]>ec_[1]-.10*k_));
        if key=='hair' and hk in('hood','shawl'): kp&=Q[:,2]>p.J['head'][2]-.02*k_;Q=np.where((Q[:,1]>ec_[1]-.15*k_)[:,None]&(np.abs(Q[:,0])>.03)[:,None],Q*[.93,1,1],Q)
        q=part(Q,W,c.UV,c.F,c.FU,kp);im=rd(c.tex['diffuseTexture']).astype(np.float32)
        if tint is not None:
            l=im[...,:3].mean(2,keepdims=True);m_=l[im[...,3]>128].mean() if (im[...,3]>128).any() else 90;im[...,:3]=np.clip(np.array(tint)[None,None]*(.35+.65*np.clip(l/m_,0,2.4)),0,255)
        put(C,im.astype(np.uint8),t);add(key,q,uvto(q['U'],t),.46 if key=='hair' else .7,1)
        if key=='hair': h=cv2.resize(im[...,:3].mean(2)/255,TI['hair'][2:]);x,y,w,hh=TI['hair'];Nm[y:y+hh,x:x+w]=n_from_h(h,1.6)
    if s.get('teeth'): c=Clo(A+f"teeth/{s['teeth']}/{s['teeth']}.mhclo");Q,W=p.clo(c);q=part(Q,W,c.UV,c.F,c.FU);im=rd(c.tex['diffuseTexture']);im[...,3]=255;im[...,:3]=np.clip(im[...,:3]*np.array(s.get('tt',(1,1,1))),0,255);put(C,im,'teeth');add('teeth',q,uvto(q['U'],'teeth'),.35)
    if s.get('hat'):
        k,c_=s['hat'][:2];q=hatmesh(p,k);n=TI['hat'][2];b,h=(knit if k in('knit','shawl') else fur if k=='ush' else cloth)(n,c_,seed=3);x,y,w,hh=TI['hat'];C[y:y+hh,x:x+w,:3]=b;Nm[y:y+hh,x:x+w]=n_from_h(h.astype(np.float32),1.1 if k=='knit' else .6)
        if k=='ush': top=np.array(s['hat'][2]);g=np.mgrid[0:n,0:n][0]/n;m_=((1-g)>.40)[...,None]&True;nz=np.random.default_rng(5).random((n,n,1))*.25+.8;C[y:y+hh,x:x+w,:3]=np.where((1-g)[...,None]>.42,top*nz,C[y:y+hh,x:x+w,:3])
        add('hat',q,uvto(q['U'],'hat'),.95)
    if s.get('scarf'):
        c_=s['scarf'][0];q=ring(p,s['scarf'][1],s['scarf'][2],thick=s['scarf'][3] if len(s['scarf'])>3 else .030);n=TI['scarf'][2];b,h=knit(n,c_,seed=7,c2=s['scarf'][4] if len(s['scarf'])>4 else None);x,y,w,hh=TI['scarf'];C[y:y+hh,x:x+w,:3]=b;Nm[y:y+hh,x:x+w]=n_from_h(h.astype(np.float32),1.1);add('scarf',q,uvto(q['U'],'scarf'),.95)
    if 'extra' in s: s['extra'](p,add,C,Nm)
    # сшить
    o=0;P=[];W=[];UVs=[];T=[];PI_=[];K=[]
    for i,q in enumerate(parts): t=tris(q['F'])+o;T.append(t);P.append(q['P']);W.append(q['W']);UVs.append(q['uv']);K+= [i]*len(t);o+=len(q['P'])
    P=np.concatenate(P);W=np.concatenate(W);UVs=np.concatenate(UVs);T=np.concatenate(T);K=np.array(K);PV=np.concatenate([np.full(len(q['P']),i) for i,q in enumerate(parts)])
    # общие нормали для склеенных по положению вершин
    key=np.round(P*1e5).astype(np.int64);_,g=np.unique(np.column_stack([key,PV]),axis=0,return_inverse=True);g=g.ravel();N0=np.zeros((g.max()+1,3));a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];fn=np.cross(b-a,c-a)
    for i in range(3): np.add.at(N0,g[T[:,i]],fn)
    N0/=np.maximum(np.linalg.norm(N0,axis=1,keepdims=True),1e-12);N=N0[g]
    ug,first=np.unique(g,return_index=True);ao=np.ones(len(ug));solid=np.array([parts[i]['al']==0 for i in K]);a_=vao(P[first],N[first],g[T[solid]] if 0 else np.searchsorted(ug,g[T[solid]]),n=26);ao=a_[g]
    if s.get('holes'):
        # под дырами кожа не должна быть чёрной
        ks=np.array([parts[i]['k'].startswith('skin') for i in K]);vi=np.array([parts[i]['k'].startswith('skin') for i in PV])[first];sub=np.where(vi)[0];m_=np.full(len(ug),-1);m_[sub]=np.arange(len(sub));a2=vao(P[first][sub],N[first][sub],m_[np.searchsorted(ug,g[T[ks]])],n=26);a_[sub]=np.maximum(a_[sub],a2*.82);ao=a_[g]
    at=np.column_stack([P,N,ao]);o_,id_=ras(UVs,T,at,K);cov=id_>=0
    # запас вокруг островов
    d,lab=cv2.distanceTransformWithLabels((~cov).astype(np.uint8),cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(cov);LUT=np.zeros(lab.max()+1,np.int64);LUT[lab[yy,xx]]=yy.astype(np.int64)*S+xx;src=LUT[lab]
    isal=np.zeros((S,S),bool)
    for q,t in((q,q['k']) for q in parts if q['al']): x,y,w,h=TI[t];isal[y:y+h,x:x+w]=True
    PX=o_.reshape(-1,7)[src.ravel()].reshape(S,S,7);ID=id_.ravel()[src.ravel()].reshape(S,S);alp=C[...,3].copy();Cx=C.reshape(-1,4)[src.ravel()].reshape(S,S,4);C=np.where(isal[...,None],C,Cx);C[...,3]=np.where(isal,alp,255);Nm=np.where(isal[...,None],Nm,Nm.reshape(-1,2)[src.ravel()].reshape(S,S,2))
    for i,q in enumerate(parts): Ro[ID==i]=q['r']
    pos=PX[...,:3];nr=PX[...,3:6];AO=PX[...,6];col=C[...,:3].astype(np.float32)/255
    kd=np.array([q['k'] for q in parts]);KD=kd[np.clip(ID,0,len(kd)-1)]
    if s.get('beard'): col,Ro=beard(p,s['beard'],pos,nr,KD,col,Ro)
    col,Ro=grime(p,s,pos,nr,AO,KD,col,Ro)
    if 'paint' in s: col,Ro=s['paint'](p,pos,nr,AO,KD,col,Ro,Nm)
    if s.get('holes'):
        sd,th=s['holes'];hn=vnoise(pos,11,4,sd)*.6+vnoise(pos,42,3,sd+1)*.4;e=np.minimum(np.linalg.norm(pos-p.J['lh'],axis=-1),np.linalg.norm(pos-p.J['rh'],axis=-1));th_=th+.13-.17*sm(.22,.02,e)-.20*sm(.30,.12,pos[...,1])*np.char.startswith(KD.astype(str),'clo');ho=(hn>th_)&(KD=='clo');C[...,3]=np.where(ho,0,C[...,3]);ed=np.clip(1-np.abs(hn-th_)/.02,0,1)*(KD=='clo');col=col*(1-ed[...,None]*.55)
    # складки темнее, выступы светлее: читается и без карты нормалей
    g_=col.mean(2,keepdims=True);col=g_+(col-g_)*s.get('sat',.80)
    ak=np.where(np.char.startswith(KD.astype(str),'eye'),.35,1.);A_=1-(1-np.clip(AO*1.12,0,1)**1.1)*.78*ak;col=col*A_[...,None]
    C[...,:3]=np.clip(col*255,0,255);cv2.imwrite(OUT+nm+'_c.png',C);nn=np.clip(Nm*s.get('nk',1.)*127.5+127.5,0,255);cv2.imwrite(OUT+nm+'_n.png',np.dstack([np.clip(Ro/1.15*255,0,255),nn[...,1],nn[...,0]]).astype(np.uint8))
    np.savez_compressed(OUT+nm+'.npz',P=P.astype(np.float32),N=N.astype(np.float32),W=W.astype(np.float32),U=(UVs/S).astype(np.float32),T=T,K=K,kn=kd,J=np.array([p.J[b] for b in UB]),al=np.array([q['al'] for q in parts]),**(dict(mon=1) if 'sculpt' in s else {}),**(dict(dc=np.array(p.dc)) if hasattr(p,'dc') else {}))
    print(nm,'вершин',len(P),'треугольников',len(T),'рост %.2f'%p.Pose[sorted(GV['body']),1].max());return p
def beard(p,b,pos,nr,KD,col,Ro):
    """щетина и борода: короткие штрихи по нижней половине лица"""
    amt,c,ln=b;P=p.Pose;m=joint(P,'mouth') if 'joint-mouth' in GV else p.J['jaw'];ec=(P[sorted(GV['helper-l-eye'])].mean(0)+P[sorted(GV['helper-r-eye'])].mean(0))/2;lip=P[sorted(GV['joint-mouth'])].mean(0);x=np.abs(pos[...,0]-ec[0]);y=pos[...,1]-ec[1];z=pos[...,2]
    k=p.k/.1;ly=-.066*k
    jaw=sm(-.036*k,-.060*k,y)*sm(-.150*k,-.112*k,y);side=sm(.020*k,.034*k,x)+sm(ly+.004*k,ly-.012*k,y)+sm(ly+.004*k,ly+.012*k,y)*sm(.034*k,.022*k,x)*sm(-.036*k,-.046*k,y);side=np.clip(side,0,1)
    ear=sm(ec[2]-.105*k,ec[2]-.075*k,z);cheek=1-sm(.030*k,.048*k,x)*sm(-.075*k,-.045*k,y)*.75
    lipm=np.exp(-((x/(.024*k))**2+((y-ly)/(.0085*k))**2)**2);M=jaw*side*ear*cheek*(1-lipm)*np.char.startswith(KD.astype(str),'skin_head')
    w_=pos+(vnoise(pos,60/k,2,4)-.5)[...,None]*.010*k;st=vnoise(w_*np.array([1,.20,.6]),1500/k,2,3);st2=vnoise(w_*np.array([1,.25,.6]),620/k,2,9);h_=st*.6+st2*.4;th=.78-.62*np.clip(M*amt,0,1);d=sm(th-.05,th+.07,h_)*sm(.03,.16,M);a=np.clip(d*.93+M*amt*.42,0,.96)[...,None];cc=np.array(c[::-1])[None,None]*(.45+1.5*np.clip(h_-.25,0,1)[...,None]);col=col*(1-a)+cc*a;Ro=Ro*(1-a[...,0])+.75*a[...,0];return col,Ro
def grime(p,s,pos,nr,AO,KD,col,Ro):
    g=s.get('dirt',.6);H=p.h;a=vnoise(pos,7,4,1);b=vnoise(pos,38,3,2);f=vnoise(pos,150,2,5);kd=KD.astype(str);skin=np.char.startswith(kd,'skin');clo=np.isin(kd,['clo','shoe','scarf','hat','coat']);y=pos[...,1]/H
    low=sm(.34,.02,y);cuff=sm(.12,.0,np.minimum(np.linalg.norm(pos-p.J['lh'],axis=-1),np.linalg.norm(pos-p.J['rh'],axis=-1)));k=np.clip(sm(.44,.70,a*.6+b*.4)*.55+low*.75*sm(.30,.62,b)+cuff*.55*sm(.3,.6,b)+(1-AO)*.35,0,1)*g
    dc=np.array([.075,.095,.115])[None,None]*(.7+.6*b[...,None]);kc=(k*clo)[...,None]*.80;col=col*(1-kc)+dc*kc
    ks=np.clip(sm(.52,.74,a*.45+b*.55)*.55+(1-AO)*.5+sm(.60,.75,f)*sm(.45,.7,b)*.35,0,1)*g*.62*skin;col=col*(1-ks[...,None])+np.array([.10,.135,.185])[None,None]*ks[...,None];Ro=np.where(clo,np.clip(Ro+.1*k,0,1),np.where(skin,Ro+.20*ks,Ro));return col,Ro
