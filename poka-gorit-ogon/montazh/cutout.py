# real candle (from the customer's photo) as a lit cutout on transparent background
import re
s=open('comp.py').read().split("P=[(rng.uniform")[0]; exec(s)
fl,fa,g=flame(1.3)
C=np.zeros((H,W,3),np.float32); A=np.zeros((H,W),np.float32)
C+=ol*(.55+.45*g)+rf*1.1; A=np.maximum(oa[...,0],np.clip(rf.max(2)*1.1,0,.6)*ga[...,0]); A=np.maximum(A,ga[...,0]*.14)
C[fy0:fy1,fx0:fx1]=C[fy0:fy1,fx0:fx1]*(1-.85*fa[...,None])+fl; A[fy0:fy1,fx0:fx1]=np.maximum(A[fy0:fy1,fx0:fx1],fa)
x0,x1,y0,y1=300,780,540,1560
np.savez('candle.npz',c=C[y0:y1,x0:x1],a=A[y0:y1,x0:x1],g=ga[y0:y1,x0:x1,0])
print(np.argwhere(ga[...,0]>.5).min(0),np.argwhere(ga[...,0]>.5).max(0))
cv2.imwrite('o.png',(np.clip(C[y0:y1,x0:x1]+.15*(1-A[y0:y1,x0:x1,None]),0,1)*255).astype(np.uint8)[...,::-1])
