"""Подвесная бирочка 28x48 мм «Парфюм для текстиля», односторонняя, одна краска по кремовой бумаге.
pip install uharfbuzz reportlab pillow numpy ; python3 make_odnostoronnyaya.py [фото_флаконов_с_логотипом.jpg]"""
import math, sys, subprocess, pathlib
import numpy as np, uharfbuzz as hb
from PIL import Image, ImageOps, ImageFilter, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColorSep
HERE=pathlib.Path(__file__).parent
# ---------- ТЕКСТ, который можно менять ----------
SCENTS=[("lavanda","ЛАВАНДА"),("pihta","ПИХТА"),("pustaya",None)]   # None: линия, аромат вписывают от руки
SUB=["Парфюм","для текстиля"]; VOL="30 мл"
USE=["Встряхните","15 секунд.",None,"Распылите на","бельё, одежду,","мебель, обувь,","шторы."]
BEZ="--bez-nazvaniya" in sys.argv; sys.argv=[a for a in sys.argv if a!="--bez-nazvaniya"]   # только текст, без аромата
MESTO="--mesto" in sys.argv; sys.argv=[a for a in sys.argv if a!="--mesto"]   # строка, чтобы вписать аромат от руки
if MESTO: SCENTS=[("mesto-dlya-aromata",None)]
if BEZ: SCENTS=[("bez-nazvaniya",None)]
W,H,X,R=20 if BEZ else 28,48,2.2,1.5; HOLE=(W/2,4.6,1.5)      # размер, поле, скругление, отверстие d3
INK=("#33253F",(.75,.80,.35,.45)); PAPER="#F8F2E7"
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

def rect(x,y,w,h): paths.append([("M",[(x,y)]),("L",[(x+w,y)]),("L",[(x+w,y+h)]),("L",[(x,y+h)]),("Z",[])])
YB=45.4; X2=X if BEZ else 10.2                                # низ названия и последней строки; левый край текста
def front(name):
    paths.clear()
    if MESTO:
        text(BOLD,"Парфюм для текстиля",X,12.2,2.15); rect(X,22.4,W-2*X,.15); text(REG,"аромат",X,25.2,1.9); y=31.4
        for l in["Встряхните 15 секунд.",None,"Распылите на бельё,","одежду, мебель,","обувь, шторы."]:
            if l is None: y+=1; continue
            assert width(REG,l,2.1)<=W-2*X+.1,(l,width(REG,l,2.1)); text(REG,l,X,y,2.1); y+=2.95
        text(BOLD,VOL,W-X-width(BOLD,VOL,2.15),YB,2.15); return list(paths)
    if name:
        s=6.2; text(TITLE,name,0,0,s,.45); paths[:]=[[(o,[(X+4.36+b,YB+.2-a) for a,b in q]) for o,q in p] for p in paths]
        top=min(b for p in paths for o,q in p for a,b in q); assert top>=3,(name,top)
    elif not BEZ: rect(X+4.3,10,.12,YB-10)
    y=12.6
    for l in SUB: text(BOLD,l,X2,y,2.15); y+=2.95
    y+=2.2
    for l in USE:
        if l is None: y+=1.3; continue
        assert X2+width(REG,l,2.1)<=W-X+.1,l; text(REG,l,X2,y,2.1); y+=2.95
    text(BOLD,VOL,X2,YB,2.15)
    return list(paths)
pages=[(k,front(n)) for k,n in SCENTS]
D=lambda ps:"".join(o+" ".join(f"{a:.3f},{b:.3f}" for a,b in q) for p in ps for o,q in p)
for k,ps in pages:
    f=HERE/f"odna-storona-{k}.svg"
    f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"><mask id="m"><rect width="{W}" height="{H}" rx="{R}" fill="#fff"/><circle cx="{HOLE[0]}" cy="{HOLE[1]}" r="{HOLE[2]}"/></mask><rect width="{W}" height="{H}" fill="{PAPER}" mask="url(#m)"/><path fill="{INK[0]}" d="{D(ps)}"/></svg>')
    subprocess.run(["node","-e",f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W*20},height:{H*20}}},deviceScaleFactor:2}});
await p.setContent(`<style>body{{margin:0}}svg{{display:block;width:100vw;height:100vh}}</style>`+require('fs').readFileSync('{f}','utf8'));await p.screenshot({{path:'{f.with_suffix(".png")}',omitBackground:true}});await b.close()}})()"""],check=True)
mm=72/25.4; B=2
def draw(c,ps,x0,y0,Hp):       # x0,y0: левый верхний угол бирки, мм
    c.setFillColorCMYK(*INK[1])
    for p in ps:
        o=c.beginPath()
        for op,q in p:
            v=[t for a,b in q for t in((a+x0)*mm,(Hp-y0-b)*mm)]; {"M":o.moveTo,"L":o.lineTo,"C":o.curveTo,"Z":o.close}[op](*v)
        c.drawPath(o,stroke=0,fill=1,fillMode=1)
NX,NY=9 if BEZ else 7,5; MX,MY=(210-NX*W)/2,(297-NY*H)/2
for k,ps in pages:
    c=canvas.Canvas(str(HERE/f"odna-storona-{k}-pechat.pdf"),pagesize=((W+2*B)*mm,(H+2*B)*mm)); c.setTitle(f"Бирочка {W}x{H} мм, односторонняя, {k}")
    c.setTrimBox((B*mm,B*mm,(W+B)*mm,(H+B)*mm)); draw(c,ps,B,B,H+2*B)
    c.setStrokeColor(CMYKColorSep(0,1,0,0,spotName="CutContour")); c.setLineWidth(.25); c.setStrokeOverprint(True)
    c.roundRect(B*mm,B*mm,W*mm,H*mm,R*mm); c.circle((HOLE[0]+B)*mm,(H+B-HOLE[1])*mm,HOLE[2]*mm); c.save()
    # лист А4 для своего принтера: 35 шт., резать по серым линиям, прокалывать по крестику
    c=canvas.Canvas(str(HERE/f"odna-storona-{k}-a4.pdf"),pagesize=(210*mm,297*mm)); c.setTitle(f"Бирочки {W}x{H} мм, {k}, {NX*NY} шт. на А4")
    c.setStrokeColorCMYK(0,0,0,.3); c.setLineWidth(.3); L=lambda a,b,d,e:c.line(a*mm,(297-b)*mm,d*mm,(297-e)*mm)
    for i in range(NX+1): L(MX+i*W,MY,MX+i*W,MY+NY*H)
    for j in range(NY+1): L(MX,MY+j*H,MX+NX*W,MY+j*H)
    for i in range(NX):
        for j in range(NY):
            x,y=MX+i*W,MY+j*H; draw(c,ps,x,y,297); a,b=x+HOLE[0],y+HOLE[1]; L(a-.7,b,a+.7,b); L(a,b-.7,a,b+.7)
    c.save()
# ---------- примерка ----------
if len(sys.argv)>1:
    ph=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB"); q=2; OX,OY=240,1080
    big=ph.crop((OX,OY,1720,2040)); big=big.resize((big.width*q,big.height*q),Image.LANCZOS).convert("RGBA"); ppm=6.6*q
    def pt(P): return [((x-OX)*q,(y-OY)*q) for x,y in P]
    def twine(P,w=4.6):
        P=np.array(pt(P)); t=np.linspace(0,1,400); n=len(P)-1; C=sum(math.comb(n,i)*((1-t)**(n-i)*t**i)[:,None]*P[i] for i in range(n+1))
        sd=Image.new("L",big.size); ImageDraw.Draw(sd).line([(x+3*q,y+4*q) for x,y in C],fill=115,width=int(w*q)); big.paste((20,10,5),(0,0),sd.filter(ImageFilter.GaussianBlur(2*q)))
        d=ImageDraw.Draw(big); r=w*q/2
        for x,y in C: d.ellipse((x-r,y-r,x+r,y+r),fill=(156,126,90))
        A=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]
        for s in np.arange(0,A[-1],w*q*.62):
            i=min(np.searchsorted(A,s),398); dx,dy=(C[i+1]-C[i])/(np.hypot(*(C[i+1]-C[i]))+1e-9); x,y=C[i]; u=r*.85
            d.line([(x-dx*u+dy*u,y-dy*u-dx*u),(x+dx*u-dy*u,y+dy*u+dx*u)],fill=(212,184,143),width=max(1,int(r*.55)))
    def hang(png,hole,ang,neck,side):
        tag=Image.open(HERE/png).convert("RGBA").resize((round(W*ppm),round(H*ppm)),Image.LANCZOS); a=np.asarray(tag).astype(float); yy=np.linspace(0,1,tag.height)[:,None,None]
        a[...,:3]*=(.96-.06*yy)*np.array([1,.985,.955]); tag=Image.fromarray(a.clip(0,255).astype("uint8"))
        n=int(H*ppm*1.1); L=Image.new("RGBA",(2*n,2*n)); L.paste(tag,(round(n-HOLE[0]*ppm),round(n-HOLE[1]*ppm))); L=L.rotate(ang,Image.BICUBIC)
        hx,hy=pt([hole])[0]; pos=(round(hx-n),round(hy-n)); al=L.getchannel("A")
        for off,bl,o in((10,10,.45),(3,3,.35)):
            s=Image.new("L",big.size); s.paste(al,(pos[0]+int(off*q*.6),pos[1]+off*q)); big.paste((18,10,6),(0,0),s.filter(ImageFilter.GaussianBlur(bl*q)).point(lambda v:int(v*o)))
        (x0,y0),(x1,y1)=neck; e=neck[1] if side>0 else neck[0]
        ly=Image.new("RGBA",big.size); ly.paste(L,pos); big.alpha_composite(ly)
        twine([(x0,y0),((x0+x1)/2,(y0+y1)/2+9),(x1,y1)]); m=(e[0]+hole[0])/2
        twine([e,(m,e[1]+8),(hole[0]-side*6,hole[1]-34),hole]); twine([e,(m-side*8,e[1]+30),(hole[0]-side*22,hole[1]-14),hole]); twine([(e[0]-2,e[1]-5),(e[0]+2,e[1]+5)],8)
    A,Z=(SCENTS[0][0],)*2 if BEZ or MESTO else ("lavanda","pihta")
    hang(f"odna-storona-{A}.png",(1437 if BEZ else 1467,1462),9,((1192,1370),(1322,1383)),1)
    hang(f"odna-storona-{Z}.png",(487 if BEZ else 452,1462),-8,((590,1379),(722,1379)),-1)
    big.convert("RGB").save(HERE/(f"odna-storona-{SCENTS[0][0]}-primerka.jpg" if BEZ or MESTO else "odna-storona-primerka.jpg"),quality=94,subsampling=0)
