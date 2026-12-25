"""Второй лист надписей: юг города (сад, ШАР, магазины). Первый лист трогать нельзя — на него завязан запечённый свет."""
import signs as A
from signs import *
_old=dict(A.S);OLD_SZ=A.SZ;OLD=dict(A.RECT);A.S.clear()
A.stname('lrt_bot','Ботаникалық бақ','Botanical Garden');A.stname('lrt_expo','Шар','Shar');A.totem('tot_bot','Ботаникалық бақ','Botanical Garden');A.totem('tot_expo','ШАР','Shar')
board('bot3',1024,72,['БОТАНИКАЛЫҚ САЯБАҚ'],'#00000000','#d9b45c',0);board('bot2',640,56,['BOTANICAL GARDEN'],'#00000000','#d9b45c',0);board('bot1',640,56,['БОТАНИЧЕСКИЙ САД'],'#00000000','#d9b45c',0)
board('fuel',768,128,['ЖАНАРМАЙ · АЗС'],'#0f6d5a');board('shop24',768,96,['ДҮКЕН 24 · КОФЕ'],'#b3261e');board('emh',768,112,['ЕМХАНА · ПОЛИКЛИНИКА № 9'],'#1c6b8a',icon=cross);board('apt',512,96,['ДӘРІХАНА · АПТЕКА'],'#1c8a4a',icon=cross)
board('univ',1024,96,['ӨНЕР УНИВЕРСИТЕТІ'],'#00000000','#6d5a34',0);board('mega',1024,160,['ALYP MALL'],'#00000000','#e8edf0',0);board('hall',768,96,['КОНЦЕРТ ЗАЛЫ · КОНЦЕРТНЫЙ ЗАЛ'],'#2a1c14','#e7c98a',.3)
board('nur',1024,160,[('ШАР',.9),('ЗДЕСЬ ТЕПЛО. ЗДЕСЬ ЛЮДИ',.55)],'#0c2b2e','#9fe8d8',.3);board('rules',512,384,[('ЕРЕЖЕ · ПРАВИЛА',.75),('Оружие стволом вниз',.6),('Едой делимся поровну',.6),('Свет не гасим никогда',.6)],'#d9d4c2','#1b1a16',.5)
board('med',512,112,['МЕДПУНКТ · ЖАННА'],'#f0f3f2','#b3261e',.4,icon=cup if 0 else None);board('radio',512,96,['РАДИО «НҰР» · 98.4'],'#15202b','#ffb52e',.4);board('green',512,96,['ЖЫЛЫЖАЙ · ОГОРОД'],'#1d5a33','#e6f2d8',.4);board('kitch',512,96,['АСХАНА · СТОЛОВАЯ'],'#7a3b16','#f5e3c8',.4)
board('lk1',768,112,['БІРІНШІ ҚАҚПА · ПЕРВЫЕ ВОРОТА'],'#c98a10','#17130a',.55);board('lk2',768,112,['ЕКІНШІ ҚАҚПА · ВТОРЫЕ ВОРОТА'],'#c98a10','#17130a',.55);board('insp',512,144,[('ТЕКСЕРУ · ДОСМОТР',.8),('қар қағып кір · стряхни снег',.5)],'#e4e0d2','#8c1c12',.5);board('karan',512,96,['КАРАНТИН · 21 КҮН'],'#e4e0d2','#b3261e',.5);board('arms',512,96,['ҚАРУ БӨЛМЕСІ · ОРУЖЕЙНАЯ'],'#2a2f2c','#e0a42a',.5);board('wat',512,96,['СУ · ВОДА · 2 Л В ДЕНЬ'],'#1c4f6b','#e8f1f2',.5);board('noc',512,96,['ТҮНДЕ ҚАҚПА АШЫЛМАЙДЫ'],'#8c1c12','#f3e9d8',.5);A.graf('g_expo',768,160,['ЖИВЫЕ — В ШАР','ТІРІЛЕР — ШАР-ДА'],'#c9361f',seed=11);A.graf('g_zver',768,160,['В САД НЕ ХОДИ','БАҚҚА КІРМЕ'],'#c9361f',seed=12);A.graf('g_arrow',512,128,['ШАР · 2 КМ'],'#e0a42a',seed=13);A.graf('g_light',768,128,['ТАМ ГОРИТ СВЕТ'],'#dfe6ea',seed=14)
poster('pe1',['#0c3b46','#2aa58c','#e9f3ee','#f2f7f4'],['БУДУЩЕЕ','ЭНЕРГИИ'],['Астана','мұрағат · архив'],seed=21);poster('pe2',['#e9e2cf','#c2571a','#24476b','#17130a'],['КОНЦЕРТ','ҚЫСҚЫ КЕШ'],['25 желтоқсан','19:00'],seed=22);poster('pe3',['#123a2a','#7fb069','#f1e8c8','#f4f1e2'],['САД','БАҚ'],['Орхидеи цветут','весь год'],seed=23)
for k in('azyk','dari','obmen','phone','gul','damhana','shash','exity','led','fence','p2','plate','yield','noent'):
    if k in _old: A.S[k]=_old[k]
S2=dict(A.S);A.SZ=(2048,2368);A.RECT=A.pack();SZ=A.SZ;RECT=A.RECT
if __name__=='__main__':
    import cv2
    I=Image.new('RGBA',SZ)
    for k,(x,y,w,h) in RECT.items(): I.paste(S2[k][2]().convert('RGBA'),(x,y))
    a=np.asarray(I).copy();rgb=a[...,:3].astype('float32');al=a[...,3:].astype('float32')/255;w=al.copy()
    for s in(3,9,25): b=cv2.blur(rgb*al,(s,s));q=cv2.blur(al[...,0],(s,s))[...,None];f=np.where(q>1e-3,b/np.maximum(q,1e-3),rgb);m=(al<.05)&(q>1e-3)&(w<.05);rgb=np.where(m,f,rgb);w=np.maximum(w,m)
    a[...,:3]=rgb.clip(0,255);Image.fromarray(a).save('/home/claude/ayaz3/site/t/sign2.webp',quality=88,alpha_quality=95,method=5,exact=True)
    im=Image.fromarray(a);im.resize((1432,1656),Image.LANCZOS).save('/home/claude/ayaz3/site/tm/sign2.webp',quality=78,alpha_quality=80,method=6,exact=True)
    bg=Image.new('RGBA',SZ,'#8a8f94');bg.alpha_composite(im);bg.convert('RGB').resize((900,900)).save('/tmp/sign2.jpg',quality=80);import os;print(max(y+h for x,y,w,h in RECT.values()),os.path.getsize('/home/claude/ayaz3/site/tm/sign2.webp'))
