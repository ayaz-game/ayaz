# съёмка мультика: python3 film.py still S1:0.5,S2:3  |  python3 film.py shoot S1
import sys,os,base64,ctypes,json,time;sys.path[:0]=['/home/claude/ayaz3/test','/home/claude/ayaz3/film']
import numpy as np,cv2,h;h.R='/tmp/vt'
from shots import SHOTS
W,H,FPS=1440,664,24;D='/home/claude/ayaz3/film/';cv2.setNumThreads(2)
class Par(ctypes.Structure):
    _fields_=[('fov',ctypes.c_float),('cam',ctypes.c_float*3),('m',ctypes.c_float*9),('pal',ctypes.c_float*15),('warm',ctypes.c_float*3),('hot',ctypes.c_float*3),('ink',ctypes.c_float*3)]+[(k,ctypes.c_float) for k in 'gain gam skyLo skyGain fogK fogTone fog0 snowG win winSeed winGlow edge edgeFar warmC dark vig'.split()]+[('L',(ctypes.c_float*5)*4),('fl',(ctypes.c_float*6)*2),('hz',ctypes.c_float),('hzEl',ctypes.c_float),('hzW',ctypes.c_float),('soot',ctypes.c_float),('fr',ctypes.c_float*5),('fig',(ctypes.c_float*6)*6),('t',ctypes.c_float),('lum',ctypes.c_float),('desat',ctypes.c_float),('eyeN',ctypes.c_float)]
lib=ctypes.CDLL(D+'libink.so')
COLD=[.05,.066,.094,.133,.172,.227,.29,.345,.408,.525,.573,.62,.796,.824,.84];DUSK=[.11,.07,.12,.27,.15,.20,.47,.27,.27,.72,.47,.36,.95,.76,.55]
DEF=dict(pal=COLD,warm=[.94,.463,.133],hot=[1,.77,.47],ink=[.04,.05,.078],gain=1.75,gam=.95,skyLo=.10,skyGain=1.25,fogK=1/190,fogTone=.42,fog0=18,snowG=1,win=0,winSeed=0,winGlow=1,edge=1,edgeFar=.25,warmC=0,dark=0,vig=.55,hz=.0,hzEl=3,hzW=13,soot=0,lum=1,eyeN=.8,L=[],fl=[],fr=[0,0,0,1,0],fig=[])
def noises():
    N=[]
    for s in range(6):
        r=np.random.default_rng(40+s);n=lambda k,k2=None:cv2.resize(r.random((max(2,int(H/k)),max(2,int(W/(k2 or k)))),np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
        dry=n(2.6)*.5+n(12)*.3+n(1.8,22)*.45-.62;N.append([np.ascontiguousarray(a,np.float32) for a in(dry,(n(8)-.5)*2.3,(n(8)-.5)*2.3,n(22))])
    return N
NZ=noises();iz=np.zeros((H,W),np.float32);ed=np.zeros((H,W),np.float32);pp=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def grade(col,dep,info,q,t):
    p={**DEF,**q};P=Par();P.fov=info[0];P.cam[:]=info[1:4];P.m[:]=info[4:13]
    for k in('pal','warm','hot','ink','fr'): getattr(P,k)[:]=p[k]
    for k in 'gain gam skyLo skyGain fogK fogTone fog0 snowG win winSeed winGlow edge edgeFar warmC dark vig hz hzEl hzW soot lum eyeN'.split(): setattr(P,k,p[k])
    for k in('L','fl','fig'):
        for i,r in enumerate(p[k]): getattr(P,k)[i][:]=r
    P.t=t;g=cv2.cvtColor(col,cv2.COLOR_RGB2GRAY);g=cv2.bilateralFilter(g,7,24,6);g=cv2.bilateralFilter(g,7,20,6)
    O=np.empty((H,W,3),np.uint8);z=NZ[int(t*8)%6];lib.ink(pp(col),pp(g),pp(dep),W,H,ctypes.byref(P),*[pp(a) for a in z],pp(O),pp(iz),pp(ed));return O
# снег и сажа: слои с разной глубиной
RS=np.random.default_rng(9);SN=RS.random((900,6)).astype(np.float32)
def snow(O,t,amt=1,soot=.28,wind=(-.05,.16),big=1,seed=0):
    if amt<=0: return O
    A=np.zeros((H,W),np.uint8);B=np.zeros((H,W),np.uint8);n=int(700*amt)
    for i in range(n):
        x,y,r,k,s,ph=SN[(i+seed*131)%900];dz=.25+r*r*2.4;sz=(.8+dz*1.5)*big*(H/720);u=(x+wind[0]*dz*t+.012*np.sin(t*2+ph*6.3)*dz)%1.1-.05;v=(y+wind[1]*dz*t)%1.1-.05
        ang=np.degrees(np.arctan2(wind[1]*H,wind[0]*W));cv2.ellipse(B if k<soot else A,(int(u*W*8),int(v*H*8)),(int(sz*(1.2+s)*8),int(sz*8)),float(ang+(ph-.5)*30),0,360,int(150+80*s),-1,cv2.LINE_AA,3)
    a=cv2.merge([A]*3);b=cv2.merge([B]*3);O=cv2.multiply(O,255-b,scale=1/255);return cv2.add(cv2.multiply(O,255-a,scale=1/255),cv2.multiply(a,np.full_like(a,222),scale=1/255))
# жёлтое пальто Даны: единственный цвет, который не подчиняется палитре кадра
def yellow(O,tin,k=1):
    a=tin.astype(np.float32);r,g,b=a[:,:,0],a[:,:,1],a[:,:,2];m=((r>60)&(g>.55*r)&(b<.55*r)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1.0)*k
    if m.max()<.05: return O
    l=cv2.cvtColor(O,cv2.COLOR_RGB2GRAY).astype(np.float32)/255;l=np.clip(l*1.35+.05,0,1)[...,None];c=np.array([236,176,44],np.float32)*l+np.array([20,6,0],np.float32);m=m[...,None]
    return np.clip(O*(1-m)+c*m,0,255).astype(np.uint8)
def dec(s,png): 
    a=cv2.imdecode(np.frombuffer(base64.b64decode(s.split(',',1)[1]),np.uint8),cv2.IMREAD_COLOR);return np.ascontiguousarray(a[:,:,::-1])
class Rig:
    def __init__(s,air=False):
        s.p,s.b,s.pg=h.start('index.html',W,H);s.pg.add_init_script("window.__test=1");s.pg.reload();s.pg.wait_for_function("window.ayaz&&ayaz.ok3",timeout=400000,polling=500);s.pg.evaluate(open(D+'rig.js').read());s.cur=None
        if air: s.pg.evaluate("ayaz.air();1");s.pg.wait_for_function("ayaz.ok4",timeout=400000,polling=500)
    def frame(s,id,t):
        q=SHOTS[id]
        if 'draw' in q: return q['draw'](sys.modules[__name__],t)
        if s.cur!=id:
            s.pg.evaluate("F.reset();1");s.pg.evaluate("async()=>{const a=ayaz,T=F.T;"+q['setup']+"}") if q.get('setup') else None;s.cur=id
            s.pg.evaluate(f"F.tick=(t,first)=>{{const a=ayaz,T=F.T,sm=F.sm,mix=F.mix,V=F.v;{q['tick']}}};1");s.first=True
        r=s.pg.evaluate("([t,f])=>F.tick(t,f)",[t,s.first]);s.first=False
        ims=[dec(a,0) for a in r[:-1]];ims=[a if a.shape[:2]==(H,W) else cv2.resize(a,(W,H),interpolation=cv2.INTER_NEAREST) for a in ims]
        global INFO,DEP;INFO=r[-1];DEP=ims[1]
        tin=ims.pop(2) if q.get('tint') and len(ims)>2 else None
        if 'comp' in q: O=q['comp'](sys.modules[__name__],ims,r[-1],t)
        else: O=grade(ims[0],ims[1],r[-1],q['ink'](t),t)
        if tin is not None: O=yellow(O,tin,q.get('ty',1))
        O=snow(O,t,**q['snow'](t)) if 'snow' in q else O
        return q['post'](sys.modules[__name__],O,t) if 'post' in q else O
    def close(s): s.b.close();s.p.stop()
if __name__=="__main__":
    sys.modules["film"]=sys.modules["__main__"]
    L=[a.split(':') for a in sys.argv[2].split(',')];air=any(SHOTS[a[0]].get('air') for a in L);R=Rig(air)
    if sys.argv[1]=='still':
        im=[]
        for a in L:
            for t in a[1].split('/'):
                T0=time.time();O=R.frame(a[0],float(t));im.append(cv2.resize(O,(W*5//9,H*5//9),interpolation=cv2.INTER_AREA));print(a[0],t,round(time.time()-T0,2),flush=True)
        h_,w_=im[0].shape[:2];n=(len(im)+1)//2;A=np.zeros((h_*n,w_*2,3),np.uint8)
        for i,o in enumerate(im): A[i//2*h_:i//2*h_+h_,i%2*w_:i%2*w_+w_]=o
        cv2.imwrite(sys.argv[3] if len(sys.argv)>3 else '/tmp/a.jpg',A[:,:,::-1],[1,88])
    else:
        for a in L:
            id=a[0];n=round(SHOTS[id]['dur']*FPS);os.makedirs(f'/tmp/fr/{id}',exist_ok=True);T0=time.time()
            for i in range(n): cv2.imwrite(f'/tmp/fr/{id}/{i:04d}.jpg',R.frame(id,i/FPS)[:,:,::-1],[1,95])
            print(id,n,'кадров',round(time.time()-T0),'с',flush=True)
    R.close()
