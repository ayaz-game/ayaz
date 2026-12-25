import sys,time,json,os,base64;sys.path.insert(0,'/home/claude/ayaz3/gen')
import numpy as np,mb,city,inner,kit,export,xatlas,cv2
Q=float(os.environ.get('Q','1'));T0=time.time();log=lambda *a:print(f'[{time.time()-T0:.0f}s]',*a,flush=True)
city.build(town=False);inner.build();import mapdata as MD,skyline
mb.area('far')
for h0,h1,i,p in MD.load()['b']:
    q=np.array([(float(MD.fx(x)),float(MD.fz(z))) for x,z in p]);m=q.mean(0)
    if abs(m[0])<330 and -320<m[1]<460 and h1-h0>4 and not(-152<m[0]<-60 and -112<m[1]<110): skyline.ext('fac_beige',q,h0*.72,h1*.72,(.6,.6,.55))
mb.area('out');log('геометрия')
AV=json.load(open('/home/claude/ayaz3/build/avg.json'))
INT=['under','cafe','pharm','stair','flat','arch','lobby','sph','lrtA','lrtB'];LMM={'terrazzo','concrete','tile','plaster','plasterw','brick','wood','parq','stone','lime','panel','conc2','granite','carpetd'}
VB=lambda a:a=='out' or a in INT
data={}
for (a,m),b in mb.A.items():
    d=dict(P=np.concatenate(b['p']),N=np.concatenate(b['n']),U=np.concatenate(b['u']),C=np.concatenate(b['c']),T=np.concatenate(b['t']));data[(a,m)]=d
# ——— развёртка карты света ———
LMK=[k for k in data if k[0] in INT and k[1] in LMM];at=xatlas.Atlas();SZ=2048;area=0;meta=[]
for k in LMK:
    d=data[k];K=np.round(np.concatenate([d['P']*500,d['N']*20],1)).astype(np.int64);v=np.ascontiguousarray(K).view(np.dtype((np.void,48))).ravel();_,i,inv=np.unique(v,return_index=True,return_inverse=True);P=d['P'][i].astype(np.float32);T=inv[d['T']].astype(np.uint32)
    ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);keep=np.where(ok)[0];T=T[ok];meta.append((k,i,keep));e=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);area+=np.linalg.norm(e,axis=1).sum()/2;at.add_mesh(P,T,d['N'][i].astype(np.float32))
co=xatlas.ChartOptions();co.max_iterations=1;co.normal_seam_weight=4.;po=xatlas.PackOptions();po.resolution=SZ;po.padding=3;po.texels_per_unit=float((SZ*SZ*.62/area)**.5);po.bilinear=True;po.bruteForce=False
log('площадь',int(area),'м2; тексел/м',round(po.texels_per_unit,1))
while True:
    at.generate(co,po);log('атлас',at.width,at.height,at.atlas_count,'развёрток',at.chart_count)
    if at.atlas_count==1 and at.height<=SZ and at.width<=SZ: break
    po.texels_per_unit*=.93
for n,(k,i,keep) in enumerate(meta):
    vm,ix,uv=at[n];d=data[k];# каждому треугольнику — свои вершины развёртки
    src=d['T'][keep];s2=src.ravel();new=ix.ravel();# пары (исходная вершина, вершина развёртки)
    pr=np.stack([s2,new],1);u,inv=np.unique(pr,axis=0,return_inverse=True);inv=inv.ravel();d['P']=d['P'][u[:,0]];d['N']=d['N'][u[:,0]];d['U']=d['U'][u[:,0]];d['C']=d['C'][u[:,0]];d['L']=uv[u[:,1]];d['T']=inv.reshape(-1,3)
import pickle;pickle.dump((data,LMK),open('/home/claude/ayaz3/build/data.pkl','wb'));log('развёртка готова')
# ——— сцена Blender ———
import bpy
from math import pi
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.use_denoising=False;sc.cycles.sample_clamp_indirect=4;sc.cycles.caustics_reflective=False
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
if not bg.outputs[0].links: 
    o=w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld');w.node_tree.links.new(bg.outputs[0],o.inputs[0])
def material(img=None):
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree.nodes;n.clear();o=n.new('ShaderNodeOutputMaterial');b=n.new('ShaderNodeBsdfDiffuse');a=n.new('ShaderNodeAttribute');a.attribute_name='alb';m.node_tree.links.new(a.outputs['Color'],b.inputs['Color']);m.node_tree.links.new(b.outputs[0],o.inputs[0])
    if img is not None: t=n.new('ShaderNodeTexImage');t.image=img;u=n.new('ShaderNodeUVMap');u.uv_map='L';m.node_tree.links.new(u.outputs[0],t.inputs[0]);n.active=t
    return m
DARK={'carglass':(.03,)*3,'glass':(.05,.08,.12),'dark':(.0,)*3,'leaf':(.12,.12,.12)}
def alb(m,C): 
    if m in DARK: return np.tile(DARK[m],(len(C),1))
    b=np.array(AV.get(m,[.75]*3))**2.2 if m in AV else np.array([.8]*3);return np.clip(C*b,0,.85)
def obj(name,keys,img=None,uvk=None,vc=False):
    P=[];T=[];Al=[];UV=[];o=0;rng={}
    for k in keys: d=data[k];P.append(d['P']);T.append(d['T']+o);Al.append(alb(k[1],d['C']));rng[k]=(o,o+len(d['P']));o+=len(d['P']);UV.append(d[uvk] if uvk else None)
    P=np.concatenate(P);T=np.concatenate(T).astype(np.int32);Al=np.concatenate(Al);me=bpy.data.meshes.new(name);me.vertices.add(len(P));me.vertices.foreach_set('co',np.stack([P[:,0],-P[:,2],P[:,1]],1).astype(np.float32).ravel());me.loops.add(len(T)*3);me.loops.foreach_set('vertex_index',T.ravel());me.polygons.add(len(T));me.polygons.foreach_set('loop_start',np.arange(0,len(T)*3,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(T),3,np.int32)) if False else None
    if uvk: u=me.uv_layers.new(name='L');u.data.foreach_set('uv',np.concatenate(UV)[T.ravel()].astype(np.float32).ravel())
    a=me.attributes.new('alb','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([Al,np.ones((len(Al),1))],1).astype(np.float32).ravel())
    if vc: c=me.color_attributes.new('bk','FLOAT_COLOR','POINT');me.color_attributes.active_color=c
    me.update();me.validate();ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);me.materials.append(material(img));return ob,rng
SOFT={'pane','sign','signe','wire','leaf','emit','emitp','emitb','emitr','paint','ground'}
gk=('out','ground');G=data[gk];G['L']=np.stack([(G['P'][:,0]+150)/268,(G['P'][:,2]+62)/192],1);gi=bpy.data.images.new('g',1072,768,float_buffer=True);li=bpy.data.images.new('l',SZ,SZ,float_buffer=True)
G['C']=np.full_like(G['C'],.62)
og,_=obj('ground',[gk],gi,'L');ol,_=obj('lm',LMK,li,'L')
KV=[k for k in data if VB(k[0]) and k not in LMK and k!=gk and k[1] not in SOFT];KS=[k for k in data if VB(k[0]) and k not in LMK and k!=gk and k[1] in SOFT];KF=[k for k in data if k[0] in('far','cityd') and k[1] not in SOFT]+[k for k in data if k[0].startswith('d_') and k[1] not in SOFT]
ov,rv=obj('v',KV,vc=True);os_,rs=obj('s',KS,vc=True);of,_=obj('f',KF)
for a in('visible_diffuse','visible_shadow','visible_glossy','visible_transmission'): setattr(os_,a,False)
# пробы для движущихся тел
PB=[];BX=dict(under=(-82,-32,8.6,15.6,-4.5),tech=(-61,-54,4,8,-4.5),cafe=(-101,-88.5,-47.4,-36,.15),pharm=(-114.4,-102,-47,-36,.15),stair0=(-121.4,-115.6,-45,-36,.15),stair1=(-121.4,-115.6,-45,-36.5,3.75),stair2=(-121.4,-115.6,-45,-36.5,7.35),flat=(-115,-102.6,-46.4,-37.3,7.35),arch=(-104,-80,38.4,55.8,1.5),egg=(-128.4,-103.6,34.6,59.4,1.5),lobby=(-8.2,8.2,-8.2,8.2,.9),sph=(-9.6,9.6,-9.6,9.6,84.),**{f'lrt{k}{j}':(city.ST[k]+a,city.ST[k]+b,city.LZ+c,city.LZ+d,y) for k in 'AB' for j,(a,b,c,d,y) in enumerate(((-3.4,19,-12.6,-6.6,.12),(-6.8,26.8,-9.2,-1.7,8.)))})
PI={}
for k,(x0,x1,z0,z1,y) in BX.items():
    st=1.2;nx=max(2,int((x1-x0)/st)+1);nz=max(2,int((z1-z0)/st)+1);PI[k]=dict(x0=x0,x1=x1,z0=z0,z1=z1,y=y,nx=nx,nz=nz,o=len(PB))
    for j in range(nz):
        for i in range(nx): PB.append((x0+(x1-x0)*i/(nx-1),y+1.15,z0+(z1-z0)*j/(nz-1)))
PB=np.array(PB);DV=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1.]]);PP=[];TT=[]
for p in PB:
    for n in DV: a=np.cross(n,[.3,.5,.8]);a/=np.linalg.norm(a);b=np.cross(n,a);o=len(PP);PP+=[p+n*.03+a*.02,p+n*.03-a*.01+b*.017,p+n*.03-a*.01-b*.017];TT.append((o,o+1,o+2))
data[('pb','x')]=dict(P=np.array(PP),T=np.array(TT),C=np.ones((len(PP),3)));op,_=obj('p',[('pb','x')],vc=True)
for a in('visible_diffuse','visible_shadow','visible_glossy','visible_transmission'): setattr(op,a,False)
LT=[]
kit.LIGHTS+=[[-52,-1.4,12,1,.5,.2,16,.2,0],[-64,-1.4,12.4,1,.5,.2,16,.2,0]]
for x,y,z,r,g,b,W,rad,gr in kit.LIGHTS:
    l=bpy.data.lights.new('l','POINT');l.energy=W;l.color=(r,g,b);l.shadow_soft_size=rad;o=bpy.data.objects.new('l',l);o.location=(x,-z,y);sc.collection.objects.link(o);LT.append((o,gr))
log('ламп',len(LT),'проб',len(PB),'вершин',len(ov.data.vertices),len(os_.data.vertices))
bk=sc.render.bake;bk.use_pass_direct=True;bk.use_pass_indirect=True;bk.use_pass_color=False;bk.margin=4
def bake(ob,vert,spp):
    for o in bpy.data.objects: o.select_set(False)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob;bk.target='VERTEX_COLORS' if vert else'IMAGE_TEXTURES';sc.cycles.samples=max(1,int(spp*Q));bpy.ops.object.bake(type='DIFFUSE')
def vget(ob): c=ob.data.color_attributes['bk'];a=np.empty(len(ob.data.vertices)*4,np.float32);c.data.foreach_get('color',a);return a.reshape(-1,4)[:,:3].copy()
def iget(im): a=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(a);return a.reshape(im.size[1],im.size[0],4)[:,:,:3].copy()
R={}
for name,sky,gr in(('sky',1,None),('a',0,0),('b',0,1)):
    bg.inputs[0].default_value=(sky,sky,sky,1);bg.inputs[1].default_value=1
    for o,g in LT: o.hide_render=(g!=gr)
    for ob,v,s in((og,0,40),(ol,0,56),(ov,1,36),(os_,1,36),(op,1,80)):
        bake(ob,v,s);R[name+ob.name]=vget(ob) if v else iget(gi if ob is og else li);log(name,ob.name,'сред',float(R[name+ob.name].mean()),'99%',float(np.percentile(R[name+ob.name],99)))
pickle.dump((R,rv,rs,PI,len(PB)),open('/home/claude/ayaz3/build/bake.pkl','wb'));log('готово')
