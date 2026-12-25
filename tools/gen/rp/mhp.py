# MakeHuman: основа, цели, одежда, веса. Всё CC0
import subprocess,json,os,pickle,numpy as np
D='/tmp/mh/';A=D+'mc/data/'
def objload(p):
    V=[];U=[];F=[];FU=[];FG=[];g=''
    for l in open(p,errors='ignore'):
        if l[:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:3]=='vt ': U.append([float(x) for x in l.split()[1:3]])
        elif l[:2]=='g ': g=l.split()[1] if len(l.split())>1 else ''
        elif l[:2]=='f ':
            a=[x.split('/') for x in l.split()[1:]];F.append([int(x[0])-1 for x in a]);FU.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in a]);FG.append(g)
    return np.array(V),np.array(U) if U else np.zeros((1,2)),F,FU,FG
V,UV,F,FU,FG=objload(D+'base.obj')
names=open(D+'mh.txt').read().split('\n');_c={}
def T(p):
    if p in _c: return _c[p]
    q=[n for n in names if n.endswith('/'+p+'.target')];d=np.zeros_like(V)
    if not q: print('нет цели',p);return d
    t=subprocess.run(['git','-C',D+'mh','show','HEAD:'+q[0]],capture_output=True,text=True).stdout
    for l in t.split('\n'):
        a=l.split()
        if len(a)==4 and a[0]!='#': d[int(a[0])]=[float(x) for x in a[1:]]
    _c[p]=d;return d
def person(tg): return V+sum(w*T(k) for k,w in tg.items())
GV={}
for f,g in zip(F,FG): GV.setdefault(g,set()).update(f)
def joint(P,n): return P[sorted(GV['joint-'+n])].mean(0)
def weights():
    j=json.load(open(A+'rigs/default_weights.mhw'))['weights'];sk=json.load(open(A+'rigs/default.mhskel'));return j,sk
class Clo:
    """одежда, сидящая на теле: каждая вершина привязана к трём вершинам тела"""
    def __init__(s,path):
        s.R=[];s.W=[];s.O=[];s.sc={};s.dl=set();s.z=50;m=None;d=os.path.dirname(path)
        for l in open(path,errors='ignore'):
            a=l.split()
            if not a or a[0][0]=='#': continue
            if a[0]=='verts': m='v';continue
            if a[0]=='delete_verts': m='d';continue
            if a[0] in('obj_file',): s.obj=d+'/'+a[1];continue
            if a[0]=='z_depth': s.z=int(a[1]);continue
            if a[0]=='material': s.mat=d+'/'+a[1];continue
            if a[0] in('x_scale','y_scale','z_scale'): s.sc[a[0][0]]=(int(a[1]),int(a[2]),float(a[3]));continue
            if m=='v' and a[0].lstrip('-').isdigit():
                if len(a)>=6: s.R.append([int(x) for x in a[:3]]);s.W.append([float(x) for x in a[3:6]]);s.O.append([float(x) for x in a[6:9]] if len(a)>=9 else [0,0,0])
                else: i=int(a[0]);s.R.append([i,i,i]);s.W.append([1,0,0]);s.O.append([0,0,0])
            elif m=='d':
                k=0
                while k<len(a):
                    if k+2<len(a) and a[k+1]=='-': s.dl.update(range(int(a[k]),int(a[k+2])+1));k+=3
                    else: s.dl.add(int(a[k]));k+=1
            elif m=='d': m=None
        s.R=np.array(s.R);s.W=np.array(s.W);s.O=np.array(s.O);s.V,s.UV,s.F,s.FU,_=objload(s.obj)
        s.tex={}
        for l in open(s.mat,errors='ignore'):
            a=l.split()
            if len(a)>1 and a[0].endswith('Texture'): s.tex[a[0]]=os.path.normpath(os.path.dirname(s.mat)+'/'+a[1])
    def fit(s,P):
        k=np.ones(3)
        for i,c in enumerate('xyz'):
            if c in s.sc: a,b,q=s.sc[c];k[i]=abs(P[a][i]-P[b][i])/q
        return (P[s.R]*s.W[:,:,None]).sum(1)+s.O*k
