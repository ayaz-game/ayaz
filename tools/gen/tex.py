# Текстуры: сканы материалов (CC0) -> цвет + (нормаль XY, шероховатость B)
import cv2,numpy as np,glob,json,os
K='/home/claude/petroulacl/fps-asset-kit/textures/';O='/home/claude/ayaz3/site/t/';N=1024
rd=lambda p,g=0:cv2.imread(p,0 if g else 1)
def save(name,c,n,r,size=N,qc=86,qn=88):
    c=cv2.resize(c,(size,size),interpolation=cv2.INTER_AREA);n=cv2.resize(n,(size,size),interpolation=cv2.INTER_AREA);r=cv2.resize(r,(size,size),interpolation=cv2.INTER_AREA)
    cv2.imwrite(O+name+'_c.jpg',c,[1,qc,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420])
    m=np.dstack([r,n[...,1],n[...,2]]) # BGR: B=rough,G=ny,R=nx
    cv2.imwrite(O+name+'_n.jpg',m,[1,qn,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]);AV[name]=[float(v)/255 for v in cv2.mean(c)[:3][::-1]]
AV={}
def kit(name,src,size=N,sat=1,gain=1,rough=1):
    p=K+src+'/'+src+'_2K-JPG_';c=rd(p+'Color.jpg').astype(np.float32);g=c.mean(2,keepdims=True);c=(g+(c-g)*sat)*gain
    r=rd(p+'Roughness.jpg',1).astype(np.float32)*rough;save(name,c.clip(0,255).astype('uint8'),rd(p+'NormalGL.jpg'),r.clip(0,255).astype('uint8'),size)
def nrm(h,s):
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*s;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*s;l=1/np.sqrt(dx*dx+dy*dy+1)
    return np.dstack([(l*.5+.5)*255,(-dy*l*.5+.5)*255,(dx*l*.5+.5)*255]).clip(0,255).astype('uint8')
rg=np.random.default_rng(5)
def tn(n,p,o=6,g=.55):
    out=np.zeros((n,n),np.float32);a=1;t=0
    for k in range(o):
        q=p*2**k
        if q>n//2: break
        z=rg.random((q,q)).astype(np.float32);z=np.pad(z,((2,2),(2,2)),'wrap');b=cv2.resize(z,(int(n*(q+4)/q),)*2,interpolation=cv2.INTER_CUBIC);f=int(round(2*n/q));out+=a*b[f:f+n,f:f+n];t+=a;a*=g
    out/=t;return (out-out.min())/(out.max()-out.min())
if __name__=='__main__':
    kit('asphalt','Asphalt031',gain=.62);kit('concrete','Concrete034',gain=.86);kit('conc2','Concrete048',gain=.8,sat=.7);kit('plaster','Plaster007',gain=.88,sat=.7);kit('plasterw','Plaster001',512,gain=.9);kit('brick','Bricks097',sat=.75,gain=.75)
    kit('metal','Metal055A',512);kit('rust','Metal063',512,gain=.9);kit('wood','Wood094',512,gain=.8,sat=.9)
    # плитка бульвара: гранитные плиты с фактурой скана
    n=N;c=rd(K+'Asphalt023S/Asphalt023S_2K-JPG_Color.jpg');c=cv2.resize(c,(n,n),interpolation=cv2.INTER_AREA).astype(np.float32);g=c.mean(2)/c.mean();h=np.zeros((n,n),np.float32);col=np.zeros((n,n,3),np.float32);rr=np.zeros((n,n),np.float32)
    ny,nx=8,4;yy,xx=np.mgrid[0:n,0:n]
    base=np.array([112,124,146],np.float32)
    for j in range(ny):
        for i in range(nx):
            off=(n//nx//2) if j%2 else 0;x0=i*n//nx+off;m=((yy//(n//ny))==j)&(((xx-off)%n)//(n//nx)==i);t=.84+rg.random()*.3;tint=np.array([1-rg.random()*.08,1,1+rg.random()*.08])
            col[m]=(base*tint*t);h[m]=rg.random()*.35
            if rg.random()<.12: h[m]-=.3
    a=tn(n,6);b=tn(n,24)
    ex=np.minimum((xx-((yy//(n//ny))%2)*(n//nx//2))%(n//nx),(n//nx)-1-(xx-((yy//(n//ny))%2)*(n//nx//2))%(n//nx));ey=np.minimum(yy%(n//ny),(n//ny)-1-yy%(n//ny));e=np.minimum(ex,ey).astype(np.float32);gr=np.clip(1-e/3.2,0,1)
    col*=(.55+.45*g[...,None])*(.8+.4*a[...,None]);col=col*(1-gr[...,None]*.75)+np.array([40,42,46])*gr[...,None]*.75;H=h*1.2-gr*2.2-np.clip(1-e/7,0,1)*.4+b*.5+(g-1)*.8;save('pave',col.clip(0,255).astype('uint8'),nrm(cv2.GaussianBlur(H,(0,0),.8),1.5),((.62+.25*b+.2*gr)*255).clip(0,255).astype('uint8'))
    # полированный гранит парапетов
    c2=(np.array([88,96,112],np.float32)*(.35+.65*g[...,None]**1.6)*(.85+.3*a[...,None]));save('granite',c2.clip(0,255).astype('uint8'),nrm(b*.6,1.),((.3+.35*a)*255).astype('uint8'),512)
    # снег
    a=tn(n,5,8,.5);b=tn(n,64,4,.7);s=np.dstack([246-10*b,243-14*b,238-18*b])*(.9+.1*a[...,None]);sp=(rg.random((n,n))>.997)*255.;save('snow',s.clip(0,255).astype('uint8'),nrm(a*5+b*1.1,1.4),((.78+.2*b)*255-sp*.6).clip(0,255).astype('uint8'))
    # облицовка: известняк архива с горизонтальными швами
    p=rd(K+'Plaster002/Plaster002_2K-JPG_Color.jpg');p=cv2.resize(p,(n,n),interpolation=cv2.INTER_AREA).astype(np.float32)/255;r=n//8;L=np.ones((n,n),np.float32);T=np.zeros((n,n),np.float32)
    for j in range(8):
        for i in range(4):
            o=(n//8) if j%2 else 0;m=((yy//r)==j)&(((xx-o)%n)//(n//4)==i);T[m]=.9+rg.random()*.14
    o=((yy//r)%2)*(n//8);ex=(xx-o)%(n//4);ex=np.minimum(ex,n//4-1-ex);ey=np.minimum(yy%r,r-1-yy%r);e=np.minimum(ex,ey);gr=np.clip(1-e/2.6,0,1);st=tn(n,8);dr=cv2.resize(tn(n,40,3)[::16],(n,n));c3=np.array([158,184,200],np.float32)*p*T[...,None]*(1-.28*np.clip(dr*st*2-.35,0,1)[...,None]);c3*=(1-gr[...,None]*.5);save('lime',c3.clip(0,255).astype('uint8'),nrm(cv2.GaussianBlur(-gr*2.5+T*3+st*.4,(0,0),.8),1.2),((.8-.1*st)*255).astype('uint8'))
    # алюминиевые панели
    r=n//4;ex=np.minimum(xx%(n//2),n//2-1-xx%(n//2));ey=np.minimum(yy%r,r-1-yy%r);e=np.minimum(ex,ey);gr=np.clip(1-e/2.5,0,1);dr=cv2.resize(tn(n,64,3)[::16],(n,n));c4=np.array([226,226,222],np.float32)*(1-.3*np.clip(dr*a*2.4-.5,0,1)[...,None])*(1-gr[...,None]*.7)*(.93+.07*a[...,None]);save('panel',c4.clip(0,255).astype('uint8'),nrm(cv2.GaussianBlur(-gr*2.+a*.8,(0,0),.8),1.2),((.35+.3*a)*255).astype('uint8'),512)
    # лёд
    a=tn(n,4,8,.55);w=tn(n,10,5);cr=np.clip(1-np.abs(w-.5)*38,0,1);c5=np.array([196,178,142],np.float32)*(.5+.6*a[...,None])+cr[...,None]*70;save('ice',c5.clip(0,255).astype('uint8'),nrm(a*4-cr*.6,1.2),((.12+.25*b+.3*cr)*255).clip(0,255).astype('uint8'),512)
    # из набора мебели: плитка, мрамор, терраццо, ковролин
    import re,base64,subprocess
    D='/tmp/npmq/x_fitout-assets-1.2.0.tgz/package/models/'
    import struct
    for nm,f in(('tile','floor.tile'),('stone','floor.stone'),('terrazzo','floor.terrazzo'),('parq','floor.oak-herringbone')):
        b=base64.b64decode(re.search(r'["\'`]([A-Za-z0-9+/=]{1000,})["\'`]',open(D+f+'.js').read()).group(1));jl=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+jl]);bo=20+jl+8;ims=[]
        for im in j['images']: v=j['bufferViews'][im['bufferView']];ims.append(cv2.imdecode(np.frombuffer(b[bo+v.get('byteOffset',0):bo+v.get('byteOffset',0)+v['byteLength']],np.uint8),1))
        m=j['materials'][0];ti=lambda q:ims[(lambda t:t.get('source',t.get('extensions',{}).get('EXT_texture_webp',{}).get('source')))(j['textures'][q['index']])]
        c=ti(m['pbrMetallicRoughness']['baseColorTexture']);nn=ti(m['normalTexture']);rq=m['pbrMetallicRoughness'].get('metallicRoughnessTexture');ro=ti(rq)[...,1] if rq else np.full(c.shape[:2],160,np.uint8);save(nm,c,cv2.resize(nn,c.shape[:2]),cv2.resize(ro,c.shape[:2]),512)
    # атлас мебели 4x4 по 512
    G='/home/claude/ayaz3/assets/glb/';L=['sofa.two-seat','chair.dining','table.cafe-round','stool.bar-metal','shelf.steel-frame','cabinet.wood-modern','decor.books','chair.arm-classic','light.pendant-industrial','art.frame-landscape','bench.painted','table.coffee-rect','plant.floor-02','shelf.display-oak','chair.shell-stacking']
    AC=np.zeros((2048,2048,4),np.uint8);AN=np.full((2048,2048,3),128,np.uint8);AT={};k=0
    for l in L:
        i=0
        while True:
            f=[q for q in glob.glob(f'{G}{l}/{i}_c.*')]
            if not f: break
            if k<16:
                c=cv2.imread(f[0],-1);c=cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA)
                if c.shape[2]==3: c=np.dstack([c,np.full((512,512),255,np.uint8)])
                x,y=(k%4)*512,(k//4)*512;AC[y:y+512,x:x+512]=c;g2=glob.glob(f'{G}{l}/{i}_n.*');r2=glob.glob(f'{G}{l}/{i}_r.*');nn=cv2.resize(cv2.imread(g2[0]),(512,512)) if g2 else np.dstack([np.full((512,512),255),np.full((512,512),128),np.full((512,512),128)]).astype('uint8');rf=cv2.resize(cv2.imread(r2[0]),(512,512))[...,1] if r2 else np.full((512,512),170,np.uint8)
                AN[y:y+512,x:x+512]=np.dstack([rf,nn[...,1],nn[...,2]]);AT[l+'/'+str(i)]=[x/2048,y/2048,.25,.25];k+=1
            else: print('no room',l,i)
            i+=1
    print('furn slots',k);cv2.imwrite(O+'furn_c.webp',AC,[cv2.IMWRITE_WEBP_QUALITY,84]);cv2.imwrite(O+'furn_n.jpg',AN,[1,86,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    # атлас машин: кузова светло-серые, перекрашиваются цветом вершин
    D='/home/claude/kayquer/rally-cars-low-poly-3d-models/textures_hd/';CA=np.full((1024,2048,3),200,np.uint8);slots={}
    P=dict(street_hatchback_brigadeiro=[(192,184,177)],street_wagon_rapadura=[(94,146,184),(196,188,180)],street_minivan_pudim=[(54,154,218)],rally_sedan_candeia=[(20,118,244),(192,184,177)],rally_van_lestada=[(238,242,240)],rally_suv_borrasca=[(76,28,18)])
    for q,(nm,cs) in enumerate(P.items()):
        im=cv2.imread(D+nm+'_body.webp').astype(np.float32);b0=cs[0];hs=im.shape[0]/512
        def wipe(x0,y0,x1,y1,col=(205,205,205)): im[int(y0*hs):int(y1*hs),int(x0*hs):int(x1*hs)]=col
        for cc in cs:
            d=np.abs(im-np.array(cc,np.float32)).max(2);im[d<46]=205
        if 'brigad' in nm: d=np.abs(im-np.array([110,44,34])).max(2);im[d<50]=205
        if 'candeia' in nm:
            wipe(286,172,352,212);wipe(216,328,266,372);wipe(216,456,266,502)
            hsv=im.max(2)-im.min(2);yy2=np.arange(im.shape[0])[:,None];im[(hsv>60)&(yy2>130*hs)]=205
            for sl in((258,372),(386,500)):  # косая чёрная полоса
                for Y in range(int(sl[0]*hs),int(sl[1]*hs)):
                    t=(Y/hs-sl[0])/(sl[1]-sl[0]);xa=100+t*110;xb=128+t*112;im[Y,int(xa*hs):int(min(xb,215)*hs)]=205
        if 'lestada' in nm: hsv=im.max(2)-im.min(2);im[(hsv>40)&(np.arange(im.shape[0])[:,None]>130*hs)]=205;wipe(318,174,380,212);wipe(200,336,246,368);wipe(200,464,246,496)
        if 'borrasca' in nm:
            hsv=im.max(2)-im.min(2);im[(hsv>36)&(np.arange(im.shape[0])[:,None]>128*hs)]=205;wipe(334,172,392,210);wipe(194,330,240,364);wipe(194,458,240,492);im[im.min(2)>225]=205
        c=cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA);x,y=(q%4)*512,(q//4)*512;CA[y:y+512,x:x+512]=c.clip(0,255);slots[nm]=[x/2048,y/1024,.25,.5]
        w=cv2.resize(cv2.imread(D+nm+'_wheel.webp'),(256,128),interpolation=cv2.INTER_AREA)
        if q<6: X=1024+(q%2)*256;Y=512+(q//2)*128;CA[Y:Y+128,X:X+256]=w;slots[nm+'/w']=[X/2048,Y/1024,.125,.125]
    cv2.imwrite(O+'car_c.jpg',CA,[1,90]);AT.update(slots);json.dump(AT,open('/home/claude/ayaz3/build/atlas.json','w'));json.dump(AV,open('/home/claude/ayaz3/build/avg.json','w'));print(AV)
    t=sorted(glob.glob(O+'*_c.jpg'));S=np.zeros((260*3,260*8,3),np.uint8)
    for i,f in enumerate(t[:24]): S[(i//8)*260:(i//8)*260+256,(i%8)*260:(i%8)*260+256]=cv2.resize(cv2.imread(f),(256,256),interpolation=cv2.INTER_AREA)
    cv2.imwrite('/tmp/t.jpg',S)
