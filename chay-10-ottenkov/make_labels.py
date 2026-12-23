"""Чай «10 оттенков вкуса»: лицо (прозрачная плёнка + белая подложка) и оборот, 60x60 мм, вылет 2 мм.
pip install uharfbuzz reportlab pypdf pillow
python3 make_labels.py [фото_пакета.jpg]"""
import sys, subprocess, pathlib, uharfbuzz as hb
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColor, CMYKColorSep
from pypdf import PdfReader, PdfWriter
HERE=pathlib.Path(__file__).parent.resolve(); SIZE=60                         # готовый размер наклейки, мм
K=SIZE/75; S,BL,mm=75,2/K,72/25.4*K   # макет построен в сетке 75, вылет всегда 2 мм
# цвет: (экран, CMYK)
CREAM=("#F6F0E3",(.02,.04,.11,0)); INK=("#2F2A24",(.45,.50,.60,.75))
TEN=[("#E6D9B0",(.08,.11,.35,0)),("#D8B49E",(.13,.31,.36,0)),("#BC8579",(.23,.52,.48,.04)),("#8B4848",(.28,.78,.62,.25)),("#A35F3A",(.24,.68,.85,.14)),
     ("#C48F4E",(.20,.45,.79,.04)),("#B6A568",(.29,.30,.69,.03)),("#8B9669",(.46,.28,.68,.06)),("#5E7159",(.60,.36,.65,.22)),("#43392F",(.50,.58,.68,.56))]
def font(f,w=None):
    F=hb.Font(hb.Face(hb.Blob.from_file_path(str(HERE/"fonts"/f))))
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
# ================= ЛИЦО =================
front=[]; white=[]               # front: [(цвет, контуры)], white: контуры подложки
P=33.5; M=6                      # верх плашки, поле
front.append((CREAM,[rect(-BL,P,S+2*BL,S-P+BL)])); white.append(rect(-BL,P+.12,S+2*BL,S-P+BL))
HT=[17.5,21.5,19,24,20.5,25.5,22,26.5,21,18]; step=(S-2*M-5.6)/9
for i,c in enumerate(TEN):
    x=M+2.8+i*step; front.append((c,[leaf(x,P-1.6,HT[i],6.2)])); white.append(leaf(x,P-1.6,HT[i],6.2,.12))
    front.append((CREAM,[rect(x-.09,P-1.6-HT[i]*.72,.18,HT[i]*.60)]))
t=[]
def fit(F,s,w,size): return (w-width(F,s,size))/(len(s)-1)
z=8.5; tr=fit(LIGHT,"10 ОТТЕНКОВ",S-2*M+.9,z)
text(LIGHT,"10 ОТТЕНКОВ",M-.75,47.2,z,tr,to=t); text(LIGHT,"ВКУСА",M-.25,56.8,z,tr,to=t)
text(SANS,"АВТОРСКИЕ КУПАЖИ",M,68.6,2.35,.36,to=t); text(SANS,"10 видов чая",S-M,68.6,2.75,.03,"r",to=t)
front.append((INK,t))
# ================= ЛИЦО ПОЛНОСТЬЮ ПРОЗРАЧНОЕ (без плашки и белил) =================
def clear(leaves):
    L=[]; dy=0 if leaves else -10
    if leaves:
        for i,c in enumerate(TEN):       # прожилка — сквозной просвет: обратный обход контура
            x=M+2.8+i*step; a,b,y0=x-.1,x+.1,P-1.6-HT[i]*.72; y1=y0+HT[i]*.6
            L.append((c,[leaf(x,P-1.6,HT[i],6.2)+[("M",[(a,y0)]),("L",[(a,y1)]),("L",[(b,y1)]),("L",[(b,y0)]),("Z",[])]]))
    t=[]; z=8.5; tr=fit(SERIF,"10 ОТТЕНКОВ",S-2*M+.9,z)
    text(SERIF,"10 ОТТЕНКОВ",M-.75,46+dy,z,tr,to=t); text(SERIF,"ВКУСА",M-.25,55.6+dy,z,tr,to=t)
    text(SANS5,"АВТОРСКИЕ КУПАЖИ",M,68.6+dy,2.45,.36,to=t); text(SANS5,"10 видов чая",S-M,68.6+dy,2.85,.03,"r",to=t)
    L.append((INK,t)); return L
CLEAR={"1-lico-prozrachnoe":clear(True),"1-lico-prozrachnoe-bez-listev":clear(False)}
# ================= ОБОРОТ =================
TXT=["Десять разных характеров, собранных в одной чайной композиции. Ягодная сладость малины и вишни, нежные цветочные оттенки жасмина и розы, свежесть марокканской мяты, фруктовые акценты и лёгкая пряность имбиря. Зелёные чаи и травяные ноты дополняют это необычное сочетание.",
     "Каждая чашка раскрывается по-своему, создавая многогранный вкус, который хочется исследовать снова и снова."]
back=[(CREAM,[rect(-BL,-BL,S+2*BL,S+2*BL)])]
for i,c in enumerate(TEN): back.append((c,[leaf(M+1.1+i*3.1,13.2,HT[i]*.3,2.1)]))
t=[]; y=19.6; z,lead=2.85,3.95
for p in TXT:
    ln=""
    for w in p.split()+[None]:
        if w and width(SERIF,(ln+" "+w).strip(),z)<=S-2*M: ln=(ln+" "+w).strip(); continue
        short=[]                                   # не оставлять «и», «в» в конце строки
        ws=ln.split()
        while w and len(ws[-1])<=2: short.insert(0,ws.pop())
        text(SERIF," ".join(ws),M,y,z,to=t); y+=lead; ln=" ".join(short+([w] if w else []))
    y+=1.7
back.append((INK,t)); print("текст оборота до y=",round(y-lead-1.7,1),"мм; свободно до",S-M)
# ================= ВЫВОД =================
def d(p): return "".join(o+" ".join(f"{a:.3f},{b:.3f}" for a,b in q) for o,q in p)
def svg(layers,b=0): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{(S+2*b)*K:g}mm" height="{(S+2*b)*K:g}mm" viewBox="{-b} {-b} {S+2*b} {S+2*b}">'+"".join(f'<path fill="{c[0]}" d="{"".join(d(p) for p in P)}"/>' for c,P in layers)+"</svg>"
def pdf(name,title,layers,under=None):
    out=HERE/name; W=(S+2*BL)*mm; c=canvas.Canvas(str(out),pagesize=(W,W)); c._preamble="1 0 0 1 0 0 cm"; c.setTitle(title)
    c.setTrimBox((BL*mm,BL*mm,W-BL*mm,W-BL*mm)); c.setBleedBox((0,0,W,W))
    def draw(P):
        for p in P:
            o=c.beginPath()
            for op,q in p: {"M":o.moveTo,"L":o.lineTo,"C":o.curveTo,"Z":o.close}[op](*[k for a,b in q for k in((a+BL)*mm,(S+BL-b)*mm)])
            c.drawPath(o,stroke=0,fill=1,fillMode=1)
    if under:
        c.setFillColor(CMYKColorSep(0,0,0,0,spotName="White",density=1)); draw(under); c.setFillOverprint(True)   # краски поверх белил, без выворотки
    for col,P in layers: c.setFillColor(CMYKColor(*col[1])); draw(P)
    c.save(); w=PdfWriter(clone_from=PdfReader(out)); w.pages[0]["/Resources"].pop("/Font",None); w.compress_identical_objects(remove_unreferenced=True); w.write(out)
pdf("1-lico-pechat.pdf","10 оттенков вкуса, лицо, 60x60 мм, белила = White",front,white)
pdf("1-lico-belila.pdf","10 оттенков вкуса, лицо: форма белил, 100K",[(("#000",(0,0,0,1)),white)])
pdf("2-oborot-pechat.pdf","10 оттенков вкуса, оборот, 60x60 мм",back)
(HERE/"1-lico.svg").write_text(svg(front,BL)); (HERE/"2-oborot.svg").write_text(svg(back,BL))
for n,L in CLEAR.items(): pdf(n+"-pechat.pdf","10 оттенков вкуса, лицо прозрачное, 60x60 мм",L); (HERE/(n+".svg")).write_text(svg(L,BL))
def shot(html,out,w,h,k,transp=False):
    (HERE/"_t.html").write_text(html)
    js=f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{w},height:{h}}},deviceScaleFactor:{k}}});await p.goto('file://{HERE}/_t.html');await p.screenshot({{path:'{HERE}/{out}',omitBackground:{str(transp).lower()}}});await b.close()}})()"""
    subprocess.run(["node","-e",js],check=True); (HERE/"_t.html").unlink()
full="<style>body{margin:0}svg{display:block;width:100vw;height:100vh}</style>"
shot(full+svg(front),"1-lico.png",750,750,2.3622*K,True); shot(full+svg(back),"2-oborot.png",750,750,2.3622*K)
for n,L in CLEAR.items(): shot(full+svg(L),n+".png",750,750,2.3622*K,True)
from PIL import Image, ImageOps
for n in["1-lico.png","2-oborot.png"]+[n+".png" for n in CLEAR]: im=Image.open(HERE/n); im.save(HERE/n,dpi=(600,600)); print(n,im.size,im.mode)
if len(sys.argv)>1:
    ph=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB").resize((2000,1500),Image.LANCZOS).rotate(-90,expand=True); ph.save(HERE/"_p.jpg",quality=95)
    bag=lambda s,x:f'<div class="b" style="left:{x}px"><img src="_p.jpg"><div class="l">{s}<i></i></div></div>'
    css=f"body{{margin:0;background:#ddd}}.b{{position:absolute;top:0;width:1000px;height:1260px;overflow:hidden}}.b img{{position:absolute;left:-112px;top:-400px}}.l{{position:absolute;left:{500-277*K:.0f}px;top:{627-277*K:.0f}px;width:{555*K:.0f}px;height:{555*K:.0f}px;transform:rotate(-.6deg);filter:drop-shadow(0 1px 2px #0004)}}.l svg{{width:100%;height:100%;display:block}}.l i{{position:absolute;inset:0;background:linear-gradient(115deg,#fff2,#fff0 30%,#0001 55%,#fff2 75%,#0001)}}"
    shot(f"<style>{css}</style>"+bag(svg(front),0)+bag(svg(back),1010),"primerka.png",2010,1260,1.5);
    css2=css.replace("filter:drop-shadow(0 1px 2px #0004)","mix-blend-mode:multiply")
    shot(f"<style>{css2}</style>"+"".join(bag(svg(L),x).replace("<i></i>","") for L,x in zip(CLEAR.values(),(0,1010))),"primerka-prozrachnoe.png",2010,1260,1.5); (HERE/"_p.jpg").unlink()
