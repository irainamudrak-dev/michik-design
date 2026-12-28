import numpy as np,cv2,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
R='/home/user/michik-design/'; W,H=1080,1920
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
bg=cv2.resize(cv2.imread('bg.png'),(W,H),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255
src=cv2.imread('crop.png')[...,::-1].astype(np.float32)/255
h,w=src.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32)
# glass outline in crop coordinates
SS=4; m=np.zeros((h*SS,w*SS),np.uint8)
cv2.ellipse(m,(341*SS,107*SS),(279*SS,33*SS),-1,0,360,255,-1)
cv2.ellipse(m,(357*SS,1158*SS),(217*SS,66*SS),-2,0,360,255,-1)
cv2.fillPoly(m,[np.array([[62,112],[619,102],[574,1152],[140,1166]])*SS],255)
glass=cv2.GaussianBlur(cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),1.2)
# wax body: below front rim of wax and above clear foot
wx=(X-344)/266
front=276+22*np.sqrt(np.clip(1-wx**2,0,1)); back=276-24*np.sqrt(np.clip(1-wx**2,0,1))
foot=1118+44*np.sqrt(np.clip(1-((X-357)/217)**2,0,1))
body=ss(-3,3,Y-back)*(1-ss(-5,5,Y-foot))
# wick and needles in clear glass zone: distance from local beige
ref=cv2.GaussianBlur(src,(0,0),60); hsv=cv2.cvtColor(src,cv2.COLOR_RGB2HSV)
lum=src.mean(2)
obj=ss(.22,.36,hsv[...,1])*(Y>128)*(Y<300)
cv2.rectangle(tmp:=np.zeros((h,w),np.float32),(301,146),(407,262),1,-1); obj=np.maximum(obj,cv2.GaussianBlur(tmp,(0,0),1))
opaque=np.clip(np.maximum(body,obj),0,1)*glass
# relight
fy=np.clip((Y-back)/ (foot-back+1),0,1)
glow=1.02*np.exp(-fy*1.9)+.30
side=1-.42*np.abs((X-352)/250)**2.4
col=np.stack([np.full_like(X,1.06),.83-.10*fy,.60-.02*fy],-1)
lit=np.clip(src,0,1)**1.25*(glow*side)[...,None]*col
lit+= (np.exp(-((X-352)/190)**2-((Y-300)/120)**2)*body)[...,None]*np.array([.20,.10,.02])
# clear glass reflections
hp=lum-cv2.GaussianBlur(lum,(0,0),9)
edge=np.clip(np.abs(hp)*4,0,.55)*glass*(1-np.clip(cv2.GaussianBlur(cv2.dilate(obj,np.ones((25,25))),(0,0),6)*1.3,0,1))
er=cv2.erode((glass>.5).astype(np.uint8),np.ones((9,9)));rim=np.clip(glass-cv2.GaussianBlur(er.astype(np.float32),(0,0),3),0,1)
refl=(edge[...,None]*np.array([1,.76,.45])+rim[...,None]*np.array([.42,.36,.36])*.55)*(1-opaque[...,None]) + rim[...,None]*np.array([.10,.17,.28])*.5
S=.70; OX=540-352*S; OY=757-107*S
M=lambda im,s=S:cv2.warpAffine(im.astype(np.float32),np.float32([[S,0,OX],[0,S,OY]]),(W,H),flags=cv2.INTER_AREA)
oa=M(opaque)[...,None]; ol=M(lit*opaque[...,None]); rf=M(refl); ga=M(glass)[...,None]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
by=OY+1190*S
sh=np.exp(-((xx-545)/215)**2-((yy-by)/42)**2)*.78+np.exp(-((xx-545)/330)**2-((yy-by-10)/90)**2)*.35
pool=np.exp(-((xx-540)/560)**2-((yy-by)/300)**2)*ss(1000,1150,yy)
base=bg*(1-.12*(1-ss(500,1000,yy)))[...,None]*(1-np.clip(sh,0,.9))[...,None]
foottint=np.array([.62,.55,.48])
plate=base*(1-ga)+base*ga*np.where((yy>OY+1100*S)[...,None],foottint+.35,.80)
def comp0(g):
    b=plate*(1+pool[...,None]*np.array([.55,.36,.14])*g)
    halo=(np.exp(-(((xx-540)**2+(yy-685)**2)/330**2))*.20+np.exp(-(((xx-540)**2+(yy-695)**2)/120**2))*.22)[...,None]*np.array([1,.55,.18])*g
    im=b*(1-oa)+ol*(.55+.45*g)+rf*(.5+.6*g)
    return im+halo*(1-.6*oa)
# flame, wide wooden wick
rng=np.random.default_rng(4); N=[cv2.GaussianBlur(rng.standard_normal((1700,260)).astype(np.float32),(0,0),s) for s in (26,11)]
N=[n/n.std() for n in N]
fx0,fx1=390,690; fy0,fy1=555,825; fY,fX=np.mgrid[fy0:fy1,fx0:fx1].astype(np.float32)
wickx=OX+354*S; wickt=OY+150*S; hw=53*S
def flame(t):
    g=1+.035*np.sin(2*np.pi*t*.9)+.03*np.sin(2*np.pi*t*2.3+1)
    Ht=138*g; v=(wickt+6-fY)/Ht; sway=6*np.sin(2*np.pi*t*.37)+3*np.sin(2*np.pi*t*.83+2)
    sh=(t*95)
    def n(k,sp): return cv2.remap(N[k],((fX-fx0)*.8+5),((fY-fy0)+sh*sp).astype(np.float32),cv2.INTER_LINEAR)
    vv=np.clip(v,0,1)
    cx=wickx+sway*vv**1.6+vv**1.2*(n(0,1)*6+n(1,1.5)*2.5)
    prof=hw*(1.02+.10*np.sin(np.pi*np.clip(vv*1.6,0,1)))*(1-vv**1.45)**.95
    d=np.abs(fX-cx)/np.maximum(prof,.6)
    f=np.where((v>0)&(v<1),1-d,-1); f=np.clip(f,-1,1)
    a=ss(-.02,.42,f)*ss(0,.10,v)
    core=ss(.25,.85,f)*ss(.04,.25,v)*(1-ss(.55,.95,v))
    c=np.stack([np.ones_like(a),.50+.36*ss(.05,.6,f)+.10*core,.10+.24*ss(.2,.8,f)+.42*core],-1)
    alpha=a*(.55+.45*ss(.05,.3,v))
    blue=np.exp(-((v-.02)/.05)**2)*(np.abs(fX-wickx)<hw)*.35
    out=c*alpha[...,None]*1.05+blue[...,None]*np.array([.15,.3,.8]); 
    return cv2.GaussianBlur(out,(0,0),1.3),cv2.GaussianBlur(alpha,(0,0),1.3),g
# logo from the label, titles
lg=cv2.cvtColor((src[448:552,276:496]*255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
lg=cv2.resize(lg,None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC); la=cv2.GaussianBlur(lg,(0,0),90)-cv2.GaussianBlur(lg,(0,0),3.2)
la=ss(28,58,la); LW=380; la=cv2.resize(la,(LW,int(la.shape[0]*LW/la.shape[1])),interpolation=cv2.INTER_AREA)
Lm=np.zeros((H,W),np.float32); Lm[212:212+la.shape[0],540-LW//2:540+LW//2]=la
t=Image.new('L',(W,H)); d=ImageDraw.Draw(t); F=ImageFont.truetype(R+'chay-10-ottenkov/fonts/Spectral-Light.ttf',66)
for i,s in enumerate(["Пусть в вашем доме","всегда горит свой огонь"]): d.text((540,456+i*76),s,font=F,fill=255,anchor='mm')
Tm=np.asarray(t,np.float32)/255; MILK=np.array([.953,.925,.875])
P=[(rng.uniform(430,650),rng.uniform(0,8),rng.uniform(16,30),rng.uniform(1.4,2.6),rng.uniform(0,6)) for _ in range(9)]
def frame(t,titles=True):
    fl,fa,g=flame(t); ig=comp0(g if g else 1)
    r=ig[fy0:fy1,fx0:fx1]; ig[fy0:fy1,fx0:fx1]=r*(1-.85*fa[...,None])+fl
    for x,t0,sp,rad,ph in P:
        age=(t-t0)%8
        if age<4:
            y=745-age*sp; xx1=x+10*np.sin(age*1.5+ph); al=np.sin(np.pi*age/4)*.8
            x0,y0=int(xx1)-8,int(y)-8; gy,gx=np.mgrid[y0:y0+17,x0:x0+17]
            ig[y0:y0+17,x0:x0+17]+=(al*np.exp(-((gx-xx1)**2+(gy-y)**2)/(2*rad**2)))[...,None]*np.array([1,.68,.26])
    z=1+.05*ss(0,8,np.float32(t)) if titles is not None else 1
    ig=cv2.warpAffine(ig.astype(np.float32),np.float32([[z,0,540*(1-z)],[0,z,1050*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if titles:
        for mk,t0 in ((Lm,1.0),(Tm,2.5)):
            k=(mk*float(ss(t0,t0+.75,np.float32(t))))[...,None]; ig=ig*(1-k)+MILK*k
    ig=ig+np.random.default_rng(int(t*24)).normal(0,.008,(H,W,1))
    return (np.clip(ig,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    cv2.setNumThreads(1); k=int(sys.argv[2]); tt=sys.argv[1]=='t'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p',f'seg{sys.argv[1]}{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(k*48,k*48+48): p.stdin.write(frame(i/24,tt).tobytes())
    p.stdin.close(); p.wait()
