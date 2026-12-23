"""Три концепции наклейки MICHIK «Чайное настроение», 75x75 мм (viewBox 750x750, 10 ед. = 1 мм).
python3 koncepcii.py фото_пакета.jpg"""
import math, random, subprocess, sys, pathlib, base64
H=pathlib.Path(__file__).parent.resolve(); random.seed(4)
def T(x,y,s,f,t,fill,extra=""): return f'<text x="{x}" y="{y}" font-size="{s}" font-family="{f}" fill="{fill}" {extra}>{t}</text>'
S1,S2="«Каждый пакетик — новое настроение.","Каждый вкус — маленькое открытие»."
def label(bg,body,id): return f'<svg id="{id}" class="lab" viewBox="0 0 750 750" xmlns="http://www.w3.org/2000/svg"><rect width="750" height="750" fill="{bg}"/>{body}</svg>'
# ---------- А. пар над чашкой = северное сияние ----------
def A():
    ink,amber="#163A3C","#D27A1E"; o=""
    def curve(t):   # от чашки (t=0) вверх и через всё поле влево
        x=575-60*math.sin(t*5.2)*(1-t)-t**1.25*640+70*math.sin(t*7)*t; y=470-250*t**.55+46*math.sin(t*9.5)*t+30*max(0,t-.8)*5
        return x,y
    n=230
    for i in range(n):
        t=(i/n)**.9; x,y=curve(t); a=t**.7
        h=(14+150*a)*(.62+.38*math.sin(i*.21)*math.cos(i*.057))*min(1,.45+(1-t)*4)+random.uniform(-5,8)
        o+=f'<path d="M{x:.1f} {y:.1f}V{y-h:.1f}" stroke="{ink}" stroke-width="{1.5+.5*math.sin(i*.4):.2f}" stroke-linecap="round" opacity="{1 if t<.93 else max(.0,(1-t)/.07):.2f}"/>'
    # чашка без ручки
    o+=f'<path d="M497 497C500 560 532 594 575 594S650 560 653 497Z" fill="{ink}"/><ellipse cx="575" cy="497" rx="78" ry="17" fill="{ink}"/><ellipse cx="575" cy="497" rx="69" ry="12" fill="{amber}"/><path d="M547 594h56l4 11h-64Z" fill="{ink}"/>'
    o+=T(48,82,30,"Onest","MICHIK",ink,'font-weight="600" letter-spacing="7"')
    o+=T(45,505,74,"SpectralL","Чайное",ink)+T(45,575,74,"SpectralL","настроение",ink)
    o+=T(48,622,25,"Onest","Микс разных вкусов",amber.replace("D27A1E","A85A0C"),'font-weight="500"')
    o+=T(48,674,21.5,"SpectralI",S1,ink)+T(48,701,21.5,"SpectralI",S2,ink)
    return label("#EDF1EC",o+T(702,701,21.5,"Onest","Вес: ___ г",ink,'text-anchor="end"'),"A")
# ---------- Б. десять чашек сверху: десять настроений ----------
def Bb():
    ink="#2A1716"; cols=["#D98518","#9E1B34","#A9B23A","#5B2413","#F0B63C","#79B79A","#C9502B","#E7A9A0","#6E8B3D","#B8691C"]; o=""
    for i,c in enumerate(cols):
        x,y=109+133*(i%5),109+133*(i//5); a=[20,200,75,310,140,255,35,165,290,100][i]
        o+=f'<circle cx="{x}" cy="{y}" r="61" fill="#fff"/><circle cx="{x}" cy="{y}" r="52" fill="{c}"/>'
        p=lambda d,r:(x+r*math.cos(math.radians(a+d)),y+r*math.sin(math.radians(a+d)))
        q=[p(-34,42),p(34,42)]; o+=f'<path d="M{q[0][0]:.1f} {q[0][1]:.1f}A42 42 0 0 1 {q[1][0]:.1f} {q[1][1]:.1f}" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".75"/>'
    o+=T(43,402,94,"Unbounded","Чайное",ink,'font-weight="400" letter-spacing="-2"')+T(43,492,94,"Unbounded","настроение",ink,'font-weight="400" letter-spacing="-2"')
    o+=T(48,548,28,"Onest","Микс разных вкусов",ink,'font-weight="600"')
    o+=T(48,598,23,"Onest",S1,ink)+T(48,628,23,"Onest",S2,ink)
    o+=T(48,701,30,"Onest","MICHIK",ink,'font-weight="700" letter-spacing="7"')+T(702,701,23,"Onest","Вес: ___ г",ink,'text-anchor="end"')
    return label("#DCE6E1",o,"B")
# ---------- В. лировидный узор, завитки которого заканчиваются чайными листьями ----------
def C():
    bg,pale="#7B142C","#F6D9CB"; o=""
    leaf=lambda x,y,r,s=1:f'<g transform="translate({x} {y}) rotate({r}) scale({s})"><path d="M0 0C10 -15 30 -17 46 0C30 17 10 15 0 0Z" fill="{pale}"/><path d="M8 0H34" stroke="{bg}" stroke-width="2.4" stroke-linecap="round"/></g>'
    half=f'<path d="M0 74C-6 40 -52 40 -52 -2C-52 -34 -14 -40 -8 -14C-4 4 -28 8 -29 -6" fill="none" stroke="{pale}" stroke-width="8" stroke-linecap="round"/>'+leaf(-50,14,128,.8)
    motif=half+f'<g transform="scale(-1 1)">{half}</g>'+leaf(0,-24,-90,1.05)+f'<path d="M0 -24V74" stroke="{pale}" stroke-width="5"/>'
    for i in range(5): o+=f'<g transform="translate({119+128*i} 404)">{motif}</g>'
    for i in range(4): o+=f'<path d="M{183+128*i} 447l11 15l-11 15l-11 -15Z" fill="{pale}"/>'
    for y in(318,496): o+=f'<path d="M45 {y}H705" stroke="{pale}" stroke-width="4"/>'
    o+=T(48,82,30,"Onest","MICHIK",pale,'font-weight="600" letter-spacing="7"')+T(702,82,23,"Onest","Вес: ___ г",pale,'text-anchor="end"')
    o+=T(43,180,94,"Yeseva","Чайное",pale)+T(43,266,94,"Yeseva","настроение",pale)
    o+=T(48,562,32,"Onest","Микс разных вкусов",pale,'font-weight="600"')
    o+=T(48,672,24,"Onest",S1,pale)+T(48,703,24,"Onest",S2,pale)
    return label(bg,o,"V")
labs=[("А","Северное чаепитие",A()),("Б","Коллекция настроений",Bb()),("В","Узор дома",C())]
photo="file://"+str(pathlib.Path(sys.argv[1]).resolve())
face=lambda n,f,w="":f'@font-face{{font-family:{n};src:url(fonts/{f});{w}}}'
css=face("SpectralL","Spectral-Light.ttf")+face("SpectralI","Spectral-LightItalic.ttf")+face("Yeseva","YesevaOne.ttf")+face("Unbounded","Unbounded.ttf","font-weight:200 900")+face("Onest","Onest.ttf","font-weight:100 900")+'''
body{margin:0;background:#fff;font-family:Onest;color:#222;width:2100px}.row{display:flex;gap:60px;padding:50px 60px 0}.c{width:620px}h2{font-size:34px;font-weight:600;margin:0 0 22px}
.c>.lab{width:620px;display:block;border-radius:16px}.ph{position:relative;width:620px;height:660px;overflow:hidden;border-radius:16px;margin:30px 0 50px}
.ph .in{position:absolute;width:1500px;height:2000px;transform-origin:0 0;transform:scale(.62) translate(-142px,-640px)}.in img{width:1500px;height:2000px;display:block}
.in .w{position:absolute;left:352px;top:806px;width:585px;height:585px;transform:rotate(-.9deg);border-radius:14px;overflow:hidden;box-shadow:0 3px 9px #0006}.w .lab{width:585px;display:block}
.w:after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,#fff2 0,#fff0 32%,#0001 55%,#fff1 72%,#0002)}'''
html=f'<meta charset="utf-8"><style>{css}</style><div class="row">'+"".join(f'<div class="c"><h2>{k}. {n}</h2>{s}<div class="ph"><div class="in"><img src="{photo}"><div class="w">{s}</div></div></div></div>' for k,n,s in labs)+"</div>"
(H/"_k.html").write_text(html)
js=f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:2100,height:1400}},deviceScaleFactor:1.5}});await p.goto('file://{H}/_k.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{H}/koncepcii.png',fullPage:true}});await b.close()}})()"""
subprocess.run(["node","-e",js],check=True); (H/"_k.html").unlink()
