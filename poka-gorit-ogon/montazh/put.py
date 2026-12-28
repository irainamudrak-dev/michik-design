import cv2,numpy as np,sys
def put(src,dst,cx,by,h,shade=1.0):
    d=np.load('candle.npz'); c,a,g=d['c'],d['a'],d['g']; H0=998-196; s=h/H0
    im=cv2.imread(src)[...,::-1].astype(np.float32)/255; H,W=im.shape[:2]; y,x=np.mgrid[0:H,0:W].astype(np.float32)
    M=np.float32([[s,0,cx-232*s],[0,s,by-998*s]]); w=lambda q:cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_AREA)
    C,A=w(c),w(a)[...,None]
    sh=np.exp(-((x-cx)/(210*s))**2-((y-by+6*s)/(34*s))**2)*.75; gl=np.exp(-((x-cx)/(620*s))**2-((y-by-60*s)/(210*s))**2)*np.clip((y-by+230*s)/(170*s),0,1); ha=np.exp(-((x-cx-20*s)**2+(y-by+840*s)**2)/(330*s)**2)*.22
    o=im*(1-sh)[...,None]*(1+gl[...,None]*np.array([.6,.4,.15])); o=o*(1-A)+C*shade; o+=(ha*(1-.6*A[...,0]))[...,None]*np.array([1,.55,.18])
    cv2.imwrite(dst,(np.clip(o,0,1)[...,::-1]*255).astype(np.uint8))
if __name__=='__main__': put(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]))
