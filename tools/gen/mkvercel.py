"""Сборка сайта: site/ -> vercel/. Один сжатый js-файл, адреса файлов с отпечатком содержимого (браузер хранит их год, меняется файл — меняется адрес)."""
import os,shutil,json,hashlib,gzip,re,subprocess
B='/home/claude/ayaz3/';S=B+'site/';V=B+'vercel/';shutil.rmtree(V,ignore_errors=True);os.makedirs(V+'js')
for d in('t','tm','w','snd','app','film'): os.path.isdir(S+d) and shutil.copytree(S+d,V+d)
subprocess.run([B+'node_modules/.bin/esbuild',S+'js/game.js','--bundle','--minify','--format=esm','--target=es2022','--legal-comments=none','--outfile='+V+'js/ayaz.js'],check=True,cwd=B)
VH={}
for r,_,F in os.walk(V):
    for f in sorted(F):
        p=os.path.join(r,f);k=p[len(V):];b=open(p,'rb').read();VH[k]=[hashlib.sha1(b).hexdigest()[:8],len(gzip.compress(b,6)) if f.endswith(('.json','.js')) else len(b)]
u=lambda p:p+'?v='+VH[p][0]
TV=hashlib.sha1(''.join(VH[k][0] for k in sorted(VH) if k.startswith('w/t/')).encode()).hexdigest()[:8]
h=open(S+'index.html').read()
h=re.sub(r'<script type="importmap">.*?</script>\n','',h);h=h.replace('url(w/menu.webp)',f'url({u("w/menu.webp")})').replace('<script type="module" src="./js/game.js"></script>','')
a='<!--VH-->';assert a in h
h=h.replace(a,f'<link rel="preload" as="image" href="{u("w/menu.webp")}" fetchpriority="high"><script type="module" src="{u("js/ayaz.js")}"></script>\n<script>window.VH={json.dumps({k:v for k,v in sorted(VH.items()) if not k.startswith(("js/","app/","w/t/"))},separators=(",",":"))};window.AU=p=>VH[p]?p+"?v="+VH[p][0]:p.startsWith("w/t/")?p+"?v={TV}":p;window.PRE={{}};{{const low=matchMedia("(pointer:coarse)").matches&&Math.min(screen.width,screen.height)<900||/[?&]low/.test(location.search);for(const p of["w/a.bin","w/level.json","w/r/guns.bin"]){{const q=PRE[p]=fetch(AU(p),{{priority:"low"}});q.catch(()=>{{}})}}}}</script>')
open(V+'index.html','w').write(h);shutil.copytree(S+'api',V+'api')
json.dump({"cleanUrls":True,"headers":[{"source":"/(t|tm|w|snd|js|film)/(.*)","headers":[{"key":"Cache-Control","value":"public, max-age=31536000, immutable"}]}]},open(V+'vercel.json','w'),indent=1)
g=lambda L:round(sum(VH[k][1] for k in VH if any(k.startswith(q) for q in L))/1e6,2)
print('до меню',round((VH['js/ayaz.js'][1]+VH['w/menu.webp'][1]+len(gzip.compress(h.encode())))/1e6,2),'МБ; до игры на телефоне',g(['js/','tm/','w/a.','w/level','w/r/guns.bin','w/r/guns_c_l','w/r/guns_n_l','w/r/hands_l','w/r/hands_R_c_l','w/r/hands_L_c_l','w/r/gh1_l','w/r/gh1_c_l','w/r/lis_l','w/r/lis_c_l','w/r/fz','w/mask','w/gl','w/menu']),'МБ; в фоне',g(['w/b.','w/c.','w/lm','snd/']),'МБ')
