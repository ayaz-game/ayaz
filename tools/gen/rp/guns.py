"""Оружие: револьвер, помповое ружьё, винтовка. Сетка с фасками, износ граней, воронёная сталь и орех → w/r/guns*.bin, guns_c/_n.webp
Модели свои, без марок и клейм. Оси игры: x вправо, y вверх, ствол смотрит в -z"""
import sys,os,bpy,bmesh,numpy as np,cv2,math
from mathutils import Matrix,Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stat_ import packs
W='/home/claude/ayaz3/site/w/r/';D='/home/claude/ayaz3/build/guns/';os.makedirs(D,exist_ok=True);PI=math.pi
def wipe():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
def obj(V,F,name='o'):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,v)) for v in V],[],F);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e);o.modifiers.clear();old=o.data;o.data=me;bpy.data.meshes.remove(old);return o
def rev(pr,n=24,at=(0,0,0),ax='z',cap=True):
    """тело вращения: профиль [(вдоль оси, радиус)]"""
    V=[];F=[]
    for z,r in pr:
        for i in range(n): a=i/n*2*PI;c,s=math.cos(a)*r,math.sin(a)*r;V.append({'z':(c,s,z),'x':(z,c,s),'y':(c,z,s)}[ax])
    for j in range(len(pr)-1):
        for i in range(n): k=(i+1)%n;F.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    if cap: F.append(tuple(range(n)));F.append(tuple((len(pr)-1)*n+i for i in range(n)))
    return obj([(v[0]+at[0],v[1]+at[1],v[2]+at[2]) for v in V],F)
def ext(poly,w,x=0.):
    """вырезать профиль (y,z) толщиной w"""
    n=len(poly);V=[(x-w/2,y,z) for y,z in poly]+[(x+w/2,y,z) for y,z in poly];return obj(V,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def loft(S,n=20):
    """сечения [(x,y,z, полуширина, полувысота, квадратность, наклон)] — приклад, цевьё, рукоять"""
    V=[]
    for x,y,z,a,b,q,t in S:
        for i in range(n):
            u=i/n*2*PI;c,s=math.cos(u),math.sin(u);p=2./q;X=a*abs(c)**p*(1 if c>0 else -1);Y=b*abs(s)**p*(1 if s>0 else -1);V.append((x+X,y+Y*math.cos(t),z+Y*math.sin(t)))
    m=len(S);return obj(V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)]+[tuple(range(n)),tuple((m-1)*n+i for i in range(n))])
def tube(pts,r,n=10,sq=(1,1)):
    P=[Vector(p) for p in pts];V=[];F=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=Vector((1,0,0));v=d.cross(u).normalized()
        for k in range(n): a=k/n*2*PI;V.append(tuple(p+u*math.cos(a)*r*sq[0]+v*math.sin(a)*r*sq[1]))
    for j in range(len(P)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    return obj(V,F+[tuple(range(n)),tuple((len(P)-1)*n+i for i in range(n))])
def box(c,s): x,y,z=c;a,b,d=(q/2 for q in s);return obj([(x+i*a,y+j*b,z+k*d) for i in(-1,1) for j in(-1,1) for k in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
def cut(o,*T):
    for t in T: m=o.modifiers.new('b','BOOLEAN');m.object=t;m.operation='DIFFERENCE';m.solver='EXACT'
    apply(o)
    for t in T: bpy.data.objects.remove(t)
    return o
def add(o,*T):
    for t in T: m=o.modifiers.new('b','BOOLEAN');m.object=t;m.operation='UNION';m.solver='EXACT'
    apply(o)
    for t in T: bpy.data.objects.remove(t)
    return o
def bev(o,w=.0011,s=2,a=32):
    m=o.modifiers.new('v','BEVEL');m.width=w;m.segments=s;m.limit_method='ANGLE';m.angle_limit=math.radians(a);m.use_clamp_overlap=True;m.harden_normals=False;apply(o);return o
def sub(o,l=1): m=o.modifiers.new('s','SUBSURF');m.levels=l;apply(o);return o
def screw(x,y,z,r=.0032,s=1,a=.6):
    o=rev([(0,r),(s*.0012,r),(s*.0017,r*.8)],14,(x,y,z),'x');b=box((x+s*.0019,y,z),(.0016,.0009,r*2.4));b.data.transform(Matrix.Translation((0,y,z))@Matrix.Rotation(a,4,'X')@Matrix.Translation((0,-y,-z)));return cut(o,b)
PARTS={}
def part(nm,mat,*O): PARTS.setdefault(nm,[]);[PARTS[nm].append((o,mat)) for o in O]
# ——— револьвер ———
def revolver():
    fr=ext([(.0565,-.066),(.0575,-.030),(.0565,.006),(.0535,.016),(.043,.0225),(.020,.030),(-.002,.036),(-.030,.046),(-.066,.0585),(-.072,.052),(-.070,.040),(-.040,.026),(-.016,.014),(-.0115,.006),(-.0115,-.060),(-.003,-.068),(.030,-.069)],.0168)
    fr=cut(fr,box((0,.0225,-.0305),(.05,.0495,.0505)));bev(fr,.0016,2)
    ho=rev([(-.0055,.0105),(-.0055,.0225),(.0045,.0235),(.0075,.020)],28,(0,.022,.0),'z');cut(ho,box((0,-.018,0),(.06,.034,.05)));bev(ho,.0010)      # щиток позади барабана
    br=rev([(-.066,.0118),(-.072,.0122),(-.236,.0112),(-.2405,.0098),(-.2412,.0070)],28,(0,.032,0));cut(br,rev([(-.25,.0050),(-.20,.0050)],16,(0,.032,0)));bev(br,.0006,1)
    rib=ext([(.0405,-.064),(.0505,-.066),(.0505,-.232),(.0465,-.2385),(.0405,-.2385)],.0072);bev(rib,.0009)
    lug=loft([(0,.0155,-.066,.0088,.0100,2.6,0),(0,.0155,-.150,.0082,.0095,2.6,0),(0,.0175,-.212,.0074,.0080,2.4,0),(0,.0215,-.234,.0050,.0050,2.2,0)],22);cut(lug,box((0,.0045,-.110),(.0098,.014,.088)));bev(lug,.0007,1)
    rod=rev([(-.066,.0034),(-.146,.0034),(-.147,.0046),(-.156,.0046),(-.1575,.0036)],14,(0,.0090,0))
    sight=ext([(.0495,-.202),(.0505,-.206),(.0610,-.2265),(.0610,-.2305),(.0495,-.2320)],.0032);bev(sight,.0005,1);rs=ext([(.056,-.002),(.0625,.004),(.0625,.012),(.056,.0135)],.0130);cut(rs,box((0,.0625,.008),(.0030,.0060,.03)));bev(rs,.0006,1)
    gd=tube([(0,-.0105,-.050),(0,-.0180,-.0525),(0,-.0300,-.0490),(0,-.0390,-.0370),(0,-.0415,-.0220),(0,-.0390,-.0060),(0,-.0330,.0060),(0,-.0240,.0150),(0,-.0160,.0185)],.0030,12,(1.55,.75));gd=sub(gd,1)
    tr=tube([(0,-.006,-.020),(0,-.014,-.0185),(0,-.022,-.0200),(0,-.030,-.0245),(0,-.0335,-.0285)],.0024,10,(1.5,1.0));tr=sub(tr,1)
    lat=box((-.0100,.030,.0135),(.0040,.0090,.0150));bev(lat,.0012,2)
    part('rev','m',fr,ho,br,rib,lug,rod,sight,rs,gd,tr,lat,screw(.0084,.002,-.014),screw(.0084,.040,.012,.0026,1,1.4),screw(.0084,-.006,-.052,.0026,1,.2),screw(-.0084,-.004,.010,.0030,-1,1.))
    # щёчки рукояти: орех, изгиб под ладонь
    C=[(-.002,.0190,.0118,.0150),(-.012,.0225,.0140,.0165),(-.024,.0280,.0155,.0185),(-.038,.0345,.0160,.0195),(-.052,.0410,.0160,.0198),(-.066,.0470,.0163,.0205),(-.078,.0515,.0165,.0205),(-.0845,.0535,.0145,.0180)]
    gp=loft([(0,y,z,a,b,2.35,-1.17) for y,z,a,b in C][::-1],26)
    part('rev','w',gp);part('rev','m',screw(.0158,-.040,.036,.0036,1,.9),screw(-.0158,-.040,.036,.0036,-1,.3))
    # барабан: каморы, долы
    cy=rev([(-.0230,.0190),(-.0215,.0222),(-.0170,.0236),(.0215,.0236),(.0225,.0228)],36)
    K=[]
    for i in range(6): a=i/6*2*PI+PI/6;K.append(rev([(-.03,.0052),(.0205,.0052)],14,(math.cos(a)*.0152,math.sin(a)*.0152,0)));b=a+PI/6;K.append(rev([(-.034,.0062),(-.0010,.0062),(.0045,.0036)],14,(math.cos(b)*.0262,math.sin(b)*.0262,0)))
    cut(cy,*K);bev(cy,.0005,1,38);part('cyl','m',cy,rev([(-.0265,.0040),(-.022,.0046)],14))
    for i in range(6): a=i/6*2*PI+PI/6;part('cyl','b',rev([(.0222,.0066),(.0240,.0066),(.0246,.0060)],14,(math.cos(a)*.0152,math.sin(a)*.0152,0)),rev([(-.0175,.0050),(-.0205,.0040),(-.0222,.0022)],12,(math.cos(a)*.0152,math.sin(a)*.0152,0)))
    # курок: ось внизу, в покое повёрнут на 0.5 (так его крутит игра)
    h=ext([(-.004,-.004),(-.004,.006),(.010,.0085),(.0190,.0100),(.0250,.0175),(.0300,.0235),(.0325,.0225),(.0315,.0140),(.0290,.0050),(.0240,-.0010),(.0120,-.0035)],.0068);h.data.transform(Matrix.Rotation(-.5,4,'X'));bev(h,.0011,2);part('ham','m',h)
# ——— помповое ружьё ———
def shotgun():
    rc=ext([(.0520,.120),(.0540,.105),(.0540,-.070),(.0520,-.078),(-.0100,-.078),(-.0120,-.072),(-.0125,.020),(-.0170,.030),(-.0170,.100),(-.0080,.118),(.0200,.128)],.0350);cut(rc,box((.0165,.0265,-.012),(.012,.0230,.072)),box((0,-.012,-.022),(.022,.012,.074)));bev(rc,.0036,3)
    bo=box((.0095,.0265,-.004),(.014,.0205,.050));bev(bo,.002,2)
    br=rev([(-.070,.0142),(-.110,.0136),(-.140,.0124),(-.664,.0114),(-.669,.0108),(-.670,.0095)],28,(0,.034,0));cut(br,rev([(-.68,.0082),(-.60,.0082)],18,(0,.034,0)));bev(br,.0006,1)
    rib=box((0,.0475,-.365),(.0068,.0024,.590));P_=[box((0,.0457,-.09-i*.0525),(.0052,.0034,.010)) for i in range(12)];bev(rib,.0005,1)
    mg=rev([(-.070,.0122),(-.500,.0122),(-.503,.0136),(-.520,.0140),(-.5285,.0128),(-.5300,.0100)],26,(0,.006,0));bev(mg,.0007,1);cl=ext([(.0480,-.492),(.0480,-.478),(-.0085,-.478),(-.0085,-.492)],.0085);bev(cl,.0015,2);bd=rev([(.048,.0020),(.0495,.0032),(.0525,.0030),(.0535,.0016)],12,(0,.0,-.655),'y')
    gd=tube([(0,-.0165,.022),(0,-.0260,.0190),(0,-.0370,.0260),(0,-.0410,.0420),(0,-.0390,.0620),(0,-.0310,.0760),(0,-.0170,.0850)],.0032,12,(1.7,.8));gd=sub(gd,1);tr=tube([(0,-.012,.052),(0,-.020,.053),(0,-.028,.050),(0,-.034,.044)],.0026,10,(1.5,1));tr=sub(tr,1);sf=rev([(-.0190,.0042),(.0190,.0042)],14,(0,-.006,.084),'x');bev(sf,.0006,1)
    part('sg','m',rc,bo,br,rib,*P_,mg,cl,bd,gd,tr,sf,screw(.0175,.004,-.055,.0036,1,.4),screw(.0175,-.006,.064,.0036,1,1.2),screw(-.0175,.004,-.055,.0036,-1,.4),screw(-.0175,-.006,.064,.0036,-1,1.2))
    st=loft([(0,.0165,.108,.0170,.0330,3.0,-.10),(0,.0080,.128,.0172,.0300,2.7,-.45),(0,-.0050,.146,.0168,.0245,2.4,-.72),(0,-.0130,.166,.0170,.0245,2.35,-.62),(0,-.0145,.196,.0176,.0330,2.4,-.30),(0,-.0160,.236,.0185,.0425,2.5,-.10),(0,-.0215,.290,.0190,.0520,2.6,-.04),(0,-.0270,.346,.0190,.0585,2.7,-.02)],26);st=sub(st,1)
    pad=loft([(0,-.0270,.3465,.0192,.0590,2.7,-.02),(0,-.0275,.3600,.0190,.0590,2.7,-.02),(0,-.0275,.3680,.0165,.0555,2.6,-.02)],26);bev(pad,.001,1)
    part('sg','w',st);part('sg','r',pad)
    # цевьё с кольцевыми проточками
    pr=[(-.078,.0165),(-.0755,.0190)]
    for i in range(9): z=-.066+i*.0150;pr+=[(z-.0052,.0222),(z+.0042,.0222),(z+.0058,.0200),(z+.0082,.0200)]
    pr+=[(.0740,.0205),(.0765,.0170)];pm=rev(pr,28);pm.data.transform(Matrix.Scale(.96,4,(0,1,0)));bev(pm,.0006,1,24);part('pump','w',pm)
# ——— винтовка ———
def rifle():
    br=rev([(-.150,.0142),(-.200,.0128),(-.250,.0112),(-.840,.0086),(-.842,.0098),(-.846,.0122),(-.900,.0122),(-.906,.0108),(-.907,.0080)],26,(0,.026,0));cut(br,rev([(-.92,.0052),(-.80,.0052)],14,(0,.026,0)),*[box((0,.026,-.858-.0135*i),(.05,.0095,.0055)) for i in range(3)]);bev(br,.0006,1)
    rc=rev([(.090,.0128),(.086,.0148),(-.150,.0150),(-.156,.0138)],28,(0,.026,0));cut(rc,box((.0125,.0310,-.030),(.014,.0165,.085)));bev(rc,.0010,2)
    tg=ext([(.0230,.088),(.0230,.120),(.0170,.128),(.0100,.120),(.0100,.088)],.0150);bev(tg,.0025,2);bs=box((0,.0440,-.055),(.0145,.0060,.200));bev(bs,.0014,2)
    mz=ext([(-.004,-.082),(-.004,-.012),(-.0560,-.006),(-.0600,-.012),(-.0620,-.074),(-.0580,-.082)],.0215);bev(mz,.0022,2)
    gd=tube([(0,-.0200,.004),(0,-.0310,.0010),(0,-.0420,.0090),(0,-.0450,.0250),(0,-.0430,.0450),(0,-.0350,.0590),(0,-.0210,.0660)],.0031,12,(1.7,.8));gd=sub(gd,1);tr=tube([(0,-.016,.036),(0,-.024,.037),(0,-.032,.034),(0,-.038,.028)],.0025,10,(1.5,1));tr=sub(tr,1)
    part('rf','m',br,rc,tg,bs,mz,gd,tr,screw(.0195,-.006,-.105,.0034,1,.5),screw(.0195,-.008,.070,.0034,1,1.1),screw(-.0195,-.006,-.105,.0034,-1,.5))
    st=loft([(0,.0110,-.565,.0080,.0085,2.3,0),(0,.0085,-.560,.0135,.0130,2.4,0),(0,.0050,-.520,.0168,.0168,2.5,0),(0,.0020,-.400,.0185,.0190,2.6,0),(0,-.0020,-.260,.0195,.0215,2.8,0),(0,-.0060,-.140,.0205,.0245,3.0,0),(0,-.0060,.020,.0205,.0245,3.0,0),(0,-.0040,.080,.0190,.0225,2.8,-.10),(0,-.0110,.112,.0172,.0225,2.5,-.50),(0,-.0215,.138,.0168,.0240,2.4,-.72),(0,-.0235,.164,.0170,.0280,2.4,-.48),(0,-.0210,.196,.0180,.0375,2.5,-.20),(0,-.0215,.246,.0190,.0470,2.6,-.06),(0,-.0260,.320,.0190,.0545,2.7,-.02)],26);st=sub(st,1);cut(st,rev([(-.60,.0128),(-.19,.0140),(.10,.0150)],22,(0,.0265,0)),box((0,.034,-.03),(.027,.03,.245)))
    ck=loft([(0,.030,.175,.0100,.0050,2.2,0),(0,.032,.190,.0150,.0120,2.4,0),(0,.0325,.270,.0155,.0125,2.4,0),(0,.0290,.290,.0100,.0050,2.2,0)],18);ck=sub(ck,1)
    pad=loft([(0,-.0260,.3205,.0192,.0550,2.7,-.02),(0,-.0265,.3340,.0190,.0550,2.7,-.02),(0,-.0265,.3420,.0165,.0515,2.6,-.02)],26);bev(pad,.001,1)
    part('rf','w',st,ck);part('rf','r',pad)
    y=.0925;sc=rev([(.1210,.0168),(.1210,.0192),(.1170,.0200),(.0880,.0200),(.0850,.0188),(.0700,.0178),(.0560,.0130),(-.1650,.0130),(-.1850,.0142),(-.2180,.0212),(-.2230,.0220),(-.2720,.0220),(-.2790,.0212),(-.2790,.0190)],32,(0,y,0),cap=False);bev(sc,.0006,1,24)
    sd=box((0,y,-.055),(.0300,.0290,.0340));bev(sd,.0060,3)
    def turret(ax,at,s=1):
        o=rev([(s*.0,.0088),(s*.0045,.0088),(s*.0050,.0098),(s*.0150,.0098),(s*.0165,.0086)],40,at,ax);me=o.data
        for v in me.vertices:
            d=(v.co-Vector(at));k=d.x if ax=='x' else d.y;a=math.atan2(d.z,d.y if ax=='x' else d.x)
            if abs(k)>.0048 and abs(k)<.0155:
                q=1-.05*(round((a%(2*PI))/(2*PI)*40)%2);
                if ax=='x': v.co.y=at[1]+d.y*q;v.co.z=at[2]+d.z*q
                else: v.co.x=at[0]+d.x*q;v.co.z=at[2]+d.z*q
        return o
    part('rf','r',sc,sd,turret('y',(0,y+.0140,-.055)),turret('x',(.0145,y,-.055)),turret('x',(-.0145,y,-.055),-1))
    for z in(-.122,.018):
        r=rev([(z-.0085,.0131),(z-.0085,.0168),(z+.0085,.0168),(z+.0085,.0131)],28,(0,y,0),cap=False);bev(r,.0008,1);b=ext([(y-.012,z-.0085),(y-.012,z+.0085),(.0465,z+.0085),(.0465,z-.0085)],.0150);bev(b,.0014,2);part('rf','m',r,b,screw(.0075,.0600,z,.0036,1,.7),*[box((s*.0172,y,z),(.0060,.0052,.0150)) for s in(1,-1)])
    # затвор
    b=rev([(-.055,.0082),(-.053,.0090),(.0700,.0090),(.0720,.0100),(.0920,.0100),(.0950,.0080)],22);bev(b,.0006,1);h=tube([(.004,0,.060),(.018,-.004,.060),(.030,-.0105,.062),(.043,-.0195,.066)],.0036,12);h=sub(h,1);kn=rev([(-.0110,.0030),(-.0095,.0068),(-.0050,.0094),(.0,.0102),(.0050,.0094),(.0095,.0068),(.0110,.0030)],18);kn.data.transform(Matrix.Translation((.0485,-.0235,.0675)));part('bolt','s',b,h,kn)
# ——— фонарь: корпус под ладонь, рёбра у головы, кольцо ———
def torch():
    n=40;pr=[(.0790,.0120),(.0775,.0150),(.0620,.0160),(.0610,.0150),(.0590,.0150),(.0580,.0164)]
    for i in range(7): z=.050-i*.0145;pr+=[(z,.0166),(z-.0095,.0166),(z-.0105,.0156),(z-.0135,.0156)]
    pr+=[(-.0530,.0166),(-.0640,.0166),(-.0655,.0190)]
    for i in range(3): z=-.0660-i*.0052;pr+=[(z,.0215),(z-.0028,.0215),(z-.0034,.0180),(z-.0046,.0180)]
    pr+=[(-.0830,.0225),(-.0930,.0275),(-.1030,.0290),(-.1190,.0290),(-.1195,.0282),(-.1215,.0282),(-.1220,.0296),(-.1290,.0296),(-.1305,.0284),(-.1305,.0258),(-.1240,.0250)]
    b=rev(pr,n,cap=False);bev(b,.0005,1,26);k=[box((math.cos(a)*.0300,math.sin(a)*.0300,-.111),(.0052,.0052,.0130)) for a in [i/12*2*PI for i in range(12)]]
    for q,a in zip(k,[i/12*2*PI for i in range(12)]): c=Vector((math.cos(a)*.0300,math.sin(a)*.0300,-.111));q.data.transform(Matrix.Translation(c)@Matrix.Rotation(a+PI/4,4,'Z')@Matrix.Translation(-c))
    cut(b,*k);sw=rev([(.0140,.0072),(.0172,.0072),(.0178,.0060),(.0192,.0052),(.0196,.0030)],20,(0,0,-.040),'y');bev(sw,.0004,1);part('torch','r',b,sw,rev([(.0785,.0118),(.0790,.0100)],20))
MATS={}
def mat(k,what):
    """k: m сталь, w орех, r резина и чернёный алюминий, b латунь, s белая сталь; what: c цвет, r шероховатость, h рельеф"""
    m=bpy.data.materials.new(k+what);m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;N.clear();O=N.new('ShaderNodeOutputMaterial');E=N.new('ShaderNodeEmission');L.new(E.outputs[0],O.inputs[0]);tc=N.new('ShaderNodeTexCoord').outputs['Object']
    def mp(s): q=N.new('ShaderNodeMapping');q.inputs['Scale'].default_value=s;L.new(tc,q.inputs[0]);return q.outputs[0]
    def noise(s,d=6,sc=(1,1,1),r=.55,ds=0): q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=d;q.inputs['Roughness'].default_value=r;q.inputs['Distortion'].default_value=ds;L.new(mp(sc),q.inputs['Vector']);return q.outputs[0]
    def M(op,a,b=None,c=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    def sm(a,b,x): q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs[1].default_value=a;q.inputs[2].default_value=b;L.new(x,q.inputs[0]);return q.outputs[0]
    def mix(f,a,b):
        q=N.new('ShaderNodeMix');q.data_type='RGBA'
        if isinstance(f,(int,float)): q.inputs[0].default_value=f
        else: L.new(f,q.inputs[0])
        for i,v in((6,a),(7,b)):
            if isinstance(v,tuple): q.inputs[i].default_value=(*v,1)
            else: L.new(v,q.inputs[i])
        return q.outputs[2]
    bv=N.new('ShaderNodeBevel');bv.samples=12;bv.inputs[0].default_value=.0022;ge=N.new('ShaderNodeNewGeometry');dt=N.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L.new(bv.outputs[0],dt.inputs[0]);L.new(ge.outputs['Normal'],dt.inputs[1])
    ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=24;ao.inputs['Distance'].default_value=.02;A=ao.outputs['AO'];pt=ge.outputs['Pointiness'];edge=M('MULTIPLY',sm(.004,.075,M('SUBTRACT',1.,dt.outputs['Value'])),sm(.42,.60,A))      # грань, но не впадина
    n1=noise(38);n2=noise(160,8);n3=noise(620,4);scr=sm(.655,.70,noise(210,3,(1,1,.035),.6));scr2=sm(.66,.71,noise(150,3,(.05,1,1),.6));wear=M('MULTIPLY',edge,sm(.36,.62,M('ADD',M('MULTIPLY',n1,.6),M('MULTIPLY',n2,.4))));dirt=M('MULTIPLY',sm(.72,.30,A),sm(.30,.62,n2))
    if k in 'mrs':
        base={'m':((.033,.033,.035),(.058,.057,.058)),'r':((.014,.014,.015),(.026,.026,.028)),'s':((.30,.30,.31),(.42,.42,.42))}[k];bare={'m':(.36,.35,.335),'r':(.10,.10,.10),'s':(.55,.54,.52)}[k]
        if what=='c': c=mix(n1,*base);c=mix(M('MULTIPLY',M('MAXIMUM',scr,scr2),.30 if k!='r' else .16),c,bare);c=mix(wear,c,bare);ru=M('MULTIPLY',sm(.60,.72,M('ADD',M('MULTIPLY',noise(24),.55),M('MULTIPLY',n2,.45))),.75 if k=='m' else .15);c=mix(ru,c,(.105,.040,.016));c=mix(M('MULTIPLY',dirt,.75),c,(.040,.032,.024))
        elif what=='r': c=M('ADD',{'m':.30,'r':.58,'s':.22}[k],M('MULTIPLY',n1,.16));c=M('SUBTRACT',c,M('MULTIPLY',wear,.06));c=M('ADD',c,M('MULTIPLY',dirt,.35));c=M('ADD',c,M('MULTIPLY',sm(.60,.72,M('ADD',M('MULTIPLY',noise(24),.55),M('MULTIPLY',n2,.45))),.35 if k=='m' else 0.));c=M('ADD',c,M('MULTIPLY',M('SUBTRACT',n3,.5),.16))
        else: c=M('ADD',M('MULTIPLY',n3,.35 if k!='r' else .7),M('MULTIPLY',M('MAXIMUM',scr,scr2),-.5));c=M('ADD',c,M('MULTIPLY',n2,.5))
    elif k=='b':
        if what=='c': c=mix(n1,(.42,.26,.09),(.30,.18,.07));c=mix(M('MULTIPLY',dirt,.8),c,(.05,.035,.02))
        elif what=='r': c=M('ADD',.26,M('MULTIPLY',n2,.25))
        else: c=M('MULTIPLY',n3,.3)
    else:
        g=noise(26,5,(1.,1.,.09),.6,1.4);ring=N.new('ShaderNodeMath');ring.operation='SINE';L.new(M('MULTIPLY',g,46.),ring.inputs[0]);rg=M('MULTIPLY_ADD',ring.outputs[0],.5,.5);po=sm(.60,.74,noise(330,3,(1,1,.045),.6))
        if what=='c': c=mix(g,(.052,.022,.010),(.215,.098,.040));c=mix(M('MULTIPLY',rg,.45),c,(.060,.026,.012));c=mix(M('MULTIPLY',po,.65),c,(.022,.010,.006));c=mix(M('MULTIPLY',wear,.75),c,(.30,.17,.085));c=mix(M('MULTIPLY',M('MAXIMUM',scr,scr2),.32),c,(.26,.15,.08));c=mix(M('MULTIPLY',dirt,.85),c,(.018,.012,.009));c=mix(M('MULTIPLY',sm(.56,.75,n1),.45),c,(.030,.016,.010))
        elif what=='r': c=M('ADD',.44,M('MULTIPLY',n1,.22));c=M('ADD',c,M('MULTIPLY',po,.25));c=M('ADD',c,M('MULTIPLY',wear,.12));c=M('ADD',c,M('MULTIPLY',dirt,.3))
        else: c=M('ADD',M('MULTIPLY',po,-1.1),M('MULTIPLY',rg,.28));c=M('ADD',c,M('MULTIPLY',M('MAXIMUM',scr,scr2),-.7));c=M('ADD',c,M('MULTIPLY',n3,.3))
    if what=='c':       # затенение впадин сразу в цвет
        q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type='MULTIPLY';q.inputs[0].default_value=.8;L.new(c,q.inputs[6]);L.new(M('POWER',A,.8),q.inputs[7]);c=q.outputs[2]
    if what=='h': c=M('MULTIPLY_ADD',c,.3,.5)
    L.new(c,E.inputs[0]);return m
def build():
    wipe();revolver();shotgun();rifle();torch();sc=bpy.context.scene;OB=[]
    for nm,L in PARTS.items():
        for o,k in L:
            for p in o.data.polygons: p.use_smooth=True
            o['nm']=nm;o['k']=k;OB.append(o)
    # сглаживание по углу
    for o in OB:
        bm=bmesh.new();bm.from_mesh(o.data)
        for e in bm.edges: e.smooth=not(len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(38))
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(bm_:=o.data);bm.free()
    bpy.ops.object.select_all(action='DESELECT')
    for o in OB: o.select_set(True)
    bpy.context.view_layer.objects.active=OB[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0,area_weight=.6);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0018,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
    return OB
def export(OB):
    G={}
    for o in OB:
        me=o.data;me.calc_loop_triangles();n=len(me.loops);P=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);vi=np.zeros(n,np.int32);me.loops.foreach_get('vertex_index',vi);U=np.zeros(n*2,np.float32);me.uv_layers.active.data.foreach_get('uv',U);U=U.reshape(-1,2);Nn=np.zeros(n*3,np.float32);me.corner_normals.foreach_get('vector',Nn);Nn=Nn.reshape(-1,3);T=np.zeros(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T)
        kk='w' if o['k']=='w' else 'm';G.setdefault(o['nm']+'_'+kk,[]).append((P[vi],Nn,np.column_stack([U[:,0],1-U[:,1]]),T.reshape(-1,3)))
    L=[]
    for nm,Q in G.items():
        P=np.concatenate([q[0] for q in Q]);N=np.concatenate([q[1] for q in Q]);U=np.concatenate([q[2] for q in Q]);b=np.cumsum([0]+[len(q[0]) for q in Q]);T=np.concatenate([q[3]+b[i] for i,q in enumerate(Q)]);key=np.round(np.column_stack([P*2e4,N*60,U*8192])).astype(np.int64);_,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);L.append((nm,(P[i],N[i],U[i],inv.ravel()[T])))
    return L
def bake_(OB,S=2048):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=False;sc.render.bake.margin=6;sc.render.bake.use_clear=False;R={};NM=sorted({o['nm'] for o in OB})
    for o in OB: o.location.x=NM.index(o['nm'])*3.      # иначе стволы затеняют друг друга
    for w in 'crh':
        im=bpy.data.images.new('t'+w,S,S,float_buffer=True);im.colorspace_settings.name='Non-Color';C={}
        for o in OB:
            k=o['k']
            if k not in C: m=C[k]=mat(k,w);q=m.node_tree.nodes.new('ShaderNodeTexImage');q.image=im;m.node_tree.nodes.active=q
            o.data.materials.clear();o.data.materials.append(C[k])
        bpy.ops.object.bake(type='EMIT');a=np.zeros(S*S*4,np.float32);im.pixels.foreach_get(a);R[w]=a.reshape(S,S,4)[::-1,:,:3].copy();print('bake',w,flush=True)
    c=np.clip(R['c'],0,1);c=np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055);cv2.imwrite(D+'guns_c.png',(c[...,::-1]*255).astype(np.uint8));h=R['h'][...,0].astype(np.float32);gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*1.1;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*1.1;l=np.sqrt(1+gx*gx+gy*gy);cv2.imwrite(D+'guns_n.png',np.dstack([np.clip(R['r'][...,0]/1.15*255,0,255),127.5-gy/l*127.5,127.5-gx/l*127.5]).astype(np.uint8))
def save():
    c=cv2.imread(D+'guns_c.png');n=cv2.imread(D+'guns_n.png')
    for sz,q,s in((2048,88,''),(1024,84,'_l')): cv2.imwrite(W+'guns_c'+s+'.webp',c if sz==2048 else cv2.resize(c,(sz,sz),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,q])
    cv2.imwrite(W+'guns_n.webp',cv2.resize(n,(1536,1536),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,74]);cv2.imwrite(W+'guns_n_l.webp',cv2.resize(n,(768,768),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,76])
if __name__=='__main__':
    OB=build();L=export(OB);print({n:(len(q[0]),len(q[3])) for n,q in L},packs(W+'guns.bin',L),flush=True)
    if 'nobake' not in sys.argv: bake_(OB)
    save();print({f:os.path.getsize(W+f) for f in os.listdir(W) if f.startswith('guns')})
