"""Мягкий конец для старых реплик: python3 gen/tail.py ru_yt1 kk_ya2 ..."""
import sys,subprocess,numpy as np
SR=44100;B='/home/claude/ayaz3/site/snd/';rg=np.random.default_rng(4);m=int(.34*SR);t=np.arange(m)/SR;ir=np.convolve(rg.standard_normal(m)*np.exp(-t*6.9/.30),np.ones(5)/5,'same');ir[:260]=0;ir/=np.sqrt((ir**2).sum())
for n in sys.argv[1:]:
    p=B+n+'.mp3';x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
    k=int(.09*SR);x[-k:]*=(.5+.5*np.cos(np.pi*np.arange(k)/k));z=np.concatenate([x,np.zeros(int(.5*SR))]);L=len(z)+m;r=np.fft.irfft(np.fft.rfft(z,L)*np.fft.rfft(ir,L),L)[:len(z)]*.10;z+=r;z*=min(1,.97/np.abs(z).max());o=int(.1*SR);z[-o:]*=np.linspace(1,0,o)
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','80k','-metadata','title=AYAZ game voice, elevenlabs.io','-metadata','comment=AI-generated voice (ElevenLabs). digitalSourceType=trainedAlgorithmicMedia',p],input=z.astype(np.float32).tobytes(),check=True);print(n,round(len(z)/SR,2))
