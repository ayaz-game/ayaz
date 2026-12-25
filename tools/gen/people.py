"""Головы живых людей. Основа: MakeHuman (CC0), дальше свои пропорции, краска, волосы, борода. Выход: build/heads.json (глаза на y=.002, половина расстояния между зрачками .0315)"""
import sys,json,base64;sys.path.insert(0,'/tmp/mh')
from face import *
import mathutils
HP=.0315
def T2(k):
    try: return T(k)
    except AssertionError: print('нет цели',k);return np.zeros_like(V)
def bl(p): return (p[0],-p[2],p[1])
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
LIP=np.linalg.norm(T('mouth-lowerlip-volume-incr')+T('mouth-upperlip-volume-incr'),axis=1);LIP/=LIP.max();CH=np.linalg.norm(T('l-cheek-volume-incr')+T('r-cheek-volume-incr'),axis=1);CH/=CH.max();EAR=np.linalg.norm(T2('l-ear-scale-incr')+T2('r-ear-scale-incr'),axis=1);EAR/=max(EAR.max(),1e-6)
Y=lambda s,a,**k:{f'asian-{s}-{a}':.72,f'caucasian-{s}-{a}':.28,f'universal-{s}-{a}-averagemuscle-averageweight':1.,**{q.replace('_','-'):w for q,w in k.items()}}
DK=(.040,.028,.022);DIRT=dict(mar=1.,zhanna=.55,erlan=.9,aigerim=.7,saken=.85,ata=.8,timur=.75,girl=.65,erm=.7,kul=.5,dil=.55,ase=.45,rayaw=.3,danaw=.45)
# skin, hair, lips, пол, волосы: tail/short/none, борода, n вершин
S=dict(
 dana=(Y('female','young',head_oval=.5,mouth_corner_puller=.40,l_eye_scale_incr=.35,r_eye_scale_incr=.35),(.74,.53,.43),DK,(.60,.235,.225),'f','tail',0,6400),
 mar0=(Y('male','young',head_square=.25,mouth_corner_puller=.30),(.60,.41,.31),(.032,.025,.021),(.44,.225,.19),'m','short',.16,5200),
 mar=(Y('male','young',head_square=.30,mouth_corner_puller=.05,l_cheek_volume_decr=.5,r_cheek_volume_decr=.5),(.47,.32,.245),(.034,.027,.023),(.34,.18,.155),'m','none',1.,5600),
 a=(Y('male','young',head_round=.4),(.55,.38,.29),DK,(.40,.21,.18),'m','short',.10,2600),
 b=(Y('female','young',head_round=.35,mouth_corner_puller=.2),(.66,.47,.38),(.11,.060,.034),(.55,.20,.20),'f','tail',0,2600),
 k=(Y('male','child',head_round=.4,mouth_corner_puller=.4),(.66,.48,.39),DK,(.50,.25,.22),'c','none',0,2200),
 raya=(Y('female','old',head_round=.45,mouth_corner_puller=.55),(.60,.43,.34),(.42,.40,.38),(.42,.22,.19),'o','none',0,4200),
 zhanna=(Y('female','young',head_oval=.3,head_fat_incr=.1,mouth_corner_puller=.15),(.62,.445,.355),DK,(.46,.19,.175),'f','tail',0,4600),
 erlan=(Y('male','young',head_square=.45),(.50,.345,.265),(.040,.032,.027),(.35,.19,.16),'m','none',1.3,3600),
 aigerim=(Y('female','young',head_round=.55,mouth_corner_puller=.35),(.58,.41,.32),DK,(.43,.19,.17),'f','none',0,3800),
 saken=(Y('male','old',head_square=.3,mouth_corner_puller=.3),(.50,.34,.26),(.50,.48,.45),(.36,.20,.17),'mo','none',2.4,3800),
 ata=(Y('male','old',head_oval=.3,mouth_corner_puller=.35),(.52,.35,.265),(.46,.44,.41),(.37,.21,.18),'mo','none',2.7,3800),
 timur=(Y('male','child',head_round=.45,mouth_corner_puller=.35),(.62,.44,.35),DK,(.47,.23,.20),'c','none',0,3400),
 rayaw=(Y('female','old',head_round=.45,mouth_corner_puller=.25),(.36,.345,.36),(.42,.40,.38),(.24,.19,.21),'o','none',0,3400),
 danaw=(Y('female','young',head_oval=.5,mouth_corner_puller=.40,l_eye_scale_incr=.35,r_eye_scale_incr=.35),(.66,.465,.37),DK,(.50,.215,.20),'f','tail',0,5600),
 erm=(Y('male','old',head_round=.35,mouth_corner_puller=.2),(.53,.365,.275),(.30,.285,.27),(.37,.205,.175),'mo','short',.9,3600),
 kul=(Y('female','old',head_oval=.55,mouth_corner_puller=.45,l_cheek_volume_decr=.5,r_cheek_volume_decr=.5),(.56,.395,.31),(.52,.50,.48),(.40,.21,.18),'o','none',0,3600),
 dil=(Y('female','young',head_oval=.15,head_square=.25,mouth_corner_puller=.25),(.60,.43,.34),DK,(.44,.19,.175),'f','tail',0,4200),
 ase=(Y('female','child',head_round=.35,mouth_corner_puller=.35),(.66,.475,.385),DK,(.52,.23,.21),'cf','tail',0,4400),
 girl=(Y('female','child',head_oval=.3,mouth_corner_puller=.2),(.66,.475,.385),DK,(.52,.23,.21),'cf','none',0,4200))
def sub(P,f,A,lv):
    me=bpy.data.meshes.new('t');me.from_pydata([bl(p) for p in P],[],f)
    for i,q in enumerate(A): me.attributes.new(f'm{i}','FLOAT','POINT').data.foreach_set('value',q.astype(np.float32))
    o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o);s=o.modifiers.new('s','SUBSURF');s.levels=lv;r=rd(o,len(A));bpy.data.objects.remove(o);return r
def rd(o,k):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();n=len(e.vertices);v=np.empty(n*3,np.float32);e.vertices.foreach_get('co',v);v=v.reshape(-1,3);r=np.empty(n*3,np.float32);e.vertices.foreach_get('normal',r);r=r.reshape(-1,3);M=[]
    for i in range(k): b=np.empty(n,np.float32);e.attributes[f'm{i}'].data.foreach_get('value',b);M.append(b)
    return np.c_[v[:,0],v[:,2],-v[:,1]].astype(float),np.c_[r[:,0],r[:,2],-r[:,1]].astype(float),[list(q.vertices) for q in e.polygons],M
def deci(P,f,C,W,n,N=None,k=0.):
    """упрощение с оглядкой на краску: перед упрощением яркость приподнимает поверхность, поэтому края бровей, губ и век остаются густыми"""
    B=P if N is None else P+N*(C.sum(1)*W*k)[:,None];me=bpy.data.meshes.new('t');me.from_pydata([bl(p) for p in B],[],f);A=np.c_[C,P]
    for i in range(6): me.attributes.new(f'm{i}','FLOAT','POINT').data.foreach_set('value',A[:,i].astype(np.float32))
    o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o);o.modifiers.new('t','TRIANGULATE');d=o.modifiers.new('d','DECIMATE');d.use_collapse_triangulate=True;nt=sum(len(q)-2 for q in f);d.ratio=min(1,2*n/nt);p,r,f,M=rd(o,6);bpy.data.objects.remove(o);M=np.stack(M,1).astype(float);p=M[:,3:];T_=np.array(tri(f));fn=np.cross(p[T_[:,1]]-p[T_[:,0]],p[T_[:,2]]-p[T_[:,0]]);r=np.zeros_like(p);[np.add.at(r,T_[:,i],fn) for i in range(3)];r/=np.linalg.norm(r,axis=1)[:,None]+1e-12;return p,r,T_.tolist(),M[:,:3]
def pick(f): u=sorted({i for q in f for i in q});r={v:i for i,v in enumerate(u)};return np.array(u),[[r[i] for i in q] for q in f]
def tri(f): return [t for q in f for t in ([q] if len(q)==3 else [[q[0],q[1],q[2]],[q[0],q[2],q[3]]])]
OUT={}
def build(k):
    tg,skin,hair,lip,sx,hk,bd,nv=S[k];P=V+sum(w*T2(q) for q,w in tg.items());rnd=np.random.default_rng(abs(hash(k))%999 if 0 else sum(map(ord,k)));parts=[];eye={};skin=np.array(skin);hc=np.array(hair);old='o' in sx;fem='f' in sx or sx=='o';kid='c' in sx
    for s in 'lr': u=sorted({i for q,g in zip(F,FG) if g==f'helper-{s}-eye' for i in q});e=P[u];eye[s]=((e.max(0)+e.min(0))/2,(e.max(0)-e.min(0)).max()/2)
    ec=(eye['l'][0]+eye['r'][0])/2;h=abs(eye['l'][0][0]-eye['r'][0][0])/2;lo=ec[1]-(5.7 if not kid else 5.6)*h
    bf=[q for q,g in zip(F,FG) if g=='body' and all(P[i][1]>lo and abs(P[i][0])<3.0*h for i in q)];u,ff=pick(bf);Q,N,ff,(lp,ck,er)=sub(P[u],ff,[LIP[u],CH[u],EAR[u]],2)
    N0=N.copy();b=(Q-ec)/h;bx,by,bz=np.abs(b[:,0]),b[:,1],-b[:,2];C=np.tile(skin,(len(Q),1));front=sm(1.0,.2,bz)
    def mix(c,a): nonlocal C;a=np.clip(a,0,1)[:,None];C=C*(1-a)+np.array(c)*a
    n1=sum(np.sin(b@v*w+p) for v,w,p in((np.array([1,.3,.2]),2.1,1),(np.array([-.3,1,.4]),2.9,2),(np.array([.2,-.4,1]),3.7,4)))/3;C*=(1+.045*n1)[:,None]
    mix(skin*[1.02,.70,.64],ck**1.4*(.34 if fem or kid else .22));mix(skin*[1.0,.74,.70],np.exp(-(bx**2*5+(by+1.25)**2*5))*front*.38);mix(skin*[.80,.70,.66],np.exp(-(((bx-.95)/.72)**2+((by-.06)/.42)**2)**2)*(.34 if not old else .5)*front)
    mix(skin*[.72,.62,.60],np.exp(-(((bx-.62)/.42)**2+((by+.62-.18*bx)/.10)**2))*(.10 if not old else .34)*front)   # под глазами
    mix(skin*.62,sm(-3.0,-4.3,by)*.55*sm(.2,1.4,bz+0*by));mix(skin*[.9,.72,.68],er*.5)
    if old:
        for x0,y0,x1,y1,w in((1.55,-.05,2.0,.25,.05),(1.55,-.12,2.05,-.05,.05),(1.5,-.25,1.95,-.40,.05),(.62,-1.2,1.02,-2.25,.07),(0,1.35,1.3,1.42,.05),(0,1.75,1.2,1.78,.05),(.10,.45,.14,.85,.05)):
            d=np.array([x1-x0,y1-y0]);t=np.clip(((bx-x0)*d[0]+(by-y0)*d[1])/(d@d),0,1);r=np.hypot(bx-x0-d[0]*t,by-y0-d[1]*t);mix(skin*[.62,.50,.46],np.exp(-(r/w)**2)*.55*front)
    mix(lip,lp*1.9-.34);mix(np.array(lip)*.35,np.exp(-((lp-.0)*0+((by+2.02)/.0+0)**2) if 0 else np.zeros(len(Q)))*0)
    arc=.62+.15*np.sin(np.clip((bx-.42)/1.2,0,1)*math.pi)-.10*np.clip(bx-1.2,0,1);wd=(.095 if fem or kid else .15)*(1-.55*np.clip((bx-.9)/.8,0,1));kb=sm(1.25,.5,np.abs(by-arc)/wd)*sm(.36,.54,bx)*sm(1.74,1.42,bx)*front;mix(hc*1.15 if not old else hc*.8,kb*(.80 if not old else .6)*(.75 if kid else 1))
    lid=np.hypot((bx-1)/1.02,(by-.02)/.60);mix((.030,.020,.017),sm(.11,.03,np.abs(lid-.52))*sm(-.06,.10,by)*front*(.85 if fem else .45))
    # борода и щетина
    bm=(sm(-1.40,-2.15,by-.42*np.clip(bx-1.1,0,1.4)+.13*np.sin(b[:,0]*9+by*5)+.09*np.sin(b[:,0]*21))*sm(-4.4,-3.2,by)*sm(2.5,1.5,bz)+np.exp(-(bx**2*1.5+((by+1.62)/.17)**2)**1.0)*front)*(1-np.clip(lp*2.6-.25,0,1));bm=np.clip(bm,0,1)
    if bd>0: mix(hc*1.2 if bd>=1 else (.10,.085,.08),bm*(min(.80,.55+.2*bd) if bd>=1 else bd*1.5))
    dq=DIRT.get(k,0)
    if dq:   # сажа и пыль: пятна на скулах, лбу, носу и шее, потрескавшиеся губы, круги под глазами
        from mathutils import noise as mn
        pz=rnd.uniform(0,9,9);nz=lambda g,o,t=3:np.array([mn.fractal(mathutils.Vector((v*g+pz[o]).tolist()),1.,2.1,t) for v in b])
        wp=b+np.c_[nz(.9,1),nz(.9,2),nz(.9,3)]*.7;b0=b;b=wp;N1=nz(.75,4,4);N2=nz(2.6,5,3);b=b0;big=sm(.05,.75,N1);sml=sm(.28,.8,N2)*sm(-.3,.4,N1);stre=sm(.1,.7,N2*.6+N1*.5);eyeo=1-np.exp(-(((bx-1)/.62)**2+((by)/.36)**2)**2)
        soot=np.array([.115,.085,.065]);mix(soot,big*.50*dq*eyeo);mix(soot*.8,sml*.42*dq*eyeo);mix(soot,stre*np.exp(-((by+1.0)/.8)**2)*.34*dq*eyeo);mix(soot,sm(-2.9,-4.2,by)*.50*dq);mix(soot*1.3,np.exp(-(bx**2*7+(by+1.25)**2*3))*front*.34*dq*(rnd.random()<.6))
        mix(skin*[.60,.46,.42],np.exp(-(((bx-.80)/.52)**2+((by+.52-.12*bx)/.22)**2))*.40*dq*front);mix(np.array(lip)*[.8,.85,.85]*.8,np.clip(lp*2-.4,0,1)*.6*dq*sm(-.2,.6,np.sin(bx*26+by*4)))
        for q in range(2):   # ссадина
            if rnd.random()<.5*dq: x0,y0=rnd.uniform(-1.6,1.6),rnd.choice([1.4,-1.1,-.9]);t_=(b[:,0]-x0)*.8+(by-y0)*.6;w_=-(b[:,0]-x0)*.6+(by-y0)*.8;mix((.20,.055,.045),np.exp(-(t_/.28)**4-(w_/.045)**2)*.75*front)
    # волосы
    hl=np.interp(bz,[-1,.2,.7,1.05,1.35,1.7,2.05,2.5,3.2,4.5],[2.36,2.24,1.60,.85,.05,-.45,-.6,-1.9,-2.7,-2.8] if hk!='tail' else [2.40,2.28,1.75,1.05,.5,.1,-.1,-1.4,-2.5,-2.7]);
    if fem or kid: hl=hl+.16*np.exp(-(bx*2.4)**2)
    inH=by-hl;ez=er>.55;EC=np.array([bx[ez].mean(),by[ez].mean(),bz[ez].mean()]) if ez.any() else np.array([9,9,9]);ed=np.sqrt(((bx-EC[0])/.75)**2+((by-EC[1]+.1)/1.15)**2+((bz-EC[2])/.95)**2);er_=sm(1.02,.80,ed);st=.80+.40*(.5+.5*np.sin(np.arctan2(b[:,0],bz-1.4)*52+np.sin(by*4)*.6));HC=hc[None]*st[:,None];a=(sm(-.16,.16,inH)*(1-er_))[:,None];C=C*(1-a)+HC*a
    W=np.clip(.10+front*.35+np.exp(-(((bx-1)/.75)**2+((by-.2)/.85)**2)**2)*.75*front+np.clip(lp*2,0,1)*.7+np.exp(-(bx**2*2+(by+1.3)**2*2.5))*.35*front,0,1);W[bz>1.6]=.03
    vis=np.ones(len(Q),bool)
    if hk!='none': vis=~((inH>.55)&(ed>1.3)&~((bz>EC[2]-.35)&(np.abs(by-EC[1])<1.2)&(bx>EC[0]-.45)))
    if hk=='none': vis=~((by>1.6)&(bz>1.2)) & ~(by>2.9)
    vis&=~((by<-4.3)&((bx>2.0)|(bz>3.3)));fk=[q for q in ff if all(vis[i] for i in q)];u2,f2=pick(fk);p,n,f,c=deci(Q[u2],f2,C[u2],W[u2],nv,N0[u2],.55*h);parts.append((p,n,tri(f),c))
    def shell(mask,off,col,dn,noise=0.):
        ks=[q for q in ff if all(mask[i] for i in q)];u,f=pick(ks);E=Q[u]+N[u]*(off[u]*h)[:,None];p,n,f,c=deci(E,f,col[u],np.zeros(len(u)),dn);parts.append((p,n,tri(f),c))
    if hk!='none':
        th=.30 if hk=='short' else .24;d=np.clip(inH/.8,0,1)**.55;off=np.where(inH<0,-.10,th*d*(1+.16*np.sin(np.arctan2(b[:,0],bz-1.4)*23+by*2)))+ (.16*np.exp(-((by-3.0)**2+bz**2*.6)) if hk=='short' else 0);off=np.where(er_>.3,-.25,off);shell((inH>-.45)&(er_<.5)&~((bz>EC[2]-.2)&(np.abs(by-EC[1])<1.0)&(bx>EC[0]-.25)),off,HC,nv//5)
    if bd>=1:
        L_=max(0,bd-1);off=np.where(bm<.32,-.08,.03+.10*min(bd,1.4)*bm+L_*.16*bm*sm(-2.3,-3.2,by));off=off+.035*np.sin(b[:,0]*17+by*11)*bm;n0=N.copy();N[:]=N+np.array([0,-1.,0])*(L_*.8*sm(-2.4,-3.2,by))[:,None];shell(bm>.10,off,hc[None]*(.75+.55*(.5+.5*np.sin(b[:,0]*31+np.sin(by*7))))[:,None],nv//6);N[:]=n0
    def tube(pts,rs,seg,wave=0):
        pts=np.array(pts,float);R_=[];n_=len(pts)
        for i,(q,r) in enumerate(zip(pts,rs)):
            t=pts[min(n_-1,i+1)]-pts[max(0,i-1)];t/=np.linalg.norm(t);x_=np.cross(t,[0,0,1.]);x_=x_/np.linalg.norm(x_) if np.linalg.norm(x_)>.1 else np.array([1.,0,0]);y_=np.cross(t,x_)
            for j in range(seg): a=2*math.pi*j/seg;R_.append((q+(x_*math.cos(a)+y_*math.sin(a)*.8)*r*(1+wave*math.sin(a*4+i*.5)),(x_*math.cos(a)+y_*math.sin(a)),.75+.5*(.5+.5*math.sin(a*5+i*.3))))
        p=np.array([r[0] for r in R_])*h+ec;n=np.array([r[1] for r in R_]);c=hc[None]*np.array([r[2] for r in R_])[:,None];f=[]
        for i in range(n_-1):
            for j in range(seg): a,b_,c_,d_=i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j;f+=[[a,b_,c_],[a,c_,d_]]
        # лицом наружу
        m=[(np.cross(p[t[1]]-p[t[0]],p[t[2]]-p[t[0]])@n[t[0]]) for t in f[:8]];f=[t[::-1] for t in f] if sum(m)<0 else f;parts.append((p,n,f,c))
    if hk=='tail':
        t=np.linspace(0,1,10);tube([(.15*q,-.6-4.6*q,-(3.95+.55*math.sin(q*2.6)-.75*q*q)) for q in t],[.30,.52,.62,.66,.66,.62,.56,.46,.32,.06],12,.10)
        pass
    dq=dq or(.22 if fem and k!='raya' else 0)
    if dq:   # выбившиеся пряди
        an_=np.arctan2(b[:,0],bz-1.4);rim=np.where((np.abs(inH)<.22)&(er_<.4)&(bz<2.6)&(by<1.0))[0] if hk=='none' or k=='zhanna' else np.where((inH>-.1)&(inH<1.6)&(er_<.4))[0]
        for j in range(int((46 if fem else 30)*dq+4)):
            i=rnd.choice(rim);q0=b[i]*[1,1,1];nn=N0[i]*[1,1,1];sd=np.sign(q0[0]) or 1;L=rnd.uniform(.7,1.9)*(1.25 if fem else .75);dn=np.array([sd*rnd.uniform(-.1,.45),-1. if fem or q0[1]<2 else rnd.uniform(-1,.4),rnd.uniform(-.5,.35)]);P0=[]
            for t in np.linspace(0,1,5): P0.append(q0+nn*(.03+.42*math.sin(t*2.4)*rnd.uniform(.75,1.05))+dn*L*t**1.35)
            tube(P0,[.040,.044,.040,.030,.006],4)
    for s in 'lr':
        c0,r=eye[s];r*=.988;A=[0,.10,.205,.225,.34,.455,.50,.56,.72,.95,1.25];K=22;p=[];cc=[]
        for a in A:
            for j in range(K):
                t=2*math.pi*j/K;d=np.array([math.sin(a)*math.cos(t),math.sin(a)*math.sin(t),math.cos(a)]);p.append(c0+d*r*(1.0+(.012 if a<.5 else 0)));w=np.array([.70,.665,.63])*(1-.35*max(0,d[1]*1.6))*(1-.25*max(0,a-.7));q=(.006,.005,.005) if a<=.205 else np.array([.115,.056,.024])*(1.25-.5*(d[1]>0)*1) if a<=.455 else np.array([.030,.018,.012]) if a<=.50 else w;cc.append(q)
        p=np.array(p);f=[t for i in range(len(A)-1) for j in range(K) for t in([i*K+j,(i+1)*K+j,(i+1)*K+(j+1)%K],[i*K+j,(i+1)*K+(j+1)%K,i*K+(j+1)%K])];parts.append((p,(p-c0)/r,f,np.array(cc,float)))
        g=c0+np.array([-.16,.20,1.]) /np.linalg.norm([-.16,.20,1.])*r*1.03;q=np.array([g+np.array([math.cos(t)*.045,math.sin(t)*.045,0])*r*1.5 for t in np.linspace(0,2*math.pi,7)[:-1]]);parts.append((q,np.tile([0,0,1.],(6,1)),[[0,i,i+1] for i in range(1,5)],np.full((6,3),.95)))
    P_,N_,C_,T_=[],[],[],[];m=0
    for p,n,f,c in parts: P_.append(p);N_.append(n);C_.append(c);T_+=[[a+m for a in t] for t in f];m+=len(p)
    p=(np.concatenate(P_)-ec)/h*HP+[0,.002,.0760];n=np.concatenate(N_);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;c=np.clip(np.concatenate(C_),.003,1);e=lambda a,t:base64.b64encode(np.asarray(a,t).tobytes()).decode();OUT[k]=dict(p=e(p,'<f4'),n=e(n,'<f4'),c=e(c,'<f4'),t=e(T_,'<u4'));print(k,m,len(T_),np.round(p.min(0),3),np.round(p.max(0),3),flush=True)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
import os
FN='/home/claude/ayaz3/build/heads.json'
if len(sys.argv)>1: OUT=json.load(open(FN)) if os.path.exists(FN) else {}
for k in (sys.argv[1:] or S): build(k)
json.dump(OUT,open(FN,'w'))
