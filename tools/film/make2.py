# сборка нового мультика: немое видео для игры (большое и для телефона), звук на двух языках, готовый ролик с титрами
import os,sys,subprocess,glob,json;sys.path.insert(0,'/home/claude/ayaz3/film')
from order import ORDER,TOTAL
from shots import SHOTS
R=lambda *a:subprocess.run(['ffmpeg','-v','error','-y',*a],check=True);mb=lambda f:print(f,round(os.path.getsize(f)/1e6,2),'МБ')
os.makedirs('/tmp/all',exist_ok=True);[os.remove(f) for f in glob.glob('/tmp/all/*')];n=0
for o in ORDER:
    F=sorted(glob.glob(f'/tmp/fr/{o}/*.jpg'));w=round(SHOTS[o]['dur']*24);assert len(F)>=w,(o,len(F),w)
    for f in F[:w]: os.symlink(f,f'/tmp/all/{n:05d}.jpg');n+=1
print('кадров',n,n/24,TOTAL);S='/home/claude/ayaz3/site/film/';A=['-framerate','24','-i','/tmp/all/%05d.jpg'];V=sys.argv[1] if len(sys.argv)>1 else '1'
if 'a' not in sys.argv[2:]:
    R(*A,'-vf','hqdn3d=1.2:1:2:2,format=yuv420p','-c:v','libx264','-preset','slow','-tune','animation','-crf','25','-maxrate','2300k','-bufsize','5200k','-profile:v','high','-level','4.0','-g','72','-an','-movflags','+faststart',S+f'm{V}.mp4');mb(S+f'm{V}.mp4')
    R(*A,'-vf','hqdn3d=2:1.5:3:3,scale=1120:-2:flags=area,format=yuv420p','-c:v','libx264','-preset','slow','-crf','28','-maxrate','1000k','-bufsize','2600k','-profile:v','main','-level','3.2','-g','72','-an','-movflags','+faststart',S+f'm{V}_p.mp4');mb(S+f'm{V}_p.mp4')
SUB=json.load(open('/tmp/snd/subs.json'));ts=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
for l in('ru','kk'):
    R('-i',f'/tmp/snd/{l}.wav','-c:a','libmp3lame','-b:a','128k',S+f'{l}{V}.mp3');mb(S+f'{l}{V}.mp3')
    open(f'/tmp/{l}.ass','w').write('[Script Info]\nPlayResX: 1440\nPlayResY: 664\nWrapStyle: 0\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: D,Fira Sans Extra Condensed,40,&H00F2EFEA,&H00101010,&H80000000,1,2.4,1,2,120,120,26\n[Events]\nFormat: Start,End,Style,Text\n'+''.join(f'Dialogue: {ts(a)},{ts(b)},D,{{\\fad(180,180)}}{r}\n' for a,b,r in SUB[l]))
    D_=f'/tmp/out/AYAZ-multik-{l}.mp4'
    if 'a' in sys.argv[2:] and os.path.exists(D_): R('-i',D_,'-i',f'/tmp/snd/{l}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart','/tmp/out/t.mp4');os.replace('/tmp/out/t.mp4',D_);mb(D_)
    elif l=='ru' or 'kk' in sys.argv[2:]: R('-i',S+f'm{V}.mp4','-i',f'/tmp/snd/{l}.wav','-vf',f'ass=/tmp/{l}.ass:fontsdir=/tmp/fonts','-c:v','libx264','-preset','medium','-crf','23','-maxrate','2800k','-bufsize','6000k','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',f'/tmp/out/AYAZ-multik-{l}.mp4');mb(f'/tmp/out/AYAZ-multik-{l}.mp4')
