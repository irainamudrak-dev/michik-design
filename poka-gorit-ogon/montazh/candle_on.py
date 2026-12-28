# overlay the real candle with a small living flame on a locked-off shot: src out n_frames start cx by h
import cv2,numpy as np,sys,subprocess
from multiprocessing import Pool
s=open('comp.py').read().split("P=[(rng.uniform")[0]; exec(s)
x0,x1,y0,y1=300,780,540,1560
src,out,n,st=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); cx,by,h=map(float,sys.argv[5:8]); sc=h/802
Q=cv2.warpAffine; MM=np.float32([[sc,0,cx-232*sc],[0,sc,by-998*sc]])
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32)
sh=(np.exp(-((xx-cx)/(210*sc))**2-((yy-by+6*sc)/(34*sc))**2)*.7)[...,None]
gl=(np.exp(-((xx-cx)/(620*sc))**2-((yy-by-60*sc)/(210*sc))**2)*np.clip((yy-by+230*sc)/(170*sc),0,1))[...,None]
ha=np.exp(-((xx-cx-20*sc)**2+(yy-by+840*sc)**2)/(300*sc)**2)[...,None]*.20
def one(k):
    fl,fa,g=flame(1.3+k/24)
    C=(ol*(.55+.45*g)+rf*1.1).astype(np.float32); A=np.maximum(oa[...,0],np.clip(rf.max(2)*1.1,0,.6)*ga[...,0]); A=np.maximum(A,ga[...,0]*.14).astype(np.float32)
    C[fy0:fy1,fx0:fx1]=C[fy0:fy1,fx0:fx1]*(1-.85*fa[...,None])+fl; A[fy0:fy1,fx0:fx1]=np.maximum(A[fy0:fy1,fx0:fx1],fa)
    c=Q(C[y0:y1,x0:x1],MM,(1080,1920),flags=cv2.INTER_AREA); a=Q(A[y0:y1,x0:x1],MM,(1080,1920),flags=cv2.INTER_AREA)[...,None]
    im=cv2.imread(f'{src}/{k+st:04d}.png')
    if im.shape[0]!=1920: im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4); im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.6),-.35,0)
    im=im[...,::-1].astype(np.float32)/255
    o=im*(1-sh)*(1+gl*g*np.array([.5,.33,.12])); o=o*(1-a)+c; o+=ha*g*(1-.6*a)*np.array([1,.55,.18])
    return (np.clip(o,0,1)*255).astype(np.uint8).tobytes()
if __name__=='__main__':
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -movflags +faststart {out}',shell=True,stdin=subprocess.PIPE)
    cv2.setNumThreads(1)
    with Pool(4) as P:
        for f in P.imap(one,range(n),chunksize=2): p.stdin.write(f)
    p.stdin.close(); p.wait()
