# elder close-ups: calm time stays slow, blinks play at living speed. args: name crop?
import cv2,numpy as np,subprocess,sys
SEG={'el':[(4.77,6.06,3.5),(6.06,6.62,.4),(6.62,7.06,1.5),(7.06,7.66,.42),(7.66,8.0,1.1)],'cl':[(5.25,6.06,2.35),(6.06,6.62,.4),(6.62,7.04,1.2)]}
name=sys.argv[1]; seg=SEG[name]; T=sum(s[2] for s in seg); st=[4.75,5.55,6.35,7.15]
import glob; cnt=[len(glob.glob(f'h{i}/*.jpg')) for i in range(4)]; print(cnt)
def raw(t):
    for a,b,d in seg:
        if t<=d: return a+(b-a)*t/d
        t-=d
    return seg[-1][1]
def fr(r):
    i=max(j for j in range(4) if st[j]<=r+1e-6); n=int(round((r-st[i])*120))+1; n=min(n,cnt[i]); return cv2.imread(f'h{i}/{n:04d}.jpg')
p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p m4/{name}.mp4',shell=True,stdin=subprocess.PIPE)
N=int(T*24)
for k in range(N):
    f=fr(raw(k/24))
    if name=='cl':
        z=1.75+.10*k/N; w,h=1080/z,1920/z; cx,cy=585,410; x=min(max(cx-w/2,0),1080-w); y=max(cy-h*.36,0)
        f=cv2.warpAffine(f,np.float32([[z,0,-x*z],[0,z,-y*z]]),(1080,1920),flags=cv2.INTER_LANCZOS4); f=cv2.addWeighted(f,1.4,cv2.GaussianBlur(f,(0,0),2),-.4,0)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print(name,T)
