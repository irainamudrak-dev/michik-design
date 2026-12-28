import onnxruntime as ort,numpy as np,cv2
s=ort.InferenceSession('models/lama.onnx',providers=['CPUExecutionProvider']); N=[i.name for i in s.get_inputs()]
def fill(im,m,x0,y0,x1,y1,b=2.5):
    f=im.astype(np.float32); h,w=y1-y0,x1-x0
    c=cv2.resize(im[y0:y1,x0:x1],(512,512),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255
    k=(cv2.resize(m[y0:y1,x0:x1],(512,512))>0).astype(np.float32)
    o=s.run(None,{N[0]:c.transpose(2,0,1)[None],N[1]:k[None,None]})[0][0].transpose(1,2,0); o=o*255 if o.max()<2 else o
    o=cv2.resize(o[...,::-1].astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    K=cv2.GaussianBlur((m[y0:y1,x0:x1]>0).astype(np.float32),(0,0),b)[...,None]
    f[y0:y1,x0:x1]=f[y0:y1,x0:x1]*(1-K)+o*K; return np.clip(f,0,255).astype(np.uint8)
# spark trail
i=cv2.imread('spark.png'); H,W=i.shape[:2]; m=np.zeros((H,W),np.uint8)
P=np.array([[120,372],[128,300],[140,270],[165,245],[195,232],[225,208],[242,182],[253,160]])*4-[0,8]
for a,b,t in zip(P[:-1],P[1:],(150,150,130,110,100,90,90)): cv2.line(m,tuple(map(int,a)),tuple(map(int,b)),255,t)
cv2.circle(m,(1012,632),110,255,-1)
j=fill(i,m,250,300,1392,1700,8); cv2.imwrite('spark_c.png',j)
# woman: AI flame and thin extra wick
w=cv2.imread('woman2.png'); m=np.zeros(w.shape[:2],np.uint8)
cv2.ellipse(m,(960,1790),(44,150),0,0,360,255,-1); cv2.rectangle(m,(930,1860),(980,1895),255,-1)
keep=np.zeros_like(m); 
v=fill(w,m,700,1500,1240,2040,3); cv2.imwrite('woman_c.png',v)
A=cv2.resize(j,(585,1094),interpolation=cv2.INTER_AREA); B=cv2.resize(v[1450:2150,560:1260],(1094,1094)); f=cv2.imread('elder.png'); C=cv2.resize(f,(615,1094),interpolation=cv2.INTER_AREA)
cv2.imwrite('o.png',np.hstack([A,B,C]))
