"""Прозрачная наклейка 20x50 мм «Парфюм для текстиля» на заднюю грань флакона.
pip install uharfbuzz reportlab pillow numpy ; python3 make_sticker.py [фото_флаконов.jpg]"""
import math, sys, subprocess, pathlib
import numpy as np, uharfbuzz as hb
from PIL import Image, ImageOps, ImageFilter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColorSep
HERE=pathlib.Path(__file__).parent
# ---------- ТЕКСТ, который можно менять ----------
NAME="ПАРФЮМ"; SUB="для текстиля"; HEAD="Как использовать"
USE=["Встряхните","15 секунд.",None,"Распылите на","бельё, одежду,","мебель, обувь,","шторы."]
VOL="30 мл"
W,H,X,R=20,50,1.5,1.5                # размер, поле, скругление угла, мм
INK=("#33253F",(.75,.80,.35,.45))
def font(f,w=None):
    F=hb.Font(hb.Face(hb.Blob.from_file_path(str(HERE/f))))
    if w: F.set_variations({"wght":w})
    return F
TITLE=font("TenorSans.ttf"); REG=font("Onest.ttf",480); BOLD=font("Onest.ttf",650); paths=[]
def shape(F,t):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(F,b); return list(zip(b.glyph_infos,b.glyph_positions))
def width(F,t,s): return sum(p.x_advance for _,p in shape(F,t))*s/F.face.upem
def text(F,t,x,y,s,tr=0):
    k=s/F.face.upem
    for g,p in shape(F,t):
        out=[]; m=lambda a,b:(x+a*k,y-b*k); st={"c":(0,0)}; fn=hb.DrawFuncs()
        fn.set_move_to_func(lambda a,b,c:(out.append(("M",[m(a,b)])),st.update(c=(a,b))))
        fn.set_line_to_func(lambda a,b,c:(out.append(("L",[m(a,b)])),st.update(c=(a,b))))
        def q(cx,cy,a,b,c):
            u,v=st["c"]; out.append(("C",[m(u+2/3*(cx-u),v+2/3*(cy-v)),m(a+2/3*(cx-a),b+2/3*(cy-b)),m(a,b)])); st["c"]=(a,b)
        fn.set_quadratic_to_func(q)
        fn.set_cubic_to_func(lambda a,b,c,d,e,f,_:(out.append(("C",[m(a,b),m(c,d),m(e,f)])),st.update(c=(e,f))))
        fn.set_close_path_func(lambda c:out.append(("Z",[])))
        F.draw_glyph(g.codepoint,fn)
        if out: paths.append(out)
        x+=p.x_advance*k+tr
L=W-2*X
s=3.3; text(TITLE,NAME,X-.25,6.0,s,(L+.4-width(TITLE,NAME,s))/(len(NAME)-1))
text(REG,SUB,X,9.7,2.45)
text(BOLD,HEAD,X,19.2,1.92); y=22.8
for l in USE:
    if l is None: y+=1.2; continue
    text(REG,l,X,y,2.15); y+=2.95
text(TITLE,VOL,X,H-2.6,3.75)
for F,t,z in[(REG,SUB,2.45),(BOLD,HEAD,1.92)]+[(REG,l,2.15) for l in USE if l]: assert width(F,t,z)<=L+.05,(t,width(F,t,z))
# ---------- вывод ----------
d="".join(o+" ".join(f"{a:.3f},{b:.3f}" for a,b in q) for p in paths for o,q in p)
for n,c in(("temnaya",INK[0]),("belaya","#FFFFFF")):
    f=HERE/f"nakleyka-{n}.svg"; f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"><path fill="{c}" d="{d}"/></svg>')
    subprocess.run(["node","-e",f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W*20},height:{H*20}}},deviceScaleFactor:2.362}});
await p.setContent(`<style>body{{margin:0}}svg{{display:block;width:100vw;height:100vh}}</style>`+require('fs').readFileSync('{f}','utf8'));await p.screenshot({{path:'{f.with_suffix(".png")}',omitBackground:true}});await b.close()}})()"""],check=True)
    im=Image.open(f.with_suffix(".png")); im.save(f.with_suffix(".png"),dpi=(1200,1200))
mm=72/25.4; B=2; c=canvas.Canvas(str(HERE/"nakleyka-pechat.pdf"),pagesize=((W+2*B)*mm,(H+2*B)*mm)); c.setTitle("Наклейка «Парфюм для текстиля» 20x50 мм: 1 тёмная, 2 белила (White)")
for k in(0,1):
    c.setTrimBox((B*mm,B*mm,(W+B)*mm,(H+B)*mm))
    if k: c.setFillColor(CMYKColorSep(0,0,0,.35,spotName="White"))
    else: c.setFillColorCMYK(*INK[1])
    for p in paths:
        o=c.beginPath()
        for op,q in p:
            v=[t for a,b in q for t in((a+B)*mm,(H+B-b)*mm)]; {"M":o.moveTo,"L":o.lineTo,"C":o.curveTo,"Z":o.close}[op](*v)
        c.drawPath(o,stroke=0,fill=1,fillMode=1)
    c.setStrokeColor(CMYKColorSep(0,1,0,0,spotName="CutContour")); c.setLineWidth(.25); c.setStrokeOverprint(True); c.roundRect(B*mm,B*mm,W*mm,H*mm,R*mm); c.showPage()
c.save()
# ---------- примерка: флаконы задней стороной ----------
if len(sys.argv)>1:
    ph=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB"); K=1.5; k=ph.width/1932*K
    ph=ph.crop([int(v*ph.width/1932) for v in(300,1080,1620,2030)]); ph=ph.resize((int(ph.width*K),int(ph.height*K)),Image.LANCZOS)
    M=Image.open(HERE/"nakleyka-temnaya.png").getchannel("A"); P=np.asarray(ph)/255.; G=np.asarray(ph.convert("L").filter(ImageFilter.GaussianBlur(3)))/255.; out=P.copy(); ppm=6.6*k
    dark=[0x33/255,0x25/255,0x3f/255]; wh=[1,.98,.965]
    for t,b,c in[((123,235),(108,755),dark),((327,215),(299,740),dark),((532,225),(487,750),wh),((731,230),(673,765),dark)]:
        cx=(215+t[0]+(b[0]-t[0])*.5)*k; cy=(79+t[1]+(b[1]-t[1])*.5)*k; a=math.degrees(math.atan2(b[0]-t[0],b[1]-t[1]))
        S=4; l=M.resize((round(W*ppm*S),round(H*ppm*S)),Image.LANCZOS); n=int(H*ppm*1.3); q=Image.new("L",(n*S,n*S)); q.paste(l,((n*S-l.width)//2,(n*S-l.height)//2))
        q=q.rotate(a,Image.BICUBIC).resize((n,n),Image.LANCZOS); x,y=round(cx-n/2),round(cy-n/2)
        al=np.asarray(q)[...,None]/255*.95; sl=np.s_[y:y+n,x:x+n]; g=G[sl]; sh=np.clip(g/np.median(g[al[...,0]>.5]),.85,1.15)[...,None]
        out[sl]=out[sl]*(1-al)+np.clip(np.array(c)*sh,0,1)*al
    Image.fromarray((np.clip(out,0,1)*255).round().astype("uint8")).save(HERE/"primerka.jpg",quality=95,subsampling=0)
