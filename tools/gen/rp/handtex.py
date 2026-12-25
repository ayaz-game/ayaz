"""Кисть и рукав: сетка, перчатка без пальцев, кожа, ткань → w/r/hands.bin, hands_l.bin, hands_{R,L}_{c,n}.webp"""
import sys;from export import *
from atlas import *
from specs import YM
B='/home/claude/ayaz3/build/hand/';S_=1024;Hh=600
SKIN=rd(A+'skins/'+YM) if os.path.exists(A+'skins/'+YM) else None
def sub(P,F,at,lv):
    """сглаживание сетки с переносом свойств вершин (Блендер)"""
    me=bpy.data.meshes.new('h');me.from_pydata(P.tolist(),[],F);n=at.shape[1]
    for i in range(n): a=me.attributes.new('a%d'%i,'FLOAT','POINT');a.data.foreach_set('value',at[:,i].astype(np.float32))
    o=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(o)
    if lv: d=o.modifiers.new('s','SUBSURF');d.levels=lv
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();q.calc_loop_triangles();p=np.zeros(len(q.vertices)*3,np.float32);q.vertices.foreach_get('co',p);A_=np.zeros((len(q.vertices),n),np.float32)
    for i in range(n): b=np.zeros(len(q.vertices),np.float32);q.attributes['a%d'%i].data.foreach_get('value',b);A_[:,i]=b
    t=np.zeros(len(q.loop_triangles)*3,np.int32);q.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear();bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return p.reshape(-1,3).astype(float),t.reshape(-1,3),A_
def hand(nm,lv):
    z=np.load(B+nm+'_raw.npz');F=[[i for i in f if i>=0] for f in z['F'].tolist()];FU_=[[i for i in f if i>=0] for f in z['FU'].tolist()];v=sorted({i for f in F for i in f});m={i:k for k,i in enumerate(v)}
    # развёртка по вершинам: шов дублируем
    key={};P=[];R=[];U0=[];U1=[];FF=[]
    for f,u in zip(F,FU_):
        r=[]
        for i,j in zip(f,u):
            if (i,j) not in key: key[i,j]=len(P);P.append(z['Q'][i]);R.append(z['P'][i]);U0.append(z['UV'][j]);U1.append(z['U'][i])
            r.append(key[i,j])
        FF.append(r)
    P=np.array(P);R=np.array(R);U0=np.array(U0);U1=np.array(U1)
    # шов сглаживаем отдельно: Блендер сгладил бы край, поэтому сначала сетка без швов
    v2={i:k for k,i in enumerate(v)};Pc=z['Q'][v];Rc=z['P'][v];Uc=z['U'][v];FC=[[v2[i] for i in f] for f in F];pc,tc,ac=sub(Pc,FC,np.column_stack([Rc,Uc]),lv)
    pu,tu,au=sub(np.column_stack([U0,np.zeros(len(U0))]),FF,np.zeros((len(U0),1)),lv)            # та же сетка, но в плоскости развёртки: порядок граней один
    if lv: pu=np.array(pu)
    return pc,tc,ac,pu[:,:2],tu
def sleeve(w,fa,n,k,S):
    """рукав: манжета с отворотом внутрь, складки вокруг руки"""
    u=np.cross(fa,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(u,fa);L=[(.030,-.010),(.016,-.0075),(.010,-.0035),(.008,.0)]+[(.008+.34*(i/(k-4))**1.15,0) for i in range(1,k-3)];P=[];UVs=[];r=np.random.default_rng(5 if S=='R' else 9);ph=r.random(12)*6.28
    for j,(d,dr) in enumerate(L):
        for i in range(n+1):
            a=i/n*2*np.pi;b=sm(.0,.16,np.array(d));rr=.0405+.020*b+dr;f=0
            if j>3:
                fo=0
                for q in range(5): fo+=np.sin(a*(1+q%3)+d*(62+23*q)+ph[q]+1.7*np.sin(a+ph[q+5]))*(.36-.05*q)
                f=fo*.0052*sm(.03,.075,np.array(d))+.0012*np.sin(a*5+ph[11])
            P.append(w+fa*d+(u*np.cos(a)*1.06+v*np.sin(a)*.95)*(rr+f));UVs.append((i/n,min(1,max(0,(d-.008)/.34)) if j>3 else 0.))
    T=[]
    for j in range(len(L)-1):
        for i in range(n): a=j*(n+1)+i;b=a+n+1;T+=[(a,a+1,b),(a+1,b+1,b)]
    P=np.array(P);T=np.array(T);c=P[T].mean(1);N=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);ax=w+((c-w)@fa)[:,None]*fa;out=np.array([l>=3*n*2 for l in range(len(T))])
    if np.mean(((N*(c-ax)).sum(1)>0)[out])<.5: T=T[:,::-1]
    return P,T,np.array(UVs)
def frame(U,S):
    """прямоугольник кисти в развёртке → верх плитки"""
    lo=U.min(0);hi=U.max(0);return lo,hi
CUT=lambda U1,th:np.where(th,1.95,1.28)
def make(nm,lv,seg,tile=None):
    z=np.load(B+nm+'_raw.npz');S='R' if nm=='R' else 'L';p,t,a,uv,tu=hand(nm,lv);w=z['w'];fa=z['fa'];J=z['J'].reshape(5,4,3)
    R=a[:,:3].astype(float);U1=a[:,3].astype(float);wr=p0hd['wrist.'+S];
    th=np.linalg.norm(R-JR[S][0][2],axis=1)<np.minimum.reduce([np.linalg.norm(R-JR[S][f][2],axis=1) for f in range(1,5)])
    N=normals(p,t);cu=np.where(th,1.95,1.28);g=sm(cu+.03,cu-.03,U1);p=p+N*(.0013*g+.0007*np.exp(-((U1-cu+.10)/.06)**2)*g)[:,None];N=normals(p,t)
    # склеенная сетка → вершины развёртки
    n=len(uv);mp=np.zeros(n,int);mp[tu.ravel()]=t.ravel();P=p[mp];Nn=N[mp];Ra=R[mp];U_=U1[mp];lo,hi=frame(uv,S);q=(uv-lo)/(hi-lo);q=np.stack([.004+q[:,0]*.992,(.006+(1-q[:,1])*.988)*Hh/S_],1)
    Ps,Ts,Us=sleeve(w,fa,seg[0],seg[1],S);Ns=normals(Ps,Ts);key=np.round(Ps*1e5).astype(int);_,gi=np.unique(key,axis=0,return_inverse=True);gi=gi.ravel();A_=np.zeros((gi.max()+1,3));np.add.at(A_,gi,Ns);Ns=A_[gi];Ns/=np.linalg.norm(Ns,axis=1,keepdims=True);qs=np.stack([.002+Us[:,0]*.996,(Hh+6+Us[:,1]*(S_-Hh-12))/S_],1)
    return dict(P=np.concatenate([P,Ps]),N=np.concatenate([Nn,Ns]),UV=np.concatenate([q,qs]),T=np.concatenate([tu,Ts+n]),nh=n,R=Ra,U1=U_,uv0=uv,th=th[mp],S=S,Us=Us,sl=(Ps,Ts,Ns))
def bake(nm,m):
    S=m['S'];n=m['nh'];T=m['T'];hand_=(T<n).all(1);P=m['P'];N=m['N'];_,g=np.unique(np.round(P*1e5).astype(int),axis=0,return_inverse=True);g=g.ravel();ug,first=np.unique(g,return_index=True);ao=vao(P[first],N[first],np.searchsorted(ug,g[T]),n=30,R=.05)[np.searchsorted(ug,g)]
    X=np.zeros((len(P),12));X[:n,:3]=m['R'];X[:n,3]=m['U1'];X[:n,4:6]=m['uv0'];X[:n,6]=m['th'];X[n:,:2]=m['Us'];X[:,7]=ao;X[n:,8]=1;X[:,9:12]=N
    o,i=ras(m['UV']*S_,T,X,np.zeros(len(T),np.int32),S_,S_);cov=i>=0;d,lab=cv2.distanceTransformWithLabels((~cov).astype(np.uint8),cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(cov);L=np.zeros(lab.max()+1,np.int64);L[lab[yy,xx]]=yy*S_+xx;o=o.reshape(-1,12)[L[lab].ravel()].reshape(S_,S_,12)
    R=o[...,:3];U=o[...,3];ao=o[...,7];sl=o[...,8]>.5;th=o[...,6]>.5
    # кожа: родная картинка плюс поры и складки
    h_,w_=SKIN.shape[:2];sk=cv2.remap(SKIN[...,:3],(o[...,4]*w_).astype(np.float32),((1-o[...,5])*h_).astype(np.float32),cv2.INTER_CUBIC).astype(np.float32)/255
    n1=vnoise(R,120,3,1);n2=vnoise(R,520,3,2);n3=vnoise(R,1600,2,3);n0=vnoise(R,34,3,4);red=sm(.35,.0,np.abs(U-2.))*.5+sm(2.5,3.,U)*.5
    sk=sk*np.array([.74,.76,.84])*(.80+.40*n1[...,None]);sk=sk*(1-.20*red[...,None])+np.array([.18,.17,.42])*.20*red[...,None];di=np.clip(sm(.50,.72,n1*.55+n2*.45)*.75+(1-ao)*.6,0,1)*.62;sk=sk*(1-di[...,None])+np.array([.045,.06,.08])*di[...,None]
    g_=sk.mean(2,keepdims=True);sk=(g_*.30+sk*.70)*np.array([.60,.60,.60])
    cr=np.sin(U*150+n1*7)*np.exp(-((U-2.)/.13)**2)*.7+np.sin(U*190+n1*6)*np.exp(-((U-1.)/.10)**2)*.4;hs=n3*.55+n2*.7+cr*.55
    # перчатка: старая кожа, потёртая на суставах, строчка по краю
    cu=np.where(th,1.95,1.28);gl=sm(cu+.012,cu-.012,U)*(~sl);kn=np.exp(-((U-.02)/.22)**2)*.9+np.exp(-((U-1.)/.12)**2)*.7;we=np.clip(sm(.42,.66,n1*.5+n0*.5)*.55+kn*sm(.35,.6,n2*.5+n1*.5),0,1)
    lc=np.array([.066,.074,.084])*(.72+.7*n0[...,None]);lc=lc*(1-we[...,None])+np.array([.135,.150,.172])*(.8+.4*n2[...,None])*we[...,None];hem=np.exp(-((U-cu+.075)/.020)**2);st=(np.sin(R[...,0]*5200)*np.sin(R[...,1]*5200+R[...,2]*5200)>-.1)*np.exp(-((U-cu+.12)/.012)**2);lc=lc*(1-.55*np.exp(-((U-cu+.035)/.02)**2)[...,None]);lc=lc*(1-.8*st[...,None])+np.array([.30,.34,.38])*.8*st[...,None]
    fold=np.sin(U*46+n0*12+R[...,0]*300)*(np.exp(-((U-1.)/.20)**2)+np.exp(-((U-0.)/.25)**2)*.7);hg=n2*1.0+n3*.55+fold*1.1+hem*1.6+st*1.0+vnoise(R,60,3,8)*3.2
    # ткань рукава
    u,v=o[...,0],o[...,1];D=v*.34;Y=np.stack([np.cos(u*6.2832)*.05,D,np.sin(u*6.2832)*.05],-1);a0=vnoise(Y,22,4,11);a1=vnoise(Y,90,3,12);a2=vnoise(Y,420,3,13);we_=np.sin(u*2*np.pi*150)*np.sin(D*2*np.pi*520)
    cl=np.array([.060,.080,.074])*(.72+.62*a0[...,None])*(.90+.10*we_[...,None]);ds=np.clip(sm(.50,.72,a0*.5+a1*.5)*.75+sm(.05,.0,D)*.55*sm(.35,.6,a1),0,1);cl=cl*(1-ds[...,None]*.62)+np.array([.040,.052,.064])*ds[...,None]*.62;ed=np.exp(-((D-.0)/.004)**2);se=np.exp(-((D-.026)/.0016)**2)*(np.sin(u*2*np.pi*46)>-.35)+np.exp(-((D-.030)/.0016)**2)*(np.sin(u*2*np.pi*46)>-.35);cl=cl*(1+.7*ed[...,None]);cl=cl*(1-.65*se[...,None])+np.array([.16,.19,.19])*.65*se[...,None]
    hc=we_*.35+a2*1.0+a1*2.2+a0*5-1.5*np.exp(-((D-.028)/.004)**2)+se*.7+vnoise(Y*np.array([1,2.6,1]),46,3,15)*4.5
    col=np.where(sl[...,None],cl,lc*gl[...,None]+sk*(1-gl[...,None]));h=np.where(sl,hc,hg*gl+hs*(1-gl)).astype(np.float32);ro=np.where(sl,.93,(.62-.16*we+.2*n2)*gl+(.60+.12*n2)*(1-gl))
    col=col*np.clip(.30+.80*ao,0,1.05)[...,None];gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*.16;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*.16;l=np.sqrt(1+gx*gx+gy*gy);nx,ny=-gx/l,gy/l
    c=np.clip((np.clip(col,0,1)**(1/1.0))*255,0,255).astype(np.uint8);nn=np.dstack([np.clip(ro/1.15*255,0,255),np.clip(ny*127.5+127.5,0,255),np.clip(nx*127.5+127.5,0,255)]).astype(np.uint8);cv2.imwrite(B+f'{S}_c.png',c);cv2.imwrite(B+f'{S}_n.png',nn);r=[]
    for f,im,q in((f'hands_{S}_c',c,88),(f'hands_{S}_n',nn,86),(f'hands_{S}_c_l',cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA),84)): cv2.imwrite(W+f+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q]);r.append(os.path.getsize(W+f+'.webp'))
    return r
import rp
p0=rp.Person(__import__('specs').tg('male','young',head_square=.5),H=1.80);p0hd=p0.hd;JR={S:[[None]+[p0hd[f'finger{f}-{k}.{S}'] for k in(1,2,3)] for f in range(1,6)] for S in 'RL'}
for S in 'RL':
    for f in range(5): JR[S][f][2]=JR[S][f][3]
from stat_ import packs
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
hi=[];lo=[]
for nm in 'RLF':
    m=make(nm,1,(56,44));hi.append((nm+'#0',(m['P'],m['N'],m['UV'],m['T'])));l=make(nm,0,(20,16));lo.append((nm+'#0',(l['P'],l['N'],l['UV'],l['T'])))
    np.savez(B+nm+'_m.npz',P=m['P'],N=m['N'],U=m['UV'],T=m['T']);print(nm,len(m['T']),len(l['T']),bake(nm,m) if nm in 'RL' else '',flush=True)
print(packs(W+'hands.bin',hi),packs(W+'hands_l.bin',lo))
