from build import *
DK=(22,26,33);BK=(14,15,18);BR=(24,36,58);GR=(150,152,155)   # BGR
def umask(im,q):
    h,w=im.shape[:2];u=q['U'].copy();u[:,1]=1-u[:,1];return ras(u*[w,h],tris(q['F']),np.ones((len(u),1)),None,w,h)[1]>=0
def dark(im):
    a=im.astype(np.float32);a[...,:3]*=np.array([.78,.70,.62]);return np.clip(a,0,255).astype(np.uint8)
def suit(jk=None,jn=None,sh=None,sat=None):
    """перекраска по кускам кроя: куртка, джинсы, рубашка (BGR)"""
    def fn(im,c,q):
        h,w=im.shape[:2];cq,nc=comps(q['F'],len(q['P']));u=q['U'].copy();u[:,1]=1-u[:,1];t=tris(q['F']);_,idm=ras(u*[w,h],t,np.ones((len(u),1)),cq[t[:,0]],w,h);a=im[...,:3].astype(np.float32);l=a.mean(2,keepdims=True);o=a.copy()
        for k in range(nc):
            m=idm==k
            if m.sum()<30: continue
            b_,g_,r_=a[m].mean(0);cl=jn if b_>r_*1.12 and b_>45 else sh if r_>g_*1.10 else jk
            if cl is None: continue
            m2=cv2.dilate(m.astype(np.uint8),np.ones((9,9)))>0;m2&=(idm==k)|(idm<0);o[m2]=np.clip(np.array(cl)[None]*(l[m2]/l[m].mean()),0,255)
        im=im.copy();im[...,:3]=o;return im
    return fn
def solid(cs,k=1.):
    def fn(im,c,q):
        a=im[...,:3].astype(np.float32);l=a.mean(2,keepdims=True);im=im.copy();im[...,:3]=np.clip(np.array(cs)[None,None]*(l/max(4,l[umask(im,q)].mean()))**k,0,255);return im
    return fn
def nologo(f):
    """убрать чужой знак с футболки"""
    def fn(im,c,q):
        a=im[...,:3].astype(np.int32);m=((a[...,2]>a[...,0]*1.15)&(a[...,2]>90))|((a.min(2)>120)&(a.max(2)-a.min(2)<60));y,x=np.mgrid[0:im.shape[0],0:im.shape[1]];m&=(y<im.shape[0]*.45);m=cv2.dilate(m.astype(np.uint8),np.ones((9,9)));h=cv2.resize(im[...,:3],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);h=cv2.inpaint(h,cv2.resize(m,(h.shape[1],h.shape[0]),interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_TELEA);h=cv2.resize(h,(im.shape[1],im.shape[0]));im=im.copy();im[...,:3]=np.where(m[...,None]>0,h,im[...,:3]);return f(im,c,q)
    return fn
YM='young_asian_male/young_lightskinned_male_diffuse3.png';YF='young_asian_female/young_lightskinned_female_diffuse3.png';MM='middleage_asian_male/middleage_lightskinned_male_diffuse2.png';MF='middleage_asian_female/middleage_lightskinned_female_diffuse2.png';OM='old_asian_male/old_lightskinned_male_diffuse2.png';OF='old_asian_female/old_lightskinned_female_diffuse2.png'
def tg(sx,age,asian=.75,mus='average',wt='average',thin=None,**k):
    thin=(.5 if sx=='female' and age=='young' else 0) if thin is None else thin
    return {f'asian-{sx}-{age}':asian,f'caucasian-{sx}-{age}':1-asian,f'universal-{sx}-{age}-{mus}muscle-{wt}weight':1.-thin,**({f'universal-{sx}-{age}-{mus}muscle-minweight':thin} if thin else {}),**{q.replace('_','-'):w for q,w in k.items()}}
J5='male_casualsuit05';SH=lambda c:('shoes01',dict(fn=solid(c)));L1=('eyelashes01',None);B=lambda n,c=DK:(f'eyebrow{n:03d}',c)
def J(jk,jn=(58,52,50),sh=(60,66,84)): return (J5,dict(fn=suit(jk=jk,jn=jn,sh=sh)))
FW=dict(l_eye_scale_incr=.25,r_eye_scale_incr=.25,mouth_upperlip_volume_incr=.35,mouth_lowerlip_volume_incr=.30,chin_width_decr=.35,chin_bones_decr=.25);FL=dict(l_eye_scale_incr=.35,r_eye_scale_incr=.35,mouth_upperlip_volume_incr=.45,mouth_lowerlip_volume_incr=.40,nose_scale_horiz_decr=.30,chin_width_decr=.45,chin_bones_decr=.35,forehead_nubian_decr=.0);SIT=dict(arm=((.42,-1,.05),(.26,-1,.22)))
P_={
 'erlan':dict(eyefn=dark,tg=tg('male','young',head_square=.5),H=1.80,skin=YM,st=(.80,.80,.84),clo=[J((48,60,56),(58,52,50),(40,44,58)),SH((30,34,44))],brow=B(1),lash=L1,hat=('knit',(38,40,40)),beard=(.95,(.07,.06,.055),1),dirt=.8,scarf=((52,60,66),.082,.0,.026)),
 'zhanna':dict(eyefn=dark,tg={**tg('female','young',head_oval=.4,mouth_corner_puller=.18,**FL)},H=1.68,skin=MF,st=(.86,.86,.90),clo=[J((150,156,158),(66,50,42),(120,60,48)),SH((36,42,58))],brow=B(9),lash=L1,hair=('long01',(24,26,36)),hat=('knit',(44,40,104)),dirt=.55,scarf=((40,36,118),.070,-.004,.022)),
 'timur':dict(eyefn=dark,tg=tg('male','child',head_round=.3,mouth_corner_puller=.35),H=1.44,skin=YM,st=(.86,.86,.90),clo=[J((30,92,176),(80,56,44),(90,90,96)),SH((40,46,60))],brow=B(3),lash=L1,hat=('knit',(110,72,34)),dirt=.6,scarf=((100,96,46),.064,-.006,.020)),
 'aigerim':dict(eyefn=dark,tg=tg('female','young',head_oval=.4,mouth_corner_puller=.25,**FW),H=1.65,skin=YF,st=(.80,.82,.88),clo=[J((52,86,84),(50,56,66),(70,84,120)),SH((34,44,62))],brow=B(10,(34,38,46)),lash=L1,hair=('long01',(26,30,42)),hat=('shawl',(46,130,170)),dirt=.6,scarf=((60,120,150),.070,-.012,.020)),
 'saken':dict(eyefn=dark,tg=tg('male','old',asian=.8,head_round=.2),H=1.68,skin=OM,st=(.80,.82,.88),clo=[('male_elegantsuit01',dict(fn=solid((44,60,88)))),SH((26,30,38))],brow=B(2,(150,152,156)),hat=('ush',(48,66,92),(40,52,74)),beard=(1.25,(.70,.68,.66),1),dirt=.55,scarf=((60,96,130),.080,-.010,.028)),
 'ata':dict(eyefn=dark,tg=tg('male','old',asian=.85,wt='average',head_square=.2),H=1.72,skin=OM,st=(.72,.74,.80),clo=[J((74,58,48),(48,48,50),(60,64,70)),SH((28,32,40))],brow=B(7,(120,122,126)),hat=('ush',(62,68,76),(52,52,54)),beard=(1.1,(.52,.50,.48),1),dirt=.9,scarf=((66,72,80),.080,-.010,.028)),
 'girl':dict(eyefn=dark,tg=tg('female','young',head_oval=.55,mouth_corner_puller=.12,**FL),H=1.66,skin=YF,st=(.86,.87,.92),clo=[J((28,26,150),(56,50,52),(120,122,128)),SH((34,40,54))],brow=B(9),lash=L1,hair=('long01',(20,20,26)),hat=('knit',(30,28,134)),dirt=.45,scarf=((120,132,146),.070,-.010,.020)),
 'dana':dict(eyefn=dark,tg=tg('female','young',head_oval=.5,mouth_corner_puller=.40,**FL),H=1.66,skin=YF,st=(.93,.93,.96),clo=[J((44,110,168),(52,42,38),(150,156,160)),SH((36,50,86))],brow=B(9),lash=L1,hair=('ponytail01',(28,32,46)),dirt=.02,scarf=((150,164,176),.068,-.012,.018)),
 'danaw':dict(eyefn=dark,tg=tg('female','young',head_oval=.5,mouth_corner_puller=.30,**FL),H=1.66,skin=YF,st=(.86,.87,.92),clo=[J((40,92,138),(52,42,38),(150,156,160)),SH((36,46,72))],brow=B(9),lash=L1,hair=('ponytail01',(28,32,46)),dirt=.4,scarf=((120,134,146),.070,-.008,.022)),
 'mar0':dict(eyefn=dark,tg=tg('male','young',head_square=.25,mouth_corner_puller=.30),H=1.78,skin=YM,st=(.88,.88,.92),clo=[('male_casualsuit01',{}),SH((40,48,66))],brow=B(1),lash=L1,hair=('short02',(24,26,32)),beard=(.35,(.10,.085,.08),1),dirt=.02),
 'mar':dict(eyefn=dark,tg=tg('male','young',head_square=.30,l_cheek_volume_decr=.6,r_cheek_volume_decr=.6,mouth_corner_puller=.05),H=1.80,skin=MM,st=(.74,.75,.80),clo=[J((44,58,62),(46,46,48),(48,52,70)),SH((26,30,38))],brow=B(1),lash=L1,hat=('knit',(26,32,96)),beard=(1.0,(.075,.062,.058),1),dirt=1.,scarf=((60,70,84),.082,-.004,.027)),
 'a':dict(eyefn=dark,tg=tg('male','young',head_round=.4),H=1.76,skin=YM,st=(.86,.86,.90),clo=[('male_casualsuit05',{}),SH((40,48,66))],brow=B(4),lash=L1,hair=('short04',(22,24,30)),beard=(.25,(.10,.085,.08),1),dirt=.15),
 'b':dict(eyefn=dark,tg=tg('female','young',asian=.6,head_round=.35,mouth_corner_puller=.2,**FW),H=1.64,skin=YF,st=(.90,.90,.94),clo=[J((52,40,122),(60,48,46),(160,160,166)),SH((34,40,60))],brow=B(10,(34,44,66)),lash=L1,hair=('long01',(36,52,86)),dirt=.12,scarf=((140,150,164),.068,-.012,.018)),
 'k':dict(eyefn=dark,tg=tg('male','child',head_round=.4,mouth_corner_puller=.4),H=1.36,skin=YM,st=(.90,.90,.94),clo=[J((34,120,190),(110,70,44),(150,150,156)),SH((50,56,80))],brow=B(3),lash=L1,hat=('knit',(130,84,30)),dirt=.1),
 'raya':dict(eyefn=dark,tg=tg('female','old',head_round=.45,mouth_corner_puller=.55),H=1.56,skin=OF,st=(.88,.89,.93),clo=[J((86,52,74),(44,44,52),(110,110,130)),SH((34,34,44))],brow=B(8,(120,122,128)),hat=('shawl',(150,156,166)),dirt=.05,scarf=((138,146,158),.072,-.016,.022)),
 'rayaw':dict(eyefn=dark,tg=tg('female','old',head_round=.45,mouth_corner_puller=.25),H=1.56,skin=OF,st=(.74,.75,.79),clo=[J((74,46,62),(42,42,48),(90,90,106)),SH((32,32,40))],brow=B(8,(120,122,128)),hat=('shawl',(116,120,126)),dirt=.6,scarf=((108,114,122),.072,-.016,.022)),
 'kul':dict(eyefn=dark,tg=tg('female','old',asian=.9,head_round=.3,mouth_corner_puller=.2),H=1.58,skin=OF,st=(.80,.81,.86),clo=[J((40,62,96),(40,34,40),(80,90,110)),SH((32,34,42))],brow=B(8,(120,122,128)),hat=('shawl',(150,164,172)),dirt=.6,scarf=((90,76,60),.074,-.014,.024)),
 'ase':dict(eyefn=dark,tg={**tg('female','child',head_round=.5,mouth_corner_puller=.25,l_eye_scale_incr=.4,r_eye_scale_incr=.4)},H=1.20,skin=YF,st=(.88,.89,.93),clo=[J((26,26,128),(64,48,44),(140,140,150)),SH((36,40,66))],brow=B(9),lash=L1,hair=('ponytail01',(24,28,38)),dirt=.35,scarf=((130,144,156),.056,-.010,.019)),
 'erm':dict(eyefn=dark,tg=tg('male','young',asian=.8,head_rectangular=.3),H=1.75,skin=MM,st=(.80,.81,.86),clo=[J((96,68,40),(48,46,50),(110,116,122)),SH((30,34,42))],brow=B(5),lash=L1,hair=('short02',(60,62,66)),beard=(.62,(.30,.28,.27),1),dirt=.6,scarf=((86,96,102),.082,-.004,.026)),
 'dil':dict(eyefn=dark,tg=tg('female','young',head_oval=.3,mouth_corner_puller=.1,**FW),H=1.63,skin=YF,st=(.82,.83,.88),clo=[J((88,76,44),(48,40,46),(110,110,120)),SH((34,40,54))],brow=B(6),lash=L1,hair=('bob01',(26,26,34)),dirt=.6,scarf=((36,54,136),.070,-.008,.023)),
}

# ——— Үсік: бывшие люди. Истощённое тело, серая кожа, чёрные вены, белые глаза, длинные пальцы ———
def claws(p,k=1.55):
    """пальцы вытягиваются и сужаются к концу"""
    for S in 'LR':
        for f in range(1,6):
            b=[BI[f'finger{f}-{i}.{S}'] for i in(1,2,3)];w=WM[:,b].sum(1);a=(s_:=p.G)[b[0]]@p.hd[f'finger{f}-1.{S}']+p.t[b[0]];e=p.G[b[2]]@p.hd[f'finger{f}-3.{S}']+p.t[b[2]];d=e-a;L=np.linalg.norm(d);d/=L;i=np.where(w>.02)[0];q=p.Pose[i]-a;t=q@d;r=q-t[:,None]*d;kk=k if f>1 else 1.25;tt=np.clip(t/(L*1.45),0,1.2);nr=r*(1-.62*tt[:,None]**1.6);nw=a+d*(t*kk)[:,None]+nr;p.Pose[i]=p.Pose[i]*(1-w[i,None])+nw*w[i,None]
RIB=[.0036]
def gaunt(p):
    """рёбра, ключицы, впалый живот, открытая пасть"""
    P=p.Pose;b=np.array(sorted(GV['body']));J=p.J;x,y,z=P[b,0],P[b,1],P[b,2];cy=J['chest'][1];sh=J['neck'][1]
    N=normals(P,tris([f for f,g in zip(F,FG) if g=='body']))[b]
    rib=np.sin((y+np.abs(x)*.42)*2*np.pi/.036)*sm(cy-.08,cy-.02,y)*sm(sh-.035,sh-.075,y)*sm(.02,.05,np.abs(x))*sm(.20,.14,np.abs(x))
    P[b]+=N*(rib*RIB[0])[:,None]
    bel=sm(J['hips'][1]+.02,J['hips'][1]+.10,y)*sm(cy+.03,cy-.06,y)*sm(.16,.06,np.abs(x))*(z>0);P[b,2]-=bel*.030
    # пасть: нижняя челюсть вниз
    k=p.k/.1;w=np.clip(p.W[:,5],0,1);ec=P[sorted(GV['helper-l-eye'])].mean(0);pv=np.array([0,ec[1]-.022*k,ec[2]-.075*k]);R=rot([1,0,0],.34);Q=(P-pv)@R.T+pv;P[:]=P*(1-w[:,None])+Q*w[:,None]
    # ввалившиеся щёки и глазницы
    for s_ in(1,-1):
        c=np.array([s_*.040*k,ec[1]-.048*k,ec[2]-.012*k]);d=np.linalg.norm((P[b]-c)*[1,.8,.8],axis=1);P[b]-=(P[b]-(P[b]*[0,1,1]+[0,0,-.03]))*(np.exp(-(d/(.020*k))**2)*.16)[:,None]
    claws(p)
def ghskin(col_,vein=1.,blood=1.,seed=0,pale=(.33,.335,.325)):
    def paint(p,pos,nr,AO,KD,col,Ro,Nm):
        kd=KD.astype(str);sk=np.char.startswith(kd,'skin').astype(np.float32);g=col.mean(2,keepdims=True);h=vnoise(pos,9,4,seed+1);h2=vnoise(pos,46,3,seed+2);h3=vnoise(pos,190,2,seed+3)
        base=np.array(pale)[None,None]*(.42+1.05*g/.55);base=base*(.78+.44*h[...,None]);mot=sm(.50,.68,h*.55+h2*.45)[...,None];base=base*(1-mot*.55)+np.array([.30,.20,.24])[None,None]*mot*.55*(.6+g)
        v=1-sm(.0,.030,np.abs(vnoise(pos+(h2[...,None]-.5)*.03,17,3,seed+5)-.5));v2=1-sm(.0,.022,np.abs(vnoise(pos,38,2,seed+6)-.5));ve=np.clip(v*.75+v2*.40,0,1)*sm(.35,.62,h)*vein;base=base*(1-ve[...,None]*.72)+np.array([.16,.09,.10])[None,None]*ve[...,None]*.72
        # раны: рваные края, мясо
        wd=vnoise(pos,13,4,seed+8);wd=wd*.72+vnoise(pos,60,3,seed+12)*.28;wm=sm(.655,.685,wd);ed=sm(.615,.655,wd)*(1-wm);meat=np.array([.055,.05,.23])[None,None]*(.45+1.3*h3[...,None]);base=base*(1-ed[...,None]*.7)+np.array([.10,.08,.16])[None,None]*ed[...,None]*.7;base=base*(1-wm[...,None])+meat*wm[...,None]
        P=p.Pose;ec=(P[sorted(GV['helper-l-eye'])].mean(0)+P[sorted(GV['helper-r-eye'])].mean(0))/2;k=p.k/.1;ex=np.minimum(np.linalg.norm((pos-P[sorted(GV['helper-l-eye'])].mean(0))*[1,1.25,.6],axis=-1),np.linalg.norm((pos-P[sorted(GV['helper-r-eye'])].mean(0))*[1,1.25,.6],axis=-1));eh=np.exp(-(ex/(.021*k))**2);base=base*(1-eh[...,None]*.86)+np.array([.07,.045,.07])[None,None]*eh[...,None]*.86
        m=pos-np.array([ec[0],ec[1]-.070*k,ec[2]]);mo=np.exp(-((m[...,0]/(.034*k))**2+(m[...,1]/(.024*k))**2))*(pos[...,2]>ec[2]-.03);dr=np.exp(-(m[...,0]/(.030*k))**2)*sm(.0,-.03,m[...,1])*sm(-.30,-.02,m[...,1])*sm(.40,.60,vnoise(pos*[1,.22,1],70,2,seed+9))*(pos[...,2]>ec[2]-.10);bl=np.clip(mo*.95+dr*1.0,0,1)*blood
        base=base*(1-bl[...,None]*.9)+np.array([.030,.024,.155])[None,None]*(.5+h3[...,None])*bl[...,None]*.9
        hd=sm(.30,.0,np.minimum(np.linalg.norm(pos-p.J['lh'],axis=-1),np.linalg.norm(pos-p.J['rh'],axis=-1)))*sm(p.J['lh'][1]+.06,p.J['lh'][1]-.13,pos[...,1]);base=base*(1-hd[...,None]*.84)+np.array([.055,.04,.05])[None,None]*hd[...,None]*.84
        fr=sm(.45,.9,nr[...,1]*.6+h*.7)*.0;out=col*(1-sk[...,None])+base*sk[...,None];Ro=np.where(sk>0,np.clip(.62-.22*wm-.30*bl-.12*ve,.12,1),Ro)
        cl=np.isin(kd,['clo','shoe'])
        cb=np.clip(sm(.60,.72,vnoise(pos,6,4,seed+11))*.9+dr*.9,0,1)*cl*blood;out=out*(1-cb[...,None]*.82)+np.array([.026,.022,.10])[None,None]*(.5+h2[...,None])*cb[...,None]*.82
        for q in('eye',):
            e=kd==q;out[e]=np.clip(col[e].mean(1,keepdims=True)*.35+np.array([.62,.66,.62])[None]*.62,0,1)
        t=kd=='teeth';out[t]=out[t]*np.array([.45,.66,.72])[None]
        return out,Ro
    return paint
def rags(seed=0,am=.5,low=.0):
    """дыры и лохмотья в одежде: прозрачность по шуму, больше у краёв"""
    def fn(im,c,q):
        return im
    return fn
GD=dict(head_fat_decr=1.,l_cheek_volume_decr=1.3,r_cheek_volume_decr=1.3,l_cheek_inner_decr=1.,r_cheek_inner_decr=1.,l_cheek_bones_incr=.8,r_cheek_bones_incr=.8,mouth_scale_horiz_incr=.9,mouth_upperlip_volume_decr=1.2,mouth_lowerlip_volume_decr=1.2,mouth_upperlip_middle_up=1.,mouth_upperlip_ext_up=.9,mouth_lowerlip_middle_down=1.,l_eye_bag_incr=1.,r_eye_bag_incr=1.,forehead_temple_decr=1.,nose_scale_horiz_decr=.6,neck_scale_horiz_decr=.5,forehead_nubian_incr=.0,l_eye_scale_incr=.5,r_eye_scale_incr=.5)
GH=dict(curl=.62,skn=3.6,sat=1.,dirt=1.25,nk=1.25)
P_.update({
 'gh1':dict(GH,teeth='teeth_base',tg=tg('male','old',asian=.7,mus='min',wt='min',thin=0,**GD),H=1.80,skin=OM,clo=[('male_casualsuit01',dict(fn=suit(jk=(96,102,104),jn=(74,66,62),sh=(96,102,104)))),('shoes02',{})],sculpt=gaunt,paint=ghskin(None,seed=0),holes=(3,.52)),
 'gh2':dict(GH,teeth='teeth_base',tg=tg('female','old',asian=.7,mus='min',wt='min',thin=0,**GD),H=1.70,skin=OF,clo=[('female_casualsuit01',dict(fn=nologo(solid((104,92,74))))),],hair=('long01',(30,30,34)),sculpt=gaunt,paint=ghskin(None,seed=20,pale=(.36,.37,.37)),holes=(9,.555)),
 'gh3':dict(GH,teeth='teeth_base',tg=tg('male','young',asian=.7,mus='max',wt='min',thin=0,**{**GD,'head_square':.6,'chin_prognathism_incr':.8}),H=1.86,skin=MM,clo=[('male_worksuit01',dict(fn=suit(jk=(112,120,126),jn=(66,58,46),sh=(112,120,126)))),('shoes03',{})],sculpt=gaunt,paint=ghskin(None,seed=40,pale=(.29,.32,.345)),holes=(15,.54)),
})

def stretch(p,ka=.30,kl=.10):
    P=p.Pose
    for a,c,k in(('l','h',ka),('r','h',ka)):
        u,f,h=UB.index(a+'u'),UB.index(a+'f'),UB.index(a+'h');sh=p.J[a+'u'].copy();d=p.J[a+'h']-sh;d/=np.linalg.norm(d);w=p.W[:,[u,f,h]].sum(1);P+=d[None]*(np.maximum((P-sh)@d,0)*k*w)[:,None]
        for j in(a+'f',a+'h'): p.J[j]=p.J[j]+d*max(0,(p.J[j]-sh)@d)*k
def dish(p):
    """голова-чаша: лицо растянуто по вогнутой тарелке, которой он слушает"""
    RIB[0]=.0105;gaunt(p);RIB[0]=.0036;stretch(p);P=p.Pose;ec=P[sorted(GV['helper-l-eye'])].mean(0);k=p.k/.1;w=np.clip(p.W[:,4]+p.W[:,5],0,1);hv=P[(w>.6)];c=np.array([0,ec[1]-.030*k,(hv[:,2].max()+hv[:,2].min())/2]);f=np.array([0,-.16,1.]);f/=np.linalg.norm(f);d=P-c;L=np.linalg.norm(d,axis=1);u=d/np.maximum(L,1e-6)[:,None];th=np.arccos(np.clip(u@f,-1,1));rd=u-(u@f)[:,None]*f;rd/=np.maximum(np.linalg.norm(rd,axis=1),1e-6)[:,None];an=np.arctan2(rd[:,0],rd[:,1]);R=.30*(1+.07*np.sin(an*3+1)+.045*np.sin(an*7)+.03*np.sin(an*13+2));TM=1.45;s_=np.clip(th/TM,0,1);rel=(L-.085*k)*.55
    bowl=c+f*(.040+.175*s_[:,None]**2.2)+rd*(R*s_**1.05)[:,None]+f*(np.clip(rel,-.03,.05)*(1-s_)*1.2)[:,None];rim=c+f*.215+rd*R[:,None];t=np.clip((th-TM)/(np.pi-TM),0,1);bk=rim*(1-sm(0,.55,t))[:,None]+P*sm(0,.55,t)[:,None];nw=np.where((th<TM)[:,None],bowl,bk);ww=sm(.45,.85,w)*sm(p.J['neck'][1]+.02,p.J['neck'][1]+.12,P[:,1]);P[:]=P*(1-ww[:,None])+nw*ww[:,None];p.dc=(c,f)
def dpaint(f0):
    """внутри чаши сырая плоть, в центре глотка, по краю жилы"""
    def fn(p,pos,nr,AO,KD,col,Ro,Nm):
        col,Ro=f0(p,pos,nr,AO,KD,col,Ro,Nm);c,f=p.dc;d=pos-c;a=d@f;r=np.linalg.norm(d-a[...,None]*f,axis=-1);sk=np.char.startswith(KD.astype(str),'skin')&(pos[...,1]>p.J['neck'][1])&((nr@f)>-.1);h=vnoise(pos,60,3,8);an=np.arctan2(d[...,0],d[...,1]);ry=np.abs(np.sin(an*17+vnoise(pos,20,2,5)*5));inn=sm(.27,.20,r)*sk;fl=np.array([.115,.10,.235])[None,None]*(.45+.75*h[...,None])*(.72+.5*ry[...,None]**3);w=(inn*.72)[...,None];col=col*(1-w)+fl*w;th=(np.exp(-(r/.040)**4)*sk)[...,None];col=col*(1-th*.93)+np.array([.012,.008,.035])[None,None]*th*.93;Ro=np.where(inn>.4,.36,Ro);return col,Ro
    return fn
def dteeth(p,add,C,Nm):
    c,f=p.dc;up=np.array([0,1,0])-f*f[1];up/=np.linalg.norm(up);rt=np.cross(up,f);V_=[];F_=[];U_=[];r=np.random.default_rng(4)
    for ring,n,R,l in((0,13,.046,.030),(1,19,.074,.034)):
        for i in range(n):
            a=(i+r.random()*.5)/n*6.283;d=rt*np.sin(a)+up*np.cos(a);o=c+f*(.046+.10*(R/.30)**2)+d*R;tp=o-d*l*(.75+.5*r.random())+f*l*.55;w=.0046+.003*r.random();s1=np.cross(d,f);b0=len(V_)
            for q in range(5): g=q/5*6.283;V_.append(o+(s1*np.cos(g)+f*np.sin(g)*.8+d*0)*w);U_.append([.3+.2*q/5,.5])
            V_.append(tp);U_.append([.4,.35])
            for q in range(5): F_.append([b0+q,b0+(q+1)%5,b0+5])
    P=np.array(V_);W=np.zeros((len(P),18));W[:,4]=1;q=dict(P=P,W=W,U=np.array(U_),F=F_);x,y,w,h=TI['teeth'];C[y:y+h,x:x+w]=(120,150,165,255);add('teeth',q,uvto(q['U'],'teeth'),.3)
P_.update({
 'gh4':dict(GH,teeth='teeth_base',tg=tg('male','young',asian=.7,mus='max',wt='max',thin=0,**{**GD,'head_fat_decr':.2,'l_cheek_volume_decr':.4,'r_cheek_volume_decr':.4,'chin_prognathism_incr':1.}),H=1.98,skin=MM,clo=[('male_casualsuit03',dict(fn=suit(jk=(70,74,84),jn=(64,56,50),sh=(64,70,96)))),('shoes01',dict(fn=solid((26,30,36))))],sculpt=gaunt,paint=ghskin(None,seed=60,pale=(.30,.31,.37)),holes=(21,.50)),
 'ghm':dict({**P_['mar'],**GH},teeth='teeth_base',sculpt=gaunt,paint=ghskin(None,seed=80,pale=(.36,.38,.40),blood=.7),holes=(27,.60),curl=.5),
 'lis':dict(GH,tg=dict(tg('male','old',asian=.5,mus='min',wt='min',thin=0,neck_scale_vert_incr=1.,torso_scale_horiz_decr=1.,torso_scale_vert_incr=1.)),H=2.72,skin=OM,clo=[('male_casualsuit01',dict(fn=suit(jk=(40,40,42),jn=(48,46,46),sh=(40,40,42)),cut=lambda p,c:c[1]<p.J['hips'][1]+.10))],sculpt=dish,extra=dteeth,noeye=1,paint=dpaint(ghskin(None,seed=100,pale=(.185,.19,.21),blood=.25,vein=1.3)),holes=(33,.44)),
})

# ——— замёрзшие: обычные люди под инеем. Сидят и лежат, никого не трогают ———
def frost(seed=0,am=1.):
    def paint(p,pos,nr,AO,KD,col,Ro,Nm):
        kd=KD.astype(str);sk=np.char.startswith(kd,'skin')[...,None];h=vnoise(pos,7,4,seed+1);h2=vnoise(pos,60,3,seed+2);h3=vnoise(pos,230,2,seed+3);g=col.mean(2,keepdims=True)
        out=np.where(sk,g*.55+col*.25+np.array([.115,.085,.066])[None,None]*(.5+g),g*.45+col*.52)            # кожа синеет, ткань выцветает
        up=nr[...,1]*.62+.38*np.clip(nr[...,2],0,1)*sm(.95,.70,pos[...,1])*sm(.35,.50,pos[...,1]);f=sm(.40,.86,up*.62+h*.62+h2*.18);f=np.maximum(f,sm(.54,.74,h*.6+h2*.4)*.66);edge=sm(.62,.80,h3*.5+h2*.5)*.45
        f=np.clip((f+edge*(1-f))*am,0,.93)*np.where(sk[...,0],.72,1.);ice=np.array([.66,.60,.55])[None,None]*(.74+.40*h3[...,None])*(.70+.30*AO[...,None] if AO is not None and AO.ndim==2 else 1.)
        e=kd=='eye';out=out*(1-f[...,None])+ice*f[...,None];out[e]=np.array([.50,.47,.44]);b=np.isin(kd,['brow','lash']);out[b]=out[b]*.35+np.array([.60,.57,.54])*.65
        return np.clip(out,0,1),np.clip(np.where(f>.4,.62,Ro),.12,1)
    return paint
P_.update({
 'fz0':dict(eyefn=dark,tg=tg('male','young',head_square=.3),H=1.76,skin=MM,st=(.80,.80,.84),clo=[J((78,58,42),(52,46,44),(40,44,58)),SH((30,34,44))],brow=B(1),lash=L1,hat=('knit',(70,46,30)),beard=(.5,(.10,.085,.08),1),dirt=.3,paint=frost(3)),
 'fz1':dict(eyefn=dark,tg=tg('female','young',head_oval=.4,**FW),H=1.62,skin=MF,st=(.82,.82,.86),clo=[J((40,48,92),(46,44,50),(80,84,100)),SH((34,40,54))],brow=B(9),lash=L1,hat=('shawl',(70,86,108)),dirt=.3,scarf=((110,120,134),.070,-.012,.020),paint=frost(17)),
 'fz2':dict(eyefn=dark,tg=tg('male','old',asian=.8,head_round=.2),H=1.70,skin=OM,st=(.80,.80,.84),clo=[J((44,64,58),(44,48,54),(50,54,66)),SH((26,30,38))],brow=B(2,(150,152,156)),hat=('ush',(44,54,64),(46,50,56)),beard=(1.1,(.66,.64,.62),1),dirt=.3,scarf=((40,48,104),.080,-.010,.028),paint=frost(31)),
})
