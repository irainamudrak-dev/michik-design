import cv2,numpy as np,onnxruntime as ort
W,H=1080,1920
i=cv2.resize(cv2.imread('fr2.png'),(W,round(2572*W/2768)),interpolation=cv2.INTER_AREA)[:-8]; h=i.shape[0]; T=330; B=H-T-h
s=ort.InferenceSession('models/lama.onnx',providers=['CPUExecutionProvider']); N=[k.name for k in s.get_inputs()]
def lama(im,m):
    c=cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255; k=(cv2.resize(m,(512,512),interpolation=cv2.INTER_NEAREST)>0).astype(np.float32)
    o=s.run(None,{N[0]:c.transpose(2,0,1)[None],N[1]:k[None,None]})[0][0].transpose(1,2,0); o=o*255 if o.max()<2 else o
    return cv2.resize(o[...,::-1].astype(np.float32),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
# remove the generated candle with wrong label (coords in the 692-wide source)
k=W/692; m=np.zeros((h,W),np.uint8); cv2.rectangle(m,(int(404*k),int(372*k)),(int(526*k),int(582*k)),255,-1)
y0=int(300*k); cr=i[y0:]; f=lama(cr,m[y0:]); K=cv2.GaussianBlur((m[y0:]>0).astype(np.float32),(0,0),6)[...,None]; i=i.astype(np.float32); i[y0:]=cr*(1-K)+f*K; i=np.clip(i,0,255).astype(np.uint8)
C=np.zeros((H,W,3),np.uint8); M=np.zeros((H,W),np.uint8); C[T:T+h]=i; M[:T+6]=255; M[T+h-6:]=255
out=C.astype(np.float32)
# top: extend dark room progressively
a=lama(C[:1080],M[:1080]); C2=out.copy(); C2[:T]=a[:T]
b=lama(np.clip(C2,0,255).astype(np.uint8)[H-1080:],M[H-1080:]); C2[T+h:]=b[T+h-(H-1080):]
yy=np.mgrid[0:H,0:W][0].astype(np.float32)
bl=cv2.GaussianBlur(C2,(0,0),16); u=np.clip((T+14-yy)/60,0,1)[...,None]; d=np.clip((yy-(T+h-60))/90,0,1)[...,None]
C2=C2*(1-u)+bl*u; tex=cv2.GaussianBlur(cv2.imread('bg.png') if 0 else C2,(0,0),22); C2=C2*(1-d)+tex*d
C2*=(1-.55*np.clip((T-yy)/T,0,1)**1.1-.62*np.clip((yy-(T+h-40))/B,0,1)**.8)[...,None]
# table wood from the product scene under the candle
bg=cv2.resize(cv2.imread('bg.png'),(W,H)).astype(np.float32); w=np.clip((yy-(T+h-150))/230,0,1)[...,None]; C2=C2*(1-w)+bg*.85*w
cv2.imwrite('fr9.png',np.clip(C2,0,255).astype(np.uint8))
