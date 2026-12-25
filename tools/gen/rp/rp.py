# Сборка живого человека: тело MakeHuman, поза, одежда, кожа. bpy для показа и упрощения сетки
import sys,math,os,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mhp import *
J_,SK=weights();JN=SK['joints'];BN=SK['bones']
UB=['hips','spine','chest','neck','head','jaw','lu','lf','lh','ru','rf','rh','lt','ls','lft','rt','rs','rft']
def ub(b):
    s={'L':'l','R':'r'}.get(b[-1]) if b[-2:-1]=='.' else None;n=b.split('.')[0]
    if n in('root','pelvis','spine05'): return 'hips'
    if n in('spine04','spine03'): return 'spine'
    if n in('spine02','spine01','clavicle','breast'): return 'chest'
    if n=='shoulder01': return s+'u'
    if n.startswith('neck'): return 'neck'
    if n in('jaw','oris05','oris06','oris07','special04') or n.startswith('tongue'): return 'jaw'
    if n.startswith('upperarm'): return s+'u'
    if n.startswith('lowerarm'): return s+'f'
    if n in('wrist',) or n.startswith('metacarpal') or n.startswith('finger'): return s+'h'
    if n.startswith('upperleg'): return s+'t'
    if n.startswith('lowerleg'): return s+'s'
    if n=='foot' or n.startswith('toe'): return s+'ft'
    return 'head'
NB=[]
def _w(p):
    for b,d in BN.items():
        if d['parent']==p: NB.append(b);_w(b)
_w(None);BI={b:i for i,b in enumerate(NB)}
WM=np.zeros((len(V),len(NB)),np.float32)
for b,L in J_.items():
    for i,w in L: WM[i,BI[b]]+=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-6)
B2U=np.zeros((len(NB),18),np.float32)
for b in NB: B2U[BI[b],UB.index(ub(b))]=1
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);x,y,z=ax;c,s=math.cos(a),math.sin(a);C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def between(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);s=np.linalg.norm(v)
    return np.eye(3) if s<1e-6 else rot(v,math.atan2(s,a@b))
class Person:
    def __init__(s,tg,H=None,arm=((.52,-1,.04),(.36,-1,.16)),leg=((.05,-1,.02),(.03,-1,-.06)),curl=.35,spread=0.):
        P=person(tg);b=np.array(sorted(GV['body']));s.P0=P;s.k=.1
        y0=P[b,1].min();h=(P[b,1].max()-y0)*.1
        if H: s.k=.1*H/h
        s.P=(P-[0,y0,0])*s.k;s.h=H or h
        s.hd={b_:s.P[JN[BN[b_]['head']]].mean(0) for b_ in NB}
        # поза
        M={};R={}
        jt=lambda n:joint(s.P,n)
        for S,q in(('L',1),('R',-1)):
            p='l' if q>0 else 'r';sh,el,ha,ul,kn,an=[jt(f'{p}-{x}') for x in('shoulder','elbow','hand','upper-leg','knee','ankle')]
            d=lambda v:np.array([v[0]*q,v[1],v[2]])
            Ru=between(el-sh,d(arm[0]));Rf=between(Ru@(ha-el),d(arm[1]))
            R['upperarm01.'+S]=Ru;R['lowerarm01.'+S]=Rf
            # плечо чуть опускается вместе с рукой
            R['shoulder01.'+S]=between(np.array([1.,0,0]),np.array([1.,-.22*q if 0 else -.18,0])) if q>0 else between(np.array([-1.,0,0]),np.array([-1.,-.18,0]))
            Rt=between(kn-ul,d(leg[0]));Rs=between(Rt@(an-kn),d(leg[1]));R['upperleg01.'+S]=Rt;R['lowerleg01.'+S]=Rs
            for f in range(1,6):
                for k_ in range(1,4):
                    n=f'finger{f}-{k_}.{S}'
                    if n in s.hd: R[n]=('c',curl*(1.0 if f>1 else .35)*(.8+.12*f))
        for b_ in NB:
            pa=BN[b_]['parent'];Gp,tp=M[pa] if pa else (np.eye(3),np.zeros(3));L=np.eye(3)
            if b_ in R:
                r=R[b_]
                if isinstance(r,tuple):
                    # сгиб пальца вокруг оси, поперёк пальца и нормали ладони
                    S=b_[-1];f=int(b_[6]);w=s.hd['wrist.'+S];a=s.hd[f'finger2-1.{S}']-w;c=s.hd[f'finger5-1.{S}']-w;nrm=np.cross(a,c)*(1 if S=='L' else -1);k2=f'finger{f}-{min(3,int(b_[8])+1)}.{S}';dr=s.hd[k2]-s.hd[b_] if k2!=b_ else s.hd[b_]-s.hd[f'finger{f}-2.{S}'];ax=np.cross(dr,nrm);L=rot(ax,-r[1]);G=Gp@L
                else: G=r if b_[:8] in('upperarm','lowerarm','upperleg','lowerleg') else Gp@r
            else: G=Gp
            o=Gp@s.hd[b_]+tp;M[b_]=(G,o-G@s.hd[b_])
        s.G=np.stack([M[b_][0] for b_ in NB]);s.t=np.stack([M[b_][1] for b_ in NB]);s.Pose=s.lbs(s.P,WM)
        g=s.Pose[b,1].min();s.t[:,1]-=g;s.Pose[:,1]-=g
        s.J={}
        def jp(n): i=sorted(GV['joint-'+n]);return s.Pose[i].mean(0)
        s.J=dict(hips=jp('pelvis')+[0,.02,-.0],spine=jp('spine-3'),chest=jp('spine-2'),neck=jp('neck'),head=jp('head'),jaw=(jp('head')*.45+jp('jaw')*.55)+[0,.008,-.045])
        for p in 'lr': s.J.update({p+'u':jp(p+'-shoulder'),p+'f':jp(p+'-elbow'),p+'h':jp(p+'-hand'),p+'t':jp(p+'-upper-leg'),p+'s':jp(p+'-knee'),p+'ft':jp(p+'-ankle')})
        s.W=WM@B2U
    def lbs(s,P,W): return np.einsum('vb,bij,vj->vi',W,s.G,P)+W@s.t
    def clo(s,c):
        Q=c.fit(s.P);W=(WM[c.R]*np.clip(c.W,0,1)[:,:,None]).sum(1);W/=np.maximum(W.sum(1,keepdims=True),1e-6);return s.lbs(Q,W),W@B2U
def part(P,W,UVs,F_,FU_,keep=None):
    """треугольники/четырёхугольники с развёрткой: вершины расклеены по uv"""
    m={};Pv=[];Wv=[];Uv=[];Fo=[]
    for f,u in zip(F_,FU_):
        if keep is not None and not all(keep[i] for i in f): continue
        q=[]
        for i,j in zip(f,u):
            k=(i,j)
            if k not in m: m[k]=len(Pv);Pv.append(P[i]);Wv.append(W[i]);Uv.append(UVs[j])
            q.append(m[k])
        Fo.append(q)
    return dict(P=np.array(Pv),W=np.array(Wv),U=np.array(Uv),F=Fo)
