"""Озвучка нового сюжета: python3 gen/voice3.py ru файл.mp3 | kk файл.mp3. Файлы собраны в ElevenLabs, времена в build/vox3/t_*.txt"""
import sys,json,subprocess,os
B='/home/claude/ayaz3/site/snd/';l,f=sys.argv[1:3];V=json.load(open(B+'voices.json'))
META=['-metadata','title=AYAZ game voice, elevenlabs.io','-metadata','comment=AI-generated voice (ElevenLabs). digitalSourceType=trainedAlgorithmicMedia']
for q in open(f'/home/claude/ayaz3/build/vox3/t_{l}.txt').read().split():
    k,a,d=q.split(':');subprocess.run(['ffmpeg','-y','-v','error','-ss',str(max(0,float(a)-.05)),'-t',str(float(d)+.35),'-i',f,'-ac','1','-ar','44100','-b:a','80k',*META,f'{B}{l}_{k}.mp3'],check=True)
    if k not in V[l]: V[l].append(k)
json.dump(V,open(B+'voices.json','w'));print(l,len(V[l]))
