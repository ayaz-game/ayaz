"""Звери: волк, тварь (без шерсти, с огромной пастью) и птица. Тело лепится полем расстояний, шерсть и перья карточками. python3 beasts.py wolf beast flyer"""
import sys;from export import *
from atlas import *
from skimage.measure import marching_cubes
OUT='/home/claude/ayaz3/build/rp/';AT=2048;BT=1536
WB=[('hips',-1,(0,.74,-.46)),('spine',0,(0,.77,-.12)),('chest',1,(0,.74,.26)),('neck',2,(0,.86,.44)),('head',3,(0,1.0,.64)),('jaw',4,(0,.965,.68)),('fl',2,(.11,.66,.28)),('fl2',6,(.112,.41,.215)),('fr',2,(-.11,.66,.28)),('fr2',8,(-.112,.41,.215)),('hl',0,(.10,.68,-.46)),('hl2',10,(.11,.27,-.61)),('hr',0,(-.10,.68,-.46)),('hr2',12,(-.11,.27,-.61)),('tail',0,(0,.77,-.60))]
FB=[('body',-1,(0,0,0)),('neck',0,(0,.06,.36)),('head',1,(0,.10,.62)),('jaw',2,(0,.05,.66)),('wl',0,(.16,.12,.14)),('wl2',4,(1.20,.12,.10)),('wr',0,(-.16,.12,.14)),('wr2',6,(-1.20,.12,.10)),('tail',0,(0,0,-.44))]
V=lambda *a:np.array(a,np.float32)
class Prim:
    def __init__(s,b,kind,a,c=None,r=None,k=.03,fl=(1,1,1)): s.b=b;s.t=kind;s.a=V(*a);s.c=None if c is None else V(*c);s.r=r;s.k=k;s.fl=V(*fl)
    def box(s,m):
        if s.t=='e': return s.a-V(*s.r)-m,s.a+V(*s.r)+m
        q=max(s.r)*max(1,1/min(s.fl));return np.minimum(s.a,s.c)-q-m,np.maximum(s.a,s.c)+q+m
    def d(s,p):
        if s.t=='e':
            r=V(*s.r);q=(p-s.a);k0=np.sqrt(((q/r)**2).sum(-1));k1=np.sqrt(((q/r**2)**2).sum(-1))+1e-9;return k0*(k0-1)/k1
        ba=s.c-s.a;t=np.clip(((p-s.a)@ba)/(ba@ba),0,1);q=p-s.a-t[...,None]*ba;return np.sqrt(((q/s.fl)**2).sum(-1))*min(s.fl)**.5-(s.r[0]+(s.r[1]-s.r[0])*t)*min(s.fl)**.5
E_=lambda b,a,r,k=.03:Prim(b,'e',a,None,r,k)
C_=lambda b,a,c,r0,r1,k=.03,fl=(1,1,1):Prim(b,'c',a,c,(r0,r1),k,fl)
mir=lambda f:f(1)+f(-1)
def mesh(P,cuts,lo,hi,h,disp=None):
    lo=V(*lo);n=np.ceil((V(*hi)-lo)/h).astype(int)+1;ax=[lo[i]+np.arange(n[i],dtype=np.float32)*h for i in range(3)];F=np.full(n,9.,np.float32)
    def sub(p,m):
        a,b=p.box(m);i0=np.maximum(((a-lo)/h).astype(int),0);i1=np.minimum(((b-lo)/h).astype(int)+2,n);s=tuple(slice(i0[i],i1[i]) for i in range(3));g=np.stack(np.meshgrid(*[ax[i][s[i]] for i in range(3)],indexing='ij'),-1);return s,g
    for p in P:
        s,g=sub(p,p.k+.03);d=p.d(g);a=F[s];q=np.maximum(p.k-np.abs(a-d),0)/p.k;F[s]=np.minimum(a,d)-q*q*p.k*.25
    for p in cuts:
        s,g=sub(p,p.k+.03);d=-p.d(g);a=F[s];q=np.maximum(p.k-np.abs(a-d),0)/p.k;F[s]=np.maximum(a,d)+q*q*p.k*.25
    if disp is not None:
        m=np.abs(F)<.06;i=np.where(m);g=np.stack([ax[k][i[k]] for k in range(3)],-1);F[m]+=disp(g)
    v,f,_,_=marching_cubes(F,0.);v=v*h+lo;return v.astype(np.float64),f[:,::-1]
def weights(v,P,nb,sg=.020):
    d=np.full((len(v),nb),9.)
    for p in P: d[:,p.b]=np.minimum(d[:,p.b],p.d(v.astype(np.float32)))
    w=np.exp(-(d-d.min(1,keepdims=True))/sg);w[w<.02]=0;return w/w.sum(1,keepdims=True)
def reduce_uv(v,f,n):
    """упростить и развернуть: Блендер"""
    me=bpy.data.meshes.new('b');me.from_pydata(v.tolist(),[],f.tolist());o=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    # отдельные крошки убираем
    m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,n/len(f));bpy.ops.object.modifier_apply(modifier='d');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.006);bpy.ops.object.mode_set(mode='OBJECT')
    me=o.data;me.calc_loop_triangles();p=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',p);lt=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('loops',lt);vt=np.zeros_like(lt);me.loop_triangles.foreach_get('vertices',vt);uv=np.zeros(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);bpy.data.objects.remove(o)
    key=np.column_stack([vt,np.round(uv[lt]*1e6)]).astype(np.int64);_,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);return p.reshape(-1,3)[vt[i]],inv.ravel().reshape(-1,3),uv[lt[i]]
def strands(w,h,n,seed,tone,tip,curve=.25,wid=(1.2,2.6),lmin=.45):
    """пучок шерсти: BGRA, корень внизу"""
    r=np.random.default_rng(seed);S=2;a=np.zeros((h*S,w*S),np.float32);c=np.zeros((h*S,w*S,3),np.float32)
    for i in range(n):
        x0=r.uniform(.12,.88);l=r.uniform(lmin,.98)*(1-.55*abs(x0-.5)*2*r.uniform(.4,1));cx=r.normal(0,curve)*.5;pts=[];t=np.linspace(0,1,14);x=(x0+cx*t**2)*w*S;y=h*S-1-t*l*(h*S-2);k=r.uniform(.6,1.3);wd=r.uniform(*wid)*S
        for j in range(13):
            q=wd*(1-t[j]**1.6);cc=(np.array(tone)*(.45+.55*t[j])*k*(1-t[j]**3)+np.array(tip)*t[j]**3*k);cv2.line(c,(int(x[j]*8),int(y[j]*8)),(int(x[j+1]*8),int(y[j+1]*8)),cc.tolist(),max(1,int(round(q))),cv2.LINE_AA,3);cv2.line(a,(int(x[j]*8),int(y[j]*8)),(int(x[j+1]*8),int(y[j+1]*8)),1.,max(1,int(round(q))),cv2.LINE_AA,3)
    m=cv2.GaussianBlur(a,(0,0),3)[...,None];cb=cv2.GaussianBlur(c*(a[...,None]>.3),(0,0),6)/np.maximum(cv2.GaussianBlur((a>.3).astype(np.float32),(0,0),6)[...,None],1e-3);c=np.where(a[...,None]>.3,c,cb);im=np.dstack([np.clip(c,0,1)*255,np.clip(a,0,1)*255]).astype(np.float32);return cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)
def feather(w,h,seed,tone,edge,ragged=.5):
    r=np.random.default_rng(seed);S=2;W_,H_=w*S,h*S;yy,xx=np.mgrid[0:H_,0:W_].astype(np.float32);t=1-yy/H_;cx=.5+.05*np.sin(t*2.2+seed);u=(xx/W_-cx);side=np.sign(u);half=np.where(u>0,.40,.24)*np.clip(t*9,0,1)*(1-np.clip((t-.62)/.38,0,1)**2.4)+.012
    ph=(t-np.abs(u)*.9*(W_/H_)*1.6)*H_/5.2;n1=np.interp(ph.ravel()%997,np.arange(997),r.random(997)).reshape(ph.shape);barb=.5+.5*np.sin(ph*6.28*.9);gap=np.interp((ph*.12).ravel()%311,np.arange(311),(r.random(311)>.80).astype(float)).reshape(ph.shape)
    al=(np.abs(u)<half*(1-.55*ragged*gap*np.clip(np.abs(u)/half,0,1)-.10*n1)).astype(np.float32);sh=np.abs(u)<.012*(1.2-t);al=np.maximum(al,sh*(t<.97));k=(.62+.5*n1*.6+.22*barb)*(.75+.5*np.clip(np.abs(u)/half,0,1));c=np.array(tone)[None,None]*k[...,None];e=np.clip(np.abs(u)/half*1.1-.35,0,1)[...,None]*np.clip(t*1.4-.3,0,1)[...,None];c=c*(1-e*.55)+np.array(edge)[None,None]*e*.55*(.6+.6*n1[...,None]);c=np.where(sh[...,None],np.array([.20,.24,.27])[None,None],c)
    im=np.dstack([np.clip(c,0,1)*255,al*255]);return cv2.resize(im.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)
class Parts:
    """треугольники с весами и готовыми координатами картинки (в долях атласа)"""
    def __init__(s): s.P=[];s.N=[];s.U=[];s.W=[];s.T=[];s.K=[];s.S=[];s.n=0
    def add(s,P,N,U,W,T,k,size=0.):
        T=np.array(T);fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);q=(fn*N[T].mean(1)).sum(1)<0;T[q]=T[q][:,::-1]
        s.P.append(P);s.N.append(N);s.U.append(U);s.W.append(W);s.T.append(np.asarray(T)+s.n);s.K+=[k]*len(T);s.S+=[size]*len(T);s.n+=len(P)
    def get(s): return [np.concatenate(x) for x in(s.P,s.N,s.U,s.W,s.T)]+[np.array(s.K),np.array(s.S)]
def rect(t): x,y,w,h=t;return x/AT,y/AT,w/AT,h/AT
def cards(X,p,n,f,w,l,lift,tile,wt,seed,seg=2,droop=.0):
    """X — Parts; p,n,f — точки, нормали, направление шерсти; tile — функция номера → плитка"""
    r=np.random.default_rng(seed)
    for i in range(len(p)):
        t=f[i]-(f[i]@n[i])*n[i];t/=np.linalg.norm(t)+1e-9;t=t+np.cross(n[i],t)*r.normal(0,.22);t/=np.linalg.norm(t);b=np.cross(n[i],t);b/=np.linalg.norm(b);L=lift[i]*r.uniform(.7,1.3);wi=w[i]*r.uniform(.8,1.2);le=l[i]*r.uniform(.8,1.25);x,y,cw,ch=rect(tile(i,r));fl=r.random()>.5;P=[];U=[];o=p[i]-n[i]*.004
        for j in range(seg+1):
            q=j/seg;c=o+(t*np.cos(L)+n[i]*np.sin(L))*le*q-n[i]*droop*le*q*q
            for s in(-1,1): P.append(c+b*s*wi*.5);u=(.03+.94*((s+1)/2 if not fl else (1-s)/2));U.append((x+u*cw,y+(1-q*.985-.005)*ch))
        T=[]
        for j in range(seg): a=2*j;T+=[(a,a+1,a+3),(a,a+3,a+2)]
        X.add(np.array(P),np.tile(n[i]*.8+t*.2,(len(P),1)),np.array(U),np.tile(wt[i],(len(P),1)),T,'fur',float(i%100)/100)
def cone(X,a,d,l,r,b,nb,tile,bend=(0,0,0),n=7):
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.cross(d,[.3,.9,.2]);u/=np.linalg.norm(u);v=np.cross(d,u);P=[];N=[];U=[];x,y,w,h=rect(tile);W=np.zeros(nb);W[b]=1
    for j,(q,k) in enumerate(((0,1),(.45,.78),(.8,.40),(1,.03))):
        c=np.array(a)+d*l*q+np.array(bend)*l*q*q
        for i in range(n): t=i/n*6.2832;o=u*np.cos(t)+v*np.sin(t);P.append(c+o*r*k);N.append(o*.95+d*.3);U.append((x+w*(.1+.8*i/n),y+h*(.95-.9*q)))
    T=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n) for j in range(3) for i in range(n)]+[(j*n+i,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)];X.add(np.array(P),np.array(N),np.array(U),np.tile(W,(len(P),1)),T,'teeth')
def ball(X,c,r,b,nb,tile,n=10,front=(0,0,1)):
    f=np.array(front,float);f/=np.linalg.norm(f);u=np.cross([0,1,0],f);u/=np.linalg.norm(u);v=np.cross(f,u);P=[];U=[];x,y,w,h=rect(tile);W=np.zeros(nb);W[b]=1
    for j in range(n+1):
        a=j/n*np.pi
        for i in range(n+1): t=i/n*6.2832;d=f*np.cos(a)+(u*np.cos(t)+v*np.sin(t))*np.sin(a);P.append(d);q=min(.49,a/np.pi*.75);U.append((x+w*(.5+np.cos(t)*q),y+h*(.5-np.sin(t)*q)))
    P=np.array(P);T=[]
    for j in range(n):
        for i in range(n): a=j*(n+1)+i;T+=[(a,a+n+1,a+1),(a+1,a+n+1,a+n+2)]
    X.add(np.array(c)+P*r,P,np.array(U),np.tile(W,(len(P),1)),np.array(T)[:,::-1],'eye')
def bake(nm,v,uv,T,N,paint,tiles):
    ao=vao(v,N,T,n=24,R=.16);at=np.column_stack([v,N,ao]);o,i=ras(uv*BT,T,at,np.zeros(len(T),np.int32),BT,BT);cov=i>=0;d,lab=cv2.distanceTransformWithLabels((~cov).astype(np.uint8),cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(cov);L=np.zeros(lab.max()+1,np.int64);L[lab[yy,xx]]=yy*BT+xx;o=o.reshape(-1,7)[L[lab].ravel()].reshape(BT,BT,7)
    col,ro,h=paint(o[...,:3],o[...,3:6],o[...,6]);a=np.clip(o[...,6]*1.1,0,1);col=col*(.28+.72*a)[...,None];h=h.astype(np.float32);gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*.22;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*.22;l=np.sqrt(1+gx*gx+gy*gy)
    A_=np.zeros((AT,AT,4),np.uint8);A_[...,3]=255;A_[:BT,:BT,:3]=np.clip(col*255,0,255);Nn=np.zeros((AT,AT,3),np.uint8);Nn[...]=(200,128,128);Nn[:BT,:BT]=np.dstack([np.clip(ro/1.15*255,0,255),np.clip(gy/l*-127.5*-1+127.5,0,255),np.clip(-gx/l*127.5+127.5,0,255)])
    for (x,y,w,h_),im,rr in tiles:
        im=im if im.shape[2]==4 else np.dstack([im,np.full(im.shape[:2],255,np.uint8)]);A_[y:y+h_,x:x+w]=im;Nn[y:y+h_,x:x+w,0]=int(rr/1.15*255)
    cv2.imwrite(OUT+nm+'_c.png',A_);cv2.imwrite(OUT+nm+'_n.png',Nn)
def solid_(w,h,c,seed=0,g=.25):
    r=np.random.default_rng(seed);n=cv2.resize(r.random((h//8+1,w//8+1),np.float32),(w,h),interpolation=cv2.INTER_CUBIC);y=np.linspace(0,1,h)[:,None];return np.clip(np.array(c)[None,None]*(1-g+2*g*n)[...,None]*(.75+.45*(1-y))[...,None]*255,0,255).astype(np.uint8)
def eyeim(n,iris,white,pup=.045,pc=.10):
    """мутный глаз: тёмный край, бледная радужка, размытый зрачок"""
    yy,xx=np.mgrid[0:n,0:n]/(n-1.)-.5;r=np.hypot(xx,yy);t=np.arctan2(yy,xx);k=np.clip((.185-r)/.05,0,1)[...,None];c=np.ones((n,n,3))*np.array(white)*(1-k)+np.array(iris)*k*(.82+.30*np.abs(np.sin(t*13+np.sin(t*5)*2))[...,None]);c*=(1-.90*np.clip((r-.155)/.10,0,1)**.7)[...,None];p=np.clip((pup-r)/.022,0,1)[...,None];c=c*(1-p)+pc*p;return np.clip(c*255,0,255).astype(np.uint8)
def finish(nm,v,uv,T,N,W,X,BN,glow=()):
    """собрать, упростить тело, добавить карточки и записать"""
    nb=len(BN);W18=np.pad(W,((0,0),(0,18-nb)));kn=np.array(['skin','eye','teeth','fur']);U2=uv*BT/AT
    body=dict(P=v,T=T,U=np.column_stack([U2[:,0],U2[:,1]]),W=W18,K=np.zeros(len(T),int),al=np.array([0,0,0,1]),N=N,kn=kn,J=np.array([b[2] for b in BN]+[(0,-9,0)]*0),mon=np.array(1));P,Nn,U,Wt,TT,K,S=X.get();Wt=np.pad(Wt,((0,0),(0,18-nb)));s4=np.argsort(-Wt,1)[:,:4];w4=np.take_along_axis(Wt,s4,1);w4/=w4.sum(1,keepdims=True);LL=[]
    for n,(q,wk) in((9000,(1.,1.)),(3600,(.55,1.35)),(1100,(.20,2.0))):
        z=dict(body);J5=np.zeros((5,3));J5[:len(BN[:5])]=body['J'][:5];z['J']=np.vstack([body['J'],np.zeros((max(0,5-nb),3))]);bp=lod(z,n);keep=(K!='fur')|(S<q) if n>2000 else ((K=='eye')|((K=='fur')&(S<q)));t=TT[keep];Q=P.copy()
        if wk!=1:   # меньше карточек, зато шире
            for a in np.unique(t[K[keep]=='fur']) if 0 else (): pass
        used,inv=np.unique(t.ravel(),return_inverse=True);inv=inv.ravel().reshape(-1,3);g=np.isin(np.arange(len(P)),np.unique(TT[K=='eye']))*.6
        bN=np.nan_to_num(bp[1]);bN[np.linalg.norm(bN,axis=1)<.1]=(0,1,0);a=[np.concatenate(x) for x in((bp[0],Q[used]),(bN,Nn[used]/np.linalg.norm(Nn[used],axis=1,keepdims=True)),(bp[2],U[used]),(bp[3],s4[used]),(bp[4],w4[used]))];tt=np.concatenate([bp[5],inv+len(bp[0])]);G=np.concatenate([np.zeros(len(bp[0])),g[used]])
        _,i,iv=np.unique(tt.ravel(),return_index=True,return_inverse=True);o=np.argsort(i);r=np.empty_like(o);r[o]=np.arange(len(o));vv=tt.ravel()[i][o];tt=r[iv.ravel()].reshape(-1,3);LL.append((a[0][vv],a[1][vv],a[2][vv],a[3][vv],a[4][vv],tt,G[vv]))
    J=np.array([b[2] for b in BN]);m=dict(bn=[[b[0],b[1]] for b in BN]);A=pack(W_+nm+'.bin',[(nm+'#%d'%i,q) for i,q in enumerate(LL)],J,m);B=pack(W_+nm+'_l.bin',[(nm+'#0',LL[1]),(nm+'#1',LL[2])],J,m)
    np.savez(OUT+nm+'.npz',P=LL[0][0],N=LL[0][1],U=LL[0][2],T=LL[0][5]);print(nm,[len(q[5]) for q in LL],A,B,tex(nm,None),flush=True)
W_=W
FURT=lambda c,k:(BT+256*c,256*k,256,256)
TOOTH=(0,1540,64,128);EYE=(80,1540,128,128);CLAW=(220,1540,64,128)
def nrm(v,T):
    key=np.round(v*1e5).astype(np.int64);_,g=np.unique(key,axis=0,return_inverse=True);g=g.ravel();A=np.zeros((g.max()+1,3));a,b,c=v[T[:,0]],v[T[:,1]],v[T[:,2]];f=np.cross(b-a,c-a)
    for i in range(3): np.add.at(A,g[T[:,i]],f)
    A/=np.maximum(np.linalg.norm(A,axis=1,keepdims=True),1e-12);return A[g]
def scatter(v,T,N,W,n,seed,mask):
    r=np.random.default_rng(seed);a,b,c=v[T[:,0]],v[T[:,1]],v[T[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1);m=mask(((a+b+c)/3));p=ar*m;p/=p.sum();i=r.choice(len(T),n,p=p);u=r.random((n,2));f=u.sum(1)>1;u[f]=1-u[f];w=np.column_stack([1-u.sum(1),u]);t=T[i];return (v[t]*w[...,None]).sum(1),(lambda q:q/np.linalg.norm(q,axis=1,keepdims=True))((N[t]*w[...,None]).sum(1)),(W[t]*w[...,None]).sum(1)
def legs(b,g=1.,x=1.):
    """передние и задние лапы: лопатка, локоть, запястье, пальцы; бедро, колено, скакательный сустав"""
    L=[]
    for s,u in((1,6),(-1,8)):
        L+=[E_(2,(s*.088*x,.68,.25),(.046*g,.125,.085*g),.04),C_(u,(s*.100*x,.60,.285),(s*.112*x,.42,.225),.054*g,.034*g,.035),C_(u,(s*.105*x,.60,.24),(s*.112*x,.43,.200),.036*g,.022*g,.03),E_(u+1,(s*.112*x,.415,.198),(.022*g,.030,.026*g),.02),C_(u+1,(s*.113*x,.40,.226),(s*.113*x,.18,.258),.034*g,.0185*g,.02),E_(u+1,(s*.113*x,.165,.262),(.023*g,.026,.024*g),.018),C_(u+1,(s*.113*x,.15,.264),(s*.114*x,.055,.282),.0185*g,.020*g,.015),E_(u+1,(s*.115*x,.032,.300),(.034*g,.026,.044*g),.02)]
        L+=[C_(u+1,(s*(.115+d)*x,.030,.315+e),(s*(.115+d*1.35)*x,.020,.352+e),.0135*g,.0115*g,.008) for d,e in((-.024,-.012),(-.008,.0),(.009,.0),(.025,-.012))]
    for s,u in((1,10),(-1,12)):
        L+=[E_(u,(s*.080*x,.64,-.44),(.056*g,.135,.105*g),.045),C_(u,(s*.092*x,.57,-.40),(s*.112*x,.43,-.375),.070*g,.041*g,.035),C_(u,(s*.090*x,.58,-.50),(s*.108*x,.42,-.47),.050*g,.030*g,.035),C_(u,(s*.112*x,.43,-.385),(s*.111*x,.285,-.585),.042*g,.020*g,.022),C_(u,(s*.110*x,.40,-.47),(s*.110*x,.29,-.61),.022*g,.011*g,.015),E_(u+1,(s*.110*x,.275,-.612),(.020*g,.028,.022*g),.014),C_(u+1,(s*.110*x,.265,-.605),(s*.112*x,.055,-.555),.0185*g,.019*g,.015),E_(u+1,(s*.113*x,.030,-.535),(.031*g,.025,.044*g),.02)]
        L+=[C_(u+1,(s*(.113+d)*x,.028,-.520+e),(s*(.113+d*1.35)*x,.019,-.483+e),.013*g,.011*g,.008) for d,e in((-.022,-.012),(-.008,.0),(.008,.0),(.023,-.012))]
    return L
def claws_(X,nb,x=1.,l=.024,r=.0052):
    for s,f,h in((1,7,11),(-1,9,13)):
        for d,e in((-.024,-.012),(-.008,.0),(.009,.0),(.025,-.012)): cone(X,(s*(.115+d*1.35)*x,.022,.358+e),(s*d*.6,-.35,1),l,r,f,nb,CLAW,(0,-.35,0));cone(X,(s*(.113+d*1.30)*x,.021,-.477+e),(s*d*.6,-.35,1),l*.9,r*.95,h,nb,CLAW,(0,-.35,0))
