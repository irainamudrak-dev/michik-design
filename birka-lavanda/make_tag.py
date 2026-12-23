"""Бирка на верёвке 35x65 мм, двусторонняя (вылет 2 мм): PDF CMYK в кривых, SVG, PNG, примерка.
pip install fonttools uharfbuzz potracer reportlab pillow numpy
python3 make_tag.py [фото_флакона.jpg]"""
import math, sys, subprocess, pathlib
import numpy as np, uharfbuzz as hb, potrace
from PIL import Image, ImageOps, ImageFilter, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColorSep
HERE=pathlib.Path(__file__).parent
# ---------- ТЕКСТ, который можно менять ----------
NAME="ЛАВАНДА"; KIND="текстильный спрей"; VOL="50 мл"
HEAD="Как пользоваться"
STEPS=[["Встряхивайте","флакон 15 секунд."],["Распылите на бельё,","одежду, мебель,","обувь, шторы."]]
COMP=["Состав: аромамасло,","эмульгатор, вода."]
# ---------- размеры и цвета: (экран, CMYK) ----------
W,H,BL=35,65,2; HOLE=(W/2,6,2)      # центр и радиус отверстия, мм
C={"cream":("#F8F2E7",(.02,.04,.10,0)),"ink":("#33253F",(.75,.80,.35,.45)),"green":("#23513F",(.80,.35,.70,.45)),
   "coral":("#E9967F",(.04,.50,.45,0)),"sage":("#A9B27C",(.35,.18,.60,.05)),"blue":("#B7D0D6",(.30,.08,.13,0)),
   "sand":("#F0DDA0",(.05,.11,.43,0)),"lilac":("#B3A5CE",(.32,.37,0,0))}
def font(f,w=None):
    F=hb.Font(hb.Face(hb.Blob.from_file_path(str(HERE/f))))
    if w: F.set_variations({"wght":w})
    return F
TITLE=font("TenorSans.ttf"); REG=font("Onest.ttf",450); BOLD=font("Onest.ttf",650)
page=[]                                   # [(цвет, путь)], мм, y вниз
def shape(F,t):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(F,b); return list(zip(b.glyph_infos,b.glyph_positions))
def width(F,t,s,tr=0): return sum(p.x_advance for _,p in shape(F,t))*s/F.face.upem+tr*(len(t)-1)
def text(F,t,x,y,s,col="ink",tr=0,align="l"):
    k=s/F.face.upem; x-={"l":0,"c":width(F,t,s,tr)/2}[align]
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
        if out: page.append((col,out))
        x+=p.x_advance*k+tr
def poly(col,pts): page.append((col,[("M",[tuple(pts[0])])]+[("L",[tuple(p)]) for p in pts[1:]]+[("Z",[])]))
def rect(col,x,y,w,h): poly(col,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
def ell(col,x,y,a,b=None,rot=0):
    b=b or a; c=.5523; R=lambda u,v:(x+u*math.cos(rot)-v*math.sin(rot),y+u*math.sin(rot)+v*math.cos(rot))
    page.append((col,[("M",[R(a,0)]),("C",[R(a,c*b),R(c*a,b),R(0,b)]),("C",[R(-c*a,b),R(-a,c*b),R(-a,0)]),
      ("C",[R(-a,-c*b),R(-c*a,-b),R(0,-b)]),("C",[R(c*a,-b),R(a,-c*b),R(a,0)]),("Z",[])]))
# ---------- логотип из растра в кривые ----------
A=Image.open(HERE/"logo-michik-beliy.png").getchannel("A")
def trace(box):
    im=A.crop(box); im=im.crop(im.point(lambda v:255*(v>20)).getbbox()); im=im.resize((im.width*3,im.height*3),Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
    r=[]
    for c in potrace.Bitmap(np.asarray(im)<=127).trace(turdsize=30,alphamax=1.15,opttolerance=.6):
        P=lambda p:(p.x/im.width,p.y/im.width); r.append(("M",[P(c.start_point)]))
        for s in c.segments: r+= [("L",[P(s.c)]),("L",[P(s.end_point)])] if s.is_corner else [("C",[P(s.c1),P(s.c2),P(s.end_point)])]
        r.append(("Z",[]))
    return r,im.height/im.width
LOGO,LR=trace((0,0,A.width,A.height)); MARK,MR=trace((0,0,240,A.height))
def put(col,src,x,y,w): page.append((col,[(o,[(x+a*w,y+b*w) for a,b in p]) for o,p in src]))
# ---------- мотивы с этикетки: клетка T, центр (x,y) ----------
def star(col,x,y,r):
    poly(col,[(x+(r if i%2==0 else r*.62)*math.sin(i*math.pi/8),y-(r if i%2==0 else r*.62)*math.cos(i*math.pi/8)) for i in range(16)])
def rhombs(col,x,y,r):
    for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1)):
        a,b=x+i*r*.68,y+j*r*.68; q=r*.32; poly(col,[(a,b-q),(a+q,b),(a,b+q),(a-q,b)])
def candle(col,bg,x,y,r):
    w=r*.56; t=y-r*.22
    rect(col,x-w,t,2*w,r*1.02); ell(col,x,t+r*1.02,w,r*.2); ell(col,x,t,w,r*.2); ell(bg,x,t,w*.8,r*.12)
    rect(col,x-r*.045,t-r*.3,r*.09,r*.34)
    page.append((col,[("M",[(x,y-r)]),("C",[(x+r*.1,y-r*.8),(x+r*.2,y-r*.72),(x+r*.14,y-r*.56)]),("C",[(x+r*.08,y-r*.46),(x-r*.08,y-r*.46),(x-r*.14,y-r*.56)]),("C",[(x-r*.2,y-r*.72),(x-r*.1,y-r*.8),(x,y-r)]),("Z",[])]))
def choron(col,x,y,r):
    m=lambda a,b:(x+a*r,y+b*r)
    page.append((col,[("M",[m(-.42,-.95)]),("C",[m(-.2,-.87),m(.2,-.87),m(.42,-.95)]),("C",[m(.36,-.6),m(.62,-.4),m(.58,0)]),("C",[m(.55,.32),m(.3,.44),m(0,.44)]),("C",[m(-.3,.44),m(-.55,.32),m(-.58,0)]),("C",[m(-.62,-.4),m(-.36,-.6),m(-.42,-.95)]),("Z",[])]))
    for a,b in((-.3,-.5),(0,0),(.3,.5)): poly(col,[m(a-.1,.36),m(a+.1,.36),m(b+.07,.95),m(b-.07,.95)])
def stripes(col,x,y,r):
    for i,d in((-1,-.12),(0,0),(1,.12)): rect(col,x+i*r*.52-r*.15,y-r*.8+d*r,r*.3,r*1.6)
def sprig(col,stem,x,y,r):
    rect(stem,x-r*.05,y-r*.5,r*.1,r*1.45)
    for s in(-1,1): ell(stem,x+s*r*.24,y+r*.62,r*.3,r*.075,-s*.75)
    ell(col,x,y-r*.86,r*.12,r*.19)
    for i in range(4):
        for s in(-1,1): ell(col,x+s*r*(.2+.03*i),y-r*(.62-.25*i),r*.2,r*.115,-s*.6)
def tile(i,j,kind,bg,fg,y0):
    T=W/4; x,y=i*T,y0+j*T
    l=BL if i==0 else 0; r=BL if i==3 else 0; b=BL if y+T>H-.01 else 0
    rect(bg,x-l,y,T+l+r+(0 if i==3 else .02),T+b); cx,cy,R=x+T/2,y+T/2,T*.33
    if kind=="star": star(fg,cx,cy,R*1.08)
    if kind=="rhombs": rhombs(fg,cx,cy,R*1.08)
    if kind=="candle": candle(fg,bg,cx,cy+.15,R)
    if kind=="choron": choron(fg,cx,cy,R)
    if kind=="stripes": stripes(fg,cx,cy,R)
    if kind=="sprig": sprig(fg,"green",cx,cy,R*1.1)
    if kind=="mark": w=R*1.6; put(fg,MARK,cx-w/2,cy-w*MR/2,w)
def ground(): rect("cream",-BL,-BL,W+2*BL,H+2*BL)
T=W/4
# ---------- лицо ----------
ground()
lw=20.5; put("ink",LOGO,(W-lw)/2,12.2,lw)
nw=28; tr=.35; s=(nw-tr*(len(NAME)-1))/width(TITLE,NAME,1); text(TITLE,NAME,W/2,31.6,s,"green",tr,"c")
text(REG,KIND,W/2,37.0,2.75,align="c"); text(REG,VOL,W/2,41.4,2.75,align="c")
for i,(k,b,f) in enumerate([("sprig","cream","lilac"),("rhombs","coral","cream"),("candle","blue","ink"),("star","sage","cream")]): tile(i,0,k,b,f,H-2*T)
for i,(k,b,f) in enumerate([("choron","sand","green"),("mark","ink","cream"),("sprig","lilac","ink"),("stripes","coral","ink")]): tile(i,1,k,b,f,H-2*T)
front=page
# ---------- оборот ----------
page=[]; ground(); x0=3.5
text(BOLD,HEAD,x0,15.0,3.05,"green")
y=22
for n,ls in enumerate(STEPS,1):
    text(TITLE,str(n),x0,y+.35,4.6,"coral")
    for l in ls: text(REG,l,x0+3.9,y,2.45); y+=3.6
    y+=2.1
rect("ink",x0,y-2.7,W-2*x0,.12); y+=1.3
for l in COMP: text(REG,l,x0,y,2.45); y+=3.6
for i,(k,b,f) in enumerate([("star","sage","cream"),("sprig","lilac","ink"),("rhombs","coral","cream"),("candle","blue","ink")]): tile(i,0,k,b,f,H-T)
back=page
# ---------- вывод ----------
d=lambda p:"".join(o+" ".join(f"{a:.3f},{b:.3f}" for a,b in q) for o,q in p)
def svg(pg,hole):
    m=f'<mask id="m"><rect width="{W}" height="{H}" fill="#fff"/><circle cx="{HOLE[0]}" cy="{HOLE[1]}" r="{HOLE[2]}" fill="#000"/></mask>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">{m}<g mask="url(#m)">'+"".join(f'<path fill="{C[c][0]}" d="{d(p)}"/>' for c,p in pg)+"</g></svg>"
mm=72/25.4; c=canvas.Canvas(str(HERE/"birka-lavanda-pechat.pdf"),pagesize=((W+2*BL)*mm,(H+2*BL)*mm)); c.setTitle("Бирка «Лаванда», 35x65 мм, вылет 2 мм")
for pg in(front,back):
    c.setTrimBox((BL*mm,BL*mm,(W+BL)*mm,(H+BL)*mm))
    for col,p in pg:
        c.setFillColorCMYK(*C[col][1]); o=c.beginPath()
        for op,q in p:
            v=[k for a,b in q for k in((a+BL)*mm,(H+BL-b)*mm)]; {"M":o.moveTo,"L":o.lineTo,"C":o.curveTo,"Z":o.close}[op](*v)
        c.drawPath(o,stroke=0,fill=1,fillMode=1)
    c.setStrokeColor(CMYKColorSep(0,1,0,0,spotName="CutContour")); c.setLineWidth(.25); c.setStrokeOverprint(True)
    c.circle((HOLE[0]+BL)*mm,(H+BL-HOLE[1])*mm,HOLE[2]*mm); c.showPage()
c.save()
for n,pg in(("lico",front),("oborot",back)):
    f=HERE/f"birka-lavanda-{n}.svg"; f.write_text(svg(pg,1))
    subprocess.run(["node","-e",f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W*10},height:{H*10}}},deviceScaleFactor:4}});
await p.setContent(`<style>body{{margin:0}}svg{{display:block;width:100vw;height:100vh}}</style>`+require('fs').readFileSync('{f}','utf8'));await p.screenshot({{path:'{f.with_suffix(".png")}',omitBackground:true}});await b.close()}})()"""],check=True)
    im=Image.open(f.with_suffix(".png")); im.save(f.with_suffix(".png"),dpi=(1016,1016))
# ---------- примерка ----------
if len(sys.argv)>1:
    ph=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB"); k=ph.width/1500; SS=2; q=k*SS
    big=ph.resize((ph.width*SS,ph.height*SS),Image.LANCZOS).convert("RGBA")
    ppm=9.4*q; tag=Image.open(HERE/"birka-lavanda-lico.png").convert("RGBA").resize((round(W*ppm),round(H*ppm)),Image.LANCZOS)
    a=np.asarray(tag).astype(float); yy,xx=np.mgrid[0:tag.height,0:tag.width]
    sh=.90-.07*xx/tag.width-.06*yy/tag.height; a[...,:3]*=sh[...,None]*np.array([1,.985,.95]); tag=Image.fromarray(a.clip(0,255).astype("uint8"))
    ang=11; hx,hy=930*q,1130*q                        # отверстие на фото
    pad=int(H*ppm*1.1); L=Image.new("RGBA",(2*pad,2*pad)); L.paste(tag,(round(pad-HOLE[0]*ppm),round(pad-HOLE[1]*ppm)))
    L=L.rotate(ang,Image.BICUBIC); pos=(round(hx-pad),round(hy-pad))
    al=L.getchannel("A")
    for off,bl,o in((14,16,.42),(4,4,.35)):
        s=Image.new("L",big.size); s.paste(al,(pos[0]+int(off*q*.6),pos[1]+int(off*q))); s=s.filter(ImageFilter.GaussianBlur(bl*q)).point(lambda v:int(v*o)); big.paste((18,10,6),(0,0),s)
    def twine(pts,w=6.5):
        P=np.array(pts,float)*q; t=np.linspace(0,1,500); n=len(P)-1
        B=sum(math.comb(n,i)*((1-t)**(n-i)*t**i)[:,None]*P[i] for i in range(n+1))
        sd=Image.new("L",big.size); ImageDraw.Draw(sd).line([(x+3*q,y+5*q) for x,y in B],fill=120,width=int(w*q)); big.paste((15,8,4),(0,0),sd.filter(ImageFilter.GaussianBlur(3*q)))
        D=ImageDraw.Draw(big); R=w*q/2
        for (x,y) in B: D.ellipse((x-R,y-R,x+R,y+R),fill=(150,120,84))
        L_=np.r_[0,np.cumsum(np.hypot(*np.diff(B,axis=0).T))]
        for s in np.arange(0,L_[-1],w*q*.62):
            i=min(np.searchsorted(L_,s),498); dx,dy=(B[i+1]-B[i])/(np.hypot(*(B[i+1]-B[i]))+1e-9); x,y=B[i]; u=R*.85
            D.line([(x-dx*u+dy*u,y-dy*u-dx*u),(x+dx*u-dy*u,y+dy*u+dx*u)],fill=(205,176,134),width=max(1,int(R*.55)))
    twine([(868,1042),(905,1085),(934,1105),(hx/q,hy/q)])                      # нить за биркой
    big.alpha_composite(L,pos)
    twine([(630,1003),(655,1024),(740,1030),(806,1008)]); twine([(630,1011),(660,1033),(745,1038),(806,1012)])   # петля на горлышке
    twine([(806,1010),(860,1035),(905,1075),(hx/q,hy/q)])
    twine([(800,1004),(812,1012),(806,1020)],10)
    big.convert("RGB").resize(ph.size,Image.LANCZOS).save(HERE/"primerka.jpg",quality=94,subsampling=0)
