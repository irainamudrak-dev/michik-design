"""Электронные сертификаты MICHIK: «Тот самый дуэт» или на сумму, на основе действующих образцов MICHIK.
python3 make_sertifikat.py [номер] [дата] [сумма]   ->  <номер>.png (2160x2700) и .pdf (A5)
С суммой (например "3 000 ₽") вместо мастер-класса печатается номинал,
с текстом через | (например "Мастер-класс|по объёмной картине") печатаются крупные строки;
строка со звёздочкой в начале ("*по ассоциации друг с другом") идёт курсивом мельче.
Нужны: pikepdf, opencv-python-headless, numpy, node + playwright."""
import base64, pathlib, subprocess, sys, tempfile
import cv2, numpy as np, pikepdf

HERE = pathlib.Path(__file__).resolve().parent
NOMER = sys.argv[1] if len(sys.argv) > 1 else "MCH-2026-342"
DATA = sys.argv[2] if len(sys.argv) > 2 else "25.12.2026"
SUMMA = sys.argv[3].replace(" ", "\u00a0") if len(sys.argv) > 3 else None
STROKI = SUMMA.split("|") if SUMMA and "|" in SUMMA else None
SRC = HERE / "ishodniki"

def face(fam, slug, w, st):
    out = ""
    for sub, rng in (("cyrillic", "U+0400-045F,U+2116"), ("latin", "U+0000-00FF,U+2000-206F"),
                     ("latin-ext", "U+20BD")):
        if not (HERE / f"fonts/{slug}-{sub}-{w}-{st}.woff2").exists(): continue  # знак ₽ нужен только для суммы
        b = base64.b64encode((HERE / f"fonts/{slug}-{sub}-{w}-{st}.woff2").read_bytes()).decode()
        out += (f"@font-face{{font-family:{fam};font-weight:{w};font-style:{st};"
                f"src:url(data:font/woff2;base64,{b});unicode-range:{rng}}}")
    return out

CSS = (face("CG", "cormorant-garamond", 500, "normal") + face("CG", "cormorant-garamond", 400, "italic")
       + face("MS", "montserrat", 500, "normal")
       + "*{margin:0}body{position:relative}p{position:absolute;white-space:nowrap;line-height:1}"
         ".t{font:500 1px/1 CG;color:#5b524a}.i{font:italic 400 1px/1 CG;color:#5b524a}"
         ".s{font:500 1px/1 CG;color:#2e2b28}.m{font:500 1px/1 MS;color:#2e2b28}")

def page(w, h, items, bg=""):
    ps = "".join(f'<p class="{c}" style="top:{y}px;font-size:{s}px;letter-spacing:{ls}em;'
                 + (f"left:{x}px" if al == "l" else f"left:{x}px;transform:translateX(-50%)")
                 + f'">{t}</p>' for c, x, y, s, ls, al, t in items)
    return (f"<meta charset=utf-8><style>@page{{size:{w}px {h}px;margin:0}}{CSS}"
            f"body{{width:{w}px;height:{h}px;{bg}}}</style>{ps}")

tmp = pathlib.Path(tempfile.mkdtemp())

# --- PNG: чистый фон из образца (стираем прежние название, поздравление, номер, дату)
a, b, c = (cv2.imread(str(SRC / f"obrazec-{n}.png")) for n in (330, 308, 328))
ZNAK = int(a[1090, 850, 1])  # цвет водяного знака
def erase(img, y0, y1, x0, x1):
    r = img[y0:y1, x0:x1]
    med = np.dstack([cv2.medianBlur(r[..., c], 91) for c in range(3)])
    # только сам текст: он заметно темнее водяного знака, знак не трогаем
    d = (r[..., 1] < ZNAK - 2).astype("uint8")
    d = cv2.dilate(d, np.ones((7, 7))) > 0
    r[d] = med[d]
bg = a.copy()
bg[1080:1540, 300:1860] = np.maximum(np.maximum(a, b), c)[1080:1540, 300:1860]
erase(bg, 1080, 1540, 300, 1860)
erase(bg, 2195, 2275, 430, 860)
erase(bg, 2195, 2275, 980, 1240)
cv2.imwrite(str(tmp / "bg.png"), bg)
uri = "data:image/png;base64," + base64.b64encode((tmp / "bg.png").read_bytes()).decode()
(tmp / "png.html").write_text(page(2160, 2700, ([("i", 1080, 1185 + 158 * i, 84, 0, "c", t[1:]) if t[0] == "*" else
     ("t", 1080, 1140 + 158 * i, 150, 0, "c", t) for i, t in enumerate(STROKI)] if STROKI else
    [("s", 1080, 1180, 230, 0, "c", SUMMA)] if SUMMA else [
    ("t", 1080, 1145, 176, 0, "c", "«Тот самый дуэт»"),
    ("t", 1080, 1385, 82, 0, "c", "Мастер-класс по свечеварению"),
    ("t", 1080, 1485, 82, 0, "c", "и созданию декора из гипса"),
    ("i", 1080, 1640, 78, 0, "c", "на 1 персону")]) + [
    ("m", 643, 2212, 44, .08, "c", NOMER),
    ("m", 1109, 2212, 40, .02, "c", DATA)], f"background:url({uri})"))

# --- PDF: из образца убираем те же строки, поверх кладём новый векторный текст
pdf = pikepdf.open(SRC / "obrazec-330.pdf")
pg = pdf.pages[0]
drop = {("71.796875", "329"), ("71.796875", "377"), ("575.5", "89"), ("575.5", "129")}
out, blk = [], None
for ins in pikepdf.parse_content_stream(pg):
    op = str(ins.operator)
    if op == "BT": blk = []
    if blk is None: out.append(ins); continue
    blk.append(ins)
    if op == "ET":
        tm = next(i for i in blk if str(i.operator) == "Tm").operands
        if (str(tm[4]), str(tm[5])) not in drop: out += blk
        blk = None
pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
W, H = 793.28, 560
(tmp / "pdf.html").write_text(page(W, H, ([("i", 71.8, 305 + 52 * i, 26, 0, "l", t[1:]) if t[0] == "*" else
     ("t", 71.8, 292 + 52 * i, 46, 0, "l", t) for i, t in enumerate(STROKI)] if STROKI else
    [("s", 71.8, 300, 72, 0, "l", SUMMA)] if SUMMA else [
    ("t", 71.8, 288, 52, 0, "l", "«Тот самый дуэт»"),
    ("t", 71.8, 361, 25, 0, "l", "Мастер-класс по свечеварению"),
    ("t", 71.8, 391, 25, 0, "l", "и созданию декора из гипса"),
    ("i", 71.8, 436, 24, 0, "l", "на 1 персону")]) + [
    ("m", 575.5, 78.2, 12.8, .09, "l", NOMER),
    ("m", 575.5, 119.3, 11.46, .03, "l", DATA)]))
(tmp / "r.js").write_text(f"""const {{chromium}}=require('playwright');(async()=>{{
const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:2160,height:2700}}}});
await p.goto('file://{tmp}/png.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({{path:'{HERE}/{NOMER}.png'}});
await p.goto('file://{tmp}/pdf.html');await p.evaluate(()=>document.fonts.ready);
await p.pdf({{path:'{tmp}/t.pdf',preferCSSPageSize:true}});await b.close()}})()""")
subprocess.run(["node", str(tmp / "r.js")], check=True)
ov = pikepdf.open(tmp / "t.pdf")
assert len(ov.pages) == 1, "текст ушёл на вторую страницу"
pg.add_overlay(ov.pages[0], pikepdf.Rectangle(*[float(v) for v in pg.mediabox]))
pdf.save(HERE / f"{NOMER}.pdf")
