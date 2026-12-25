from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import numpy as np,math
from mb import *
from mapbox_earcut import triangulate_float64
_f=TTFont('/home/claude/ayaz3/fonts/fira900.ttf');_gs=_f.getGlyphSet();_cm=_f.getBestCmap();_u=_f['head'].unitsPerEm
def outline(ch):
    p=DecomposingRecordingPen(_gs);g=_cm[ord(ch)];_gs[g].draw(p);C=[];c=[]
    for op,a in p.value:
        if op=='moveTo': c=[a[0]]
        elif op=='lineTo': c.append(a[0])
        elif op in('qCurveTo',):
            pts=list(a);p0=c[-1]
            for i in range(len(pts)-1):
                q=pts[i];e=pts[i+1] if i==len(pts)-2 else((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                for t in(.33,.66,1): c.append(((1-t)**2*p0[0]+2*t*(1-t)*q[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*q[1]+t*t*e[1]))
                p0=e
        elif op=='curveTo':
            p0=c[-1]
            for t in(.25,.5,.75,1): c.append(tuple((1-t)**3*p0[k]+3*t*(1-t)**2*a[0][k]+3*t*t*(1-t)*a[1][k]+t**3*a[2][k] for k in(0,1)))
        elif op in('closePath','endPath'): C.append(np.array(c)/_u)
    return C,_f['hmtx'][g][0]/_u
def put(s,x,y,z,ry,size,depth,mat,tint,vert=False):
    M=R(0,ry,0);W=0;adv=[]
    for ch in s:
        if ch==' ': adv.append(([],.3));continue
        adv.append(outline(ch))
    W=sum(a for _,a in adv);cx=-W/2;yy=0
    for C,a in adv:
        if C:
            ar=lambda c:sum(c[i-1][0]*c[i][1]-c[i][0]*c[i-1][1] for i in range(len(c)));C=sorted(C,key=lambda c:-abs(ar(c)));sg=np.sign(ar(C[0]));outs=[c for c in C if np.sign(ar(c))==sg];ins=[c for c in C if np.sign(ar(c))!=sg]
            for o in outs:
                h=[i for i in ins if o[:,0].min()<=i[:,0].mean()<=o[:,0].max() and o[:,1].min()<=i[:,1].mean()<=o[:,1].max()];P=np.concatenate([o]+h);R_=np.cumsum([len(o)]+[len(i) for i in h]).astype(np.uint32);T=triangulate_float64(P,R_).reshape(-1,3)
                off=np.array([-a/2,-yy-.35]) if vert else np.array([cx,-.35]);q=(P+off)*size;V=np.stack([q[:,0],q[:,1],np.full(len(q),depth)],1)@M.T+[x,y,z];n=M@np.array([0,0,1.]);t=T[0];fn=np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]]);T=T if fn@n>0 else T[:,::-1];raw(mat,V,np.tile(n,(len(V),1)),None,T,tint)
                s0=0
                for r in[o]+h:
                    k=len(r)
                    for i in range(k):
                        p0=(r[i]+off)*size;p1=(r[(i+1)%k]+off)*size;Q=[M@np.array([p0[0],p0[1],0]),M@np.array([p1[0],p1[1],0]),M@np.array([p1[0],p1[1],depth]),M@np.array([p0[0],p0[1],depth])];Q=[e+[x,y,z] for e in Q]
                        if np.linalg.norm(Q[1]-Q[0])<1e-6: continue
                        quad(mat,*(Q if sg<0 else Q[::-1]),tint=[c*.6 for c in tint])
        if vert: yy+=.86
        else: cx+=a
