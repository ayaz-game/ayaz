import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy
from show_ import scene,cam
D='/home/claude/ayaz3/build/rp/'
def load(n,x=0,suf=''):
    z=np.load(D+n+suf+'.npz',allow_pickle=True);P,T,U=z['P'],z['T'],z['U'];me=bpy.data.meshes.new(n);me.from_pydata([(a[0],-a[2],a[1]) for a in P.tolist()],[],T.tolist());u=me.uv_layers.new(name='UV');uv=U[T.ravel()].copy();uv[:,1]=1-uv[:,1];u.data.foreach_set('uv',uv.ravel().astype(np.float32));me.normals_split_custom_set_from_vertices([(a[0],-a[2],a[1]) for a in z['N'].tolist()])
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(D+n+'_c.png');L.new(i.outputs[0],b.inputs['Base Color']);gt=N.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.45;L.new(i.outputs[1],gt.inputs[0]);L.new(gt.outputs[0],b.inputs['Alpha']);b.inputs['Specular IOR Level'].default_value=.3
    j=N.new('ShaderNodeTexImage');j.image=bpy.data.images.load(D+n+'_n.png');j.image.colorspace_settings.name='Non-Color';s=N.new('ShaderNodeSeparateColor');L.new(j.outputs[0],s.inputs[0]);c=N.new('ShaderNodeCombineColor');L.new(s.outputs[0],c.inputs[0]);L.new(s.outputs[1],c.inputs[1]);c.inputs[2].default_value=1;q=N.new('ShaderNodeNormalMap');L.new(c.outputs[0],q.inputs[1]);L.new(q.outputs[0],b.inputs['Normal']);L.new(s.outputs[2],b.inputs['Roughness'])
    me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o.location.x=x;return z
if __name__=='__main__':
    ns=sys.argv[1].split(',');sc=scene(330*len(ns),760,14);H=[]
    for i,n in enumerate(ns): z=load(n,(i-(len(ns)-1)/2)*1.0);H.append(z['P'][:,1].max())
    hm=max(H);cam(sc,(0,-6.4*max(1,hm/1.8),hm*.56),(0,0,hm*.5),80 if len(ns)<4 else 60);sc.render.filepath='/tmp/r_full.png';bpy.ops.render.render(write_still=True)
    sc.render.resolution_x=460;sc.render.resolution_y=520;L=[]
    for i,n in enumerate(ns): x=(i-(len(ns)-1)/2)*1.0;q=2.6 if H[i]>2.3 else 1;cam(sc,(x+.22*q,-.95*q,H[i]-.12*q),(x,0,H[i]-.15*q),60);sc.render.filepath=f'/tmp/r_f{i}.png';bpy.ops.render.render(write_still=True);L.append(sc.render.filepath)
    from PIL import Image
    a=Image.open('/tmp/r_full.png').convert('RGB');A=Image.new('RGB',(max(a.width,460*len(ns)),a.height+520));A.paste(a,((A.width-a.width)//2,0));[A.paste(Image.open(p).convert('RGB'),(i*460,a.height)) for i,p in enumerate(L)];A.save('/tmp/r_all.jpg',quality=88)
