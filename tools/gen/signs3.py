"""Третий лист надписей: аэропорт, трасса, долина"""
import signs as A
from signs import *
A.S.clear();B=board
B('term',1024,112,['НҰРСҰЛТАН НАЗАРБАЕВ ӘУЕЖАЙЫ' if 0 else 'АСТАНА ӘУЕЖАЙЫ · AIRPORT'],'#00000000','#dfe9ee',0)
B('dep',512,88,['ҰШУ · DEPARTURES'],'#15202b','#ffb52e',.3);B('gate',384,88,['ШЫҒУ · GATES'],'#ffb52e','#15202b',.3)
B('sched',640,448,[('РЕЙСТЕР · DEPARTURES',.62),('АЛМАТЫ      06:20   ОТМЕНЁН',.52),('ШЫМКЕНТ     06:45   ОТМЕНЁН',.52),('ЫСТАНБҰЛ    07:10   ОТМЕНЁН',.52),('СЕУЛ        07:30   ОТМЕНЁН',.52),('КЕЗ КЕЛГЕН  --:--   КҮТІҢІЗ',.52)],'#0a0e12','#ffb52e',.25)
B('chk',256,72,['ТІРКЕУ 1–24'],'#1c4f8a','#ffffff',.3);B('hang',512,96,['АҢҒАР 3 · АЭРОКЛУБ'],'#c98a10','#17130a',.35)
B('road1',640,224,[('ӘУЕЖАЙ  8 км',.8),('ASTANA AIRPORT',.6)],'#0f6d3a','#eef3ee',.4);B('road2',640,160,[('ӘУЕЖАЙ  2 км',.85)],'#0f6d3a','#eef3ee',.4)
B('val',768,224,[('РАХМАН ҚАЙНАРЫ',.85),('Рахмановские ключи · 1760 м',.5)],'#5a3a1c','#f3e2bd',.4)
B('warm',640,160,[('Мұнда жылы. Здесь тепло',.7),('Обувь снимать у порога',.5)],'#e9dcc0','#4a2f18',.4)
A.graf('g_que',768,160,['НЕ БЫЛО ОЧЕРЕДИ','БЫЛА ДАВКА'],'#c9361f',seed=31);A.graf('g_pil',768,128,['ПИЛОТ, ТЫ ГДЕ'],'#e8e8e8',seed=32);A.graf('g_run',512,128,['ТИШЕ ИДИ'],'#c9361f',seed=33)
A.graf('reg',512,96,['UP-A1720' if 0 else 'UP-LA172'],'#14303f',seed=2)
S3=dict(A.S);A.SZ=(1824,1120);A.RECT=A.pack();SZ=A.SZ;RECT=A.RECT
if __name__=='__main__':
    import cv2,os
    I=Image.new('RGBA',SZ)
    for k,(x,y,w,h) in RECT.items(): I.paste(S3[k][2]().convert('RGBA'),(x,y))
    a=np.asarray(I).copy();rgb=a[...,:3].astype('float32');al=a[...,3:].astype('float32')/255;b=cv2.blur(rgb*al,(9,9));q=cv2.blur(al[...,0],(9,9))[...,None];rgb=np.where((al<.05)&(q>1e-3),b/np.maximum(q,1e-3),rgb);a[...,:3]=rgb.clip(0,255);im=Image.fromarray(a)
    for d,k,ql in(('t',1,88),('tm',.75,80)): im.resize((int(SZ[0]*k),int(SZ[1]*k)),Image.LANCZOS).save(f'/home/claude/ayaz3/site/{d}/sign3.webp',quality=ql,alpha_quality=90,method=5,exact=True)
    bg=Image.new('RGBA',SZ,'#8a8f94');bg.alpha_composite(im);bg.convert('RGB').save('/tmp/sign3.jpg',quality=80);print(max(y+h for x,y,w,h in RECT.values()),os.path.getsize('/home/claude/ayaz3/site/tm/sign3.webp'))
