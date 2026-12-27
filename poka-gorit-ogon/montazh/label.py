import cv2,numpy as np
im=cv2.resize(cv2.imread('w_clean.png'),None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
src=cv2.imread('crop.png'); g=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY).astype(np.float32)
x0,x1,y0,y1=205,520,440,900
r=g[y0:y1,x0:x1]; r=cv2.resize(r,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
bg=cv2.morphologyEx(cv2.GaussianBlur(r,(0,0),1),cv2.MORPH_CLOSE,np.ones((61,61))); bg=cv2.GaussianBlur(bg,(0,0),20)
a=np.clip((bg-r-18)/95,0,1)
s=.40*2; a=cv2.resize(a,None,fx=s/4,fy=s/4,interpolation=cv2.INTER_AREA)
cx=2*462+ (( (x0+x1)/2)-347)*s; cy=2*955+((y0+y1)/2-107)*.385*2
X,Y=int(cx-a.shape[1]/2),int(cy-a.shape[0]/2); print(a.shape,X,Y)
R=im[Y:Y+a.shape[0],X:X+a.shape[1]]; k=a[...,None]*.93
R[:]=R*(1-k)+np.array([22,26,34])*k
cv2.imwrite('woman2.png',np.clip(im,0,255).astype(np.uint8)); cv2.imwrite('o.png',np.clip(im[1880:2780,660:1180],0,255).astype(np.uint8))
