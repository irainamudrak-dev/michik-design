# steady, living eyes for the elder in the hearth: clean face from frame 120 tracked onto every used frame, natural blinks
import cv2,numpy as np
from multiprocessing import Pool
X,Y,S=440,600,340
S0=cv2.imread('w3/0120.png')[Y:Y+S,X:X+S].astype(np.float32); yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
E1,E2=(206,225),(263,235)
face=np.clip(1.25-(((xx-231)/62)**2+((yy-246)/62)**2)**.5,0,1); face=cv2.GaussianBlur(np.clip(face*3,0,1),(0,0),6)
track=np.uint8((((xx-228)/78)**2+((yy-215)/95)**2<1)*255)
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(np.clip(i,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY),(0,0),3).astype(np.float32)
G0=g(S0); BL={146:.6,147:1,148:.9,149:.35,178:.6,179:1,180:.9,181:.35}
_m=np.uint8(sum((((xx-ex)/19)**2+((yy-ey-1)/9)**2<1) for ex,ey in (E1,E2))*255)
LID=cv2.GaussianBlur(cv2.inpaint(S0.astype(np.uint8),_m,7,cv2.INPAINT_TELEA),(0,0),1.2).astype(np.float32); MA=cv2.GaussianBlur(_m.astype(np.float32)/255,(0,0),2)[...,None]
def closed(s,a):
    # the lid comes down from the top edge of the eye
    cut=np.zeros((S,S),np.float32); line=cut.copy()
    for ex,ey in (E1,E2):
        d=ey-8+a*13+2.5*(1-((xx-ex)/17)**2)*(a-.3); w=np.abs(xx-ex)<22
        cut=np.maximum(cut,np.clip(d-yy+.5,0,1)*w); line=np.maximum(line,np.exp(-((yy-d)/1.1)**2)*np.clip(1.2-np.abs(xx-ex)/16,0,1))
    m=MA*cut[...,None]; o=s*(1-m)+LID*m; return o*(1-line[...,None]*.5*min(1,a*1.5))
def track1(k):
    T=cv2.imread(f'w3/{k:04d}.png')[Y:Y+S,X:X+S].astype(np.float32); G=g(T); r=cv2.matchTemplate(G,G0[120:300,150:312],cv2.TM_CCOEFF_NORMED); _,c,_,(px,py)=cv2.minMaxLoc(r)
    M=np.float32([[1,0,150-px],[0,1,120-py]])
    try: q,M=cv2.findTransformECC(G,G0,M,cv2.MOTION_EUCLIDEAN,(3,120,1e-5),None,7)
    except cv2.error: q=0
    return k,q,M
H0=g(cv2.imread('w3/0001.png')[Y:Y+S,X:X+S]); hm=np.uint8((((xx-200)/80)**2+((yy-195)/42)**2<1)*255)
def early(k):
    # eyes of frame 1 -> eyes of the clean face, then head motion measured against frame 1
    p=complex(248,238)-complex(193,245); q=complex(*E2)-complex(*E1); r=q/p; t=complex(*E1)-r*complex(193,245); A=np.array([[r.real,-r.imag,t.real],[r.imag,r.real,t.imag],[0,0,1]])
    G=g(cv2.imread(f'w3/{k:04d}.png')[Y:Y+S,X:X+S]); T=H0[140:240,120:285]; _,c,_,(px,py)=cv2.minMaxLoc(cv2.matchTemplate(G,T,cv2.TM_CCOEFF_NORMED)); M=np.float32([[1,0,120-px],[0,1,140-py]])
    c,M=cv2.findTransformECC(G,H0,np.linalg.inv(np.vstack([M,[0,0,1]]))[:2].astype(np.float32),cv2.MOTION_EUCLIDEAN,(3,150,1e-5),None,7) if False else (c,M)
    return k,c,(A@np.vstack([M,[0,0,1]]))[:2]
def paint(a):
    k,M=a; I=cv2.imread(f'w3/{k:04d}.png'); T=I[Y:Y+S,X:X+S].astype(np.float32); s=closed(S0,BL.get(k,0)) if k in BL else S0
    W=cv2.warpAffine(s,M,(S,S),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(face,M,(S,S),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)[...,None]
    b=lambda i:cv2.GaussianBlur(i*m,(0,0),26)/(cv2.GaussianBlur(m,(0,0),26)[...,None]+1e-3)
    W=W*np.clip((b(T)+4)/(b(W)+4),.75,1.3); I[Y:Y+S,X:X+S]=np.clip(T*(1-m)+W*m,0,255).astype(np.uint8); cv2.imwrite(f'x3/{k:04d}.png',I)
if __name__=='__main__':
    cv2.setNumThreads(1); from scipy.ndimage import gaussian_filter1d as gf
    with Pool(4) as P:
        for R in (range(1,28),range(119,193)):
            r=P.map(track1 if R[0]>50 else early,R); Q=np.array([x[2] for x in r]); print(R,'ecc min',min(x[1] for x in r),Q[::12,:,2].round(0).tolist()); Q=gf(Q,1.5,axis=0).astype(np.float32); P.map(paint,list(zip(R,Q)))
