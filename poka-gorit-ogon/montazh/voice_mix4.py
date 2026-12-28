import numpy as np,scipy.io.wavfile as w,subprocess
from scipy.ndimage import gaussian_filter1d as gf
sr,v=w.read('m4/v.wav'); v=v/32768; _,b=w.read('m4/mix.wav'); b=b/32768; n=len(b); out=np.zeros(n); act=np.zeros(n//480+1)
rms=lambda x:np.sqrt((x**2).mean()+1e-12)
P=[(.1,8.95,.5,1.08),(9.46,15.65,9.0,1.08),(16.2,24.8,15.1,1.08),(25.28,30.95,23.4,1.08),(31.4,37.35,29.0,1.08),(38.02,41.25,35.0,1.08),(41.65,45.85,38.3,1.08),(46.88,49.32,42.7,1.08),(49.34,51.57,45.9,1.08),(51.58,54.0,48.7,1.08),(54.5,56.75,51.8,1.08),(57.15,len(v)/sr,54.2,1.08)]
spans=[]
for a,z,at,tp in P:
    s=v[int(a*sr):int(z*sr)].copy(); f=int(.02*sr); s[:f]*=np.linspace(0,1,f); s[-f*3:]*=np.linspace(1,0,f*3)
    if tp!=1:
        w.write('m4/t.wav',sr,s.astype(np.float32)); subprocess.run(f'ffmpeg -y -loglevel error -i m4/t.wav -af atempo={tp} -c:a pcm_f32le m4/t2.wav',shell=True,check=True); s=w.read('m4/t2.wav')[1]
    loud=np.abs(s)>.02; s=s*(.105/rms(s[loud])); i=int(at*sr); s=s[:n-i]; out[i:i+len(s)]+=s; spans.append((at,at+len(s)/sr)); act[int(at*100)-15:int((at+len(s)/sr)*100)]=1
# duck the bed so the voice always stands clear of it
g=np.ones(len(act))
for a,z in spans:
    B=rms(b[int(a*sr):int(z*sr)]); g[int(a*100)-15:int(z*100)]=min(.8,.105*10**(-11/20)/B)
g=np.interp(np.arange(n)/480,np.arange(len(g)),gf(g,18)); bed=b*g[:,None]*1.0
w.write('m4/mix_v0.wav',sr,(bed+out[:,None]).astype(np.float32))
for a,z in spans: print(round(a,2),round(z,2),'voice over bed dB',round(20*np.log10(rms(out[int(a*sr):int(z*sr)])/rms(bed[int(a*sr):int(z*sr)])),1),'bed gain',round(float(g[int((a+z)/2*sr)]),2))
