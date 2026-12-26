"""Листы А4 для домашнего принтера: шесть этикеток на странице, страница на каждый размер.
python3 make_a4.py                 три длины: 135, 141.2, 148 мм
python3 make_a4.py 139 143x38 ...  свои размеры (длина или длинаxвысота, мм; высота до 40)"""
import sys,subprocess,pathlib,tempfile,io
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader,PdfWriter,Transformation
HERE=pathlib.Path(__file__).parent.resolve(); MM=72/25.4; BL=3
sizes=[(float(v.split("x")[0]),float((v.split("x")+["40"])[1])) for v in(sys.argv[1:] or ["135","141.2","148"])]
pdfmetrics.registerFont(TTFont("F",str(HERE/"fonts/Forum-Regular.ttf"))); out=PdfWriter(); n=lambda v:f"{v/10:.2f}".rstrip("0").rstrip(".").replace(".",",")
for W,H in sizes:
    assert H<=40 and W<=190,"не помещается на А4"
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable,str(HERE/"make_labels.py"),"config-chb.json",str(W),str(H),t],check=True,stdout=subprocess.DEVNULL)
        src=[PdfReader(io.BytesIO(f.read_bytes())).pages[0] for f in sorted(pathlib.Path(t,"tipografiya-cmyk").glob("*.pdf"))]
    pg=out.add_blank_page(210*MM,297*MM); x=(210-W)/2; y0=297-13-H; step=H+2*BL; b=io.BytesIO(); c=canvas.Canvas(b,pagesize=(210*MM,297*MM))
    c.setFont("F",9); c.drawString(x*MM,289*MM,f"Этикетка {n(W)} × {n(H)} см. Печатать в масштабе 100 %, без подгонки по странице.")
    for i,s in enumerate(src):
        y=y0-i*step; pg.merge_transformed_page(s,Transformation().translate((x-BL)*MM,(y-BL)*MM))
        c.setStrokeGray(.6); c.setLineWidth(.3); c.setDash(2,2); c.rect(x*MM,y*MM,W*MM,H*MM); c.setDash()
    yb=y0-5*step-8; c.setStrokeGray(0); c.setLineWidth(.6); c.line(x*MM,yb*MM,(x+100)*MM,yb*MM)
    for k in range(0,101,10): c.line((x+k)*MM,yb*MM,(x+k)*MM,(yb+(2.5 if k%50==0 else 1.5))*MM)
    c.drawString((x+102)*MM,yb*MM,"ровно 10 см по линейке"); c.save(); pg.merge_page(PdfReader(b).pages[0])
out.compress_identical_objects(); o=HERE/"gotovo-chb"/"pechat-A4.pdf"; out.write(o); print(o,len(out.pages),"стр.")
