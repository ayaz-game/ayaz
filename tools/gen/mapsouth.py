"""южная часть карты: приклеивается к северной"""
import sys,pickle;sys.path.insert(0,'/home/claude/ayaz3/gen')
import numpy as np,cv2,south as Q
W=Q.W;N,S,NX,NZ=pickle.load(open('/tmp/north.pkl','rb'));Z1=2640;w=N.shape[1];h=int((Z1-NZ)*S);im=np.zeros((h,w,3),np.uint8)+np.array([26,20,16],np.uint8)
X,Z=np.meshgrid(np.arange(w)/S+NX,np.arange(h)/S+NZ);r=W.samp('road',X,Z)/255.;p=W.samp('path',X,Z)/255.;l=np.clip(W.lawn(X,Z)/1.5,0,1);q=np.zeros((h,w,3),np.float32)+np.array([44,36,28]);q+=l[...,None]*np.array([-8,2,-4]);q=q*(1-.5*p[...,None])+np.array([70,62,52])*.5*p[...,None];q=q*(1-r[...,None])+np.array([92,82,70])*r[...,None]
pts=lambda P:np.round((np.array(P)-[NX,NZ])*S*16).astype(np.int32);q=q.astype(np.uint8);inn=(X>Q.SX0)&(X<Q.SX1)&(Z>320)
def poly(P,c,e): cv2.fillPoly(q,[pts(P)],c,cv2.LINE_AA,4);cv2.polylines(q,[pts(P)],True,e,1,cv2.LINE_AA,4)
for g in Q.D['water']: poly(g,(120,92,58),(140,110,70))
KEY={63813,27676,63970,63971,64278,63972,27667,27668,27669,14549,14582,21974,21926}
for i,(H,P) in sorted(Q.BD.items(),key=lambda t:t[1][0]):
    if i not in Q.HANDB and np.hypot(*(np.mean(P,0)-Q.E0))<95: continue
    k=min(1,H/110);c=(int(96+70*k),int(88+66*k),int(80+62*k));c=(96,140,190) if i in KEY else c;poly(P,c,tuple(int(v*.55) for v in c))
c=lambda x,z,r,k:cv2.circle(q,(int((x-NX)*S),int((z-NZ)*S)),int(r*S),k,-1,cv2.LINE_AA)
c(78,2316,30,(150,190,160));c(78,2316,25,(200,220,120));c(-170,1362,9,(120,150,190))
im[inn]=q[inn];im[:N.shape[0]]=np.where(inn[:N.shape[0],:,None],im[:N.shape[0]],N)
L=lambda a,b:cv2.line(im,tuple(int(v) for v in((a[0]-NX)*S,(a[1]-NZ)*S)),tuple(int(v) for v in((b[0]-NX)*S,(b[1]-NZ)*S)),(190,175,80),3,cv2.LINE_AA)
x=float(Q.sxz([163,1500])[0])+9;P=[(118,300),(x,360),(x,1600),(x,1632),(-184,1632)];[L(a,b) for a,b in zip(P,P[1:])];P=[(x,1632),(x,1950),(152,2030),(196,2110),(238,2195),(262,2290),(258,2380),(226,2465),(180,2535),(150,2590),(70,2590)];[L(a,b) for a,b in zip(P,P[1:])]
cv2.imwrite('/home/claude/ayaz3/site/w/map.webp',im,[cv2.IMWRITE_WEBP_QUALITY,80]);cv2.imwrite('/tmp/map.jpg',cv2.resize(im,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA));import os;print(im.shape,os.path.getsize('/home/claude/ayaz3/site/w/map.webp'))
