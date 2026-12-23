"""Чай «10 оттенков вкуса», наклейки 80x60 мм, вылет 2 мм. Лицо: одна белая краска на прозрачной плёнке. Оборот: непрозрачный.
python3 make_80x60.py [фото_полного_пакета.jpg]"""
import sys, subprocess, pathlib, uharfbuzz as hb, numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColor, CMYKColorSep
from pypdf import PdfReader, PdfWriter
from PIL import Image, ImageOps, ImageDraw, ImageFilter
HERE=pathlib.Path(__file__).parent.resolve(); W,H,BL,M,mm=80,60,2,8,72/25.4
WHITE=("#FFFFFF",CMYKColorSep(.25,0,0,.30,spotName="White",density=1))   # на экране PDF белила показаны серо-голубым
CREAM=("#F6F0E3",(.02,.04,.11,0)); INK=("#2F2A24",(.45,.50,.60,.75))
TEN=[("#E6D9B0",(.08,.11,.35,0)),("#D8B49E",(.13,.31,.36,0)),("#BC8579",(.23,.52,.48,.04)),("#8B4848",(.28,.78,.62,.25)),("#A35F3A",(.24,.68,.85,.14)),
     ("#C48F4E",(.20,.45,.79,.04)),("#B6A568",(.29,.30,.69,.03)),("#8B9669",(.46,.28,.68,.06)),("#5E7159",(.60,.36,.65,.22)),("#43392F",(.50,.58,.68,.56))]
def font(f,w=None):
    F=hb.Font(hb.Face(hb.Blob.from_file_path(str(HERE.parent/"fonts"/f))))
    if w: F.set_variations({"wght":w})
    return F
LIGHT,SERIF,SANS=font("Spectral-Light.ttf"),font("Spectral-Regular.ttf"),font("Onest.ttf",400)
SANS5=font("Onest.ttf",500)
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
        if out: to.append(out)
        x+=p.x_advance*k+tr

def rect(x,y,w,h): return [("M",[(x,y)]),("L",[(x+w,y)]),("L",[(x+w,y+h)]),("L",[(x,y+h)]),("Z",[])]
def leaf(x,base,h,w,ch=0):
    """Стоячий лист: ch — поджатие белой подложки, мм."""
    t=base-h+ch*2.2; b=base-ch*2.2; r=w/2-ch; H=b-t
    return [("M",[(x,b)]),("C",[(x-r*1.02,b-H*.16),(x-r*1.55,t+H*.42),(x,t)]),("C",[(x+r*1.55,t+H*.42),(x+r*1.02,b-H*.16),(x,b)]),("Z",[])]
SEMI=font("Onest.ttf",600)
def rev(p):
    """Обход контура в обратную сторону (для сквозного просвета)."""
    pts=[p[0][1][0]]; seg=[]
    for op,q in p[1:-1]: seg.append((op,[pts[-1]]+q)); pts.append(q[-1])
    return [("M",[pts[-1]])]+[(op,q[::-1][1:]) for op,q in seg[::-1]]+[("Z",[])]
def fit(F,s,w,size): return (w-width(F,s,size))/(len(s)-1)
HT=[12.5,15.5,13.5,17.5,14.5,18.5,16,19,15,13]
# ---------- лицо ----------
t=[]; base=26.6; step=(W-2*M-5.8)/9
for i,h in enumerate(HT):
    x=M+2.9+i*step; t.append(leaf(x,base,h,5.9)+rev(leaf(x,base,h,5.9,.34))); t.append(rect(x-.13,base-h*.66,.26,h*.66-1.4))
z=8.3; tr=fit(SERIF,"10 ОТТЕНКОВ",W-2*M+.9,z)
text(SERIF,"10 ОТТЕНКОВ",M-.75,37.2,z,tr,to=t); text(SERIF,"ВКУСА",M-.25,46,z,tr,to=t)
text(SEMI,"АВТОРСКИЕ КУПАЖИ",M,54.2,2.55,.34,to=t); text(SEMI,"10 видов чая",W-M,54.2,2.9,.03,"r",to=t)
front=[(WHITE,t)]
# ---------- оборот ----------
TXT=["Десять разных характеров, собранных в одной чайной композиции. Ягодная сладость малины и вишни, нежные цветочные оттенки жасмина и розы, свежесть марокканской мяты, фруктовые акценты и лёгкая пряность имбиря. Зелёные чаи и травяные ноты дополняют это необычное сочетание.",
     "Каждая чашка раскрывается по-своему, создавая многогранный вкус, который хочется исследовать снова и снова."]
back=[(CREAM,[rect(-BL,-BL,W+2*BL,H+2*BL)])]
MB=6
for i,c in enumerate(TEN): back.append((c,[leaf(MB+.9+i*2.6,10.4,HT[i]*.29,1.75)]))
t=[]; y=15.6; z,lead=2.6,3.55
for p in TXT:
    ln=""
    for w in p.split()+[None]:
        if w and width(SERIF,(ln+" "+w).strip(),z)<=W-2*MB: ln=(ln+" "+w).strip(); continue
        short=[]; ws=ln.split()
        while w and len(ws[-1])<=2: short.insert(0,ws.pop())
        text(SERIF," ".join(ws),MB,y,z,to=t); y+=lead; ln=" ".join(short+([w] if w else []))
    y+=1.4
back.append((INK,t)); print("текст оборота до",round(y-lead-1.4,1),"из",H,"мм")
# ---------- вывод ----------
def d(p): return "".join(o+" ".join(f"{a:.3f},{b:.3f}" for a,b in q) for o,q in p)
def svg(L,b=0): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W+2*b}mm" height="{H+2*b}mm" viewBox="{-b} {-b} {W+2*b} {H+2*b}">'+"".join(f'<path fill="{c[0]}" d="{"".join(d(p) for p in P)}"/>' for c,P in L)+"</svg>"
def pdf(name,title,L):
    out=HERE/name; pw,ph=(W+2*BL)*mm,(H+2*BL)*mm; c=canvas.Canvas(str(out),pagesize=(pw,ph)); c._preamble="1 0 0 1 0 0 cm"; c.setTitle(title)
    c.setTrimBox((BL*mm,BL*mm,pw-BL*mm,ph-BL*mm)); c.setBleedBox((0,0,pw,ph))
    for col,P in L:
        c.setFillColor(col[1] if hasattr(col[1],"spotName") else CMYKColor(*col[1]))
        for p in P:
            o=c.beginPath()
            for op,q in p: {"M":o.moveTo,"L":o.lineTo,"C":o.curveTo,"Z":o.close}[op](*[k for a,b in q for k in((a+BL)*mm,(H+BL-b)*mm)])
            c.drawPath(o,stroke=0,fill=1,fillMode=1)
    c.save(); w=PdfWriter(clone_from=PdfReader(out)); w.pages[0]["/Resources"].pop("/Font",None); w.compress_identical_objects(remove_unreferenced=True); w.write(out)
pdf("lico-80x60-pechat.pdf","10 оттенков вкуса, лицо 80x60 мм, одна краска White",front); pdf("oborot-80x60-pechat.pdf","10 оттенков вкуса, оборот 80x60 мм",back)
for n,L in(("lico-80x60",front),("oborot-80x60",back)):
    (HERE/(n+".svg")).write_text(svg(L,BL)); (HERE/"_t.html").write_text("<style>body{margin:0}svg{display:block;width:100vw;height:100vh}</style>"+svg(L))
    js=f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:800,height:600}},deviceScaleFactor:2.3622}});await p.goto('file://{HERE}/_t.html');await p.screenshot({{path:'{HERE}/{n}.png',omitBackground:true}});await b.close()}})()"""
    subprocess.run(["node","-e",js],check=True); (HERE/"_t.html").unlink(); im=Image.open(HERE/(n+".png")); im.save(HERE/(n+".png"),dpi=(600,600)); print(n,im.size)
# ---------- примерка ----------
if len(sys.argv)>1:
    ph=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB"); k=ph.width/1500; A=np.asarray(ph).astype(float)/255
    quad=[(597,732),(1079,735),(1042,1073),(631,1071)]             # углы наклейки на фото, сетка 1500x2000
    glove=[(500,735),(585,742),(612,760),(632,785),(638,820),(650,850),(658,870),(655,900),(645,920),(632,938),(605,945),(500,945)]
    m=Image.new("L",ph.size); ImageDraw.Draw(m).polygon([(a*k,b*k) for a,b in glove],fill=255); keep=1-np.asarray(m.filter(ImageFilter.GaussianBlur(2*k))).astype(float)/255
    blur=np.asarray(ph.convert("L").filter(ImageFilter.GaussianBlur(45*k))).astype(float)/255
    res=[]
    for n,op in(("lico-80x60",.96),("oborot-80x60",1)):
        im=Image.open(HERE/(n+".png")).convert("RGBA"); w,h=im.size; src=[(0,0),(w,0),(w,h),(0,h)]
        E=[];F_=[]
        for (x,y),(u,v) in zip([(a*k,b*k) for a,b in quad],src): E+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; F_+=[u,v]
        # 3x суперсэмплинг
        co=np.linalg.solve(np.array(E,float),np.array(F_,float)); Q=3; c2=[co[0]/Q,co[1]/Q,co[2],co[3]/Q,co[4]/Q,co[5],co[6]/Q,co[7]/Q]
        L=np.asarray(im.transform((ph.width*Q,ph.height*Q),Image.PERSPECTIVE,c2,Image.BICUBIC).resize(ph.size,Image.BOX)).astype(float)/255
        a=L[...,3]*op*keep; sh=np.clip(.86+.3*blur,0,1.0)
        R=A*(1-a[...,None])+L[...,:3]*sh[...,None]*a[...,None]
        res.append(Image.fromarray((R.clip(0,1)*255).round().astype("uint8")).crop([int(v*k) for v in(400,340,1260,1360)]))
    b=Image.new("RGB",(res[0].width*2+24,res[0].height),"white"); b.paste(res[0],(0,0)); b.paste(res[1],(res[0].width+24,0)); b.save(HERE/"primerka-80x60.png")
