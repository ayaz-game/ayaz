"""лёгкие текстуры: с них игра стартует; на компьютере потом подменяются полными"""
import os,shutil
from PIL import Image
S='/home/claude/ayaz3/site/';shutil.rmtree(S+'tm',ignore_errors=True);os.makedirs(S+'tm')
for f in sorted(os.listdir(S+'t')):
    im=Image.open(S+'t/'+f);w,h=im.size;k=.7 if f.startswith('sign') else .5 if max(w,h)>=1024 else 1;im=im.resize((int(w*k)//4*4,int(h*k)//4*4),Image.LANCZOS) if k<1 else im
    im.save(S+'tm/'+f,quality=82 if f.endswith('jpg') else 80,**({'method':6,'exact':True,'alpha_quality':80} if f.endswith('webp') else{'optimize':True}))
print(sum(os.path.getsize(S+'tm/'+f) for f in os.listdir(S+'tm')))
