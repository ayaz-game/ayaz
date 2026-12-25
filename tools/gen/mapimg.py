"""картинка карты города для экрана «Карта»"""
import sys;sys.path.insert(0,'/home/claude/ayaz3/gen')
import numpy as np,cv2,world as W,mapdata as MD,town
S=1.6;w=int((W.WX1-W.WX0)*S);h=int((W.WZ1-W.WZ0)*S);X,Z=np.meshgrid(np.arange(w)/S+W.WX0,np.arange(h)/S+W.WZ0)
r=W.samp('road',X,Z)/255.;p=W.samp('path',X,Z)/255.;l=np.clip(W.lawn(X,Z)/1.5,0,1);im=np.zeros((h,w,3),np.float32)+np.array([44,36,28]);im+=l[...,None]*np.array([-8,2,-4]);im=im*(1-.5*p[...,None])+np.array([70,62,52])*.5*p[...,None];im=im*(1-r[...,None])+np.array([92,82,70])*r[...,None]
im=im.astype(np.uint8);pts=lambda P:np.round((np.array(P)-[W.WX0,W.WZ0])*S*16).astype(np.int32)
def poly(P,c,e): cv2.fillPoly(im,[pts(P)],c,cv2.LINE_AA,4);cv2.polylines(im,[pts(P)],True,e,1,cv2.LINE_AA,4)
B={i:(h1-h0,[(float(MD.fx(a)),float(MD.fz(b))) for a,b in q]) for h0,h1,i,q in MD.load()['b']}
KEY={63961,63962,63963,63886,63888,1155,14574,14575,14576,14577,14578,1092,1093,1094,1095,13462,1100,63919,63873,63876,1091}
for i,(H,P) in sorted(B.items(),key=lambda q:q[1][0]):
    k=min(1,H/110);c=(int(96+70*k),int(88+66*k),int(80+62*k));c=(96,140,190) if i in KEY else c;poly(P,c,tuple(int(v*.55) for v in c))
circ=lambda x,z,rx,rz,c:cv2.ellipse(im,(int((x-W.WX0)*S),int((z-W.WZ0)*S)),(int(rx*S),int(rz*S)),0,0,360,c,-1,cv2.LINE_AA)
circ(0,0,15,15,(70,150,200));circ(0,0,11,11,(120,200,240));circ(-1026,3,84,69,(110,150,180));circ(-1008,3,40,34,(140,185,215))
for s in(-1,1): z0,z1=sorted((s*38,s*60));poly([(136,z0),(327,z0),(327,z1),(136,z1)],(120,112,104),(60,56,52))
z=int((300-W.WZ0)*S);cv2.line(im,(int((-560-W.WX0)*S),z),(w,z),(190,175,80),3,cv2.LINE_AA)
N0=im
import subprocess,sys,pickle
if len(sys.argv)<2:
    pickle.dump((N0,S,W.WX0,W.WZ0),open('/tmp/north.pkl','wb'));subprocess.run([sys.executable,'/home/claude/ayaz3/gen/mapsouth.py'],check=True)
