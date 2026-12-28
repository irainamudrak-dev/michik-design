import numpy as np,cv2,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H=1080,1920; D='/home/user/michik-design/'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
im=cv2.resize(cv2.imread(D+'poka-gorit-ogon/kadry/kadr-1.png'),(W,H),interpolation=cv2.INTER_LANCZOS4)[...,::-1].astype(np.float32)/255
im=np.clip(im+.35*(im-cv2.GaussianBlur(im,(0,0),1.6)),0,1)
y,x=np.mgrid[0:H,0:W].astype(np.float32); CX,CY=556,987
warm=np.clip((im[...,0]-im[...,2])*2.2,0,1)*ss(930,960,y); warm=cv2.GaussianBlur(warm,(0,0),2)
depth=ss(1180,1700,y)                       # foreground moves faster
smoke=np.exp(-((x-725)/95)**2-((y-640)/120)**2)*ss(765,730,y) if False else np.exp(-((x-725)/95)**2-((y-640)/110)**2)*(1-ss(720,750,y))
r=np.random.default_rng(7); N=cv2.GaussianBlur(r.standard_normal((1400,W)).astype(np.float32),(0,0),28); N/=N.std()
def snow(n,s0,s1,v,a): return [(r.uniform(-60,W+60),r.uniform(0,H),r.uniform(s0,s1),r.uniform(.75,1.25)*v,r.uniform(.5,1)*a,r.uniform(0,6.3)) for _ in range(n)]
L=[snow(230,1.0,1.8,45,.45),snow(80,2.2,3.6,85,.5),snow(16,9,17,170,.16)]
SP=[(r.uniform(0,3.2),r.uniform(-9,9),r.uniform(75,115),r.uniform(0,6),r.uniform(1.6,2.6)) for _ in range(13)]
t_=Image.new('L',(W,H)); d=ImageDraw.Draw(t_); F=ImageFont.truetype(D+'chay-10-ottenkov/fonts/Spectral-Light.ttf',86)
d.text((580,350),'Пока горит огонь',font=F,fill=255,anchor='mm'); T=np.asarray(t_,np.float32)/255
def frame(t):
    p=t/11.8; e=p*p*(3-2*p)*.35+p*.65; z=1+.24*e+.20*e*depth
    mx=CX+(x-CX)/z; my=CY+(y-CY)/z
    # drifting smoke
    sy=np.clip(my*.5+t*30,0,1398).astype(np.float32); n=cv2.remap(N,mx.astype(np.float32),sy,cv2.INTER_LINEAR)
    sm=cv2.remap(smoke,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR)
    g=cv2.remap(im,(mx+n*sm*13).astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC)
    wm=cv2.remap(warm,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR)
    fl=.10*np.sin(2*np.pi*.45*t)+.05*np.sin(2*np.pi*1.7*t+1)+.03*np.sin(2*np.pi*3.1*t)
    g=g*(1+(wm*fl)[...,None]*np.array([1.2,1,.7]))
    g+=(np.exp(-(((x-CX)/(150*z))**2+((y-CY)/(120*z))**2))*(.10+fl*.35))[...,None]*np.array([1,.58,.2])
    zc=1+.24*e; ov=np.zeros((H,W,3),np.float32)
    def dot(px,py,rad,c):
        R=int(rad*3)+1; X0,Y0=int(px)-R,int(py)-R; X1,Y1=X0+2*R+1,Y0+2*R+1
        a0,b0,a1,b1=max(X0,0),max(Y0,0),min(X1,W),min(Y1,H)
        if a0<a1 and b0<b1: ov[b0:b1,a0:a1]+=np.exp(-((x[b0:b1,a0:a1]-px)**2+(y[b0:b1,a0:a1]-py)**2)/(2*rad**2))[...,None]*c
    for k,l in enumerate(L):
        for X,Y,s,v,a,ph in l:
            py=(Y+v*t)%(H+60)-30; px=(X-v*.32*t+12*np.sin(t*.9+ph))%(W+120)-60
            dot(px,py,s,np.array([.82,.90,1.])*a)
    for t0,dx,v,ph,s in SP:
        a=(t-t0)%3.2
        if a<2.6:
            sx,sy0=702+dx+a*22+12*np.sin(a*2.2+ph),752-a*v
            dot(CX+(sx-CX)*zc,CY+(sy0-CY)*zc,s,np.array([1.3,.62,.18])*np.sin(np.pi*min(a/2.6+.12,1)))
    g=g+ov*(1-.5*np.clip(g,0,1))
    k=0*(T*float(ss(2.0,2.85,np.float32(t))*(1-ss(4.8,5.5,np.float32(t)))))[...,None]; g=g*(1-k)+np.array([.953,.925,.875])*k
    q=float(np.clip((t-8.9)/2.9,0,1)); q=q*q*(3-2*q)
    if q>0:
        Z=float(np.exp(np.log(9.)*q)); wx,wy=CX,CY
        g=cv2.warpAffine(g.astype(np.float32),np.float32([[Z,0,wx*(1-Z)+(540-wx)*q],[0,Z,wy*(1-Z)+(960-wy)*q]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); g=g*(1+.25*q)
    g*=float(ss(0,.9,np.float32(t)))
    g+=np.random.default_rng(int(t*24)).normal(0,.008,(H,W,1))
    return (np.clip(g,0,1)*255).astype(np.uint8)
k=int(sys.argv[1])
pr=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p',f'm3/s1_{k}.mp4'],stdin=subprocess.PIPE)
for i in range(k*71,k*71+71): pr.stdin.write(frame(i/24).tobytes())
pr.stdin.close(); pr.wait()
