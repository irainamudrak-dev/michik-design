import numpy as np,scipy.io.wavfile as w,subprocess
from scipy.ndimage import gaussian_filter1d as gf
sr,v=w.read('m2/v.wav'); v=v/32768; _,b=w.read('m2/mix.wav'); b=b/32768; n=len(b); out=np.zeros(n); act=np.zeros(n//480+1)
rms=lambda x:np.sqrt((x**2).mean()+1e-12)
P=[(.1,7.4,.4,1.08),(8.45,11.05,7.8,1),(12.05,15.05,10.9,1),(15.88,20.5,14.3,1.06),(21.45,27.5,19.2,1.08),(27.88,31.6,25.2,1.05),(32.09,36.6,29.1,1.06),(37.25,39.2,33.7,1),(39.8,len(v)/sr,36.0,1)]
spans=[]
for a,z,at,tp in P:
    s=v[int(a*sr):int(z*sr)].copy(); f=int(.02*sr); s[:f]*=np.linspace(0,1,f); s[-f*3:]*=np.linspace(1,0,f*3)
    if tp!=1:
        w.write('m2/t.wav',sr,s.astype(np.float32)); subprocess.run(f'ffmpeg -y -loglevel error -i m2/t.wav -af atempo={tp} -c:a pcm_f32le m2/t2.wav',shell=True,check=True); s=w.read('m2/t2.wav')[1]
    loud=np.abs(s)>.02; s=s*(.105/rms(s[loud])); i=int(at*sr); s=s[:n-i]; out[i:i+len(s)]+=s; spans.append((at,at+len(s)/sr)); act[int(at*100)-15:int((at+len(s)/sr)*100)]=1
# duck the bed so the voice always stands clear of it
g=np.ones(len(act))
for a,z in spans:
    B=rms(b[int(a*sr):int(z*sr)]); g[int(a*100)-15:int(z*100)]=min(.8,.105*10**(-11/20)/B)
g=np.interp(np.arange(n)/480,np.arange(len(g)),gf(g,18)); bed=b*g[:,None]*1.0
w.write('m2/mix_v0.wav',sr,(bed+out[:,None]).astype(np.float32))
for a,z in spans: print(round(a,2),round(z,2),'voice over bed dB',round(20*np.log10(rms(out[int(a*sr):int(z*sr)])/rms(bed[int(a*sr):int(z*sr)])),1),'bed gain',round(float(g[int((a+z)/2*sr)]),2))
