"""Фасады ЖК: модули 12.8 x 6.4 м (два этажа) и первые этажи 12.8 x 4.2 м из настоящей геометрии, рендер в текстуру (цвет + маска стекла)"""
import bpy,math,random,sys,numpy as np,os
OUT='/home/claude/ayaz3/build/fac/';W=12.8;RX=1024
sc=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.film_transparent=False;sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='PNG';sc.render.threads_mode='AUTO'
M={}
def mat(n,c,r=.8,tex=None,glass=0):
    k=(n,c)
    if k in M: return M[k]
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=r;b.inputs['Base Color'].default_value=(*c,1);b.inputs['Specular IOR Level'].default_value=0
    if tex:
        co=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');L.new(co.outputs['Object'],mp.inputs[0]);mp.inputs['Rotation'].default_value=(math.pi/2,0,0)
        if tex[0]=='brick':
            t=N.new('ShaderNodeTexBrick');_,c2,mo,bw,bh=tex;t.inputs['Color1'].default_value=(*c,1);t.inputs['Color2'].default_value=(*c2,1);t.inputs['Mortar'].default_value=(*mo,1);t.inputs['Scale'].default_value=1;t.inputs['Brick Width'].default_value=bw;t.inputs['Row Height'].default_value=bh;t.inputs['Mortar Size'].default_value=.007 if bw<.5 else .012;L.new(mp.outputs[0],t.inputs['Vector']);o=t.outputs['Color']
        else:
            o=None
        nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.2;nz.inputs['Detail'].default_value=6;mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
        L.new(co.outputs['Object'],nz.inputs['Vector']);rp=N.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(.78,.77,.75,1);rp.color_ramp.elements[1].color=(1.08,1.08,1.08,1);rp.color_ramp.elements[0].position=.3;rp.color_ramp.elements[1].position=.7;L.new(nz.outputs['Fac'] if 'Fac' in nz.outputs else nz.outputs[0],rp.inputs[0])
        if o: L.new(o,mx.inputs[6])
        else: mx.inputs[6].default_value=(*c,1)
        L.new(rp.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color'])
    m['glass']=glass;M[k]=m;return m
OB=[]
def box(x0,x1,z0,z1,d0,d1,m):
    """d — вылет к зрителю: d1>d0"""
    for s in(-W,0,W):
        if x1+s<-3 or x0+s>W+3: continue
        me=bpy.data.meshes.new('b');v=[(x+s,-d,z) for x in(x0,x1) for d in(d0,d1) for z in(z0,z1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('b',me);me.materials.append(m);sc.collection.objects.link(o);OB.append(o)
def poly(pts,d,m):
    for s in(-W,0,W):
        me=bpy.data.meshes.new('p');me.from_pydata([(x+s,-d,z) for x,z in pts],[],[tuple(range(len(pts)))]);o=bpy.data.objects.new('p',me);me.materials.append(m);sc.collection.objects.link(o);OB.append(o)
FT={}
def text(s,x,z,h,d,m,font='fira900'):
    for q in(-W,0,W):
        c=bpy.data.curves.new('t','FONT');c.body=s;c.size=h*1.35;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.02;FT.setdefault(font,None);FT[font]=FT[font] or bpy.data.fonts.load(f'/home/claude/ayaz3/fonts/{font}.ttf');c.font=FT[font];o=bpy.data.objects.new('t',c);o.location=(x+q,-d,z);o.rotation_euler=(math.pi/2,0,0);c.materials.append(m);sc.collection.objects.link(o);OB.append(o)
R=random.Random(4)
SNOW=mat('snow',(.80,.82,.86));DK=mat('dark',(.012,.012,.014));WF=mat('wframe',(.74,.75,.75));BF=mat('bframe',(.16,.10,.065));GF=mat('gframe',(.10,.11,.12));AL=mat('alu',(.42,.44,.46));RU=mat('rust',(.22,.11,.06),tex=('n',));PLY=mat('ply',(.34,.25,.15),tex=('n',));AC=mat('ac',(.62,.63,.62))
GL=[mat('gl%d'%i,c,glass=1) for i,c in enumerate([(.045,.060,.075),(.030,.042,.055),(.065,.080,.090)])]
def glass(x0,x1,z0,z1,d,tint=None,brk=None):
    """стекло, за ним шторы; иногда разбито или забито фанерой"""
    r=R.random() if brk is None else brk;g=mat('gt',tint,glass=1) if tint else R.choice(GL);w=x1-x0;h=z1-z0
    if r<.10:
        box(x0,x1,z0,z1,d-.02,d,DK);c=[(x0,z0),(x0+w*.3,z0),(x0+w*.18,z0+h*.3),(x0,z0+h*.5)];poly(c,d+.01,g);poly([(x1,z1),(x1-w*.45,z1),(x1-w*.2,z1-h*.22),(x1,z1-h*.55)],d+.01,g);return
    if r<.17 and w>.5:
        box(x0,x1,z0,z1,d-.02,d,DK);z=z0
        while z<z1-.1: b=min(.24+R.random()*.1,z1-z);box(x0-.05,x1+.05,z,z+b-.03,d+.01,d+.04,PLY);z+=b+(.0 if R.random()<.8 else .2)
        return
    box(x0,x1,z0,z1,d-.02,d,g)
    if r<.62:
        c=mat('cur%d'%(R.random()*4),R.choice([(.24,.24,.23),(.20,.17,.13),(.13,.16,.19),(.26,.22,.17)]),glass=1);k=.18+R.random()*.35
        if R.random()<.6: box(x0,x0+w*k,z0,z1,d,d+.004,c);box(x1-w*k*.7,x1,z0,z1,d,d+.004,c)
        else: box(x0,x1,z1-h*(.3+.5*R.random()),z1,d,d+.004,c)
def win(x,z,w,h,m=WF,rec=.16,n=2,sill=True,trim=None,tint=None,ac=False):
    """окно в проёме глубиной rec: рама, импост, отлив со снегом"""
    f=.065;box(x,x+w,z,z+h,-rec-.05,-rec,DK)
    for a,b,c,d in((x,x+f,z,z+h),(x+w-f,x+w,z,z+h),(x,x+w,z,z+f),(x,x+w,z+h-f,z+h)): box(a,b,c,d,-rec,-rec+.06,m)
    xs=np.linspace(x+f,x+w-f,n+1)
    for i in range(n):
        glass(xs[i],xs[i+1],z+f,z+h-f,-rec+.01,tint)
        if i: box(xs[i]-.035,xs[i]+.035,z,z+h,-rec,-rec+.06,m)
    if sill: box(x-.06,x+w+.06,z-.05,z,-rec,.09,AL);box(x-.04,x+w+.04,z,z+.035+R.random()*.05,-rec+.06,.08,SNOW)
    if trim:
        for a,b,c,d in((x-.16,x,z-.12,z+h+.2),(x+w,x+w+.16,z-.12,z+h+.2),(x-.22,x+w+.22,z+h,z+h+.24)): box(a,b,c,d,0,.07,trim)
    if ac: box(x+w*.2,x+w*.2+.85,z-.78,z-.2,.02,.34,AC);box(x+w*.2+.12,x+w*.2+.6,z-.7,z-.28,.34,.345,DK);box(x+w*.2,x+w*.2+.85,z-.2,z-.13,.02,.34,SNOW)
class Wall:
    """стена с проёмами: полосы между отверстиями"""
    def __init__(s,m,H): s.m=m;s.H=H;s.o=[]
    def hole(s,x,z,w,h): s.o.append((x,z,w,h))
    def done(s,mats=None):
        zs=sorted({0,s.H,*[a for o in s.o for a in(o[1],o[1]+o[3])]})
        for a,b in zip(zs,zs[1:]):
            c=(a+b)/2;L=sorted((o[0],o[0]+o[2]) for o in s.o if o[1]<c<o[1]+o[3]);x=0
            for p,q in L+[(W,W)]:
                if p>x+1e-4: s.strip(x,p,a,b,mats)
                x=max(x,q)
    def strip(s,x0,x1,z0,z1,mats):
        if not mats: box(x0,x1,z0,z1,-.4,0,s.m);return
        for a,b,m in mats:
            p,q=max(a,x0),min(b,x1)
            if q>p+1e-4: box(p,q,z0,z1,-.4,0,m)
def logg(x,w,z,H,m,fr,gl,rail=.95,n=4,out=.55,cap=None):
    """застеклённая лоджия-эркер на этаж"""
    box(x,x+w,z,z+rail,0,out,m);box(x-.04,x+w+.04,z+rail-.03,z+rail+.03,0,out+.05,fr);box(x-.05,x+w+.05,z+H-.24,z+H,0,out+.03,cap or m);xs=np.linspace(x,x+w,n+1);box(x,x+w,z+rail,z+H-.24,0,.05,DK)
    for i in range(n+1): box(xs[i]-.04,xs[i]+.04,z+rail,z+H-.24,0,out,fr)
    for i in range(n): glass(xs[i]+.04,xs[i+1]-.04,z+rail+.03,z+H-.24,out-.05,gl)
    box(x,x+w,z+H-.24-.32,z+H-.24-.27,out-.06,out-.01,fr);box(x-.03,x+w+.03,z+rail+.03,z+rail+.06,out-.02,out+.05,SNOW)
def balc(x,w,z,H,slab,rail,fr=WF):
    """открытый балкон с решёткой"""
    box(x,x+w,z-.16,z,0,1.0,slab);box(x,x+w,z,z+.05,.1,1.0,SNOW);box(x,x+w,z+1.02,z+1.08,.94,1.0,rail)
    k=int(w/.13)
    for i in range(k+1): a=x+i*w/k;box(a-.012,a+.012,z,z+1.04,.96,.98,rail)
F=3.2
def t_nur():      # кремовая штукатурка, пилястры, наличники, застеклённые эркеры
    a=mat('st',(.62,.53,.39),tex=('n',));b=mat('st2',(.76,.71,.60),tex=('n',));q=mat('st3',(.44,.34,.24),tex=('n',));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F
        for x in(.9,10.3): w.hole(x,z+.85,1.6,1.65);win(x,z+.85,1.6,1.65,trim=b,ac=f==1 and x<2)
        w.hole(6.9,z+.85,1.5,1.65);win(6.9,z+.85,1.5,1.65,trim=b,n=2)
        logg(3.35,2.7,z,F,b,BF,(.05,.055,.05),n=4)
        box(0,W,z-.09,z+.09,0,.08,b)
    w.done();[box(x,x+.42,0,2*F,0,.14,b) for x in(.12,2.75,6.25,9.15,12.2)]
    box(6.9,8.4,.45,.75,0,.03,q);box(6.9,8.4,F+.45,F+.75,0,.03,q)
def t_high():     # Highvill: белые и бежевые полосы, сплошные лоджии с голубым стеклом
    a=mat('hw',(.72,.72,.69),tex=('n',));b=mat('hb',(.50,.42,.32),tex=('n',));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F
        w.hole(.7,z+.8,2.0,1.7);win(.7,z+.8,2.0,1.7,n=2,ac=f==0);w.hole(8.9,z+.8,2.0,1.7);win(8.9,z+.8,2.0,1.7,n=2,ac=f==1);w.hole(11.55,z+1.0,.8,1.3);win(11.55,z+1.,.8,1.3,n=1)
        logg(3.3,5.0,z,F,a,WF,(.075,.115,.15),rail=.9,n=7,out=.42,cap=b)
    w.done([(0,2.95,a),(2.95,3.3,b),(3.3,8.35,a),(8.35,8.65,b),(8.65,W,a)]);box(0,W,F-.06,F+.06,0,.02,b)
def t_clk():      # комфорт-класс: клинкер двух тонов, большие окна, корзины кондиционеров
    a=mat('ck',(.105,.066,.050),tex=('brick',(.155,.090,.062),(.20,.19,.18),.25,.075));b=mat('ck2',(.60,.57,.52),tex=('brick',(.70,.68,.63),(.42,.41,.40),.25,.075));g=mat('grl',(.055,.056,.06));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F;s=.0 if f else .35
        w.hole(.8,z+.55,1.9,2.05);win(.8,z+.55,1.9,2.05,GF,n=2);w.hole(4.2+s,z+.55,1.5,2.05);win(4.2+s,z+.55,1.5,2.05,GF,n=2);w.hole(10.6,z+.55,1.4,2.05);win(10.6,z+.55,1.4,2.05,GF,n=1)
        w.hole(7.,z+.12,2.5,2.6);win(7.,z+.12,2.5,2.6,GF,n=3,sill=False,rec=.3)
        box(7.,9.5,z+1.02,z+1.08,.02,.06,GF);[box(7.+i*.125-.01,7.+i*.125+.01,z+.1,z+1.05,.03,.05,GF) for i in range(21)]
        box(2.95,3.75,z+.5,z+1.35,0,.42,g);[box(2.97,3.73,z+.54+i*.1,z+.58+i*.1,.42,.43,AL) for i in range(8)];box(2.95,3.75,z+1.35,z+1.42,0,.42,SNOW)
    w.done([(0,6.6,a),(6.6,9.9,b),(9.9,W,a)]);[box(0,W,k*F-.07,k*F+.07,0,.03,mat('bnd',(.33,.32,.31))) for k in(0,1,2)]
def t_pan():      # фиброцемент: белый и графит с терракотовым акцентом, французские балконы
    J=(.30,.30,.30);a=mat('fw',(.70,.70,.68),tex=('brick',(.74,.74,.72),J,1.2,.8));b=mat('fg',(.17,.18,.19),tex=('brick',(.20,.21,.22),(.08,.08,.08),1.2,.8));c=mat('fo',(.48,.17,.05),tex=('brick',(.52,.19,.06),(.2,.08,.03),.6,.8));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F
        for x in(.6,5.3): w.hole(x,z+.12,1.7,2.55);win(x,z+.12,1.7,2.55,GF,n=2,sill=False,rec=.22);box(x-.05,x+1.75,z+1.0,z+1.06,.02,.07,GF);[box(x+i*.13,x+i*.13+.018,z+.08,z+1.03,.03,.05,GF) for i in range(14)]
        w.hole(3.0,z+.75,1.4,1.8);win(3.0,z+.75,1.4,1.8,GF,n=1,ac=f==0);logg(8.1,3.3,z,F,b,GF,(.05,.065,.07),rail=1.0,n=4,out=.5)
    w.done([(0,2.6,a),(2.6,4.7,c),(4.7,7.4,a),(7.4,11.9,b),(11.9,W,a)])
def t_old():      # панельный дом: швы плит, лоджии застеклены кто как
    a=mat('pn',(.50,.49,.46),tex=('n',));b=mat('pn2',(.36,.37,.37),tex=('n',));s=mat('seam',(.15,.15,.15));w=Wall(a,2*F);K=[(WF,None),(BF,(.05,.05,.045)),(AL,None),(WF,(.07,.10,.12))]
    for f in(0,1):
        z=f*F
        for x,wd in((.8,1.5),(7.2,1.5),(10.6,1.1)): w.hole(x,z+.85,wd,1.5);win(x,z+.85,wd,1.5,[WF,BF,WF][(f+int(x))%3],n=2)
        for i,x in enumerate((3.1,)): q=K[(f*2+i)%4];logg(x,3.1,z,F,mat('ln%d'%f,[(.30,.36,.38),(.42,.33,.26)][f],tex=('n',)),q[0],q[1],n=5 if f else 4,out=.7,cap=b)
        box(9.0,9.7,z+1.2,z+1.65,0,.2,AC)
    w.done();[box(0,W,k*F-.02,k*F+.02,0,.004,s) for k in(0,1,2)];[box(x-.02,x+.02,0,2*F,0,.004,s) for x in(0,3.0,6.4,9.8)]
def t_blu():      # белые стены, столбцы бирюзового стекла
    a=mat('lw',(.74,.75,.75),tex=('n',));w=Wall(a,2*F);t=(.045,.17,.19)
    for f in(0,1):
        z=f*F;w.hole(.5,z+.7,1.7,1.85);win(.5,z+.7,1.7,1.85,tint=(.05,.10,.12),ac=f==1);w.hole(6.9,z+.7,1.5,1.85);win(6.9,z+.7,1.5,1.85,tint=(.05,.10,.12))
        for x,wd in((2.7,3.6),(9.0,3.2)):
            box(x,x+wd,z,z+F,0,.3,DK);n=4;xs=np.linspace(x,x+wd,n+1);[box(p-.03,p+.03,z,z+F,.3,.37,WF) for p in xs];box(x,x+wd,z-.09,z+.09,.3,.38,a);box(x,x+wd,z+1.02,z+1.08,.3,.36,WF)
            for i in range(n): box(xs[i],xs[i+1],z+.09,z+1.02,.31,.33,mat('spn',(.035,.12,.135),glass=1));glass(xs[i]+.03,xs[i+1]-.03,z+1.08,z+F-.09,.33,t)
    w.done()
def t_trav():     # элитный: травертин, бронзовое стекло, кованые балконы
    a=mat('tr',(.60,.50,.37),tex=('brick',(.66,.56,.43),(.36,.30,.22),.9,.45));b=mat('tr2',(.36,.26,.17),tex=('brick',(.40,.30,.20),(.2,.15,.1),.9,.45));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F
        for x in(1.0,3.4,8.6,10.9): w.hole(x,z+.6,1.15,2.05);win(x,z+.6,1.15,2.05,BF,n=1 if x in(3.4,8.6) else 2,rec=.25,tint=(.06,.045,.03))
        w.hole(5.6,z+.1,1.9,2.6);win(5.6,z+.1,1.9,2.6,BF,n=2,sill=False,rec=.25,tint=(.06,.045,.03));balc(5.2,2.7,z+.06,F,mat('bs',(.55,.48,.38)),mat('kov',(.02,.02,.02)))
    w.done();box(0,W,F-.12,F+.1,0,.12,b);box(0,W,-.1,.1,0,.12,b);[box(x,x+.3,0,2*F,0,.09,a) for x in(.2,4.9,7.95,12.3)]
def t_red():      # терракотовый кирпич с белыми поясами
    a=mat('rb',(.30,.115,.065),tex=('brick',(.36,.15,.085),(.36,.34,.32),.25,.085));b=mat('rw',(.66,.63,.57),tex=('n',));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F
        for x,wd in((.7,1.6),(6.6,1.6),(11.2,.9)): w.hole(x,z+.8,wd,1.65);win(x,z+.8,wd,1.65,trim=b,n=2 if wd>1 else 1,ac=f==0 and x<1)
        logg(3.0,2.9,z,F,b,WF,(.06,.075,.085),n=4,out=.6);w.hole(8.95,z+.5,1.7,2.1);win(8.95,z+.5,1.7,2.1,n=2)
    w.done();box(0,W,F-.1,F+.08,0,.05,b);box(0,W,-.1,.08,0,.05,b)
# ——— модули по фотографиям домов Астаны ———
def pan(x0,x1,z0,z1,m,d=.03): box(x0,x1,z0,z1,-.02,d,m)
def t_shy():      # охра и терракота: лоджии на три створки, балконы с решёткой в нише
    a=mat('sy',(.76,.47,.12),tex=('n',));b=mat('st',(.58,.150,.045),tex=('n',));w=Wall(a,2*F);r=mat('syr',(.62,.60,.55))
    for f in(0,1):
        z=f*F
        for x,wd in((2.75,1.05),(4.35,1.25)): w.hole(x,z+.85,wd,1.6);win(x,z+.85,wd,1.6,n=2)
        w.hole(.55,z+.1,1.5,2.35);win(.55,z+.1,1.5,2.35,n=2,sill=False);balc(.2,2.2,z+.06,F,b,r)
        w.hole(6.7,z+.75,2.5,1.75);win(6.7,z+.75,2.5,1.75,n=3);w.hole(10.35,z+.8,1.65,1.65);win(10.35,z+.8,1.65,1.65,n=2,ac=f==0)
    w.done([(0,6.0,b),(6.0,W,a)])
def t_tul():      # белые кассеты, тёмные ленты полукруглых балконов
    a=mat('ta',(.80,.80,.78),tex=('brick',(.83,.83,.81),(.42,.42,.42),.8,.4));k=mat('tk',(.050,.030,.026));w=Wall(a,2*F);t=(.055,.040,.038)
    for f in(0,1):
        z=f*F
        for x in(4.35,5.75,10.9): w.hole(x,z+.85,.95,1.6);win(x,z+.85,.95,1.6,n=1,ac=x>5 and f==0)
        for x0,x1 in((.45,3.55),(7.2,10.2)):
            box(x0,x1,z,z+.95,0,.62,a);box(x0+.1,x1-.1,z+.95,z+2.55,0,.50,k);xs=np.linspace(x0+.12,x1-.12,6)
            for i in range(5): glass(xs[i]+.04,xs[i+1]-.04,z+1.0,z+2.5,.52,t);box(xs[i]-.03,xs[i]+.03,z+.95,z+2.55,.5,.56,BF)
            box(x0,x1,z+2.55,z+F,0,.62,a);box(x0,x1,z+.95,z+1.0,.5,.66,SNOW)
    w.done()
def t_grd():      # кремовые панели и сплошные столбы лоджий с частой белой рамой
    a=mat('gda',(.70,.68,.61),tex=('brick',(.74,.72,.65),(.40,.39,.36),1.1,.55));p=mat('gdp',(.30,.34,.34),glass=1);w=Wall(a,2*F)
    for f in(0,1):
        z=f*F
        for x in(4.7,6.3,7.6): w.hole(x,z+.85,.95,1.65);win(x,z+.85,.95,1.65,n=1,ac=x>7)
        for x0,x1,n in((.2,4.1,8),(9.1,12.6,7)):
            box(x0,x1,z,z+F,0,.42,DK);xs=np.linspace(x0,x1,n+1);[box(q-.045,q+.045,z,z+F,.42,.52,WF) for q in xs]
            for y in(0,.95,1.05,2.35,F-.12): box(x0,x1,z+y-.04,z+y+.05,.42,.52,WF)
            for i in range(n): box(xs[i],xs[i+1],z+.05,z+.93,.43,.45,p if (i+f)%3 else mat('gdw',(.55,.56,.55)));glass(xs[i]+.05,xs[i+1]-.05,z+1.1,z+2.3,.44);glass(xs[i]+.05,xs[i+1]-.05,z+2.42,z+F-.16,.44)
    w.done()
def t_cas():      # матовые панели вразбежку (цвет даёт дом), чёрные окна с выступами
    a=mat('csa',(.74,.74,.73),tex=('brick',(.62,.62,.62),(.34,.34,.34),1.9,.42));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F
        for x,ww in((.7,1.5),(4.0,1.0),(6.6,1.5),(9.9,1.5)): w.hole(x,z+.75,ww,1.8);win(x,z+.75,ww,1.8,GF,rec=.24,n=2 if ww>1.2 else 1,trim=mat('cst',(.10,.10,.10)) if x>9 or x<1 else None)
    w.done();r=random.Random(9)
    for _ in range(34): x=r.uniform(0,12);z=round(r.uniform(0,2*F-.5)/.42)*.42;box(x,x+r.uniform(.8,2.2),z,z+.2,0,.07,mat('csd',(.50,.50,.50)))
def t_rom():      # белый камень, синие окна парами
    a=mat('rma',(.78,.77,.74),tex=('brick',(.81,.80,.77),(.55,.54,.52),1.0,.5));w=Wall(a,2*F);t=(.035,.085,.13)
    for f in(0,1):
        for i in range(8): x=.35+i*1.6;w.hole(x,f*F+.75,.92,1.85);win(x,f*F+.75,.92,1.85,GF,rec=.2,n=1,tint=t)
    w.done();[box(x,x+.34,0,2*F,0,.14,a) for x in(-.17,3.05,6.25,9.45)];box(0,W,-.12,.14,0,.18,a);box(0,W,2*F-.12,2*F+.14,0,.18,a)
def t_grq():      # светлые каменные рамы, голубые ленты окон с разбивкой
    a=mat('gqa',(.72,.70,.65),tex=('brick',(.75,.73,.68),(.46,.45,.42),1.4,.7));b=mat('gqb',(.22,.36,.46),glass=1);w=Wall(a,2*F);t=(.09,.16,.21)
    for f in(0,1):
        z=f*F
        for x0,x1,n in((.55,5.85,5),(6.95,12.25,5)):
            w.hole(x0,z+.05,x1-x0,F-.35);box(x0,x1,z+.05,z+F-.3,-.3,-.24,DK);xs=np.linspace(x0,x1,n+1)
            for i in range(n):
                box(xs[i]+.03,xs[i+1]-.03,z+.08,z+.78,-.24,-.18,b if (i*2+f)%5 else a);glass(xs[i]+.05,xs[i+1]-.05,z+.84,z+F-.38,-.2,t);box(xs[i]-.035,xs[i]+.035,z+.05,z+F-.3,-.24,-.1,GF)
            box(x0,x1,z+.78,z+.84,-.24,-.08,WF)
    w.done()
def t_bjr():      # кремовый камень с каннелюрами, тёмные столбы окон, кирпичные пилястры
    a=mat('bja',(.66,.62,.52),tex=('n',));k=mat('bjk',(.075,.060,.052));b=mat('bjb',(.42,.13,.055),tex=('brick',(.36,.10,.045),(.20,.15,.12),.28,.08));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F
        for x,ww in((.55,1.5),(3.35,1.35),(5.15,1.35),(7.9,1.5)): w.hole(x,z,ww,F);box(x,x+ww,z,z+F,-.34,-.2,k);win(x+.05,z+.75,ww-.1,2.2,GF,rec=.2,n=2,sill=False);box(x,x+ww,z+.55,z+.75,-.2,-.08,k)
        for x in(.45,7.8): box(x,x+1.7,z+.02,z+.12,0,.55,k);box(x,x+1.7,z+.92,z+.97,.48,.55,DK);[box(x+j*.15,x+j*.15+.03,z+.1,z+.95,.50,.53,DK) for j in range(12)]
        w.hole(10.1,z+.5,1.0,2.3);win(10.1,z+.5,1.0,2.3,GF,rec=.2,n=1,sill=False)
    w.done();[box(x+j*.17,x+j*.17+.08,0,2*F,0,.09,a) for x in(2.25,4.78,6.75) for j in range(6 if x!=4.78 else 2)];box(11.45,12.75,0,2*F,0,.22,b);box(9.7,9.95,0,2*F,0,.16,k);box(11.2,11.45,0,2*F,0,.16,k)
def t_hvr():      # белые вертикали, красно-бурые рёбра, тёмное стекло
    a=mat('hra',(.80,.80,.79),tex=('n',));b=mat('hrb',(.36,.075,.045),tex=('n',));k=mat('hrk',(.040,.042,.050));w=Wall(k,2*F)
    for f in(0,1):
        z=f*F
        for i in range(8): x=.3+i*1.6;w.hole(x,z+.5,1.0,2.3);win(x,z+.5,1.0,2.3,GF,rec=.14,n=1 if i%2 else 2,sill=False);box(x,x+1.0,z+.5,z+.54,-.12,.02,SNOW)
        for x in(3.4,9.8): box(x,x+1.2,z,z+.1,0,.4,k);box(x,x+1.2,z+.95,z+1.0,.34,.4,DK)
    w.done()
    for i in range(8): x=1.42+i*1.6;box(x,x+.34,0,2*F,0,.24,b if i%2 else a);box(x+.36,x+.46,0,2*F,0,.14,a if i%2 else b)
def t_gld():      # тёмное стекло с тонкими золотыми рёбрами
    k=mat('gdk',(.03,.035,.04));g=mat('gdg',(.62,.46,.18),r=.4);w=Wall(k,2*F);w.done()
    for f in(0,1):
        z=f*F
        for i in range(8): x=i*1.6;glass(x+.05,x+1.55,z+.72,z+F-.05,.03,(.045,.065,.08),brk=.9 if R.random()<.75 else .05);box(x+.05,x+1.55,z+.05,z+.66,.02,.04,mat('gds',(.055,.065,.075),glass=1));box(x+.05,x+1.55,z+.66,z+.72,.02,.07,GF)
    [box(i*.8-.05,i*.8+.05,0,2*F,.04,.40,g) for i in range(17)]
def t_vgl():      # Времена года, высотки: белая сетка, тёмное зеленоватое стекло, салатовая полоса
    a=mat('va',(.78,.79,.78),tex=('n',));g=mat('vg',(.24,.40,.05),tex=('n',));k=mat('vk',(.055,.065,.06));w=Wall(a,2*F);t=(.035,.065,.055)
    for f in(0,1):
        z=f*F
        for i,x in enumerate((.35,2.0,5.0,6.65,8.3,9.95)):
            w.hole(x,z+.18,1.3,2.84);box(x,x+1.3,z+.18,z+.85,-.2,-.12,k);win(x,z+.85,1.3,2.17,GF,rec=.2,n=2 if i%2 else 1,sill=False,tint=t);box(x,x+1.3,z+.85,z+.9,-.14,-.05,SNOW)
    w.done([(0,3.75,a),(3.75,4.6,g),(4.6,W,a)]);[box(x-.1,x+.12,0,2*F,0,.16,a) for x in(.1,1.8,3.55,4.8,6.45,8.1,9.75,11.45,12.55)]
def t_vgv():      # Времена года, Весна: белая стена, мелкие окна, лоджии с зелёным стеклом
    a=mat('wa',(.78,.77,.74),tex=('n',));w=Wall(a,2*F);t=(.040,.115,.065)
    for f in(0,1):
        z=f*F
        for x in(.55,5.35,6.9,11.2): w.hole(x,z+.85,1.05,1.6);win(x,z+.85,1.05,1.6,n=1,ac=f==1 and x<1)
        for x in(2.2,8.5):
            box(x,x+2.3,z,z+F,0,.3,DK);xs=np.linspace(x,x+2.3,4);[box(q-.04,q+.04,z,z+F,.3,.38,WF) for q in xs];box(x,x+2.3,z-.1,z+.1,.3,.4,WF);box(x,x+2.3,z+1.,z+1.06,.3,.37,WF)
            for i in range(3): box(xs[i],xs[i+1],z+.1,z+1.,.31,.33,mat('vsp',(.035,.13,.06),glass=1));glass(xs[i]+.04,xs[i+1]-.04,z+1.06,z+F-.1,.33,t)
    w.done()
def t_cro():      # Crocus City: кремовые простенки, тёмные вертикали окон, мятные балкончики
    a=mat('ca',(.74,.68,.55),tex=('brick',(.77,.71,.58),(.48,.44,.36),1.2,1.6));k=mat('ck_',(.085,.09,.095));b=mat('cb',(.20,.14,.09),tex=('n',));mi=mat('cm',(.10,.42,.36));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F
        for i,x in enumerate((.5,2.75,5.0,7.5,9.75)):
            w.hole(x,z,1.35,F);box(x,x+1.35,z,z+F,-.3,-.18,b if i==2 else k);win(x+.06,z+.72,1.23,1.95,GF,rec=.17,n=2,sill=True)
        for x in(2.62,9.62): box(x,x+1.6,z+.02,z+.12,0,.5,mi);box(x,x+1.6,z+.98,z+1.04,.44,.5,mi);[box(x+j*.16,x+j*.16+.03,z+.12,z+1.0,.46,.49,mi) for j in range(11)]
    w.done();[box(x,x+.2,0,2*F,0,.1,a) for x in(.1,4.45,7.05,12.3)]
def t_gvw():      # Garden View: светлый и шоколадный кирпич, рамы в два этажа, большие окна
    a=mat('ga',(.55,.49,.38),tex=('brick',(.62,.56,.44),(.36,.33,.27),.25,.075));b=mat('gb',(.075,.050,.040),tex=('brick',(.10,.066,.052),(.05,.04,.035),.25,.075));w=Wall(b,2*F);n=6;u=W/n
    for f in(0,1):
        for i in range(n): x=i*u+.42;w.hole(x,f*F+.45,u-.6,2.35);win(x,f*F+.45,u-.6,2.35,GF,rec=.22,n=2 if i%2 else 1,sill=False);box(x,x+u-.6,f*F+.45,f*F+.5,-.2,0,SNOW)
    w.done();[box(i*u-.24,i*u+.30,0,2*F,0,.26,a) for i in range(n+1)];box(0,W,-.22,.24,0,.24,a);box(0,W,2*F-.22,2*F+.24,0,.24,a);[box(i*u+.3,(i+1)*u-.24,F-.32,F+.40,0,.05,b) for i in range(n)]
def t_buq():      # Buqar Jyrau: белые кассеты, окна вразбежку, тёмные коробки лоджий
    a=mat('ba',(.76,.76,.74),tex=('brick',(.79,.79,.77),(.45,.45,.45),1.6,1.6));k=mat('bk',(.060,.065,.075));w=Wall(a,2*F)
    for f in(0,1):
        z=f*F;d=.8 if f else 0
        for x in(.7+d,3.9-d*.4,8.6+d*.6,11.2): w.hole(x,z+.6,1.15,2.0);win(x,z+.6,1.15,2.0,GF,rec=.2,n=1,sill=True)
        x=5.5+d;box(x,x+2.3,z+.1,z+3.0,0,.42,k);xs=np.linspace(x+.1,x+2.2,4);[glass(xs[i]+.03,xs[i+1]-.03,z+1.0,z+2.85,.44,(.05,.065,.08)) for i in range(3)];box(x-.03,x+2.33,z+3.0,z+3.07,0,.45,SNOW)
        x=3.7-d*.4 if f else 9.9;pan(x-.9 if f else x,(x-.9 if f else x)+.8,z+.6,z+2.6,k)
    w.done()
def t_esi():      # Есиль Плаза: терракотовые рёбра во всю высоту, графит, узкие окна
    a=mat('ea',(.075,.080,.090),tex=('n',));b=mat('eb',(.50,.170,.070),tex=('brick',(.55,.19,.08),(.25,.09,.04),.6,1.6));wt=mat('ew',(.74,.74,.73),tex=('n',));w=Wall(a,2*F);n=8;u=W/n
    for f in(0,1):
        z=f*F
        for i in range(n): w.hole(i*u+.42,z+.6,u-.62,2.1);win(i*u+.42,z+.6,u-.62,2.1,GF,rec=.14,n=1,sill=True)
    w.done();[box(i*u-.17,i*u+.22,0,2*F,0,.36,wt if i%n==0 else b) for i in range(n+1)]
def t_pro():      # Promenade Expo: кремовый камень, столбы стекла, белые вставки
    a=mat('pa',(.66,.56,.40),tex=('brick',(.70,.60,.44),(.42,.36,.26),1.2,.6));wt=mat('pw',(.76,.75,.71),tex=('brick',(.79,.78,.74),(.5,.5,.48),1.2,.6));w=Wall(a,2*F);t=(.055,.095,.115)
    for f in(0,1):
        z=f*F
        for x in(5.0,6.75,8.5): w.hole(x,z+.55,1.05,2.2);win(x,z+.55,1.05,2.2,GF,rec=.2,n=1,sill=True)
        for x,wd in((.9,3.0),(10.4,1.7)):
            box(x,x+wd,z,z+F,-.1,.05,DK);n=max(2,round(wd/.95));xs=np.linspace(x,x+wd,n+1);[box(q-.035,q+.035,z,z+F,.05,.14,AL) for q in xs];box(x,x+wd,z-.08,z+.08,.05,.15,AL);box(x,x+wd,z+.95,z+1.,.05,.12,AL)
            for i in range(n): glass(xs[i]+.035,xs[i+1]-.035,z+.08,z+.95,.08,(.04,.07,.085),brk=.9);glass(xs[i]+.035,xs[i+1]-.035,z+1.,z+F-.08,.08,t)
    w.done([(0,4.6,a),(4.6,9.9,wt),(9.9,W,a)]);[box(x,x+.5,0,2*F,0,.3,a) for x in(.3,3.95,9.8,12.2)]
def t_oli():      # Олимп палас: кремовая штукатурка, белые рамы, бронзовое стекло эркеров
    a=mat('oa',(.68,.56,.36),tex=('n',));wt=mat('ow',(.79,.77,.71),tex=('n',));w=Wall(a,2*F);t=(.075,.042,.022)
    for f in(0,1):
        z=f*F
        for x in(.75,8.7): w.hole(x,z+.75,1.3,1.8);win(x,z+.75,1.3,1.8,BF,trim=wt,n=2)
        for x,wd in((3.0,2.1),(6.1,2.1),(10.6,1.7)):
            box(x,x+wd,z,z+F,0,.35,DK);n=3;xs=np.linspace(x,x+wd,n+1);[box(q-.05,q+.05,z,z+F,.35,.42,BF) for q in xs];box(x-.05,x+wd+.05,z-.2,z+.2,.3,.45,wt);box(x,x+wd,z+1.0,z+1.06,.35,.41,BF)
            for i in range(n): glass(xs[i]+.05,xs[i+1]-.05,z+.2,z+1.0,.37,(.06,.034,.018),brk=.9);glass(xs[i]+.05,xs[i+1]-.05,z+1.06,z+F-.2,.37,t)
    w.done();[box(x,x+.3,0,2*F,0,.42,wt) for x in(2.6,5.4,8.3,10.2,12.4)];box(0,W,2*F-.14,2*F+.1,0,.2,wt);box(0,W,-.14,.1,0,.2,wt)
def t_ory():      # Orynbor Towers: сизое стекло и частые белые рёбра
    k=mat('oy',(.16,.20,.25),tex=('n',));wt=mat('oyw',(.72,.74,.76));w=Wall(k,2*F);n=12;u=W/n
    for f in(0,1):
        z=f*F
        for i in range(n): w.hole(i*u+.1,z+.75,u-.2,2.2);box(i*u+.1,(i+1)*u-.1,z+.75,z+2.95,-.2,-.16,DK);glass(i*u+.1,(i+1)*u-.1,z+.75,z+2.95,-.12,(.06,.095,.135) if i%3 else (.10,.14,.18))
    w.done();[box(i*u-.05,i*u+.06,0,2*F,0,.24,wt) for i in range(n+1)];box(0,W,F-.04,F+.04,0,.03,wt)
# ——— первые этажи ———
G=4.2
def canopy(x,w,z,m,out=1.7): box(x,x+w,z,z+.16,0,out,m);box(x-.03,x+w+.03,z+.16,z+.28,0,out,SNOW)
def door(x,z,w,h,m,g=True):
    box(x,x+w,z,z+h,-.3,-.25,DK);n=2 if w>1.3 else 1;d=w/n
    for i in range(n):
        a=x+i*d;box(a+.02,a+d-.02,z,z+h,-.25,-.19,m);g and glass(a+.14,a+d-.14,z+.25,z+h-.2,-.18,brk=.3 if i else .05);box(a+(d-.12 if i==0 else .06),a+(d-.07 if i==0 else .11),z+.8,z+1.5,-.19,-.12,AL)
def steps(x,w,n=3): [box(x-.1,x+w+.1,0,.16*(n-i),0,.45+.32*i,mat('stp',(.36,.35,.34),tex=('n',))) for i in range(n)]
def lampw(x,z): box(x-.12,x+.12,z-.07,z+.07,0,.12,mat('lmp',(.8,.75,.6)))
def roller(x,w,z,h,c=(.40,.42,.43)): 
    m=mat('rol',c,tex=('n',));box(x,x+w,z,z+h,-.2,-.12,m);k=int(h/.12);[box(x,x+w,z+i*.12,z+i*.12+.075,-.12,-.105,m) for i in range(k)]
def sign(x,w,z,h,s,bg,fg,out=.16): box(x,x+w,z,z+h,0,out,mat('sg'+s,bg));text(s,x+w/2,z+h/2,h*.62,out+.02,mat('sf'+s,fg))
def bars(x,w,z,h): [box(x+i*.16-.01,x+i*.16+.01,z,z+h,.0,.03,GF) for i in range(int(w/.16)+1)];[box(x,x+w,z+h*k-.01,z+h*k+.01,0,.03,GF) for k in(.15,.5,.85)]
def g_pod(wall,base,frame,num,signs,cap,modern=False):
    """подъезд с козырьком, домофоном и номером, рядом магазин"""
    w=Wall(wall,G);w.hole(1.2,.48,2.2,2.5);steps(1.2,2.2);door(1.35,.48,1.45,2.35,frame,g=modern);box(2.85,3.4,.48,2.98,-.24,-.2,wall if not modern else GF);glass(2.92,3.33,.9,2.9,-.18)
    canopy(.8,3.0,3.05,cap);[box(a,a+.09,.48,3.05,1.5,1.6,AL) for a in(.9,3.6)] if modern else None;lampw(2.05,3.0);box(3.5,3.68,1.5,1.85,0,.05,mat('dom',(.09,.09,.10)));box(3.52,3.66,1.72,1.82,.05,.055,mat('ds',(.25,.4,.5)))
    box(.35,1.0,2.1,2.75,0,.04,mat('nb',(.05,.12,.32)));text(num,.675,2.43,.34,.05,mat('nt',(.85,.85,.85)))
    w.hole(4.6,.9,1.5,1.9);win(4.6,.9,1.5,1.9,WF);bars(4.6,1.5,.9,1.9)
    w.hole(6.7,.5,3.2,2.5);s=signs[0];sign(6.6,3.4,3.08,.72,*s);roller(6.7,1.55,.5,2.5);glass(8.3,9.85,.5,3.0,-.15,brk=.05);[box(a-.04,a+.04,.5,3.0,-.2,-.08,GF) for a in(8.3,9.1,9.86)]
    w.hole(10.5,.5,1.8,2.5);s=signs[1];sign(10.3,2.2,3.1,.6,*s);steps(10.5,1.8);door(10.6,.48,1.0,2.4,GF);glass(11.65,12.3,.6,2.9,-.15);w.done();box(0,.0+1.2,0,.5,0,.05,base);box(3.4,10.5,0,.5,0,.05,base);box(12.3,W,0,.5,0,.05,base)
    box(4.3,4.5,.3,.31,0,.1,SNOW);box(0,W,G-.16,G+.1,0,.1,base)
    for a,b in((3.7,4.4),(9.95,10.4)): box(a,b,1.1+R.random()*.4,1.9,0,.01,mat('pap%d'%int(a),(.55,.53,.46)))
def g_shop(wall,sg,fr,base):
    """сплошные витрины: часть разбита, часть за роллетами"""
    w=Wall(wall,G);x=.35
    for i,(s,bg,fg) in enumerate(sg):
        wd=3.85;w.hole(x,.35,wd,2.6);sign(x-.05,wd+.1,3.05,.78,s,bg,fg)
        if i==1: roller(x,wd,.35,2.6,(.34,.30,.25))
        else:
            box(x,x+wd,.35,2.95,-.5,-.45,DK);d=x+(.3 if i else 2.5);door(d,.35,1.05,2.35,fr)
            for a,b in((x,d),(d+1.05,x+wd)):
                n=max(1,round((b-a)/1.2));xs=np.linspace(a,b,n+1)
                for j in range(n): glass(xs[j]+.04,xs[j+1]-.04,.45,2.9,-.16,brk=.05 if (i+j)%2 else .4);box(xs[j]-.04,xs[j]+.04,.35,2.95,-.2,-.08,fr)
        x+=4.15
    w.done();box(0,W,0,.35,0,.06,base);box(0,W,G-.16,G+.1,0,.14,base);box(0,W,3.0,3.05,0,.3,AL);box(0,W,3.05,3.1,.16,.32,SNOW)
cr=lambda:mat('gst',(.40,.31,.22),tex=('brick',(.46,.36,.26),(.2,.16,.12),.8,.42));gr=lambda:mat('gra',(.13,.12,.125),tex=('brick',(.16,.15,.155),(.05,.05,.05),.9,.6));
T=[('nur',t_nur,2*F),('high',t_high,2*F),('clk',t_clk,2*F),('pan',t_pan,2*F),('old',t_old,2*F),('blu',t_blu,2*F),('trav',t_trav,2*F),('red',t_red,2*F),('shy',t_shy,2*F),('tul',t_tul,2*F),('grd',t_grd,2*F),('cas',t_cas,2*F),('rom',t_rom,2*F),('grq',t_grq,2*F),('bjr',t_bjr,2*F),('hvr',t_hvr,2*F),('gld',t_gld,2*F),('vgl',t_vgl,2*F),('vgv',t_vgv,2*F),('cro',t_cro,2*F),('gvw',t_gvw,2*F),('buq',t_buq,2*F),('esi',t_esi,2*F),('pro',t_pro,2*F),('oli',t_oli,2*F),('ory',t_ory,2*F),
 ('g0',lambda:g_pod(cr(),gr(),BF,'12',[('АЗЫҚ-ТҮЛІК',(.05,.22,.09),(.85,.85,.8)),('НАН',(.45,.09,.04),(.9,.8,.5))],mat('cp',(.30,.20,.14))),G),
 ('g1',lambda:g_pod(gr(),mat('b2',(.08,.08,.085)),GF,'7/1',[('ДӘРІХАНА 24',(.02,.25,.12),(.9,.95,.9)),('КОФЕ',(.03,.03,.03),(.85,.62,.30))],mat('cp2',(.07,.07,.075)),True),G),
 ('g2',lambda:g_shop(gr(),[('МАҒАЗИН',(.05,.12,.35),(.9,.9,.9)),('СҰЛУЛЫҚ САЛОНЫ',(.28,.05,.16),(.9,.8,.8)),('ДОНЕР',(.5,.16,.02),(.95,.85,.4))],GF,mat('b3',(.10,.10,.10))),G),
 ('g3',lambda:g_pod(mat('pg',(.42,.41,.38),tex=('n',)),mat('b4',(.20,.20,.20),tex=('n',)),RU,'3',[('ЖӨНДЕУ',(.32,.30,.10),(.05,.05,.05)),('КІЛТ',(.5,.5,.48),(.4,.05,.04))],mat('cp3',(.33,.32,.31),tex=('n',))),G)]
def world(c,s):
    w=bpy.data.worlds.get('W') or bpy.data.worlds.new('W');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*c,1);b.inputs[1].default_value=s
cam=bpy.data.cameras.new('c');cam.type='ORTHO';co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;co.rotation_euler=(math.pi/2,0,0);cam.ortho_scale=W
sun=bpy.data.lights.new('s','SUN');sun.energy=1.1;sun.angle=.5;so=bpy.data.objects.new('s',sun);so.rotation_euler=(math.radians(48),0,math.radians(-28));sc.collection.objects.link(so)
only=sys.argv[1:]
for n,f,H in T:
    if only and n not in only: continue
    for o in OB: bpy.data.objects.remove(o)
    OB.clear();R.seed(n);f();box(0,W,0,H,-.7,-.65,DK)
    if H>5:   # этажи повторяются вверх: соседи для теней
        for o in list(OB):
            for s in(-H,H): c=o.copy();c.location.z+=s;sc.collection.objects.link(c);OB.append(c)
    RY=int(RX*H/W);sc.render.resolution_x=RX;sc.render.resolution_y=RY;co.location=(W/2,-20,H/2)
    world((1,1,1),.85);sun.energy=1.1;sc.cycles.samples=40;sc.cycles.use_denoising=True;sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='16';sc.render.filepath=OUT+n+'_c.png';bpy.ops.render.render(write_still=True)
    # маска стекла
    keep=[(m,m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value[:],m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value) for m in M.values()]
    world((0,0,0),0);sun.energy=0
    for m in M.values(): b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,1,1,1);b.inputs['Emission Strength'].default_value=1. if m['glass'] else 0.
    sc.cycles.samples=8;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.render.image_settings.color_depth='8';sc.render.filepath=OUT+n+'_m.png';bpy.ops.render.render(write_still=True);sc.cycles.max_bounces=3
    for m,c,s in keep: b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=s
    print('готов',n,flush=True)
