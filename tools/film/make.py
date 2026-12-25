# сборка: кадры + звук → mp4. python3 make.py [crf] [титры]
import os,sys,subprocess,glob
sys.path.insert(0,'/home/claude/ayaz3/film');from subs import SUBS,ORDER
crf=sys.argv[1] if len(sys.argv)>1 else '26';os.makedirs('/tmp/all',exist_ok=True);[os.remove(f) for f in glob.glob('/tmp/all/*')]
n=0
for o in ORDER:
    for f in sorted(glob.glob(f'/tmp/fr/{o}/*.jpg')): os.symlink(f,f'/tmp/all/{n:05d}.jpg');n+=1
print('кадров',n,'секунд',n/24)
os.makedirs('/home/claude/ayaz3/site/film',exist_ok=True);O='/home/claude/ayaz3/site/film/ayaz.mp4'
A=['-framerate','24','-i','/tmp/all/%05d.jpg','-i','/tmp/snd/film.wav']
subprocess.run(['ffmpeg','-v','error','-y',*A,'-vf','hqdn3d=1.2:1:2:2,format=yuv420p','-c:v','libx264','-preset','slow','-tune','animation','-crf',crf,'-maxrate','2200k','-bufsize','5000k','-profile:v','high','-level','4.0','-g','96','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',O],check=True);print(round(os.path.getsize(O)/1e6,2),'МБ')
M_=O.replace('.mp4','_m.mp4');subprocess.run(['ffmpeg','-v','error','-y',*A,'-vf','hqdn3d=2:1.5:3:3,scale=1120:-2:flags=area,format=yuv420p','-c:v','libx264','-preset','slow','-crf','28','-maxrate','1000k','-bufsize','2600k','-profile:v','main','-level','3.2','-g','96','-c:a','aac','-b:a','112k','-shortest','-movflags','+faststart',M_],check=True);print('телефон',round(os.path.getsize(M_)/1e6,2),'МБ')
def ts(t): return f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
open('/tmp/s.ass','w').write('[Script Info]\nPlayResX: 1440\nPlayResY: 664\nWrapStyle: 0\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: D,Fira Sans Extra Condensed,42,&H00F2EFEA,&H00101010,&H80000000,1,2.4,1,2,120,120,30\n[Events]\nFormat: Start,End,Style,Text\n'+''.join(f'Dialogue: {ts(a)},{ts(b)},D,{{\\fad(180,180)}}{r}\n' for a,b,r,k in SUBS))
subprocess.run(['ffmpeg','-v','error','-y','-i',O,'-vf','ass=/tmp/s.ass:fontsdir=/tmp/fonts','-c:v','libx264','-preset','medium','-crf','24','-maxrate','2600k','-bufsize','6000k','-c:a','copy','-movflags','+faststart','/tmp/out/AYAZ-multik.mp4'],check=True);print(round(os.path.getsize('/tmp/out/AYAZ-multik.mp4')/1e6,2),'МБ')
