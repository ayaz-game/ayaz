from fontTools.ttLib import TTFont
from fontTools.merge import Merger
import glob,os
D='/home/claude/ayaz/node_modules/@fontsource/fira-sans-extra-condensed/files/'
for w in('700','900'):
    fs=[]
    for s in('latin','latin-ext','cyrillic','cyrillic-ext'):
        f=TTFont(D+f'fira-sans-extra-condensed-{s}-{w}-normal.woff');f.flavor=None
        for t in('GSUB','GPOS','GDEF','kern'): 
            if t in f: del f[t]
        o=f'/tmp/f_{s}_{w}.ttf';f.save(o);fs.append(o)
    m=Merger().merge(fs);m.save(f'/home/claude/ayaz3/fonts/fira{w}.ttf')
D='/home/claude/ayaz/node_modules/@fontsource/caveat/files/';fs=[]
for s in('latin','cyrillic','cyrillic-ext'):
    p=D+f'caveat-{s}-700-normal.woff'
    if not os.path.exists(p): print('no',p);continue
    f=TTFont(p);f.flavor=None
    for t in('GSUB','GPOS','GDEF','kern'):
        if t in f: del f[t]
    o=f'/tmp/c_{s}.ttf';f.save(o);fs.append(o)
Merger().merge(fs).save('/home/claude/ayaz3/fonts/caveat.ttf')
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(900,240),'white');d=ImageDraw.Draw(im)
for i,p in enumerate(['fira900','fira700','caveat']): d.text((10,8+i*74),'ЖЕРАСТЫ ӨТКЕЛІ ТОҚТА ДӘРІХАНА ҰҮҒҺІ Qazaq 7№',font=ImageFont.truetype(f'/home/claude/ayaz3/fonts/{p}.ttf',50),fill='black')
im.save('/tmp/font.png')
