"""MICHIK, коллекция «Ароматы намерений»: этикетки из config.json.
pip install uharfbuzz fonttools reportlab pypdf pillow numpy;  нужен node + playwright (для PNG)
python3 make_labels.py            всё в папку gotovo/
python3 make_labels.py config-chb.json   чёрно-белая этикетка вкруговую, папка gotovo-chb/
python3 make_labels.py 50 80 out  другой размер в другую папку (проверка)"""
import json, sys, math, base64, io, subprocess, pathlib
import uharfbuzz as hb
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColor, CMYKColorSep
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter
HERE=pathlib.Path(__file__).parent.resolve(); ARG=sys.argv[1:]; CFG=ARG.pop(0) if ARG and ARG[0].endswith(".json") else "config.json"
C=json.loads((HERE/CFG).read_text()); WRAP=C.get("maket")=="vkrug"
W,H,BL=C["shirina_mm"],C["vysota_mm"],C["vylet_mm"]; OUT=HERE/C.get("papka","gotovo")
if len(ARG)>2: W,H,OUT=float(ARG[0]),float(ARG[1]),pathlib.Path(ARG[2]).resolve()
for d in("tipografiya-cmyk",*(()if WRAP else("tipografiya-folga",)),"png-600dpi","ishodniki-svg-tekst","ishodniki-svg-krivye"): (OUT/d).mkdir(parents=True,exist_ok=True)
U=H/40 if WRAP else W/60; MM=72/25.4; M=6; TAG="" if C["razmer_utverzhden"] else "_PREDV-RAZMER"
FOIL={"gold":((16,36,70,8),"GOLD_FOIL"),"gold_dark":((28,55,92,22),"GOLD_FOIL"),"silver":((38,26,30,18),"SILVER_FOIL")}
# ---------- цвет: приблизительный просмотр CMYK на экране ----------
def rgb(c):
    c,m,y,k=[v/100 for v in c]; mix=lambda ink,a:[1-a*(1-v) for v in ink]
    r=[1,1,1]
    for ink,a in(((0,.62,.90),c),((.90,.05,.50),m),((1,.93,.05),y),((.13,.12,.12),k)): r=[p*q for p,q in zip(r,mix(ink,a))]
    return "#%02X%02X%02X"%tuple(round(v*255) for v in r)
def lum(h): v=[int(h[i:i+2],16)/255 for i in(1,3,5)]; v=[a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4 for a in v]; return .2126*v[0]+.7152*v[1]+.0722*v[2]
def contrast(a,b): x,y=sorted((lum(rgb(a)),lum(rgb(b)))); return (y+.05)/(x+.05)
# ---------- шрифты ----------
class Font:
    def __init__(s,file,css,w=None):
        s.f=hb.Font(hb.Face(hb.Blob.from_file_path(str(HERE/"fonts"/file)))); s.css=css; s.w=w or 400
        if w: s.f.set_variations({"wght":w})
TITLE=Font("Forum-Regular.ttf","Forum"); SANS=Font("Ysabeau.ttf","Ysabeau",500); BOLD=Font("Ysabeau.ttf","Ysabeau",700); LOGO=Font("Vollkorn.ttf","Vollkorn",520)
def shape(F,t,tr=0):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(F.f,b,{"lnum":True,"liga":False}); r=list(zip(b.glyph_infos,b.glyph_positions))
    assert all(g.codepoint for g,_ in r),"нет глифа: "+t
    return r
def width(F,t,s,tr=0): return sum(p.x_advance for _,p in shape(F,t))*s/F.f.face.upem+tr*(len(t)-1)
def glyphs(F,t,x,y,s,tr):
    k=s/F.f.face.upem; res=[]
    for g,p in shape(F,t):
        out=[]; m=lambda a,b:(x+a*k,y-b*k); st={"c":(0,0)}; fn=hb.DrawFuncs()
        fn.set_move_to_func(lambda a,b,c:(out.append(("M",[m(a,b)])),st.update(c=(a,b))))
        fn.set_line_to_func(lambda a,b,c:(out.append(("L",[m(a,b)])),st.update(c=(a,b))))
        def q(cx,cy,a,b,c): u,v=st["c"]; out.append(("C",[m(u+2/3*(cx-u),v+2/3*(cy-v)),m(a+2/3*(cx-a),b+2/3*(cy-b)),m(a,b)])); st["c"]=(a,b)
        fn.set_quadratic_to_func(q)
        fn.set_cubic_to_func(lambda a,b,c,d,e,f,_:(out.append(("C",[m(a,b),m(c,d),m(e,f)])),st.update(c=(e,f))))
        fn.set_close_path_func(lambda c:out.append(("Z",[]))); F.f.draw_glyph(g.codepoint,fn)
        if out: res.append(out)
        x+=p.x_advance*k+tr
    return res
# ---------- холст: список слоёв ----------
class Page:
    def __init__(s): s.L=[]; s.box=[]
    def fill(s,p,c,name=""): s.L.append(("fill",p,c,name))
    def stroke(s,p,c,w,name=""): s.L.append(("stroke",p,c,w,name))
    def text(s,F,t,x,y,z,c,tr=0,a="l"):
        w=width(F,t,z,tr); x-={"l":0,"c":w/2,"r":w}[a]; s.L.append(("text",glyphs(F,t,x,y,z,tr),c,(F,t,x,y,z,tr))); s.box.append((t,x,y-z*.75,x+w,y+z*.22,z)); return w
    def photo(s,im,x,y,w,h): s.L.append(("photo",im,x,y,w,h))
def rect(x,y,w,h): return [("M",[(x,y)]),("L",[(x+w,y)]),("L",[(x+w,y+h)]),("L",[(x,y+h)]),("Z",[])]
def circ(x,y,r): k=.5523*r; return [("M",[(x+r,y)]),("C",[(x+r,y+k),(x+k,y+r),(x,y+r)]),("C",[(x-k,y+r),(x-r,y+k),(x-r,y)]),("C",[(x-r,y-k),(x-k,y-r),(x,y-r)]),("C",[(x+k,y-r),(x+r,y-k),(x+r,y)]),("Z",[])]
def poly(*p,close=False): return [("M",[p[0]])]+[("L",[q]) for q in p[1:]]+([("Z",[])] if close else [])
def curve(p0,*c): return [("M",[p0])]+[("C",list(q)) for q in c]
def place(P,ox,oy,k): return [[(o,[(ox+a*k,oy-b*k) for a,b in q]) for o,q in p] for p in P]
def mir(p): return [(o,[(-a,b) for a,b in q]) for o,q in p]
# ---------- узоры: модуль 10x7, ось Y вверх ----------
def motif(n):
    S,F=[],[]
    if n=="heart":
        h=curve((0,.7),[(-1.4,2.2),(-3.7,3),(-3.7,4.7)],[(-3.7,6.3),(-.9,6.5),(-.9,4.8)],[(-.9,3.6),(-2.5,3.6),(-2.4,4.7)]); S+=[h,mir(h)]
        F+=[curve((0,6.5),[(-.65,5.6),(-.5,4.9),(0,4.3)],[(.5,4.9),(.65,5.6),(0,6.5)])]
    if n=="sun":
        F+=[circ(0,3.5,.75)]; S+=[circ(0,3.5,1.45)]
        for i in range(12): a=i*math.pi/6; S+=[poly((1.95*math.cos(a),3.5+1.95*math.sin(a)),((2.95 if i%3==0 else 2.5)*math.cos(a),3.5+(2.95 if i%3==0 else 2.5)*math.sin(a)))]
    if n=="star":
        p=[(0,6.6),(3.1,3.5),(0,.4),(-3.1,3.5)]; q=[("M",[p[0]])]
        for i in range(4): a,b=p[i],p[(i+1)%4]; k=.16; q.append(("C",[(a[0]*k,3.5+(a[1]-3.5)*k),(b[0]*k,3.5+(b[1]-3.5)*k),b]))
        F+=[q+[("Z",[])]]
        for sx in(-1,1):
            for sy in(-1,1): F+=[circ(sx*1.75,3.5+sy*1.75,.24)]
    if n=="rise":
        k=.5523*1.9; S+=[curve((-1.9,.9),[(-1.9,.9+k),(-k,2.8),(0,2.8)],[(k,2.8),(1.9,.9+k),(1.9,.9)]),poly((-3.7,.9),(3.7,.9))]
        for i in range(1,8): a=i*math.pi/8; r=5.6 if i==4 else 4.4 if i%2==0 else 3.7; S+=[poly((2.5*math.cos(a),.9+2.5*math.sin(a)),(r*math.cos(a),.9+r*math.sin(a)))]
    if n=="branch":
        S+=[poly((0,.5),(0,6.3))]; F+=[circ(0,6.45,.3)]
        for y,l in((1.0,3.1),(2.5,2.6),(4.0,1.8)):
            t=curve((0,y),[(-l*.45,y+.25),(-l*.85,y+.9),(-l,y+1.9)]); S+=[t,mir(t)]; F+=[circ(-l,y+1.95,.26),circ(l,y+1.95,.26)]
    if n=="house":
        S+=[poly((-3.2,.8),(.35,6.5)),poly((3.2,.8),(-.35,6.5)),poly((-3.7,.8),(3.7,.8)),poly((-1.95,2.8),(-.75,2.8)),poly((1.95,2.8),(.75,2.8)),poly((-1.33,3.8),(1.33,3.8))]
        S+=[curve((-.75,.8),[(-.75,2.2),(-.6,3.0),(0,3.0)],[(.6,3.0),(.75,2.2),(.75,.8)])]
    return S,F
def band(pg,n,y,foil,N=6):
    """Лента: 6 модулей, стык по середине ромба. Любые два флакона рядом продолжают узор."""
    mw=W/N; k=mw/10; S,F=motif(n); dia=poly((0,2.3),(.75,3.5),(0,4.7),(-.75,3.5),close=True); st,fl=[],[]
    for i in range(-1,N+1): st+=place(S,(i+.5)*mw,y+7*k,k); fl+=place(F,(i+.5)*mw,y+7*k,k)
    for i in range(-1,N+2): fl+=place([dia],i*mw,y+7*k,k)
    pg.stroke(st,foil,(.2 if WRAP else .26)*U,"узор"); pg.fill(fl,foil,"узор")
    return 7*k
# ---------- логотип (перерисован по фото, заменить на фирменный вектор) ----------
def logo(pg,x,y,s,c,tag=True):
    m=[curve((7.1,0),[(7.6,2.2),(8.6,3.6),(8.1,5.6)],[(7.8,7),(7.1,7.6),(6.8,8.4)],[(6.7,5.8),(6.6,2.6),(7.1,0)])+[("Z",[])],
       poly((3.3,8.0),(7.2,11.6),(11.3,7.6),(7.3,13.6),close=True)]
    pg.fill([[(o,[(x+(a-3.3)*s/13.6,y+b*s/13.6) for a,b in q]) for o,q in p] for p in m],c,"логотип")
    lx=x+s*.78; w=pg.text(LOGO,"МИЧИК",lx,y+s*.60,s*.72,c,s*.015)
    if tag: z=s*.24; t="для дома, души и тела"; pg.text(SANS,t,lx,y+s*.95,z*(w/width(SANS,t,z)),c)
def wrap(F,t,z,w):
    L=[""]
    ws=t.replace("— ","—\u00a0").replace(" —","\u00a0—")
    for a in("с","в","а","и"): ws=ws.replace(f" {a} ",f" {a}\u00a0")
    for x in ws.split(" "):
        n=(L[-1]+" "+x).strip()
        if width(F,n,z)<=w: L[-1]=n
        else: L.append(x)
    return L
def balance(F,t,z,w):
    """Каждое предложение с новой строки, внутри предложения строки одной длины."""
    out=[]
    for q in t.replace(". ",".|").split("|"):
        n=len(wrap(F,q,z,w)); k=w
        while k>w*.4 and len(wrap(F,q,z,k-.5))==n: k-=.5
        out+=wrap(F,q,z,k)
    return out
# ---------- лицевая ----------
TS=min(11.6,min((60-2*M)/width(TITLE,a["nazvanie"],1) for a in C["aromaty"]))*U
def front(a):
    pg=Page(); bg,tx=tuple(a["fon"]),tuple(a["tekst"]); foil=FOIL[a["folga"]]; u=U
    pg.fill([rect(-BL,-BL,W+2*BL,H+2*BL)],bg,"фон")
    top=13*u; low=41.6*u; ph=H-top-low
    assert ph>=22*u,"слишком низкая этикетка: фото не помещается"
    logo(pg,M*u,3.6*u,6.6*u,tx)
    for i,t in enumerate(("ТЕКСТИЛЬНЫЙ","СПРЕЙ")): pg.text(BOLD,t,W-M*u,(6.6+i*2.9)*u,2.15*u,tx,.2*u,"r")
    im=Image.open(HERE/"foto"/a["foto"]).convert("L"); x0,y0,x1,y1=a["kadr"]; asp=(W+2*BL)/ph
    cw=min(x1-x0,(y1-y0)*asp); ch=cw/asp; fx,fy=a["fokus"]; cx=min(max(fx-cw/2,x0),x1-cw); cy=min(max(fy-ch/2,y0),y1-ch)
    im=im.crop(tuple(round(v) for v in(cx,cy,cx+cw,cy+ch))); a["dpi"]=round(im.width/((W+2*BL)/25.4)); pg.photo(im,-BL,top,W+2*BL,ph)
    y=top+ph; y+=1.3*u; y+=band(pg,a["motiv"],y,foil)
    b=y+9.6*u; pg.text(TITLE,a["nazvanie"],(M-.3)*u,b,TS,tx)
    b+=4.6*u; pg.text(BOLD,a["podzagolovok"],M*u,b,2.55*u,tx,.24*u); pg.text(BOLD,C["obyom"],W-M*u,b,2.55*u,tx,0,"r")
    b+=3.7*u; pg.text(BOLD,a["opisanie"],M*u,b,2.45*u,tx)
    z=2.45*u; L=balance(SANS,a["pozhelanie"],z,W-2*M*u); assert len(L)<=3,L
    for i,t in enumerate(L): pg.text(SANS,t,M*u,b+(3.9+i*3.1)*u,z,tx)
    return pg
def crop(a,w,h):
    im=Image.open(HERE/"foto"/a["foto"]).convert("L"); x0,y0,x1,y1=a["kadr"]; asp=w/h
    cw=min(x1-x0,(y1-y0)*asp); ch=cw/asp; fx,fy=a["fokus"]; cx=min(max(fx-cw/2,x0),x1-cw); cy=min(max(fy-ch/2,y0),y1-ch)
    im=im.crop(tuple(round(v) for v in(cx,cy,cx+cw,cy+ch))); a["dpi"]=round(im.width/(w/25.4)); return im
def wrap_label(a):
    """Одна этикетка вокруг флакона: слева лицо (70 мм), справа оборот. Стык по краю фото."""
    pg=Page(); u=U; fs=lambda v:max(v*u,1.95)  # не мельче 5,5 pt
    bg,tx=tuple(a["fon"]),tuple(a["tekst"])
    pg.fill([rect(-BL,-BL,W+2*BL,H+2*BL)],bg,"фон")
    ph=32.4*u; pw=33*u; pg.photo(crop(a,pw+BL,ph+BL),-BL,-BL,pw+BL,ph+BL)
    N=max(6,round(W/(6.42*u))); band(pg,a["motiv"],ph+(H-ph-.7*W/N)/2-.3*u,tx,N)
    x=36.5*u; R=70*u if u>=1 else 36.5*u+38.5; w=R-x
    logo(pg,x,3.2*u,5.4*u,tx,False); pg.text(BOLD,C["obyom"],R,7*u,fs(2.1),tx,0,"r")
    pg.text(BOLD,C["produkt"],x,12.6*u,fs(2.1),tx,.2*u)
    s=min(9.4*u,min(w/width(TITLE,b["nazvanie"],1) for b in C["aromaty"])); pg.text(TITLE,a["nazvanie"],x-.2*u,20.6*u,s,tx)
    pg.text(BOLD,a["podzagolovok"],x,24.6*u,fs(2.1),tx,.2*u)
    for i,t in enumerate(balance(SANS,a["opisanie"],fs(1.95),w)): pg.text(SANS,t,x,(28.1+i*2.6)*u,fs(1.95),tx)
    x=76*u if u>=1 else R+5; R=W-5*u; w=R-x
    pg.text(BOLD,"Распылите аромат. Загадайте желание. Впустите новое.",x,5*u,fs(1.95),tx)
    z=max(2.75*u,2.5)
    while len(L:=balance(TITLE,a["pozhelanie"],z,w))>2: z-=.05*u
    for i,t in enumerate(L): pg.text(TITLE,t,x,(8.9+i*3.4)*u,z,tx)
    z=fs(2.2); rows=[]
    for k,t in C["oborot"]:
        kw=width(BOLD,k,z)+.9*u; words=t.split(" "); first=[]
        while words and width(SANS," ".join(first+words[:1]),z)<=w-kw: first.append(words.pop(0))
        rows.append((k,kw," ".join(first))); rows+=[("",0,l) for l in(wrap(SANS," ".join(words),z,w) if words else [])]
    y=30.6*u-(len(rows)-1)*3.3*u; assert y>15*u,"не помещается текст оборота"
    for i,(k,kw,t) in enumerate(rows):
        if k: pg.text(BOLD,k,x,y+i*3.3*u,z,tx)
        pg.text(SANS,t,x+kw,y+i*3.3*u,z,tx)
    return pg
# ---------- оборот ----------
def back():
    pg=Page(); u=U; bg=(4,4,10,0); tx=(60,60,65,70); gold=FOIL["gold_dark"]
    pg.fill([rect(-BL,-BL,W+2*BL,H+2*BL)],bg,"фон"); logo(pg,M*u,3.6*u,6.6*u,tx)
    for i,t in enumerate(("АРОМАТЫ","НАМЕРЕНИЙ")): pg.text(BOLD,t,W-M*u,(6.6+i*2.9)*u,2.15*u,tx,.2*u,"r")
    y=13.6*u; mw=(W-2*M*u+2.2*u)/6; k=mw/10
    for i,a in enumerate(C["aromaty"]):
        S,F=motif(a["motiv"]); pg.stroke(place(S,M*u-1.1*u+(i+.5)*mw,y+7*k,k),gold,.22*u,"узор"); pg.fill(place(F,M*u-1.1*u+(i+.5)*mw,y+7*k,k),gold,"узор")
    y+=12*u; t="Распылите аромат. Загадайте желание. Впустите новое."
    for l in("Распылите аромат. Загадайте","желание. Впустите новое."): pg.text(TITLE,l,(M-.1)*u,y,3.95*u,tx); y+=4.3*u
    y+=.9*u; z=2.1*u; f0=(8,8,18,2); fields=[("Текстильный спрей. Аромат:",0),("Способ применения:",2),("Состав:",3),("Меры предосторожности:",3),("Изготовитель, адрес, контакты:",2)]
    end=H-21.6*u; lines=sum(n for _,n in fields); lh=(end-y-len(fields)*3.1*u)/lines
    for t,n in fields:
        w=pg.text(BOLD,t,M*u,y,z,tx); 
        if n==0: pg.stroke([poly((M*u+w+1*u,y+.3*u),(W-M*u,y+.3*u))],tx,.12*u,"поле")
        y+=3.1*u
        if n: pg.fill([rect(M*u,y-2.3*u,W-2*M*u,n*lh-.6*u)],f0,"поле для заполнения"); pg.text(SANS,"[заполнить]",(M+1)*u,y-.1*u,1.9*u,tx); y+=n*lh
    y=H-21.3*u; bw,bh=25*u,15.5*u; bx=W-M*u-bw
    pg.fill([rect(bx,y,bw,bh)],(0,0,0,0),"штрихкод"); pg.text(SANS,"штрихкод EAN-13",bx+bw/2,y+bh/2+.2*u,1.9*u,tx,0,"c"); pg.text(SANS,"[вставить]",bx+bw/2,y+bh/2+2.8*u,1.9*u,tx,0,"c")
    for i,t in enumerate(("Объём: "+C["obyom"],"Партия: ________","Изготовлен: ________","Годен до: ________","ТУ / ГОСТ: ________","[знаки ЕАС, утилизация]")): pg.text(SANS,t,M*u,y+(1.7+i*2.75)*u,2*u,tx)
    pg.text(SANS,"На фото козочка Харчаана, Сунтарский улус, Якутия",M*u,H-3.1*u,1.95*u,tx)
    return pg
# ---------- вывод ----------
isf=lambda c: isinstance(c[1],str)
hexc=lambda c: rgb(c[0] if isf(c) else c)
d=lambda p:"".join(o+" ".join(f"{a:.3f},{b:.3f}" for a,b in q) for o,q in p)
def svg(pg,live=False,b=BL,guides=False,inner=False):
    o=[] if inner else [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W+2*b}mm" height="{H+2*b}mm" viewBox="{-b} {-b} {W+2*b} {H+2*b}">']
    for l in pg.L:
        if l[0]=="fill": o.append(f'<path id="" data-sloy="{l[3]}" fill="{hexc(l[2])}" d="{"".join(map(d,l[1]))}"/>'.replace('id="" ',''))
        if l[0]=="stroke": o.append(f'<path data-sloy="{l[4]}" fill="none" stroke="{hexc(l[2])}" stroke-width="{l[3]:.3f}" stroke-linecap="round" stroke-linejoin="round" d="{"".join(map(d,l[1]))}"/>')
        if l[0]=="photo":
            f=io.BytesIO(); l[1].save(f,"PNG"); o.append(f'<image data-sloy="фото" x="{l[2]}" y="{l[3]:.3f}" width="{l[4]}" height="{l[5]:.3f}" preserveAspectRatio="none" href="data:image/png;base64,{base64.b64encode(f.getvalue()).decode()}"/>')
        if l[0]=="text":
            F,t,x,y,z,tr=l[3]
            o.append(f'<text x="{x:.3f}" y="{y:.3f}" font-family="{F.css}" font-weight="{F.w}" font-size="{z:.3f}" letter-spacing="{tr:.3f}" fill="{hexc(l[2])}" xml:space="preserve" style="font-variant-numeric:lining-nums">{t}</text>' if live else f'<path data-tekst="{t}" fill="{hexc(l[2])}" d="{"".join(map(d,l[1]))}"/>')
    return "".join(o)+("" if inner else "</svg>")
def pdf(path,title,pg,foil):
    pw,ph=(W+2*BL)*MM,(H+2*BL)*MM; c=canvas.Canvas(str(path),pagesize=(pw,ph)); c._preamble="1 0 0 1 0 0 cm"; c.setTitle(title); c.setTrimBox((BL*MM,BL*MM,pw-BL*MM,ph-BL*MM)); c.setBleedBox((0,0,pw,ph)); c.setLineCap(1); c.setLineJoin(1)
    def col(k): 
        v=[x/100 for x in(k[0] if isf(k) else k)]
        return CMYKColorSep(*v,spotName=k[1],density=1) if isf(k) and foil else CMYKColor(*v)
    X=lambda a,b:((a+BL)*MM,(H+BL-b)*MM)
    for l in pg.L:
        if l[0]=="photo": c.drawImage(ImageReader(l[1]),*X(l[2],l[3]+l[5]),l[4]*MM,l[5]*MM); continue
        fill=l[0]!="stroke"; (c.setFillColor if fill else c.setStrokeColor)(col(l[2]))
        if not fill: c.setLineWidth(l[3]*MM)
        for p in l[1]:
            o=c.beginPath()
            for op,q in p: {"M":o.moveTo,"L":o.lineTo,"C":o.curveTo,"Z":o.close}[op](*[v for a in q for v in X(*a)])
            c.drawPath(o,stroke=not fill,fill=fill,fillMode=1)
    c.save(); w=PdfWriter(clone_from=PdfReader(path)); w.pages[0]["/Resources"].pop("/Font",None); w.compress_identical_objects(remove_unreferenced=True); w.write(path)
SH=HERE/"_shot.js"; SH.write_text("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();for(const j of JSON.parse(process.argv[2])){const p=await b.newPage({viewport:{width:j.w,height:j.h},deviceScaleFactor:j.s});await p.goto('file://'+j.u);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:j.o});await p.close()}await b.close()})()")
jobs=[]
def shot(html,o,w,h,s):
    t=OUT/f"_{len(jobs)}.html"; t.write_text(html); jobs.append(dict(u=str(t),o=str(o),w=round(w),h=round(h),s=s))
pages=[(a["id"],a["nazvanie"],wrap_label(a) if WRAP else front(a),a) for a in C["aromaty"]]+([] if WRAP else [("07-oborot","Оборот",back(),None)])
ok=True
for i,n,pg,a in pages:
    if a: assert set(a["nazvanie"])<=set("АБЕЙИЛОПРСТУХЬЫДҺ")
    for t,x0,y0,x1,y1,z in pg.box:
        if x0<4*U-.01 or x1>W-4*U+.01 or y0<2.4*U or y1>H-2.2*U: print("  ВНЕ БЕЗОПАСНОЙ ЗОНЫ:",n,t); ok=False
    m=min(b[5] for b in pg.box)
    if a: print(f'{n}: контраст текста {contrast(a["fon"],a["tekst"]):.1f}{"" if WRAP else ", фольги %.1f"%contrast(a["fon"],FOIL[a["folga"]][0])}; фото {a["dpi"]} dpi; мин. кегль {m*MM:.1f} pt')
    else: print(f'{n}: мин. кегль {m*MM:.1f} pt')
    pdf(OUT/"tipografiya-cmyk"/f"{i}{TAG}.pdf",f"MICHIK {n} {W}x{H}+{BL} мм CMYK",pg,False)
    if not WRAP: pdf(OUT/"tipografiya-folga"/f"{i}{TAG}.pdf",f"MICHIK {n} {W}x{H}+{BL} мм CMYK+фольга",pg,True)
    (OUT/"ishodniki-svg-krivye"/f"{i}.svg").write_text(svg(pg)); (OUT/"ishodniki-svg-tekst"/f"{i}.svg").write_text(svg(pg,True))
    shot("<style>body{margin:0}svg{display:block;width:100vw;height:100vh}</style>"+svg(pg,b=0),OUT/"png-600dpi"/f"{i}.png",W*10,H*10,60/25.4)
# ---------- общий лист ----------
one=lambda pg,x,y:f'<svg x="{x}" y="{y}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{svg(pg,b=0,inner=True)}</svg>'
if WRAP:
    ink=(0,0,0,100); css="<style>body{margin:0}svg{display:block}body>svg{width:100vw;height:100vh}</style>"
    pw=2*W+44; ph=36+3*(H+9)+7; hd=Page(); logo(hd,17,9,13,ink); hd.text(TITLE,"АРОМАТЫ НАМЕРЕНИЙ",pw-17,17.5,10,ink,.2,"r"); hd.text(SANS,"Парфюм для дома",pw-17,24,4.5,ink,0,"r")
    shot(css+f'<svg viewBox="0 0 {pw} {ph}"><rect width="{pw}" height="{ph}" fill="#C9C9C9"/>'+svg(hd,b=0,inner=True)+"".join(one(p[2],17+(i%2)*(W+10),36+(i//2)*(H+9)) for i,p in enumerate(pages))+"</svg>",OUT/"kollekciya.png",pw*4,ph*4,2.5)
else:
    g=5; pw=6*W+2*24;
    hd=Page(); ink=(60,60,65,70); logo(hd,24,14,15,ink); hd.text(TITLE,"АРОМАТЫ НАМЕРЕНИЙ",pw-24,24.5,13,ink,.2,"r"); hd.text(SANS,"Распылите аромат. Загадайте желание. Впустите новое.",pw-24,32,5,ink,0,"r")
    ph=44+H+14; sheet=f'<svg viewBox="0 0 {pw} {ph}"><rect width="{pw}" height="{ph}" fill="#ECE9E2"/>'+svg(hd,b=0,inner=True)+"".join(one(p[2],24+i*W,44) for i,p in enumerate(pages[:6]))+"</svg>"
    shot("<style>body{margin:0}svg{display:block}body>svg{width:100vw;height:100vh}</style>"+sheet,OUT/"kollekciya.png",pw*4,ph*4,2.5)
    gx=(pw-48-4*W)/3; ph2=20+2*H+16+16
    r2=f'<svg viewBox="0 0 {pw} {ph2}"><rect width="{pw}" height="{ph2}" fill="#ECE9E2"/>'+"".join(one(p[2],24+(i%4)*(W+gx),20+(i//4)*(H+16)) for i,p in enumerate(pages))+"</svg>"
    shot("<style>body{margin:0}svg{display:block}body>svg{width:100vw;height:100vh}</style>"+r2,OUT/"kollekciya-s-oborotom.png",pw*4,ph2*4,2)
subprocess.run(["node",str(SH),json.dumps(jobs)],check=True); SH.unlink()
for j in jobs: pathlib.Path(j["u"]).unlink()
for f in(OUT/"png-600dpi").glob("*.png"): im=Image.open(f).convert("RGB"); im.save(f,dpi=(600,600))
print("ПРОВЕРКА:", "все тексты в безопасной зоне" if ok else "ЕСТЬ ОШИБКИ", "| размер", W,"x",H)
