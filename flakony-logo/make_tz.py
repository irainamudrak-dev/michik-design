"""ТЗ на нанесение логотипа, А4. python3 make_tz.py (после make_print.py)"""
import pathlib, re, subprocess
HERE=pathlib.Path(__file__).parent
# название, количество, цвет корпуса, цвет контура, белый логотип?
ITEMS=[("Белый",21,"#F6F5F3","#CFCDC9",0),("Бежевый",19,"#F2E3BC","#D9C797",0),("Розовый",20,"#F3CFCD","#DDB1AF",0),("Бордовый",19,"#9E2A40","#741B2D",1),("Чёрный",21,"#1B1A1C","#38363A",1)]
INK="#33253F"; D="#B5475A"
P=re.search(r' d="([^"]+)"',(HERE/"logo-flakon-temniy.svg").read_text())[1]
tot=sum(i[1] for i in ITEMS); dark=sum(i[1] for i in ITEMS if not i[4]); white=tot-dark
g=[]
for k,(n,q,m,s,w) in enumerate(ITEMS):
    x=22+k*36; y=30
    g.append(f'<circle cx="{x}" cy="{y-14.4}" r="16" fill="{m}" stroke="{s}" stroke-width=".3"/><path d="M{x-11},{y}h22l3,3v77l-3,3h-22l-3,-3v-77z" fill="{m}" stroke="{s}" stroke-width=".3"/><path d="M{x-11},{y+3}v77M{x+11},{y+3}v77" stroke="{s}" stroke-width=".3"/><path transform="translate({x-8.5},{y+29.7})" fill="{"#fff" if w else INK}" d="{P}"/>')
def T(x,y,t,a="middle"): g.append(f'<text x="{x}" y="{y}" font-size="4.6" font-weight="500" fill="{D}" text-anchor="{a}">{t}</text>')
g.append(f'<path d="M4,30v83M2.8,30h2.4M2.8,113h2.4M8,117h28M8,115.8v2.4M36,115.8v2.4M22,30.3v28.2M20.8,58.5h2.4M13.5,77.5h17M13.5,76.3v2.4M30.5,76.3v2.4" stroke="{D}" stroke-width=".25" fill="none"/>')
g.append(f'<text transform="translate(1.6,71.5) rotate(-90)" font-size="4.6" font-weight="500" fill="{D}" text-anchor="middle">83 мм</text>'); T(22,122,"28 мм"); T(23,46,"30","start"); T(22,82.5,"17 мм")
rows="".join(f'<tr><td><i style="background:{m};border-color:{s}"></i>{n}</td><td class="n">{q}</td><td>{"белый" if w else "тёмно-фиолетовый"}</td><td>стр. {2 if w else 1}</td></tr>' for n,q,m,s,w in ITEMS)
html=f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:O;src:url(file://{HERE.parent}/etiketka-pihta-lenta/Onest.ttf);font-weight:100 900}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box}}body{{margin:0;width:210mm;height:296.5mm;padding:14mm 16mm 0;font:400 9.6pt/1.42 O;color:#2A2230}}
h1{{font-size:18pt;line-height:1.15;margin:0 0 1.5mm;font-weight:650;color:{INK}}}.s{{margin:0 0 5mm}}
h2{{font-size:11pt;margin:4.6mm 0 1.4mm;font-weight:650;color:{INK}}}p{{margin:0}}
table{{border-collapse:collapse;width:100%}}td,th{{padding:1.15mm 2mm 1.15mm 0;border-bottom:.2mm solid #D9D3DC;text-align:left;vertical-align:top}}th{{font-weight:600}}
.n{{text-align:right;padding-right:9mm;width:28mm;font-variant-numeric:tabular-nums}}tr.t td{{font-weight:650;border:0}}i{{display:inline-block;width:3.4mm;height:3.4mm;border-radius:50%;border:.25mm solid;margin-right:2.2mm;vertical-align:-.5mm}}
.g{{display:grid;grid-template-columns:86mm 1fr;gap:8mm;align-items:start}}svg{{width:100%;display:block}}
dl{{display:grid;grid-template-columns:39mm 1fr;gap:.9mm 3mm;margin:0}}dt{{font-weight:600}}dd{{margin:0}}ol{{margin:0;padding-left:5mm}}li{{margin-bottom:.7mm}}
.f{{display:grid;grid-template-columns:1fr 1fr;gap:5mm 10mm;margin-top:6mm}}.f div{{border-bottom:.2mm solid #2A2230;padding-bottom:1mm;height:7mm}}
</style><h1>ТЗ на нанесение логотипа «Мичик» на флаконы</h1><p class="s">Тираж {tot} шт., одна сторона, один цвет на флакон.</p>
<div class="g"><svg viewBox="-3 -3 187 128" font-family="O">{"".join(g)}</svg>
<dl><dt>Корпус</dt><dd>28 × 83 мм, квадратный, со скошенными рёбрами</dd><dt>Плоская часть грани</dt><dd>около 22 мм</dd><dt>Поверхность</dt><dd>глянцевая, окрашенная</dd><dt>Логотип</dt><dd>17 × 13,6 мм</dd><dt>Положение</dt><dd>по центру грани, 30 мм от верха корпуса до верха знака</dd></dl></div>
<h2>Количество и цвет логотипа</h2><table><tr><th>Флакон</th><th class="n">Штук</th><th>Логотип</th><th>Файл для печати</th></tr>{rows}<tr class="t"><td>Всего</td><td class="n">{tot}</td><td colspan="2">{dark} шт. с тёмным логотипом, {white} шт. с белым</td></tr></table>
<h2>Требования к нанесению</h2><ol><li>Способ: УФ-печать или шелкография, по согласованию с заказчиком.</li><li>Тёмный логотип: CMYK 75/80/35/45. Белый логотип: плотные белила, цвет флакона не просвечивает.</li><li>Логотип не заходит на скошенные рёбра. Пропорции и форму не менять. Допуск по положению ±1 мм.</li><li>На крышку-шар ничего не наносить.</li><li>Краска держится при трении пальцем и протирании влажной салфеткой.</li></ol>
<h2>Порядок работы</h2><ol><li>Исполнитель проверяет размеры на реальном флаконе: в ТЗ они сняты с точностью 1–2 мм.</li><li>До тиража делает две пробы: тёмный логотип на светлом флаконе и белый на тёмном. Тираж запускается после согласования проб.</li><li>Запасных флаконов нет. Условия на случай брака согласовать до начала работы.</li><li>Готовые флаконы упаковать по одному, чтобы не поцарапать.</li></ol>
<h2>Файлы</h2><p>logo-flakon-pechat.pdf: вектор 1:1, стр. 1 тёмный логотип, стр. 2 белила (плашка White, на экране серая).<br>maket-flakony-a4.pdf: вид всех цветов в натуральную величину.</p>
<div class="f"><div>Срок сдачи:</div><div>Контакт заказчика:</div></div>'''
t=HERE/"_t.html"; t.write_text(html)
subprocess.run(["node","-e",f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{t}');await p.evaluate(()=>document.fonts.ready);await p.pdf({{path:'{HERE}/tz-flakony.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"""],check=True); t.unlink()
