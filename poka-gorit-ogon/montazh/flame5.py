import cv2,numpy as np,sys,os,onnxruntime as ort,time
X0,Y0=284,640; T=float(os.environ.get('T',150))
def load(k): return cv2.imread(f'f5/{k:04d}.png')
def meas(im):
    c=im[Y0:Y0+512,X0:X0+512].astype(np.float32); m=((c[...,2]>235)&(c[...,1]>150)&(c[...,0]>40)).astype(np.uint8); m[450:]=0; m[:,:196]=0; m[:,312:]=0
    n,l,s,ce=cv2.connectedComponentsWithStats(m); best=None
    for i in range(1,n):
        if s[i,4]>150 and 180<ce[i][0]<330 and s[i,1]+s[i,3]>380 and (best is None or s[i,4]>s[best,4]): best=i
    if best is None: return None,None
    return (l==best).astype(np.uint8),s[best]
if __name__=='__main__':
    if sys.argv[1]=='m':
        R=[]
        for k in range(1,193):
            m,s=meas(load(k)); R.append([0]*4 if s is None else list(s[:4]))
        R=np.array(R); np.save('flame5.npy',R); print(R[::8].tolist()); sys.exit()
    R=np.load('flame5.npy').astype(float); G=lambda v:cv2.GaussianBlur(v.reshape(1,-1).astype(np.float32),(0,0),2.5,borderType=cv2.BORDER_REPLICATE).ravel()
    hs=G(R[:,3]); bs=G(R[:,1]+R[:,3]); xs=G(R[:,0]+R[:,2]/2)
    o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get('TH',2)); S=ort.InferenceSession('models/lama.onnx',o,providers=['CPUExecutionProvider']); N=[i.name for i in S.get_inputs()]
    os.makedirs('g5',exist_ok=True); yy,xx=np.mgrid[0:512,0:512].astype(np.float32); t=time.time()
    for k in map(int,sys.argv[1:]):
        im=load(k); h=hs[k-1]
        if h<=T*1.03: cv2.imwrite(f'g5/{k:04d}.png',im); continue
        sc=T/h; m,s=meas(im); c=im[Y0:Y0+512,X0:X0+512]
        base=bs[k-1]; cx=xs[k-1]
        M=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(67,51))); M[int(base)-6:]=0
        inp=c[...,::-1].astype(np.float32)/255
        f=S.run(None,{N[0]:inp.transpose(2,0,1)[None],N[1]:M[None,None].astype(np.float32)})[0][0].transpose(1,2,0); f=(f*255 if f.max()<2 else f)[...,::-1]
        a=cv2.GaussianBlur(M.astype(np.float32),(0,0),5)[...,None]; a[int(base)-2:]=0
        bg=c*(1-a)+f*a
        lay=np.clip(c.astype(np.float32)-bg,0,255)*(yy<base)[...,None]
        A=np.float32([[.70,0,cx*(1-.70)],[0,sc,base*(1-sc)]]); L=cv2.warpAffine(lay,A,(512,512),flags=cv2.INTER_AREA)
        u=np.clip((h/T-1)/1.6,0,1); q=np.exp(-((xx-cx)/105)**4-((yy-(base-T-120))/150)**4)[...,None]*u; bg=bg*(1-q*np.array([.38,.20,.10]))
        l=L.max(2,keepdims=True)/np.maximum(L.max(),1); al=np.clip(l*1.5,0,1); L=al*np.concatenate([60+175*l**4,140+110*l**1.6,np.full_like(l,255)],2)
        g=np.exp(-((xx-cx)**2/60**2+(yy-(base-T*.45))**2/90**2))[...,None]*np.array([14,42,70])
        r=bg*(1-al)+np.maximum(bg,L/np.maximum(al,.01))*al; r=255-(255-r)*(1-g/255*.8)
        out=im.astype(np.float32); out[Y0:Y0+512,X0:X0+512]=r; cv2.imwrite(f'g5/{k:04d}.png',np.clip(out,0,255).astype(np.uint8))
    print('done',len(sys.argv)-1,time.time()-t)
