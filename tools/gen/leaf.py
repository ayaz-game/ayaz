# Прозрачные карточки: еловая лапа, куст, ветки
import cairocffi as ca,math,random,numpy as np,cv2
W=1024;s=ca.ImageSurface(ca.FORMAT_ARGB32,W,W);c=ca.Context(s);r=random.Random(3)
def needle(x,y,a,l,w,col): c.set_source_rgba(*col);c.set_line_width(w);c.move_to(x,y);c.line_to(x+math.cos(a)*l,y+math.sin(a)*l);c.stroke()
def spray(x,y,a,L,dep):
    n=int(L/3.2);px,py=x,y
    for i in range(n):
        t=i/n;nx=x+math.cos(a)*L*t;ny=y+math.sin(a)*L*t+ (L*.06*t*t)
        for f in(-1,1):
            g=r.uniform(.6,1.15);sn=r.random();col=(.13*g,.21*g,.17*g,1) if sn>.22 else(.62,.68,.72,1)
            needle(nx,ny,a+f*r.uniform(.55,.95),r.uniform(13,21)*(1-.45*t),2.0,col)
        px,py=nx,ny
    c.set_source_rgba(.16,.11,.08,1);c.set_line_width(3.2);c.move_to(x,y);c.line_to(px,py);c.stroke()
    if dep:
        for i in range(15):
            t=.05+i/15*.9
            for f in(-1,1): spray(x+math.cos(a)*L*t,y+math.sin(a)*L*t+L*.06*t*t,a+f*r.uniform(.62,.85),L*.46*(1-t*.74)*r.uniform(.8,1.1),0)
# верхняя половина слева: еловая лапа (растёт вправо)
spray(8,256,0,492,1)
# верхняя половина справа: берёзовые ветки (свисают)
def twig(x,y,a,L,w):
    if L<14: return
    n=6;c.set_line_width(w);g=r.uniform(.8,1.2);c.set_source_rgba(.17*g,.12*g,.10*g,1);c.move_to(x,y)
    for i in range(n): a+=r.uniform(-.16,.16)+.05*math.cos(a);x+=math.cos(a)*L/n;y+=math.sin(a)*L/n;c.line_to(x,y);
    c.stroke()
    for _ in range(3): twig(x,y,a+r.uniform(-.75,.75),L*r.uniform(.5,.78),max(1.1,w*.62))
c.save();c.rectangle(512,0,512,512);c.clip()
for i in range(7): twig(768+r.uniform(-20,20),6,1.57+r.uniform(-.8,.8),r.uniform(110,170),5)
c.restore()
# низ: стриженый куст — сплетение веток с остатками листьев
c.save();c.rectangle(0,532,1024,492);c.clip()
for i in range(420):
    x=r.uniform(-20,1044);y=1024;a=-1.57+r.uniform(-.3,.3);L=r.uniform(300,480);twig(x,y,a,L*.45,3)
for i in range(2600):
    x=r.uniform(0,1024);y=540+ (r.random()**.8)*480;g=r.uniform(.6,1.2);sn=r.random();c.set_source_rgba(*((.26*g,.17*g,.08*g,1) if sn>.3 else(.6,.64,.68,1)));c.save();c.translate(x,y);c.rotate(r.uniform(0,6.28));c.scale(1,.55);c.arc(0,0,r.uniform(5,9),0,6.3);c.fill();c.restore()
c.restore()
a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(W,W,4).copy().astype(np.float32);al=a[...,3:]/255;rgb=np.where(al>0,a[...,:3]/np.maximum(al,1e-3),0)
fill=rgb*(al>.3);w=(al>.3).astype(np.float32)
for k in(5,15,45,121):
    b=cv2.blur(fill,(k,k));q=cv2.blur(w[...,0],(k,k))[...,None];m=(w<.5)&(q>1e-3);rgb=np.where(m,b/np.maximum(q,1e-3),rgb);fill=rgb*((w>.5)|m);w=np.maximum(w,m.astype(np.float32))
out=np.dstack([rgb.clip(0,255),a[...,3:]]).astype(np.uint8);cv2.imwrite('/home/claude/ayaz3/site/t/leaf.webp',out,[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite('/tmp/leaf.jpg',(out[...,:3]*(out[...,3:]/255.)+140*(1-out[...,3:]/255.)).astype(np.uint8))
