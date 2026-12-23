"""Прозрачная этикетка 36x30 мм: SVG + PDF (CMYK, кривые) + PNG 1200 dpi + примерка на фото.
python3 make_label.py [фото.jpg]"""
import math, sys, subprocess, pathlib
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
from reportlab.pdfgen import canvas
HERE=pathlib.Path(__file__).parent
W,H=36,30
RGB="#1F1838"; CMYK=(.90,.90,.35,.50)
paths=[]                                  # каждый путь: список (op, точки) в мм, y вниз
# ---------- текст в кривых ----------
F=TTFont(HERE/"Forum-Regular.ttf"); GS=F.getGlyphSet(); CM=F.getBestCmap(); U=F["head"].unitsPerEm
CAP=F["OS/2"].sCapHeight or 700
def width(t,s,tr): return sum(GS[CM[ord(c)]].width*s/U for c in t)+tr*(len(t)-1)
def text(t,x,y,s,tr=0,align="l"):
    w=width(t,s,tr); x-= {"l":0,"c":w/2,"r":w}[align]
    for c in t:
        g=GS[CM[ord(c)]]; pen=DecomposingRecordingPen(GS); g.draw(pen); out=[]; cur=None
        m=lambda p:(x+p[0]*s/U, y-p[1]*s/U)
        for op,a in pen.value:
            if op=="moveTo": cur=a[0]; out.append(("M",[m(cur)]))
            elif op=="lineTo": cur=a[0]; out.append(("L",[m(cur)]))
            elif op=="curveTo": cur=a[-1]; out.append(("C",[m(p) for p in a]))
            elif op=="qCurveTo":
                for q,e in decomposeQuadraticSegment(a):
                    c1=tuple(cur[i]+2/3*(q[i]-cur[i]) for i in(0,1)); c2=tuple(e[i]+2/3*(q[i]-e[i]) for i in(0,1))
                    out.append(("C",[m(c1),m(c2),m(e)])); cur=e
            else: out.append(("Z",[]))
        if out: paths.append(out)
        x+=g.width*s/U+tr
# ---------- ветка пихты: плоские тупые хвоинки гребнем ----------
rng=np.random.default_rng(7)
def bez(P,t):
    P=np.array(P,float); return (1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2]
def tan(P,t):
    P=np.array(P,float); d=2*(1-t)*(P[1]-P[0])+2*t*(P[2]-P[1]); return d/np.hypot(*d)
def needle(p,ang,L,w,bend):
    d=np.array([math.cos(ang),math.sin(ang)]); n=np.array([-d[1],d[0]])
    q=lambda a,b: tuple(p+d*L*a+n*(b*w+bend*L*a*a))
    paths.append([("M",[q(0,-.22)]),("C",[q(.25,-.5),q(.7,-.55),q(.93,-.42)]),
      ("C",[q(1.02,-.3),q(1.02,.3),q(.93,.42)]),("C",[q(.7,.55),q(.25,.5),q(0,.22)]),("Z",[])])
def twig(P,L,step,w0,w1,start=.04):
    ts=np.linspace(0,1,40); pts=[bez(P,t) for t in ts]; a=[];b=[]
    for t,p in zip(ts,pts):
        d=tan(P,t); n=np.array([-d[1],d[0]]); r=(w0+(w1-w0)*t)/2
        a.append(tuple(p+n*r)); b.append(tuple(p-n*r))
    r=a+b[::-1]; paths.append([("M",[r[0]])]+[("L",[q]) for q in r[1:]]+[("Z",[])])
    length=sum(np.hypot(*(pts[i+1]-pts[i])) for i in range(39)); N=int(length*(1-start)/step)
    for i in range(N+1):
        t=start+(1-start)*i/N; d=tan(P,t); base=math.atan2(d[1],d[0])
        env=min(1,.62+t*2)*(1-.42*max(0,(t-.55)/.45)**1.5)
        for s in(-1,1):
            ang=base+s*math.radians(62-30*t**2+rng.uniform(-3,3))
            needle(bez(P,min(1,t+(.35*step/length if s>0 else 0))),ang,L*env*rng.uniform(.93,1.05),.34,-s*.10)
    d=tan(P,1); needle(bez(P,1),math.atan2(d[1],d[0]),L*.6,.34,0)
main=[(4.2,13.2),(15,11.6),(30.6,3.6)]
twig(main,2.0,.70,.55,.2,.10)
for t,dx,dy,bx,by in[(.20,6.4,-6.6,2.0,-4.6),(.46,6.2,-5.6,2.2,-4.0),(.36,8.6,1.9,4.6,1.6),(.62,7.6,1.0,4.0,1.3)]:
    p=bez(main,t); twig([p,p+np.array([bx,by]),p+np.array([dx,dy])],1.75,.72,.36,.18,.30)
# ---------- надписи ----------
x0,x1=4.2,31.8
def justify(t,y,s,l=0,r=0): text(t,x0-l,y,s,(x1-x0+l+r-width(t,s,0))/(len(t)-1))   # l, r: оптическая компенсация полей
text("АРОМАТ",x0,17.2,2.55,.42)
text("50 мл",x1,17.2,2.55,.15,"r")
justify("ПИХТЫ",23.6,8.6,.38,.38)
justify("Сделано в Якутии",26.9,2.55)
# ---------- вывод ----------
def d(p): return "".join(op+" ".join(f"{a:.3f},{b:.3f}" for a,b in pts) for op,pts in p)
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"><g fill="{RGB}">'+"".join(f'<path d="{d(p)}"/>' for p in paths)+"</g></svg>"
(HERE/"etiketka-pihta.svg").write_text(svg)
mm=72/25.4; c=canvas.Canvas(str(HERE/"etiketka-pihta.pdf"),pagesize=(W*mm,H*mm)); c.setTitle("Этикетка «Аромат пихты», 36x30 мм")
c.setFillColorCMYK(*CMYK)
for p in paths:
    o=c.beginPath()
    for op,pts in p:
        v=[k for a,b in pts for k in(a*mm,(H-b)*mm)]
        {"M":o.moveTo,"L":o.lineTo,"C":o.curveTo,"Z":o.close}[op](*v)
    c.drawPath(o,stroke=0,fill=1,fillMode=1)
c.save()
js=f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W*10},height:{H*10}}},deviceScaleFactor:4.725}});
await p.setContent(`<style>body{{margin:0}}svg{{display:block;width:100vw;height:100vh}}</style>`+require('fs').readFileSync('{HERE}/etiketka-pihta.svg','utf8'));await p.screenshot({{path:'{HERE}/etiketka-pihta.png',omitBackground:true}});await b.close()}})()"""
subprocess.run(["node","-e",js],check=True)
from PIL import Image, ImageOps, ImageFilter
im=Image.open(HERE/"etiketka-pihta.png"); im.save(HERE/"etiketka-pihta.png",dpi=(1200,1200)); print(im.size,im.mode)
if len(sys.argv)>1:
    ph=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB"); print(ph.size)
    k=ph.width/1500; A=np.asarray(ph).astype(float)/255
    cx,R=885.5*k,166*k; ppm=R/23; top,bot=1022*k,1022*k+H*ppm
    lab=np.asarray(im.resize((W*20,H*20),Image.LANCZOS))[...,3]/255.
    S=3; yy,xx=np.mgrid[0:ph.height*S,int((cx-R)*S):int((cx+R)*S)][:, int((top-20)*S):int((bot+80)*S)]
    X=(xx+.5)/S; Y=(yy+.5)/S; u=(X-cx)/R; th=np.arcsin(np.clip(u,-.999,.999)); cs=np.cos(th)
    v=(Y-top)/(bot-top); sag=(14+14*np.clip(v,0,1))*k
    lx=th*23+W/2; ly=(Y-top-sag*cs)/ppm
    ok=(lx>0)&(lx<W)&(ly>0)&(ly<H)
    a=np.where(ok,lab[np.clip((ly*20).astype(int),0,H*20-1),np.clip((lx*20).astype(int),0,W*20-1)],0)
    ds=lambda z:z[:z.shape[0]//S*S,:z.shape[1]//S*S].reshape(z.shape[0]//S,S,-1,S).mean((1,3))
    a=ds(a); film=ds(ok*1.)
    y0=int((top-20)*S)//S; xs=int((cx-R)*S)//S
    ink=np.array([31,24,56])/255; reg=A[y0:y0+a.shape[0],xs:xs+a.shape[1]]
    reg[:]=reg*(1-.04*film[...,None])+.04*film[...,None]          # едва заметная плёнка
    reg[:]=reg*(1-.92*a[...,None])+(ink*.85+reg*.12)*.92*a[...,None]
    out=Image.fromarray((A.clip(0,1)*255).round().astype("uint8")); out.save(HERE/"primerka.jpg",quality=93)
    out.crop([int(q*k) for q in(640,820,1140,1360)]).save(sys.argv[2])
