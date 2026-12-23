"""Наклейка-лента 156x31 мм (вылет 2 мм): PDF CMYK в кривых, SVG, PNG, примерка.
pip install fonttools uharfbuzz reportlab pypdf pillow numpy
python3 make_label.py [исходное_фото.jpg] [--prozrachnaya]"""
import math, sys, subprocess, pathlib
import numpy as np, uharfbuzz as hb
from reportlab.pdfgen import canvas
TR="--prozrachnaya" in sys.argv; ARGS=[a for a in sys.argv[1:] if a[:2]!="--"]
NAME="pihta-prozrachnaya" if TR else "pihta-lenta"
HERE=pathlib.Path(__file__).parent
W,H,BL=156,31,2            # флакон: окружность ~162 мм (по рулетке), D ~51.6 мм
K=W/140                     # макет построен в сетке 140x28 и увеличен под размер флакона
NAVY,CREAM="#071B33","#F4E9DA"
C_NAVY,C_CREAM=(1,.85,.35,.50),(.03,.07,.14,0)
paths=[]; navy_paths=[]; discs=[]
# ---------- ТЕКСТ, который можно менять ----------
NOTES=[("Верхние ноты","хвоя, бергамот"),("Ноты сердца","пихта, кедр"),("Базовые ноты","смола, мох")]
STEPS=[["Снимите крышку","и установите палочки","в ёмкость."],
       ["Дайте палочкам","пропитаться","ароматической","жидкостью."],
       ["Через 1–2 часа","переверните палочки","ароматическими","концами вверх."],
       ["Для усиления аромата","периодически","переворачивайте","палочки."]]
# ---------- шрифты ----------
def font(f,w):
    F=hb.Font(hb.Face(hb.Blob.from_file_path(str(HERE/f)))); F.set_variations({"wght":w}); return F
TITLE=font("Unbounded.ttf",400 if TR else 300); REG=font("Onest.ttf",500 if TR else 400); BOLD=font("Onest.ttf",700 if TR else 600)
def shape(F,t):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(F,b); return list(zip(b.glyph_infos,b.glyph_positions))
def width(F,t,s,tr=0): return sum(p.x_advance for _,p in shape(F,t))*s/F.face.upem+tr*(len(t)-1)
def text(F,t,x,y,s,tr=0,align="l",to=None):
    k=s/F.face.upem; x-={"l":0,"c":width(F,t,s,tr)/2,"r":width(F,t,s,tr)}[align]
    for g,p in shape(F,t):
        out=[]; m=lambda a,b:(x+a*k,y-b*k); st={"c":(0,0)}
        fn=hb.DrawFuncs()
        fn.set_move_to_func(lambda a,b,c:(out.append(("M",[m(a,b)])),st.update(c=(a,b))))
        fn.set_line_to_func(lambda a,b,c:(out.append(("L",[m(a,b)])),st.update(c=(a,b))))
        def q(cx,cy,a,b,c):
            u,v=st["c"]; out.append(("C",[m(u+2/3*(cx-u),v+2/3*(cy-v)),m(a+2/3*(cx-a),b+2/3*(cy-b)),m(a,b)])); st["c"]=(a,b)
        fn.set_quadratic_to_func(q)
        fn.set_cubic_to_func(lambda a,b,c,d,e,f,_:(out.append(("C",[m(a,b),m(c,d),m(e,f)])),st.update(c=(e,f))))
        fn.set_close_path_func(lambda c:out.append(("Z",[])))
        F.draw_glyph(g.codepoint,fn)
        if out: (paths if to is None else to).append(out)
        x+=p.x_advance*k+tr
def rect(x,y,w,h): paths.append([("M",[(x,y)]),("L",[(x+w,y)]),("L",[(x+w,y+h)]),("L",[(x,y+h)]),("Z",[])])
def disc(x,y,r):
    c=.5523*r; paths.append([("M",[(x+r,y)]),("C",[(x+r,y+c),(x+c,y+r),(x,y+r)]),("C",[(x-c,y+r),(x-r,y+c),(x-r,y)]),("C",[(x-r,y-c),(x-c,y-r),(x,y-r)]),("C",[(x+c,y-r),(x+r,y-c),(x+r,y)]),("Z",[])])
# ---------- ветка пихты ----------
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

def sprig(ox,oy,k):
    n=len(paths); main=[(0,12),(5.5,8),(13,0)]
    twig(main,1.8,.9,.5,.2,.14)
    for t,b,e in[(.22,(.2,-3.4),(2.4,-6.4)),(.5,(.6,-2.6),(3,-4.8)),(.34,(3.6,.2),(6.6,-1.2)),(.6,(2.6,.2),(5,-.8))]:
        p=bez(main,t); twig([p,p+np.array(b),p+np.array(e)],1.4,.86,.32,.16,.42)
    for i in range(n,len(paths)): paths[i]=[(o,[(ox+a*k,oy+b*k) for a,b in q]) for o,q in paths[i]]
# ---------- 1. лицо (центр x≈34) ----------
text(REG,"АРОМАДИФФУЗОР",10.2,8.6,2.1,.42)
DX=-3.5 if TR else 0       # сдвиг блока нот
if TR:                      # «ПИХТА» ровно по ширине строки «АРОМАДИФФУЗОР»
    ts=(width(REG,"АРОМАДИФФУЗОР",2.1,.42)+.2)/width(TITLE,"ПИХТА",1); text(TITLE,"ПИХТА",9.8,16.3,ts); print("кегль ПИХТА, мм:",round(ts,2))
else: text(TITLE,"ПИХТА",10,16.8,7.8,-.05)
text(REG,"50 ml",10.2,22.4,2.6,.12)
rect(44+DX,6.9,.15,15.6)
for i,(a,b) in enumerate(NOTES):
    text(BOLD,a,46.4+DX,8.6+i*5.7,2.0,.03); text(REG,b,46.4+DX,11.1+i*5.7,2.0,.03)
# ---------- 2. инструкция ----------
for i,st in enumerate(STEPS):
    x=70+(i%2)*26; y=6.1+(i//2)*11
    disc(x+1.35,y-.72,1.35); discs.append(paths[-1]); text(BOLD,str(i+1),x+1.35,y,2.0,0,"c",navy_paths)
    for j,l in enumerate(st): text(REG,l,x+4,y+j*2.45,2.0,.02)
# ---------- 3. ветка и происхождение ----------
sprig(123.3,5.6,.86)
text(REG,"Сделано",129.6,21.0,2.0,.05,"c"); text(REG,"в Якутии",129.6,23.45,2.0,.05,"c")
for p in paths+navy_paths: p[:]=[(o,[(a*K,b*K+(H-28*K)/2) for a,b in q]) for o,q in p]
# ---------- прозрачный вариант: один тёмно-синий цвет, цифры вырублены в кружках ----------
if TR:
    paths=[p for p in paths if not any(p is q for q in discs)]; navy_paths=[a+b for a,b in zip(discs,navy_paths)]
INK,C_INK=(NAVY,C_NAVY) if TR else (CREAM,C_CREAM)
# ---------- вывод ----------
def d(p): return "".join(o+" ".join(f"{a:.3f},{b:.3f}" for a,b in q) for o,q in p)
def svg(b): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W+2*b}mm" height="{H+2*b}mm" viewBox="{-b} {-b} {W+2*b} {H+2*b}">'+('' if TR else f'<rect x="{-b}" y="{-b}" width="{W+2*b}" height="{H+2*b}" fill="{NAVY}"/>')+"".join(f'<g fill="{c}" fill-rule="{fr}">'+"".join(f'<path d="{d(p)}"/>' for p in P)+"</g>" for c,P,fr in((INK,paths,"nonzero"),(NAVY,navy_paths,"evenodd")))+"</svg>"
(HERE/(NAME+".svg")).write_text(svg(BL)); 
mm=72/25.4; OUT=HERE/(NAME+"-pechat.pdf"); c=canvas.Canvas(str(HERE/(NAME+"-pechat.pdf")),pagesize=((W+2*BL)*mm,(H+2*BL)*mm)); c.setTitle("Аромадиффузор «Пихта», 156x31 мм + вылет 2 мм")
c.setTrimBox((BL*mm,BL*mm,(W+BL)*mm,(H+BL)*mm)); c.setBleedBox((0,0,(W+2*BL)*mm,(H+2*BL)*mm))

if not TR: c.setFillColorCMYK(*C_NAVY); c.rect(0,0,(W+2*BL)*mm,(H+2*BL)*mm,stroke=0,fill=1)
for col,P,fm in((C_INK,paths,1),(C_NAVY,navy_paths,0)):
    c.setFillColorCMYK(*col)
    for p in P:
        o=c.beginPath()
        for op,q in p: {"M":o.moveTo,"L":o.lineTo,"C":o.curveTo,"Z":o.close}[op](*[k for a,b in q for k in((a+BL)*mm,(H+BL-b)*mm)])
        c.drawPath(o,stroke=0,fill=1,fillMode=fm)
c._preamble="1 0 0 1 0 0 cm"; c.save()
from pypdf import PdfReader, PdfWriter      # убрать неиспользуемую Helvetica, которую reportlab добавляет сам
w=PdfWriter(clone_from=PdfReader(OUT)); w.pages[0]["/Resources"].pop("/Font",None); w.compress_identical_objects(remove_unreferenced=True); w.write(OUT)
(HERE/"_t.html").write_text("<style>body{margin:0}svg{display:block;width:100vw;height:100vh}</style>"+svg(0))
js=f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W*10},height:{H*10}}},deviceScaleFactor:2.5}});await p.goto('file://{HERE.resolve()}/_t.html');await p.screenshot({{path:'{HERE.resolve()}/{NAME}.png',omitBackground:true}});await b.close()}})()"""
subprocess.run(["node","-e",js],check=True); (HERE/"_t.html").unlink()
# ---------- примерка: R=25.8 мм ----------
if ARGS:
    from PIL import Image, ImageOps
    ph=ImageOps.exif_transpose(Image.open(ARGS[0])).convert("RGB"); k=ph.width/1500; A=np.asarray(ph).astype(float)/255
    L=np.asarray(Image.open(HERE/(NAME+".png")).convert("RGBA")).astype(float)/255
    cx,R=886*k,165*k; ppm=R/25.8; top=1036*k; S=4
    X0,X1,Y0,Y1=int(cx-R-3),int(cx+R+4),int(top-8),int(top+H*ppm+50*k)
    yy,xx=np.mgrid[0:(Y1-Y0)*S,0:(X1-X0)*S]; X=(xx+.5)/S+X0; Y=(yy+.5)/S+Y0
    u=(X-cx)/R; th=np.arcsin(np.clip(u,-1,1)); v=(Y-top)/(H*ppm); sag=(14+15*np.clip(v,0,1))*k
    lx=(32.6 if TR else 33.8)*K+th*25.8; ly=(Y-top-sag*np.cos(th))/ppm
    ok=(abs(u)<1)&(ly>0)&(ly<H)&(lx>0)&(lx<W); n=L.shape[1]/W
    col=L[np.clip((ly*n).astype(int),0,L.shape[0]-1),np.clip((lx*n).astype(int),0,L.shape[1]-1)]
    shade=.62+.42*np.clip(np.cos(th*.98+.25),0,1)**.8*(abs(u)<1)
    gl=.10*np.exp(-((u-.80)/.07)**2)+.05*np.exp(-((u+.72)/.10)**2)+.025*np.exp(-((u+.1)/.35)**2)
    op=ok*col[...,3]*(.93 if TR else 1); film=ok*.035*TR; col=col[...,:3]
    if TR: col=np.array([7,27,51])/255
    col=col*shade[...,None]+gl[...,None]*np.array([1,.96,.92])+.008
    ds=lambda z:z.reshape(Y1-Y0,S,X1-X0,S,-1).mean((1,3))
    a=ds(op); cc=ds(col*op[...,None]); reg=A[Y0:Y1,X0:X1]; f=ds(film); reg[:]=reg*(1-f)+f; reg[:]=reg*(1-a)+cc
    Image.fromarray((A.clip(0,1)*255).round().astype("uint8")).save(HERE/("primerka-prozrachnaya.jpg" if TR else "primerka.jpg"),quality=93)
