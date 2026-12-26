"""Озвучка нового сюжета: python3 gen/voice3.py ru файл.mp3 | kk файл.mp3. Файлы собраны в ElevenLabs, времена в build/vox3/t_*.txt
Каждая реплика режется по настоящему концу речи: случайные щелчки после слова убраны, хвост затухает плавно (комната 0.3 с), дальше тишина"""
import sys,json,subprocess
import numpy as np
SR=44100;B='/home/claude/ayaz3/site/snd/';l,f=sys.argv[1:3];V=json.load(open(B+'voices.json'));rg=np.random.default_rng(4)
META=['-metadata','title=AYAZ game voice, elevenlabs.io','-metadata','comment=AI-generated voice (ElevenLabs). digitalSourceType=trainedAlgorithmicMedia']
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(np.float64)
n10=SR//100;db=lambda y:20*np.log10(np.sqrt((y[:len(y)//n10*n10].reshape(-1,n10)**2).mean(1))+1e-7)
# короткий отзвук комнаты: конец слова не обрывается в пустоту
m=int(.34*SR);t=np.arange(m)/SR;ir=rg.standard_normal(m)*np.exp(-t*6.9/.30);ir=np.convolve(ir,np.ones(5)/5,'same');ir[:int(.006*SR)]=0;ir/=np.sqrt((ir**2).sum())
def segs(w,th,join=6):
    S=[]
    for i in np.flatnonzero(w>th):
        if S and i-S[-1][1]<join:S[-1][1]=i+1
        else:S.append([i,i+1])
    return S
rep=[]
for q in open(f'/home/claude/ayaz3/build/vox3/t_{l}.txt').read().split():
    k,a,d=q.split(':');s=max(0,int((float(a)-.45)*SR));y=x[s:int((float(a)+float(d)+.55)*SR)].copy();w=db(y);pk=np.percentile(w,95);S=segs(w,pk-30);cut=0
    # одиночный тихий щелчок после паузы это не речь
    while len(S)>1 and S[-1][1]-S[-1][0]<=5 and w[S[-1][0]:S[-1][1]].max()<pk-21 and S[-1][0]-S[-2][1]>=15:S.pop();cut+=1
    while len(S)>1 and S[0][1]-S[0][0]<=4 and w[S[0][0]:S[0][1]].max()<pk-21 and S[1][0]-S[0][1]>=15:S.pop(0);cut+=1
    b=max(0,S[0][0]*n10-int(.07*SR));e=S[-1][1]*n10+int(.02*SR)
    fd=int(.26*SR);g=np.ones(len(y));g[e:]=0;c=min(fd,len(y)-e);g[e:e+c]=(.5+.5*np.cos(np.pi*np.arange(c)/fd))**1.4
    z=np.concatenate([(y*g)[b:],np.zeros(int(.4*SR))]);r=np.convolve(z,ir)[:len(z)]*.085;z=z+r
    end=min(len(z),e-b+int(.52*SR));z=z[:end];o=int(.12*SR);z[-o:]*=.5+.5*np.cos(np.pi*np.arange(o)/o);i=int(.025*SR);z[:i]*=.5-.5*np.cos(np.pi*np.arange(i)/i)
    z=np.concatenate([z,np.zeros(int(.08*SR))]);p=np.abs(z).max();z*=min(1,.97/p)
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','96k',*META,f'{B}{l}_{k}.mp3'],input=z.astype(np.float32).tobytes(),check=True)
    if k not in V[l]: V[l].append(k)
    if cut:rep.append(k)
json.dump(V,open(B+'voices.json','w'));print(l,len(V[l]),'убраны щелчки в:',rep)
