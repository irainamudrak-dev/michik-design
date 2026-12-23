"""Макет логотипа «Мичик» для нанесения на флакон: PDF для печати, SVG и лист А4 в масштабе 1:1.
pip install potracer reportlab pillow numpy ; python3 make_print.py [фото_с_линейкой.jpg]"""
import pathlib, subprocess, sys, math
import numpy as np, potrace
from PIL import Image, ImageFilter, ImageOps
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColorSep
HERE=pathlib.Path(__file__).parent
# ---------- размеры, мм (сняты с фото с рулеткой) ----------
BW,BH=28,83          # корпус флакона
FACE=22              # плоская часть передней грани
BALL=32              # крышка-шар
LW=17                # ширина логотипа
CY=.44               # центр логотипа по высоте корпуса, от верха
INK=("#33253F",(.75,.80,.35,.45))
A=Image.open(HERE/"logo-michik-beliy.png").getchannel("A")
def trace(box):
    im=A.crop(box); im=im.crop(im.point(lambda v:255*(v>20)).getbbox()); im=im.resize((im.width*3,im.height*3),Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)); r=[]
    for c in potrace.Bitmap(np.asarray(im)<=127).trace(turdsize=30,alphamax=1.15,opttolerance=.6):
        P=lambda p:(p.x/im.width,p.y/im.width); r.append(("M",[P(c.start_point)]))
        for s in c.segments: r+=[("L",[P(s.c)]),("L",[P(s.end_point)])] if s.is_corner else [("C",[P(s.c1),P(s.c2),P(s.end_point)])]
        r.append(("Z",[]))
    return r,im.height/im.width
MARK,MR=trace((0,0,240,A.height)); WORD,WR=trace((240,0,A.width,A.height))
mw=LW*.40; gap=LW*.11; LH=mw*MR+gap+LW*WR
def logo(x,y): # левый верхний угол
    f=lambda src,x,y,w:[(o,[(x+a*w,y+b*w) for a,b in p]) for o,p in src]
    return f(MARK,x+(LW-mw)/2,y,mw)+f(WORD,x,y+mw*MR+gap,LW)
d=lambda p:"".join(o+" ".join(f"{a:.3f},{b:.3f}" for a,b in q) for o,q in p)
print(f"логотип {LW} x {LH:.1f} мм; от верха корпуса {BH*CY-LH/2:.1f} мм")
# ---------- чистый вектор ----------
for n,c in(("temniy",INK[0]),("beliy","#FFFFFF")):
    (HERE/f"logo-flakon-{n}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{LW}mm" height="{LH:.2f}mm" viewBox="0 0 {LW} {LH:.3f}"><path fill="{c}" d="{d(logo(0,0))}"/></svg>')
# ---------- PDF для печати: страница = плоская часть грани ----------
mm=72/25.4; c=canvas.Canvas(str(HERE/"logo-flakon-pechat.pdf"),pagesize=(FACE*mm,BH*mm)); c.setTitle("Логотип «Мичик» на флакон, грань 22x83 мм: 1 тёмный, 2 белила (White)")
for k in(0,1):
    if k: c.setFillColor(CMYKColorSep(0,0,0,.35,spotName="White"))
    else: c.setFillColorCMYK(*INK[1])
    o=c.beginPath()
    for op,q in logo((FACE-LW)/2,BH*CY-LH/2):
        v=[t for a,b in q for t in(a*mm,(BH-b)*mm)]; {"M":o.moveTo,"L":o.lineTo,"C":o.curveTo,"Z":o.close}[op](*v)
    c.drawPath(o,stroke=0,fill=1,fillMode=1); c.showPage()
c.save()
# ---------- лист А4 1:1 ----------
COL=[("белый","#F6F5F3","#DEDDDA",0),("розовый","#F3CFCD","#DDB1AF",0),("кремовый","#F2E3BC","#D9C797",0),("бордовый","#9E2A40","#741B2D",1),("чёрный","#1B1A1C","#38363A",1)]
g=[]; y0=66; T=lambda x,y,s,t,a="middle",w=400,c="#33253F":g.append(f'<text x="{x}" y="{y}" font-size="{s}" text-anchor="{a}" font-weight="{w}" fill="{c}">{t}</text>')
T(20,20,7,"Логотип «Мичик» на флакон","start",600); T(20,27,3.6,"Масштаб 1:1. Печатайте в размере 100%, без подгонки под страницу.","start")
for i,(n,m,sh,w) in enumerate(COL):
    x=43+i*46; l=x-BW/2; b=BW-FACE; e=b/2
    g.append(f'<circle cx="{x}" cy="{y0-BALL/2+1.6}" r="{BALL/2}" fill="{m}" stroke="{sh}" stroke-width=".25"/>')
    g.append(f'<path d="M{l+e},{y0}h{FACE}l{e},{e}v{BH-2*e}l{-e},{e}h{-FACE}l{-e},{-e}v{-(BH-2*e)}z" fill="{m}" stroke="{sh}" stroke-width=".25"/>')
    g.append(f'<path d="M{l+e},{y0+e}V{y0+BH-e}M{l+BW-e},{y0+e}V{y0+BH-e}" stroke="{sh}" stroke-width=".25"/>')
    g.append(f'<path fill="{"#fff" if w else INK[0]}" d="{d(logo(x-LW/2,y0+BH*CY-LH/2))}"/>'); T(x,y0+BH+16.5,3.6,n)
DIM="#B5475A"
def dim(x1,y1,x2,y2,t,tx,ty,a="middle"):
    h=y1==y2; k=[(x1,y1),(x2,y2)]
    g.append(f'<path d="M{x1},{y1}L{x2},{y2}'+"".join(f'M{x-(0 if h else 1.2)},{y-(1.2 if h else 0)}{"v" if h else "h"}2.4' for x,y in k)+f'" stroke="{DIM}" stroke-width=".2" fill="none"/>'); T(tx,ty,2.8,t,a,500,DIM)
x=43; top=y0+BH*CY-LH/2
dim(x-BW/2,y0+BH+4,x+BW/2,y0+BH+4,"28 мм",x,y0+BH+8.6)
dim(x-BW/2-4,y0,x-BW/2-4,y0+BH,"83 мм",x-BW/2-6,y0+BH/2,"end")
dim(x-LW/2,top+LH+4,x+LW/2,top+LH+4,"17 мм",x,top+LH+8.6)
dim(x,y0+.3,x,top-1.2,f"{BH*CY-LH/2:.0f} мм",x+1.4,y0+(top-y0)/2+1,"start")
g.append(f'<path d="M20,186h50M20,184.5v3M70,184.5v3" stroke="#33253F" stroke-width=".25" fill="none"/>'); T(20,193,3.6,"Проверка масштаба: этот отрезок должен быть ровно 50 мм","start")
html=f'''<style>@font-face{{font-family:O;src:url(file://{HERE.parent}/etiketka-pihta-lenta/Onest.ttf);font-weight:100 900}}@page{{size:297mm 210mm;margin:0}}body{{margin:0}}svg{{display:block;font-family:O}}</style><svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="209.9mm" viewBox="0 0 297 209.9"><rect width="297" height="210" fill="#fff"/><g transform="translate(13,0)">{"".join(g)}</g></svg>'''
t=HERE/"_t.html"; t.write_text(html)
subprocess.run(["node","-e",f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1123,height:793}},deviceScaleFactor:2}});await p.goto('file://{t}');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({{path:'{HERE}/maket-flakony-a4.png'}});await p.pdf({{path:'{HERE}/maket-flakony-a4.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"""],check=True); t.unlink()
# ---------- примерка в масштабе рулетки ----------
if len(sys.argv)>1:
    from PIL import ImageDraw
    ph=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB"); k=ph.width/1500; SS=4; ppm=8.8*k
    # ось передней грани на фото (1500 px): верх (717,850), низ (704,1530)
    cx,cy=(717-13*CY)*k,(838+(1545-838)*CY)*k; a=math.atan2(-13,680)
    subprocess.run(["node","-e",f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{LW*100},height:{math.ceil(LH*100)}}}}});await p.setContent(`<style>body{{margin:0}}svg{{display:block;width:100vw;height:auto}}</style>`+require('fs').readFileSync('{HERE}/logo-flakon-temniy.svg','utf8'));await p.screenshot({{path:'{HERE}/_l.png',omitBackground:true}});await b.close()}})()"""],check=True)
    L=Image.open(HERE/"_l.png").getchannel("A"); (HERE/"_l.png").unlink()
    L=L.resize((round(LW*ppm*SS),round(LH*ppm*SS)),Image.LANCZOS); m=Image.new("L",(ph.width*SS,ph.height*SS)); q=Image.new("L",(L.width*2,L.width*2)); q.paste(L,((q.width-L.width)//2,(q.height-L.height)//2)); q=q.rotate(math.degrees(a),Image.BICUBIC)
    m.paste(q,(round(cx*SS-q.width/2),round(cy*SS-q.height/2))); m=m.resize(ph.size,Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5))
    P=np.asarray(ph)/255.; G=np.asarray(ph.convert("L").filter(ImageFilter.GaussianBlur(3)))/255.; al=np.asarray(m)[...,None]/255*.95
    sh=np.clip(G/np.median(G[al[...,0]>.5]),.8,1.2)[...,None]; ink=np.array([0x33,0x25,0x3f])/255
    Image.fromarray(((P*(1-al)+np.clip(ink*sh,0,1)*al)*255).round().astype("uint8")).save(HERE/"primerka-kremoviy.jpg",quality=95,subsampling=0)
