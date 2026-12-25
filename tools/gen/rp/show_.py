import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rp import *;import bpy
def scene(w=700,h=900,s=24):
    sc=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];sc.render.engine='CYCLES';sc.cycles.samples=s;sc.cycles.use_denoising=False;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.view_settings.view_transform='Standard'
    W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.36,.40,.48,1);W.node_tree.nodes['Background'].inputs[1].default_value=.9
    for n,(e,p,c) in dict(k=(180,(2.2,-3,3),(1,.88,.75)),r=(120,(-2.5,2,2.6),(.6,.75,1))).items():
        l=bpy.data.lights.new(n,'AREA');l.energy=e;l.size=1.2;l.color=c;o=bpy.data.objects.new(n,l);o.location=p;sc.collection.objects.link(o);d=np.array([0,0,1.1])-np.array(p);import mathutils;o.rotation_euler=mathutils.Vector(d).to_track_quat('-Z','Y').to_euler()
    return sc
def cam(sc,p,t,lens=60):
    import mathutils;c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);o.location=p;o.rotation_euler=mathutils.Vector(np.array(t)-np.array(p)).to_track_quat('-Z','Y').to_euler();sc.camera=o
def tmat(n,tex,nor=None,rough=.7,alpha=False,sss=0,tint=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(tex);src=i.outputs[0]
    if tint: x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(src,x.inputs[6]);x.inputs[7].default_value=(*tint,1);src=x.outputs[2]
    L.new(src,b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.3
    if alpha: L.new(i.outputs[1],b.inputs['Alpha'])
    if nor: j=N.new('ShaderNodeTexImage');j.image=bpy.data.images.load(nor);j.image.colorspace_settings.name='Non-Color';q=N.new('ShaderNodeNormalMap');L.new(j.outputs[0],q.inputs[1]);L.new(q.outputs[0],b.inputs['Normal'])
    return m
def mesh(n,p,mat,sub=0):
    me=bpy.data.meshes.new(n);me.from_pydata([(a[0],-a[2],a[1]) for a in p['P']],[],p['F']);u=me.uv_layers.new(name='UV');k=0
    lu=np.array([p['U'][i] for f in p['F'] for i in f],np.float32).ravel();u.data.foreach_set('uv',lu);[setattr(q,'use_smooth',True) for q in me.polygons];o=bpy.data.objects.new(n,me);me.materials.append(mat);bpy.context.scene.collection.objects.link(o);return o
if __name__=='__main__':
    sc=scene(1000,900,20)
    for i,(suit,x,skin) in enumerate([('male_casualsuit05',-1.05,'young_asian_male/young_lightskinned_male_diffuse3.png'),('male_casualsuit01',-.35,'middleage_asian_male/middleage_lightskinned_male_diffuse2.png'),('male_worksuit01',.35,'old_asian_male/old_lightskinned_male_diffuse2.png'),('male_elegantsuit01',1.05,'young_asian_male/young_lightskinned_male_diffuse3.png')]):
        p=Person({'asian-male-young':.8,'caucasian-male-young':.2,'universal-male-young-averagemuscle-averageweight':1.},H=1.76)
        cs=[Clo(A+f'clothes/{suit}/{suit}.mhclo'),Clo(A+'clothes/shoes01/shoes01.mhclo'),Clo(A+'hair/short02/short02.mhclo'),Clo(A+'eyebrows/eyebrow001/eyebrow001.mhclo'),Clo(A+'eyes/high-poly/high-poly.mhclo')]
        dl=set().union(*[c.dl for c in cs]);bf=[(f,u) for f,u,g in zip(F,FU,FG) if g=='body' and not all(j in dl for j in f)]
        bod=part(p.Pose,p.W,UV,[a for a,_ in bf],[b for _,b in bf]);o=mesh('b',bod,tmat('skin',A+'skins/'+skin,rough=.5));o.location.x=x
        for c in cs:
            Q,W=p.clo(c);t=c.tex.get('diffuseTexture') or A+'eyes/materials/brown_eye.png';o=mesh('c',part(Q,W,c.UV,c.F,c.FU),tmat('c',t,c.tex.get('normalmapTexture'),alpha='hair' in c.obj or 'brow' in c.obj or 'eyes' in c.obj,rough=.15 if 'eyes' in c.obj else .8));o.location.x=x
    cam(sc,(0,-5.2,1.15),(0,0,.90),62);sc.render.filepath='/tmp/mh/r1.png';bpy.ops.render.render(write_still=True)
