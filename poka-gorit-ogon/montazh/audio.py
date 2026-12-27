import numpy as np,scipy.signal as sg,scipy.io.wavfile as wf
sr=48000; T=60; n=sr*T; r=np.random.default_rng(9); t=np.arange(n)/sr
def env(pts): a=np.array(pts,float); return np.interp(t,a[:,0],a[:,1])
def bp(x,a,b): return sg.sosfilt(sg.butter(2,[a,b],'band',fs=sr,output='sos'),x)
def slow(f): return np.interp(t,np.arange(0,T+1/f,1/f)[:int(T*f)+2],r.uniform(0,1,int(T*f)+2)[:len(np.arange(0,T+1/f,1/f)[:int(T*f)+2])])
# wind
def wind():
    w=r.standard_normal(n); a=bp(w,120,420)*(.35+.65*slow(.45))+bp(w,420,900)*slow(.6)**2*.55+bp(w,900,1500)*slow(.5)**3*.35; return a/np.abs(a).max()
W=np.stack([wind(),wind()])*env([(0,0),(.8,.30),(8.6,.27),(10.6,.03),(18,.03),(28,.03),(37.8,.02),(39,.20),(43.4,.17),(45,.035),(52,.03),(60,.0)])
# hearth: low rumble plus crackles
def fire(rate):
    o=bp(r.standard_normal(n),45,170)*(.5+.5*slow(3))*.16+bp(r.standard_normal(n),1500,6000)*(.4+.6*slow(5))*.010
    for _ in range(int(rate*T)):
        i=r.integers(0,n-6000); L=int(sr*r.uniform(.0015,.012)); g=r.pareto(2.2)*.05+.02; b=r.standard_normal(L*5)*np.exp(-np.arange(L*5)/L); f=r.uniform(900,4200); b=sg.sosfilt(sg.butter(2,[f*.6,min(f*1.6,20000)],'band',fs=sr,output='sos'),b); o[i:i+len(b)]+=b*min(g,.55)
    return o
F=np.stack([fire(9),fire(9)])
c=fire(6); F=F*.6+c*.5
F*=env([(0,.05),(8.8,.10),(10.4,.95),(18,.75),(27.6,.75),(29.2,.22),(33.6,.22),(34.8,.62),(37.8,.55),(39.2,.03),(46.4,.03),(47.4,.28),(60,.22)])
# soft bells
B=np.zeros((2,n))
def bell(at,f,g,pan=.5,d=1.8):
    L=int(sr*d*3); u=np.arange(L)/sr; s=sum(a*np.sin(2*np.pi*f*m*u+p)*np.exp(-u*k/d) for m,a,k,p in ((1,1,1.6,0),(2.01,.45,2.6,1),(2.76,.28,3.6,2),(5.4,.10,6,3)))*(1-np.exp(-u/.006))
    i=int(at*sr); L=min(L,n-i); B[0,i:i+L]+=s[:L]*g*np.cos(pan*np.pi/2); B[1,i:i+L]+=s[:L]*g*np.sin(pan*np.pi/2)
P=[587.33,659.26,880,987.77,1174.66,1318.5,1760,1975.5]
for at,k,g,p in ((10.9,4,.05,.4),(11.35,6,.035,.6),(11.8,7,.03,.5),(12.5,5,.03,.35),(30.1,2,.03,.4),(30.8,4,.028,.6),(31.5,5,.022,.5),(35.0,1,.03,.5),(46.62,4,.07,.5),(46.78,6,.05,.42),(46.98,7,.035,.6),(53.1,2,.03,.45),(54.6,4,.03,.55)): bell(at,P[k],g,p)
for i,at in enumerate(np.linspace(38.7,43.0,17)): bell(at,P[[2,4,5,3,6,5,7,6,4][i%9]]*(1 if i%3 else .5),.02+.015*np.sin(np.pi*i/16),.25+.5*i/16,1.2)
bell(43.2,P[4],.05,.7)
# light reverb for the bells
ir=r.standard_normal((2,int(sr*2.4)))*np.exp(-np.arange(int(sr*2.4))/sr*2.6); ir=np.stack([bp(q,300,6000) for q in ir]); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
B=B*.7+np.stack([sg.fftconvolve(B[i],ir[i])[:n] for i in (0,1)])*.55
m=W*.55+F*.5+B; print(np.abs(m).max()); wf.write('fx.wav',sr,(np.clip(m.T,-1,1)*32767).astype(np.int16))
