import cv2,numpy as np
W,H=1080,1920
b=cv2.resize(cv2.imread('w0.png'),(W,H)).astype(np.float32)/255
# second candle = copy of the main one, so light and label match
m=np.zeros((H,W),np.float32)
cv2.fillPoly(m,[np.array([(398,1088),(420,1080),(530,1077),(640,1080),(662,1088),(655,1300),(643,1570),(625,1588),(530,1596),(435,1588),(417,1570),(405,1300)],np.int32)],1.0,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),1.2)
s=.84; cx,by=868,1530; M=np.float32([[s,0,cx-530*s],[0,s,by-1594*s]])
c=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_AREA); a=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_AREA)[...,None]
y,x=np.mgrid[0:H,0:W].astype(np.float32)
top=np.clip((1140-1077)*s,0,99); a=a*(1-.55*np.clip((by-(1594-1128)*s-y)/12,0,1)[...,None]*(np.abs(x-cx)>40)[...,None])
sh=np.exp(-((x-cx+6)/125)**2-((y-by+2)/15)**2)*.6
r=b*(1-sh[...,None]); r=r*(1-a)+c*a*.86
# small burning match tip
d=np.load('candle.npz'); f=d['c'][95:236,205:285]; f=np.clip(f-np.median(f),0,None); k=.62; f=cv2.resize(f,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)[...,::-1]
h,w=f.shape[:2]; X,Y=556-w//2-3,1080-h; fe=np.clip(np.minimum(np.arange(w),np.arange(w)[::-1])/5,0,1)[None,:,None]*np.clip(np.arange(h)[::-1]/6,0,1)[:,None,None]
f=f*fe; r[Y:Y+h,X:X+w]=1-(1-r[Y:Y+h,X:X+w])*(1-np.clip(f*1.15,0,1))
g=np.exp(-((x-556)**2+(y-1045)**2)/170**2)[...,None]; g2=np.exp(-((x-540)**2+(y-900)**2)/420**2)[...,None]
r=r*(1+g*np.array([.15,.40,.65])+g2*np.array([.05,.16,.26]))+g*np.array([.01,.03,.06])
r=np.clip(r,0,1); D='/home/user/michik-design/poka-gorit-ogon/film-2/'
cv2.imwrite(D+'5-nachalo.jpg',(r*255).astype(np.uint8),[1,95])
