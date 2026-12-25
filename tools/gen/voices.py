"""Нарезка голосов: длинная запись одной роли -> отдельные реплики. python3 gen/voices.py файл.mp3 ru_sak"""
import sys,json,subprocess,re,os
B='/home/claude/ayaz3/';M=json.load(open(B+'gen/voices.json'));f,k=sys.argv[1:3];ids=M[k]['ids'];ln=M[k]['len'];n=len(ids);S=B+'site/snd/'
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=n=-38dB:d=0.35','-f','null','-'],capture_output=True,text=True).stderr
P=[(float(a),float(b)) for a,b in zip(re.findall(r'silence_start: ([\d.-]+)',o),re.findall(r'silence_end: ([\d.]+)',o))];P=[p for p in P if p[0]>.3 and p[1]<dur-.3]
# границы: длинные паузы, рядом с местом, где реплика должна кончиться по длине текста
tot=sum(ln);best=None;import itertools
C=sorted(sorted(P,key=lambda p:p[0]-p[1])[:n+5]);acc=[sum(ln[:i+1])/tot for i in range(n-1)]
for c in itertools.combinations(C,n-1):
    cost=sum(3*abs((a+b)/2/dur-t)-.12*(b-a) for (a,b),t in zip(c,acc))
    if best is None or cost<best[0]: best=(cost,c)
cut=[0]+[x for a,b in best[1] for x in(a+.12,b-.12)]+[dur]
for i,q in enumerate(ids):
    a,b=cut[2*i],cut[2*i+1];subprocess.run(['ffmpeg','-y','-v','error','-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',f,'-af','silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.02','-ac','1','-ar','44100','-b:a','80k',f'{S}{k[:2]}_{q}.mp3'],check=True);print(q,round(b-a,1),'с',ln[i],'зн')
