"""Руки героя: кисть MakeHuman (CC0), пальцы подобраны под рукоять, фонарь и цевьё; перчатка без пальцев и рукав куртки"""
import sys,os,math,json;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
from atlas import *
from specs import tg,YM
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro_
import bpy
BF=[(f,u) for f,u,g in zip(F,FU,FG) if g=='body']
n_=lambda v:np.asarray(v,float)/np.linalg.norm(v)
rv=lambda v:Ro_.from_rotvec(v).as_matrix()
SK=json.load(open('/tmp/mh/mc/data/rigs/default.mhskel'))
p0=Person(tg('male','young',head_square=.5),H=1.80);HP=p0.P
class Hand:
    def __init__(s,S):
        s.S=S;h=p0.hd;s.w=h['wrist.'+S];s.j={(f,k):h[f'finger{f}-{k}.{S}'] for f in range(1,6) for k in range(1,4)}
        for f in range(1,6): s.j[f,4]=HP[JN[BN[f'finger{f}-3.{S}']['tail']]].mean(0)
        a=s.j[2,1]-s.w;c=s.j[5,1]-s.w;n=n_(np.cross(a,c));s.n=n if n[1]<0 else -n;s.f=n_(s.j[3,1]-s.w);s.n=n_(s.n-(s.n@s.f)*s.f);s.i=n_(np.cross(s.n,s.f))*(1 if S=='L' else -1)
        s.ax={}
        for f in range(1,6):
            for k in range(1,4):
                d=n_(s.j[f,k+1]-s.j[f,k]);s.ax[f,k]=n_(np.cross(d,s.n if f>1 else n_(s.n*.45-s.i*.9)))
    def frames(s,x):
        """x: корень 6, пальцы 4×4, большой 5 → преобразования костей"""
        R0=rv(x[:3])@s.R;t0=x[3:6];M={'wrist':(R0,t0-R0@s.w)};J={}
        G=lambda M_,p:M_[0]@p+M_[1]
        for f in range(2,6):
            q=x[6+(f-2)*4:10+(f-2)*4];cup=[0,0,.05,.12][f-2];c=(s.w+s.j[f,1])*.5;L=rot(s.ax[f,1],cup);A=M['wrist'];A=(A[0]@L,A[0]@(c-L@c)+A[1]);M['m',f]=A
            for k in range(1,4):
                L=rot(s.ax[f,k],q[k]);
                if k==1: L=rot(s.n,q[0])@L
                o=s.j[f,k];A=(A[0]@L,A[0]@(o-L@o)+A[1]);M[f,k]=A;J[f,k]=G(A,o)
            J[f,4]=G(A,s.j[f,4])
        q=x[22:27];A=M['wrist']
        for k in range(1,4):
            L=rv(q[:3]) if k==1 else rot(s.ax[1,k],q[k+1]);o=s.j[1,k];A=(A[0]@L,A[0]@(o-L@o)+A[1]);M[1,k]=A;J[1,k]=G(A,o)
        J[1,4]=G(A,s.j[1,4]);J['w']=t0;return M,J
    def fit(s,g):
        ft=n_(g['f']);nt=np.asarray(g['n'],float);nt=n_(nt-(nt@ft)*ft);it=np.cross(nt,ft)*(1 if s.S=='L' else -1);s.R=np.stack([ft,nt,it],1)@np.stack([s.f,s.n,s.i],1).T
        c=np.array(g['c'],float);a=n_(g['a']);rad=g['r']
        def dist(p):
            q=p-c;h=q@a;return np.linalg.norm(q-h*a),h
        def res(x):
            M,J=s.frames(x);r=[]
            for f in range(2,6):
                if f in g.get('free',()): continue
                h0=g['h'][f-2]
                for k,o,wt in((1,.0205,.7),(2,.0125,1.),(3,.0105,1.3),(4,.0070,1.2)):
                    d,h=dist(J[f,k]);r+=[(d-rad-o)*wt*100,(h-h0-(g.get('sl',0)*(k-1)))*wt*45]
                m=(J[f,3]+J[f,4])/2;d,_=dist(m);r.append((d-rad-.0085)*100)
                q=x[6+(f-2)*4:10+(f-2)*4];r+=[q[0]*2.5,(q[3]-.62*q[2])*1.2,(q[1]-1.05)*.35,(q[2]-1.15)*.35]
            for k,p in g.get('pt',{}).items(): r+=list((J[k]-np.array(p))*g.get('pw',60))
            if 'pdir' in g:
                for k,(d,wt) in g['pdir'].items(): r+=list((n_(J[k[0],k[1]+1]-J[k])-n_(d))*wt)
            for k,o in g.get('th',{}).items():
                d,h=dist(J[1,k]);r+=[(d-rad-o[0])*80,(h-o[1])*35]
            r+=list(x[:3]*g.get('rw',.55));q=x[22:27];r+=list(q[:3]*.55)+[(q[3]-.25)*.6,(q[4]-.35)*.6];return np.array(r)
        x0=np.zeros(27);x0[3:6]=c-s.R@((s.j[3,1]*.55+s.j[4,1]*.45)-s.w)-nt*(rad+.02);
        for f in range(4): x0[6+f*4:10+f*4]=g.get('x0',[0,.9,1.1,.7])
        for f in g.get('free',()): x0[6+(f-2)*4:10+(f-2)*4]=[0,.5,.7,.4]
        lo=np.full(27,-np.inf);hi=np.full(27,np.inf)
        for f in range(4): lo[6+f*4:10+f*4]=[-.22,-.15,.0,.0];hi[6+f*4:10+f*4]=[.22,1.65,1.85,1.15]
        lo[22:25]=-1.1;hi[22:25]=1.1;lo[25:27]=-.15;hi[25:27]=[1.0,1.2]
        q=least_squares(res,x0,bounds=(lo,hi),max_nfev=400);s.x=q.x;print(s.S,'ошибка',round(q.cost,2),'корень',np.round(q.x[:6],3));return s.frames(q.x)
G_={
 'R':('R',dict(f=(-.05,.30,-1),n=(-1,.0,.1),c=(0,-.034,.036),a=(0,.93,.37),r=.0165,h=[.040,.0125,-.0095,-.030],free=(2,),pt={(2,4):(-.004,-.016,-.0265),(2,3):(.0145,-.012,-.043)},th={3:(.0125,.044),4:(.0125,.040)},pdir={(1,3):((-.05,.12,-1),.5)},fa=(.26,-.52,1.))),
 'L':('L',dict(f=(.84,.10,-.42),n=(-.12,1,.10),c=(0,0,0),a=(0,0,-1),r=.0170,h=[.030,.009,-.012,-.031],sl=.0035,th={3:(.0125,.040),4:(.0095,.056)},fa=(-.62,-.50,.86))),
 'F':('L',dict(f=(.80,.16,-.45),n=(-.20,1,.10),c=(0,-.010,0),a=(0,0,-1),r=.0265,h=[.034,.012,-.010,-.030],sl=.004,pt={(2,1):(.010,-.057,-.034),(5,1):(.004,-.056,.026),(3,2):(.042,-.022,-.018),(4,2):(.042,-.022,.004),(3,4):(.020,.022,-.014),(4,4):(.020,.021,.008),(2,4):(.024,.018,-.036),(5,4):(.026,.010,.028)},pw=60,x0=[0,.3,.7,.6],th={3:(.013,.030),4:(.010,.052)},pdir={(1,3):((.0,.8,-.6),.8)},fa=(-.50,-.62,.80))),
}
def dq_(A,B,t): return A*(1-t)+B*t
def build(nm):
    S,g=G_[nm];H=Hand(S);M,J=H.fit(g);bn=list(NB);ix={}
    def key(b):
        if not b.endswith('.'+S): return None
        q=b[:-2]
        if q.startswith('finger'): return int(q[6]),int(q[8])
        if q.startswith('metacarpal'): return 'm',int(q[10])+1
        if q=='wrist': return 'wrist'
        if q.startswith('lowerarm'): return 'arm'
    fa=n_(g['fa']);R0=M['wrist'][0];el=p0.hd['lowerarm01.'+S];d0=n_(el-H.w);La=between(R0@d0,fa)@R0;M['arm']=(La,J['w']-La@H.w)
    W=np.zeros((len(HP),0));K=[];cols=[]
    for i,b in enumerate(bn):
        k=key(b)
        if k is not None: K.append(k);cols.append(WM[:,i] if not hasattr(WM,'toarray') else WM[:,i])
    W=np.stack([np.asarray(c).ravel() for c in cols],1);tot=W.sum(1);dl=(HP-H.w)@d0;use=(tot>.6)&(dl<.085)
    W=W/np.maximum(tot[:,None],1e-6);RR=np.stack([M[k][0] for k in K]);TT=np.stack([M[k][1] for k in K]);Q=np.einsum('vb,bij,vj->vi',W,RR,HP)+W@TT
    # длина вдоль пальца в исходной позе: по ней кончается перчатка и ложатся складки
    U_=np.zeros(len(HP));
    for f in range(1,6):
        js=[H.j[f,k] for k in(1,2,3,4)];acc=[0,1,2,3]
        for i in np.where(use)[0]:
            wf=sum(W[i,c] for c,k in enumerate(K) if k in((f,1),(f,2),(f,3)))
            if wf<.35: continue
            best=(9,0)
            for a in range(3):
                e=js[a+1]-js[a];t=float(np.clip((HP[i]-js[a])@e/(e@e),0,1));dd=np.linalg.norm(HP[i]-js[a]-t*e)
                if dd<best[0]: best=(dd,a+t)
            U_[i]=best[1]
    return H,J,Q,use,U_
if __name__=='__main__':
    for nm in sys.argv[1:] or 'RLF':
        H,J,Q,use,U_=build(nm);E=[(f,u) for f,u in BF if all(use[i] for i in f)];four=lambda L:np.array([list(f)+([-1] if len(f)==3 else []) for f in L]);np.savez(f'/home/claude/ayaz3/build/hand/{nm}_raw.npz',Q=Q,P=HP,F=four([e[0] for e in E]),FU=four([e[1] for e in E]),UV=np.array(UV),U=U_,J=np.array([J[f,k] for f in range(1,6) for k in(1,2,3,4)]),w=J['w'],fa=n_(G_[nm][1]['fa']));print(nm,len(E),'запястье',np.round(J['w'],3),{f:np.round(J[f,4],3).tolist() for f in range(1,6)})
