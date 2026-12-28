import onnxruntime as ort,numpy as np,cv2
U='/root/.claude/uploads/4682ba40-c7c9-584d-9668-aa4d878b90f9/'
im=cv2.imread(U+'9304fd8d-image.png'); m=np.zeros(im.shape[:2],np.uint8)
cv2.fillPoly(m,[np.array([[628,1000],[738,985],[735,880],[757,870],[785,985],[882,1000],[884,1060],[868,1362],[638,1362],[630,1100]])],255)
s=ort.InferenceSession('models/lama.onnx',providers=['CPUExecutionProvider']); N=[i.name for i in s.get_inputs()]
x0,y0,S=301,790,640
c=cv2.resize(im[y0:y0+S,x0:x0+S],(512,512),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255
k=(cv2.resize(m[y0:y0+S,x0:x0+S],(512,512))>0).astype(np.float32)
o=s.run(None,{N[0]:c.transpose(2,0,1)[None],N[1]:k[None,None]})[0][0].transpose(1,2,0)
if o.max()<2: o=o*255
o=cv2.resize(o[...,::-1].astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC)
f=im.astype(np.float32); K=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),2)[...,None]
f[y0:y0+S,x0:x0+S]=f[y0:y0+S,x0:x0+S]*(1-K[y0:y0+S,x0:x0+S])+o*K[y0:y0+S,x0:x0+S]
# label area: smooth fill of plain wax from both sides
a,b,l,r=1030,1268,378,554
P=f.copy(); g=np.linspace(0,1,r-l)[None,:,None]
L=cv2.GaussianBlur(f[a:b,l-10:l-2].mean(1,keepdims=True),(1,0),sigmaX=1,sigmaY=6) if 0 else f[a:b,l-10:l-2].mean(1,keepdims=True)
Rr=f[a:b,r+2:r+8].mean(1,keepdims=True); fill=L*(1-g)+Rr*g
q=cv2.GaussianBlur(f[a:b,l:r],(0,0),1); mk=np.zeros((b-a,r-l),np.float32); mk[14:-14,14:-14]=1; mk=cv2.GaussianBlur(mk,(0,0),7)[...,None]
f[a:b,l:r]=f[a:b,l:r]*(1-mk)+fill*mk
cv2.imwrite('w_clean.png',np.clip(f,0,255).astype(np.uint8)); cv2.imwrite('o.png',np.clip(f,0,255).astype(np.uint8)[780:1440])
