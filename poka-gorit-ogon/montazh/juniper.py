# draws a juniper spray, needle by needle, plus a dim interior behind it
import numpy as np,cv2
r=np.random.default_rng(11); S=2; W,H=1080*S,1920*S
img=np.zeros((H,W,4),np.float32); needles=[]
def stem(p,ang,L,depth,w):
    n=int(L/9); pts=[p]; a=ang; c=r.uniform(-.012,.012)
    for i in range(n):
        a+=c+r.normal(0,.02); q=(pts[-1][0]+9*np.cos(a),pts[-1][1]+9*np.sin(a)); pts.append(q)
        f=i/n
        needles.append((depth-.5,'s',pts[-2],q,max(1,w*(1-f*.75))))
        for k in range(3):
            ph=r.uniform(0,2*np.pi); z=np.cos(ph); sd=np.sin(ph); op=r.uniform(.75,1.15)
            na=a+sd*op; ln=(r.uniform(30,44))*(1-.35*f)*(.55+.45*abs(sd)+.15*z)
            needles.append((depth+z*.4+r.uniform(-.1,.1),'n',q,(q[0]+ln*np.cos(na),q[1]+ln*np.sin(na)+3),z,na))
        if depth<2 and i>5 and i%9==4 and f<.86:
            stem(q,a+r.choice([-1,1])*r.uniform(.4,.7),L*(1-f)*r.uniform(.45,.7)+60,depth+r.uniform(-.8,.8)+.01,w*.6)
stem((-60,1560),-.10,900,0,10); stem((1150,1640),np.pi+.16,900,.6,9); stem((-40,1790),-.16,820,1.0,9)
needles.sort(key=lambda t:t[0])
rgb=np.zeros((H,W,3),np.uint8); al=np.zeros((H,W),np.uint8)
def P(q): return (int(q[0]*S*8),int(q[1]*S*8))
for d,k,p,q,*o in needles:
    dd=np.clip(.62+d*.22,.3,1.15)
    if k=='s':
        cv2.line(rgb,P(p),P(q),tuple(float(v) for v in np.array([92,58,34])*dd),int(o[0]*S),cv2.LINE_AA,3); cv2.line(al,P(p),P(q),255,int(o[0]*S),cv2.LINE_AA,3); continue
    z,na=o; v=np.array([np.cos(na),np.sin(na)]); nrm=np.array([-v[1],v[0]])*2.7
    tri=np.array([P(np.array(p)+nrm),P(np.array(p)+v*12+nrm*1.1),P(q),P(np.array(p)+v*12-nrm*1.1),P(np.array(p)-nrm)])
    light=np.clip(.5-.5*v[1],0,1)                      # ember light from below-left, blue window from above-right
    warm=np.clip(1.15-abs(p[0]-500)/560,.15,1)*np.clip(.55+.5*v[1]+.2*z,0,1.1)
    c=np.array([50,76,40])*dd*(.65+.5*light)+np.array([150,92,30])*warm*.62*dd+np.array([14,26,40])*light*.6*dd+r.uniform(-7,7)
    cv2.fillPoly(rgb,[tri],tuple(float(x) for x in np.clip(c,0,255)),cv2.LINE_AA,3); cv2.fillPoly(al,[tri],255,cv2.LINE_AA,3)
    if z>.1: cv2.line(rgb,P(p),P(np.array(p)*.25+np.array(q)*.75),tuple(float(x) for x in np.clip(c*1.45+14,0,255)),1,cv2.LINE_AA,3)
rgb=cv2.resize(rgb,(1080,1920),interpolation=cv2.INTER_AREA).astype(np.float32)/255; al=cv2.resize(al,(1080,1920),interpolation=cv2.INTER_AREA).astype(np.float32)/255
np.savez('juniper.npz',rgb=rgb,a=al)
cv2.imwrite('o.png',((rgb*al[...,None]+.08*(1-al[...,None]))*255).astype(np.uint8)[1000:1900,:,::-1])
