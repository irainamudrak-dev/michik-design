import cv2,numpy as np
s=open('comp.py').read().split("P=[(rng.uniform")[0]; exec(s)
x0,x1,y0,y1=300,780,540,1560
C=(ol*.78)[y0:y1,x0:x1].astype(np.float32); A=np.broadcast_to(oa,oa.shape)[y0:y1,x0:x1,0].astype(np.float32); A=np.maximum(A,ga[y0:y1,x0:x1,0]*.14)
def put(f,o,cx,by,h):
    s=h/802; im=cv2.imread(f)[...,::-1].astype(np.float32)/255; im=cv2.resize(im,(1080,1920)); y,x=np.mgrid[0:1920,0:1080].astype(np.float32)
    M=np.float32([[s,0,cx-232*s],[0,s,by-998*s]]); c=cv2.warpAffine(C,M,(1080,1920),flags=cv2.INTER_AREA); a=cv2.warpAffine(A,M,(1080,1920),flags=cv2.INTER_AREA)[...,None]
    sh=np.exp(-((x-cx)/(210*s))**2-((y-by+6*s)/(34*s))**2)*.38
    a=a.copy() if 0 else a[...,None] if a.ndim==2 else a
    base=np.exp(-((x-cx)/(120*s))**4-((y-(by-24*s))/(26*s))**2)[...,None]
    lit=np.clip(1.25-.5*(x-(cx-190*s))/(380*s),.7,1.25)[...,None]; wk=1-.8*np.exp(-((x-cx-20*s)**2+(y-by+800*s)**2)/(60*s)**2)[...,None]
    c=c*lit*wk; c=c+base*np.array([.20,.13,.07])*(1-.5*a)
    r=im*(1-sh)[...,None]*(1-a)+c; cv2.imwrite(o,(np.clip(r,0,1)[...,::-1]*255).astype(np.uint8),[1,93])
D='/home/user/michik-design/poka-gorit-ogon/film-2/'
put('w0.png',D+'5-nachalo.jpg',850,1540,440); put('w1.png',D+'5-konets.jpg',880,1600,480)
cv2.imwrite('o.png',np.hstack([cv2.resize(cv2.imread(D+f),(620,1102),interpolation=cv2.INTER_AREA) for f in ('5-nachalo.jpg','5-konets.jpg')]))
