# Все надписи и плоские картинки: id -> (ширина,высота в атласе, рисовалка)
import json,math,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np
F='/home/claude/ayaz3/fonts/'
fo=lambda n,s:ImageFont.truetype(F+n+'.ttf',s)
S={}
def add(id,w,h,fn): S[id]=(w,h,fn)
def fit(d,t,f,s,w):
    while s>8 and d.textlength(t,font=fo(f,s))>w: s-=2
    return fo(f,s)
def grime(im,k=.5,seed=1):
    r=np.random.default_rng(seed);w,h=im.size;a=np.asarray(im).astype(float)
    n=np.asarray(Image.fromarray((r.random((h//24+2,w//24+2))*255).astype('uint8')).resize((w,h),Image.BICUBIC)).astype(float)/255
    m=np.asarray(Image.fromarray((r.random((h//5+2,w//5+2))*255).astype('uint8')).resize((w,h),Image.BICUBIC)).astype(float)/255
    g=np.clip((n*.6+m*.4-.5)*4,0,1)[...,None]*k
    y=np.linspace(0,1,h)[:,None,None]
    a[...,:3]=a[...,:3]*(1-g*.75)+np.array([58,44,34])*g*.75;a[...,:3]*=1-.25*k*y
    return Image.fromarray(a.clip(0,255).astype('uint8'),im.mode)
def board(id,w,h,lines,bg,fg='#fff',k=.45,font='fira900',icon=None,al='c'):
    def f():
        im=Image.new('RGBA',(w,h),bg);d=ImageDraw.Draw(im);n=len(lines);x0=int(h*.95) if icon else int(w*.04)
        if icon: icon(d,h)
        for i,l in enumerate(lines):
            sz=l[1] if isinstance(l,tuple) else .62;t=l[0] if isinstance(l,tuple) else l;q=fit(d,t,font,int(h/n*sz*1.25),w-x0-w*.04);cy=h*(i+.5)/n
            d.text(((x0+w*.96)/2 if al=='c' else x0,cy),t,font=q,fill=fg,anchor='mm' if al=='c' else 'lm')
        return grime(im,k,len(id)*7+w)
    add(id,w,h,f)
def cross(d,h): m=h*.2;d.rectangle([m,h*.4,h-m,h*.6],fill='#fff');d.rectangle([h*.4,m,h*.6,h-m],fill='#fff')
def cup(d,h): d.rounded_rectangle([h*.25,h*.35,h*.65,h*.72],h*.08,fill='#fff');d.arc([h*.58,h*.4,h*.82,h*.64],0,360,fill='#fff',width=max(2,int(h*.05)));d.rectangle([h*.2,h*.77,h*.72,h*.81],fill='#fff')
def snowf(d,h):
    for a in range(6): 
        c=math.cos(a*math.pi/3);s=math.sin(a*math.pi/3);d.line([h/2,h/2,h/2+c*h*.33,h/2+s*h*.33],fill='#fff',width=max(2,int(h*.05)))
board('dari',768,96,['ДӘРІХАНА · АПТЕКА 24'],'#1c8a4a',icon=cross)
board('damhana',768,96,['ДӘМХАНА «ТҰМАН»'],'#c2571a',icon=cup)
board('shash',512,96,['ШАШТАРАЗ · САЛОН'],'#5a2a6e')
board('azyk',512,96,['АЗЫҚ-ТҮЛІК 24/7'],'#b3261e')
board('obmen',512,96,['АЙЫРБАС ОБМЕН ВАЛЮТ'],'#1d3f7a')
board('phone',512,96,['СМАРТФОН ЖӨНДЕУ'],'#e08a14','#1a1208')
board('gul',512,96,['ГҮЛДЕР · ЦВЕТЫ'],'#d1487a')
board('entr',384,96,['КІРЕБЕРІС 3 · 41–60'],'#24476b')
board('under',1024,112,['ЖЕРАСТЫ ӨТКЕЛІ · ПОДЗЕМНЫЙ ПЕРЕХОД'],'#143f8f')
board('kara',768,192,[('КАРАНТИН АЙМАҒЫ',.8),('КАРАНТИННАЯ ЗОНА · ПРОХОДА НЕТ',.5)],'#e6b400','#17130a',.7)
board('evak',768,192,[('ЭВАКУАЦИЯ ПУНКТІ',.8),('ПУНКТ ЭВАКУАЦИИ № 1',.6)],'#e9e6da','#a3150f',.6)
board('arch',1024,96,['ҚАЛАЛЫҚ АРХИВ'],'#00000000','#6d5a34',0)
board('bai',1024,128,['АЛТЫН ҰЯ МҰНАРАСЫ · КІРУ'],'#0b2f57','#f0d9a0',.3)
board('lift',256,128,['ЛИФТ ↑'],'#22303c','#e8eef2',.4)
board('reg',384,96,['ТІРКЕУ · РЕГИСТРАТУРА'],'#3a2d1c','#ecdcb8',.3)
board('gen',384,192,[('АБАЙЛА! КЕРНЕУ',.8),('ОСТОРОЖНО! НАПРЯЖЕНИЕ',.6)],'#e6b400','#17130a',.5)
board('bus',1024,96,['12  ӘУЕЖАЙ — АЛТЫН ҰЯ — ВОКЗАЛ'],'#120d05','#ffb52e',.1,'fira700')
board('stopname',512,96,['АЛТЫН ҰЯ · аялдама'],'#0f6d5a')
board('street',512,96,['Ақмешіт көшесі'],'#123f86',k=.3)
board('ice',512,128,['БАЛМҰЗДАҚ'],'#e8f1f4','#c4417a',.3)
board('tick',384,128,['КАССА · БИЛЕТТЕР'],'#0b2f57','#f0d9a0',.3)
def tokta():
    im=Image.new('RGBA',(256,144),'#f2f2ee');d=ImageDraw.Draw(im);d.rounded_rectangle([6,6,249,137],12,outline='#111',width=5);d.text((128,46),'ТОҚТА',font=fo('fira700',58),fill='#111',anchor='mm');d.text((128,100),'СТОП',font=fo('fira700',58),fill='#111',anchor='mm');return grime(im,.35,3)
add('tokta',256,144,tokta)
def noent():
    im=Image.new('RGBA',(160,160));d=ImageDraw.Draw(im);d.ellipse([2,2,157,157],fill='#f4f4f0');d.ellipse([7,7,152,152],fill='#b5121b');d.rectangle([34,66,126,94],fill='#f4f4f0');return grime(im,.35,5)
add('noent',160,160,noent)
def yld():
    im=Image.new('RGBA',(160,144));d=ImageDraw.Draw(im);d.polygon([(4,6),(156,6),(80,140)],fill='#b5121b');d.polygon([(28,20),(132,20),(80,112)],fill='#f4f4f0');return im
add('yield',160,144,yld)
def cross_():
    im=Image.new('RGBA',(160,160),'#1553a8');d=ImageDraw.Draw(im);d.polygon([(80,16),(150,144),(10,144)],fill='#fff');d.ellipse([74,46,90,62],fill='#111');d.line([(82,62),(80,96),(66,128)],fill='#111',width=9);d.line([(80,96),(98,126)],fill='#111',width=9);d.line([(82,70),(104,88)],fill='#111',width=7);d.line([(80,70),(60,90)],fill='#111',width=7);return grime(im,.35,8)
add('zebra',160,160,cross_)
def plate():
    im=Image.new('RGBA',(256,56),'#ecebe4');d=ImageDraw.Draw(im);d.rectangle([2,2,253,53],outline='#222',width=3);d.rectangle([4,4,38,51],fill='#3aa6d0');d.text((132,28),'417 AYZ 01',font=fo('fira700',44),fill='#111',anchor='mm');return grime(im,.4,2)
add('plate',256,56,plate)
def graf(id,w,h,lines,col,font='fira900',drip=1,seed=1):
    wear=.05 if id[:2]=='e_' else .16
    def f():
        im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im);n=len(lines);r=random.Random(seed)
        for i,l in enumerate(lines): d.text((w/2+r.uniform(-8,8),h*(i+.5)/n*.86+h*.02),l,font=fit(d,l,font,int(h/n*.95),w*.94),fill=col,anchor='mm')
        if drip:
            a=im.split()[3].load()
            for _ in range(26):
                x=r.randrange(8,w-8);ys=[y for y in range(0,h,3) if a[x,y]>200]
                if ys: y=max(ys);d.rectangle([x,y,x+r.choice([2,3,4]),min(h,y+r.randrange(10,int(h*.3)))],fill=col)
        a=np.asarray(im).copy();q=np.random.default_rng(seed);m=np.asarray(Image.fromarray((q.random((h//6+1,w//6+1))*255).astype('uint8')).resize((w,h),Image.BICUBIC))/255.;a[...,3]=(a[...,3]*np.clip((m-wear)*5,.0,1)).astype('uint8');return Image.fromarray(a)
    add(id,w,h,f)
graf('g_look',768,256,['ҚАРАП ТҰР','НЕ ОТВОРАЧИВАЙСЯ'],(150,20,14,240),seed=3)
graf('g_stand',640,220,['ОЛАР ТҰРҒАН ЖОҚ','ОНИ НЕ СТОЯТ'],(20,20,22,235),seed=5)
graf('g_warm',640,200,['ЖЫЛУ ҚЫРАДЫ','ТЕПЛО УБИВАЕТ'],(168,34,20,240),seed=8)
graf('g_quiet',512,180,['ТИХО. ОН СЛЫШИТ'],(140,18,12,240),'caveat',seed=9)
graf('g_up',512,180,['НАВЕРХУ ЕСТЬ СВЕТ'],(230,225,210,230),'caveat',0,11)
graf('g_day',640,320,['1 2 3 4 5 6 7','8 9 10 11 12 13','ҚЫС БІТПЕЙДІ'],(35,30,28,225),'caveat',0,13)
graf('blood',256,256,['•'],(70,6,6,230),seed=21)
def bloodf():
    r=random.Random(4);im=Image.new('RGBA',(256,256));d=ImageDraw.Draw(im)
    for i in range(150):
        a=r.uniform(0,6.28);q=abs(r.gauss(0,46));s=max(1.5,r.gauss(20,9)*(1-q/150));x=128+math.cos(a)*q;y=128+math.sin(a)*q;d.ellipse([x-s,y-s,x+s,y+s],fill=(52,7,7,235))
    return im.filter(ImageFilter.GaussianBlur(1.2))
S['blood']=(256,256,bloodf)
def catf(d,w,h,c,b):          # толстый кот анфас
    k='#17130a';d.ellipse([w*.20,h*.47,w*.80,h*.79],fill=c)
    for q in(-1,1): d.polygon([(w*(.5+q*.21),h*.44),(w*(.5+q*.20),h*.30),(w*(.5+q*.06),h*.375)],fill=c);d.polygon([(w*(.5+q*.18),h*.40),(w*(.5+q*.175),h*.335),(w*(.5+q*.10),h*.375)],fill=b)
    d.ellipse([w*.27,h*.345,w*.73,h*.58],fill=c)
    for q in(-1,1):
        d.ellipse([w*(.5+q*.105)-11,h*.445-8,w*(.5+q*.105)+11,h*.445+8],fill=b);d.ellipse([w*(.5+q*.105)-3,h*.445-7,w*(.5+q*.105)+3,h*.445+7],fill=k)
        for a in(-7,1,9): d.line([(w*(.5+q*.07),h*.505+a*.3),(w*(.5+q*.32),h*.50+a)],fill=k,width=2)
        d.arc([w*.5+(0 if q>0 else -16),h*.505,w*.5+(16 if q>0 else 0),h*.535],0,180,fill=k,width=2)
    d.polygon([(w*.47,h*.495),(w*.53,h*.495),(w*.5,h*.515)],fill=k)
    for i in range(3): d.line([(w*(.455+i*.045),h*.355),(w*(.465+i*.035),h*.395)],fill=k,width=4)
def poster(id,cols,big,small,w=256,h=384,seed=1,cat=0):
    def f():
        im=Image.new('RGBA',(w,h),cols[0]);d=ImageDraw.Draw(im);r=random.Random(seed)
        d.polygon([(0,h*.42),(w,h*.3),(w,h*.68),(0,h*.76)],fill=cols[1]);d.ellipse([w*.3,h*.34,w*.7,h*.34+w*.4],fill=cols[2]) if not cat else catf(d,w,h,cols[2],cols[0])
        for i,l in enumerate(big): d.text((w/2,h*.1+i*h*.1),l,font=fit(d,l,'fira900',int(h*.11),w*.88),fill=cols[3],anchor='mm')
        for i,l in enumerate(small): d.text((w/2,h*.84+i*h*.055),l,font=fit(d,l,'fira700',int(h*.05),w*.88),fill=cols[3],anchor='mm')
        return grime(im,.65,seed)
    add(id,w,h,f)
poster('p1',['#0d6e8c','#e2b13c','#f5efe0','#f5efe0'],['НАУРЫЗ','КОНЦЕРТ'],['22 наурыз · 18:00','Алтын Ұя алаңы'],seed=2)
poster('p2',['#e8e2d2','#b3261e','#e8e2d2','#17130a'],['ЖЫЛЫ КИІН','ОДЕВАЙТЕСЬ ТЕПЛО'],['−58 °C · не выходите','по одному'],seed=3)
poster('p3',['#2b1b3d','#d1487a','#f7d774','#fff'],['КИНО','АСТАНА'],['барлық кинотеатрда'],seed=4)
poster('p4',['#dcd8cc','#dcd8cc','#8c8a83','#17130a'],['ІЗДЕЙМІЗ','ПРОПАЛ КОТ'],['Мысық Барсик, 7 кг','сүйегі ірі · широкая кость'],seed=5,cat=1)
def notice():
    im=Image.new('RGBA',(192,256),'#ddd7c6');d=ImageDraw.Draw(im);r=random.Random(3)
    d.text((96,26),'ХАБАРЛАНДЫРУ',font=fo('fira900',26),fill='#222',anchor='mm')
    for i in range(14): d.line([(18,56+i*13),(18+r.randrange(90,156),56+i*13)],fill='#5b564b',width=3)
    return grime(im,.5,4)
add('paper',192,256,notice)
def lib():
    im=Image.new('RGBA',(512,256),'#1a1410');d=ImageDraw.Draw(im);r=random.Random(9)
    for row in range(2):
        x=2
        while x<508:
            w=r.randrange(9,26);h=r.randrange(92,120);c=r.choice(['#5a3324','#3c4a3a','#6e5a38','#2f3a4c','#7a6a52','#44302a','#8a7d66','#503f2c','#a19474']);y=126+row*128;d.rectangle([x,y-h,x+w-2,y],fill=c)
            d.rectangle([x+1,y-h+14,x+w-3,y-h+30],fill='#c9bfa4' if r.random()<.6 else '#8b2a20')
            if r.random()<.3: d.rectangle([x+2,y-24,x+w-4,y-18],fill='#c9a35a')
            x+=w
    return im
add('files',512,256,lib)
def boxes():
    im=Image.new('RGBA',(512,256),'#1a1410');d=ImageDraw.Draw(im);r=random.Random(19)
    for row in range(2):
        for i in range(6):
            x=i*85+2;y=row*128+r.randrange(6,16);c=r.choice(['#9b7f58','#8d7350','#a68b63','#7d6748']);d.rectangle([x,y,x+80,row*128+126],fill=c);d.rectangle([x+18,y+26,x+62,y+58],fill='#e1d9c4');d.text((x+40,y+42),str(r.randrange(1901,2020)),font=fo('fira700',24),fill='#2b2620',anchor='mm');d.ellipse([x+33,y+74,x+47,y+86],fill='#2a2018')
    return grime(im,.4,2)
add('boxes',512,256,boxes)
def carpet():
    w,h=512,768;im=Image.new('RGBA',(w,h),'#4a0f12');d=ImageDraw.Draw(im);d.rectangle([18,18,w-19,h-19],fill='#170a0c');d.rectangle([30,30,w-31,h-31],fill='#6d1a1a')
    def horn(x,y,s,c,lw):
        for q in range(4):
            a=q*math.pi/2
            for f in(-1,1):
                pts=[]
                for t in np.linspace(0,1,26):
                    if t<.4: px,py=0,-s*(.12+t)
                    else:
                        u=(t-.4)/.6*math.pi*1.55;px=f*s*(.27-.27*math.cos(u));py=-s*.55-s*.3*math.sin(u)
                    pts.append((x+px*math.cos(a)-py*math.sin(a),y+px*math.sin(a)+py*math.cos(a)))
                d.line(pts,fill=c,width=lw,joint='curve')
        d.ellipse([x-s*.12,y-s*.12,x+s*.12,y+s*.12],fill=c)
    for i in range(3):
        y=150+i*234;d.polygon([(w/2,y-128),(w/2+150,y),(w/2,y+128),(w/2-150,y)],fill='#1c0d10');horn(w/2,y,92,'#c9a35a',12)
        for sx in(-1,1): horn(w/2+sx*180,y+117 if i<2 else y-117,34,'#b98b4a',6)
    for i in range(12):
        for y in(52,h-52): horn(58+i*36,y,15,'#b98b4a',3)
    return grime(im,.35,6)
add('kilem',512,768,carpet)
def drawing():
    im=Image.new('RGBA',(256,192),'#e9e3d2');d=ImageDraw.Draw(im)
    d.line([(128,170),(120,90),(100,40)],fill='#3b6fb0',width=5);d.line([(128,170),(138,90),(158,40)],fill='#3b6fb0',width=5);d.ellipse([100,14,156,68],outline='#d99b1c',width=7);d.line([(10,172),(246,170)],fill='#7a4b2a',width=4)
    for x,h in((50,44),(200,52),(222,34)): d.ellipse([x-7,172-h-14,x+7,172-h],outline='#333',width=3);d.line([(x,172-h),(x,146)],fill='#333',width=3);d.line([(x,146),(x-8,170)],fill='#333',width=3);d.line([(x,146),(x+8,170)],fill='#333',width=3);d.line([(x-11,172-h+12),(x+11,172-h+12)],fill='#333',width=3)
    return grime(im,.3,7)
add('kid',256,192,drawing)
def ornfence():
    # чёрно-золотая ограда бульвара: повторяемая секция 1.0 x 0.5
    w,h=512,256;K=2;im=Image.new('RGBA',(w*K,h*K));d=ImageDraw.Draw(im);W=w*K;H=h*K
    def curl(cx,cy,s,f,g,c,lw):
        pts=[]
        for t in np.linspace(0,1,60):
            a=t*math.pi*3.1;r=s*(1-t*.82);pts.append((cx+f*r*math.cos(a+math.pi),cy+g*r*math.sin(a+math.pi)))
        d.line(pts,fill=c,width=lw,joint='curve')
    bl=(16,15,15,255);go=(150,112,48,255)
    for i in range(4):
        x=W/4*(i+.5)
        for f in(-1,1):
            curl(x+f*W*.055,H*.30,W*.052,f,1,bl,15);curl(x+f*W*.055,H*.72,W*.052,f,-1,bl,15);curl(x+f*W*.03,H*.52,W*.035,f,1,go,9)
        d.line([(x,0),(x,H)],fill=bl,width=12)
        d.polygon([(x,H*.12),(x+22,H*.24),(x,H*.36),(x-22,H*.24)],fill=go);d.polygon([(x,H*.64),(x+26,H*.78),(x,H*.92),(x-26,H*.78)],fill=go)
        for dx in(-1,1): d.ellipse([x+dx*34-11,H*.5-11,x+dx*34+11,H*.5+11],fill=go)
    for i in range(5): x=W/4*i;d.line([(x,0),(x,H)],fill=bl,width=9)
    return im.resize((w,h),Image.LANCZOS)
add('fence',512,256,ornfence)
def wire():
    w,h=256,256;im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
    for i in range(-1,5): d.ellipse([i*64-22,22,i*64+130,h-22],outline=(70,66,62,255),width=3)
    r=random.Random(2)
    for _ in range(70):
        i=r.randrange(-1,5);a=r.uniform(0,6.28);x=i*64+54+76*math.cos(a);y=h/2+(h/2-23)*math.sin(a);d.line([(x-6,y-6),(x+6,y+6)],fill=(120,114,106,255),width=2);d.line([(x-6,y+6),(x+6,y-6)],fill=(120,114,106,255),width=2)
    return im
add('wire',256,256,wire)
def mesh_():
    im=Image.new('RGBA',(128,128));d=ImageDraw.Draw(im)
    for i in range(-4,9): d.line([(i*32,0),(i*32+128,128)],fill=(92,94,96,255),width=3);d.line([(i*32+128,0),(i*32,128)],fill=(92,94,96,255),width=3)
    return im
add('mesh',128,128,mesh_)
def ad():
    im=Image.new('RGBA',(768,192),'#e9ebec');d=ImageDraw.Draw(im);d.ellipse([30,26,170,166],fill='#1553a8');d.text((100,96),'Q',font=fo('fira900',120),fill='#fff',anchor='mm');d.text((470,98),'QOSTAR',font=fo('fira900',150),fill='#22303c',anchor='mm');return grime(im,.45,9)
add('ad',768,192,ad)
def tv():
    im=Image.new('RGBA',(128,96),'#0c1013');d=ImageDraw.Draw(im);d.rectangle([6,6,121,89],fill='#1a2326');return im
add('tv',128,96,tv)
# ——— ЛРТ ———
def stname(id,a,b):
    def f():
        im=Image.new('RGBA',(768,160));d=ImageDraw.Draw(im);d.text((384,58),a,font=fit(d,a,'fira700',92,740),fill='#f4f6f7',anchor='mm');d.text((384,126),b,font=fit(d,b,'fira700',46,740),fill='#dfe5e8',anchor='mm');return im
    add(id,768,160,f)
stname('lrt_bai','Алтын Ұя','Altyn Uya');stname('lrt_syg','Сығанақ','Syganaq')
def totem(id,a,b):
    def f():
        im=Image.new('RGBA',(128,512),'#3c4146');d=ImageDraw.Draw(im);d.rectangle([0,0,128,86],fill='#16a3c4');d.polygon([(64,8),(96,26),(64,44),(32,26)],outline='#e2b13c',width=5);d.text((64,66),'АСТАНА ЛРТ',font=fo('fira700',24),fill='#fff',anchor='mm')
        t=Image.new('RGBA',(250,70));e=ImageDraw.Draw(t);e.text((4,4),a,font=fit(e,a,'fira700',36,240),fill='#fff');e.text((4,42),b,font=fit(e,b,'fira700',20,240),fill='#cfd6da');t=t.rotate(-90,expand=True);im.alpha_composite(t,(30,96))
        d.rectangle([36,352,92,404],fill='#1c1f22');d.text((64,378),'A',font=fo('fira900',46),fill='#fff',anchor='mm');d.rectangle([0,414,128,432],fill='#16a3c4');d.rectangle([14,440,114,504],fill='#e9ecec');d.line([(22,496),(40,470),(52,452),(104,460)],fill='#14843c',width=4);return grime(im,.3,3)
    add(id,128,512,f)
totem('tot_bai','Алтын Ұя','Altyn Uya');totem('tot_syg','Сығанақ','Syganaq')
def linemap():
    im=Image.new('RGBA',(1024,128),'#eef1f1');d=ImageDraw.Draw(im);N=['Арена','Жекпе-жек сарайы','Сығанақ','Алтын Ұя','Министрліктер үйі','Ұлттық музей','Театр','Нұрлы жол'];d.line([(60,84),(964,84)],fill='#14843c',width=9)
    for i,n in enumerate(N):
        x=70+i*126;d.ellipse([x-13,71,x+13,97],fill='#fff',outline='#14843c',width=6);d.text((x,42),n,font=fit(d,n,'fira700',22,120),fill='#1d2427',anchor='mm')
    return grime(im,.4,4)
add('linemap',1024,128,linemap)
def livery():
    w,h=1024,256;im=Image.new('RGBA',(w,h),'#18a7c2');d=ImageDraw.Draw(im);r=random.Random(12)
    def dia(x,y,s,c,wd=0):
        p=[(x,y-s),(x+s,y),(x,y+s),(x-s,y)]
        if wd: d.line(p+[p[0],p[1]],fill=c,width=wd,joint='curve')
        else: d.polygon(p,fill=c)
    for i in range(9): dia(i*128+20,h+8,96,'#0f86ad' if i%2 else '#2cc0d6')
    for i in range(8):
        x=i*128+70;c=['#e59b22','#123f86','#bfeaf0'][i%3];dia(x,150+(i%2)*34,38,c,11);dia(x,150+(i%2)*34,13,c)
        if i%2: dia(x+62,96,15,'#bfeaf0',5)
        else:
            for f in(-1,1):
                for g in(-1,1): d.arc([x+60+f*14-13,92+g*14-13,x+60+f*14+13,92+g*14+13],0,360,fill='#d5f1f5',width=4)
    return grime(im,.4,5)
add('livery',1024,256,livery)
def ledt():
    im=Image.new('RGBA',(384,64),'#07090a');d=ImageDraw.Draw(im);d.text((192,33),'НҰРЛЫ ЖОЛ — ӘУЕЖАЙ',font=fo('fira700',38),fill='#ffb52e',anchor='mm');return im
add('led',384,64,ledt)
graf('g_lrt',640,200,['ПОЕЗД ВСТАЁТ','ОНИ СЛЕЗАЮТ С КРЫШИ'],(150,20,14,240),seed=17)
def palm():
    im=Image.new('RGBA',(256,256));d=ImageDraw.Draw(im);d.ellipse([4,4,251,251],fill='#8a5f22');d.ellipse([16,16,239,239],fill='#c8963c');c='#5a3a12';d.rounded_rectangle([92,120,168,206],30,fill=c)
    for x0,y0,x1,y1,w in((98,140,82,72,17),(118,130,112,48,18),(138,130,142,50,18),(157,138,170,72,16),(162,180,204,142,18)): d.line([(x0,y0),(x1,y1)],fill=c,width=w);d.ellipse([x1-w/2,y1-w/2,x1+w/2,y1+w/2],fill=c)
    return im
add('palm',256,256,palm)
# ——— ядерная зима: приказы, пайки, надписи ———
board('stopz',768,192,[('ТОҚТА! КҮЗЕТІЛЕТІН АЙМАҚ',.72),('СТОП! ОХРАНЯЕМАЯ ЗОНА · ПРОХОДА НЕТ',.5)],'#a3150f','#f4f1e6',.75)
board('food1',384,192,[('АЗЫҚ ЖОҚ',.8),('ПРОДОВОЛЬСТВИЯ НЕТ',.56)],'#d9d4c2','#1b1612',.8)
board('loot',768,192,[('ТОНАУҒА ТЫЙЫМ САЛЫНАДЫ',.72),('МАРОДЁРСТВО КАРАЕТСЯ',.72)],'#17130a','#e6b400',.8)
board('ration',512,384,[('ТӘУЛІКТІК ҮЛЕС',.7),('СУТОЧНАЯ НОРМА',.7),('НАН · ХЛЕБ   150 г',.8),('СУ · ВОДА   1 л',.8),('БАЛАЛАРҒА · ДЕТЯМ  ×2',.6)],'#e0dac8','#1b1612',.75,'fira700')
board('water',512,128,['СУ · ВОДА  06:00–08:00'],'#123f86','#eef2f4',.7)
graf('g_nofood',640,220,['АЗЫҚ ЖОҚ. АЛЫП КЕТКЕН','ЕДЫ НЕТ. ВЫНЕСЛИ ВСЁ'],(24,22,22,235),seed=31)
graf('g_loot',768,200,['БІЗДЕ БАЛАЛАР БАР. АТПАҢДАР','ЗДЕСЬ ДЕТИ. НЕ СТРЕЛЯЙТЕ'],(150,20,14,240),seed=33)
for _i,_n in enumerate(('Ерлан, 34','Белгісіз · Неизвестная','Дәулет пен Мира')): board('name%d'%(_i+1),192,96,[(_n,.9)],'#8d7350','#1c1510',.5,'caveat')
board('exity',512,60,['←  ШЫҒУ · ВЫХОД  →'],'#e0a200','#17130a',.55)
board('syg_st',512,96,['Сығанақ көшесі'],'#123f86','#eef2f4',.5)
W_=(232,228,216,238);RD=(150,20,14,240);BK=(24,22,22,238)
graf('e_lrt',576,165,['ДОСТРОИЛИ.','А ЕХАТЬ УЖЕ НЕКУДА'],RD,seed=41)
graf('e_bus',480,150,['АВТОБУС БУДЕТ','ЧЕРЕЗ 5 МИНУТ'],W_,'fira700',0,42)
graf('e_bus2',288,67,['жду с войны'],BK,'caveat',0,43)
graf('e_wind',576,97,['ВЕТЕР БЫЛ И ДО ВОЙНЫ'],W_,seed=44)
graf('e_baur',576,150,['БАУРСАКИ КОНЧИЛИСЬ.','НАДЕЖДА ЕЩЁ ЕСТЬ'],W_,'caveat',0,45)
graf('e_flat',480,187,['СДАМ КВАРТИРУ. 75 ЭТАЖ','ЛИФТ НЕ РАБОТАЕТ'],W_,'fira700',0,46)
graf('e_blink',480,112,['НЕ МОРГАЙ'],RD,seed=47)
graf('e_smile',576,150,['СЕГОДНЯ ОДИН ИЗ НИХ','УЛЫБНУЛСЯ'],BK,'caveat',0,48)
graf('e_spring',480,90,['КӨКТЕМ КЕЛЕДІ'],(38,150,92,250),'fira700',0,49)
graf('e_maks',480,82,['ИМЯ БЫЛ ЗДЕСЬ'],BK,'fira900',1,50)
graf('e_nurd',480,142,['НУРДАУЛЕТ,','ВЕРНИ ТУШЁНКУ'],RD,seed=51)
graf('e_moat',480,142,['МОАТАЗ СКАЗАЛ:','«Я УЖЕ ВЫЕХАЛ»'],BK,'fira700',0,52)
def arkar(W,H):
    def f():
        im=Image.new('RGBA',(W,H),'#0a0f1c');d=ImageDraw.Draw(im)
        for y in range(H): k=y/H;d.line([(0,y),(W,y)],fill=(int(10+14*k),int(15+22*k),int(28+34*k)))
        mk=Image.open('/home/claude/ayaz3/assets/arkar/mark.png');wd=Image.open('/home/claude/ayaz3/assets/arkar/word.png')
        big=mk.resize((int(H*1.25),)*2,Image.LANCZOS);big.putalpha(big.split()[3].point(lambda v:v*.07));im.alpha_composite(big,(int(W*.52),int(H*.02)))
        s=int(H*.30);im.alpha_composite(mk.resize((s,s),Image.LANCZOS),(int(W*.07),int(H*.14)));ww=int(W*.52);im.alpha_composite(wd.resize((ww,int(ww*40/288.46)),Image.LANCZOS),(int(W*.07)+s+int(W*.035),int(H*.29-ww*20/288.46)))
        d.text((W*.07,H*.62),'Әр жүйеде — дәлдік.',font=fo('fira700',int(H*.105)),fill='#f4f1ea',anchor='lm');d.text((W*.07,H*.77),'Точность в каждой системе.',font=fo('fira700',int(H*.085)),fill='#9fb0c4',anchor='lm')
        d.line([(W*.07,H*.89),(W*.93,H*.89)],fill='#5c6c82',width=2)
        return grime(im,.30,77)
    return f
add('arkar',704,352,arkar(704,352))
board('samgau',512,72,['SAMGAU-1'],(214,214,208,255),'#141820',.35,'fira900')
graf('e_nurs',288,105,['НУРДАУЛЕТ,','ВЕРНИ ТУШЁНКУ'],RD,'fira700',0,61)
graf('e_moas',288,105,['МОАТАЗ СКАЗАЛ:','«Я УЖЕ ВЫЕХАЛ»'],BK,'fira700',0,62)
board('e_prez',576,184,['ФАМИЛИЯ','В КОМЕНДАНТЫ'],(232,230,222,255),'#174a9c',.32,'fira900')
# упаковка в атлас
SZ=(2560,3712)
def pack():
    it=sorted(S.items(),key=lambda q:(-q[1][1],-q[1][0]));G=8;n=SZ[0]//G;sk=[0]*n;R={}
    for k,(w,h,_) in it:
        c=-(-(w+6)//G);best=min(range(n-c+1),key=lambda i:(max(sk[i:i+c]),i));y=max(sk[best:best+c]);R[k]=(best*G+3,y+3,w,h)
        for i in range(best,best+c): sk[i]=y+h+6
    assert max(sk)<SZ[1],(max(sk),);return R
RECT=pack()
def uv(k,flip=False):
    x,y,w,h=RECT[k];a,b,c,d=x/SZ[0],(y+h)/SZ[1],(x+w)/SZ[0],y/SZ[1];return [(a,b),(c,b),(c,d),(a,d)]
if __name__=='__main__':
    A=Image.new('RGBA',SZ)
    for k,(x,y,w,h) in RECT.items():
        im=S[k][2]();im=im.convert('RGBA')
        # растянуть цвет под прозрачные края, чтобы не было тёмной каймы
        A.paste(im,(x,y))
    a=np.asarray(A).copy();rgb=a[...,:3].astype('float32');al=a[...,3:].astype('float32')/255
    import cv2
    bl=rgb*al;w=al.copy()
    for s in(3,9,25):
        b=cv2.blur(rgb*al,(s,s));q=cv2.blur(al[...,0],(s,s))[...,None];f=np.where(q>1e-3,b/np.maximum(q,1e-3),rgb);m=(al<.05)&(q>1e-3)&(w<.05);rgb=np.where(m,f,rgb);w=np.maximum(w,m)
    a[...,:3]=rgb.clip(0,255);Image.fromarray(a).save('/home/claude/ayaz3/build/sign.png');Image.fromarray(a).save('/home/claude/ayaz3/site/t/sign.webp',quality=90,alpha_quality=95,method=5,exact=True)
    bg=Image.new('RGBA',SZ,'#8a8f94');bg.alpha_composite(Image.fromarray(a));bg.convert('RGB').resize((1280,1280)).save('/tmp/sign.jpg',quality=85)
