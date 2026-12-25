import sys;ar=sys.argv[1:];sys.argv=['x'];import show,numpy as np,bpy
from show_ import scene,cam
from PIL import Image
n=ar[0];V={'flyer':[((2.2,-2.6,1.2),(0,0,0),40),((.9,-1.6,.5),(0,-.6,.05),60)]}.get(n,[((2.3,-1.5,1.05),(0,.05,.58),48),((.75,-1.75,1.25),(0,-.60,.95),60),((-2.2,.5,1.0),(0,.05,.58),48)]);sc=scene(820,640,18);show.load(n);L=[]
for e,t,f in V: cam(sc,e,t,f);sc.render.filepath='/tmp/bb.png';bpy.ops.render.render(write_still=True);L.append(Image.open('/tmp/bb.png').convert('RGB'))
A=Image.new('RGB',(820*len(L),640));[A.paste(a,(i*820,0)) for i,a in enumerate(L)];A.save('/tmp/beast.jpg',quality=88)
