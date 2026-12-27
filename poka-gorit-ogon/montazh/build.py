import html,re
from PIL import Image
OUT='/home/user/michik-design/poka-gorit-ogon/'
Image.open(OUT+'personazh-uot-ichchite.png').convert('RGB').save(OUT+'personazh.jpg',quality=90)
STYLE="Style: high-end auteur 3D animated film, restrained cinematic fairytale, premium fragrance commercial. Tactile materials, realistic fire, soft volumetric light, fine film grain. Palette: deep northern blue, milk white, amber, gold, honey, warm wood. Vertical 9:16, one continuous take."
NEG="Avoid: childish cartoon look, plastic CGI, oversaturation, excessive magic, shaman cliches, drums, feathers, added text or logos, flicker, morphing faces, distorted hands."
ELD="The Elder (match the reference image exactly): a calm, kind, majestic Sakha elder, high cheekbones, hooded amber eyes, weathered bronze skin; straight snow-white hair combed back, no hat; long, narrow, silky white beard whose tip glows honey-gold and dissolves into embers; milk-white flared suede coat, dark sable collar and cuffs, honey scroll embroidery, dark belt with silver plaques; empty hands."
S=[
("Дом в снегах",0,9,"Говорят, давным-давно, когда зимы были длинными, а ночи — бесконечными, у каждого дома был свой хранитель.",1.0,
"Камера плывёт над синим снегом к дому. Светится единственное окно из льда, из трубы летят искры.",
"Winter night in ancient Yakutia. A low Sakha balagan stands alone in a small clearing: sloping walls of upright larch logs plastered with clay, thick snow banked against them, a flat earthen roof under deep snow. One small window made of a clear slab of ice glows honey-gold from the fire inside. A short clay chimney breathes pale smoke and a few orange sparks. Tall snow-laden larches surround it, deep blue sky, faint stars, frost crystals hanging in the still air.",
"The camera starts low over untouched snow behind dark out-of-focus branches, glides slowly forward at knee height, and ends in a medium shot where the glowing ice window sits in the centre of the frame. 35mm lens, smooth dolly, no shake.",
"Snow dust drifts across the ground, smoke leans gently in the wind, the light in the window pulses softly like breathing. One spark rises from the chimney and fades.",
"Cold moonlight from the upper left, one warm light source: the window, casting a long honey reflection on the snow.",""),
("Пробуждение огня",9,17,"Его звали Уот Иччитэ — хозяин огня. Седовласый старец жил в домашнем очаге и берёг семью.",9.4,
"Из живого пламени складываются борода, лицо, взгляд. Старец открывает глаза.",
"Interior of the same balagan at night. An open-fronted Sakha hearth built of clay-plastered poles, its throat narrowing up into a chimney, larch logs burning upright inside. Dark log walls, an earthen floor, soft amber haze.",
"Slow push-in from a medium shot of the hearth to a close-up of the Elder's face, eye level, 50mm lens, very shallow depth of field. The camera settles and holds for the last second.",
"The flames sway, then gradually gather: long tongues of fire straighten into the strands of a silky beard, embers settle into the outline of shoulders, and the Elder takes shape within the fire from the chest up. His lower body remains living flame. He slowly opens his eyes, exhales, and gives the faintest smile. The transformation is quiet and gradual, with no flash or explosion.",
"The fire is the only light source, flickering amber on clay and wood, with deep blue shadows at the edges of the frame. A thin golden rim surrounds his silhouette.",ELD),
("Семья у очага",17,28,"Перед дальней дорогой его просили хранить дом. За едой огонь первым принимал угощение. Люди верили: огонь слышит добрые слова.",17.6,
"Отец одет в дорогу. Он отдаёт огню первый кусочек лепёшки, семья рядом. Старец смотрит на них из пламени.",
"The same balagan interior and the same clay hearth. A Sakha family of four sits close to the fire: a grandmother, a mother, a girl of about six, and a father already dressed for a long winter journey in a plain fur-trimmed coat. Modest everyday clothing in undyed hide, fur and dark cloth; wooden bowls, flat round bread.",
"Begin behind the family's shoulders as dark soft silhouettes, then arc slowly to the right and push toward the hearth, ending on a medium close-up of the Elder with the girl's profile soft in the foreground. 40mm lens.",
"The father calmly places one small piece of bread into the fire and lowers his head in respect. The flame brightens gently in reply. Within the fire the Elder, visible from the chest up, watches the family tenderly and slowly nods. They look at the fire and do not see him. The girl smiles at the flames.",
"Warm firelight models every face softly; blue moonlight enters through the ice window in the background.",ELD),
("Можжевельник",28,35,"А ароматный дым можжевельника сопровождал обряд арчы — очищение дома.",28.6,
"Отдельная глава: старца в кадре нет. Тлеющая ветвь, светлый дым, в нём на миг читается орнамент.",
"A quiet detail scene in the same old wooden house in pale blue morning light. A small bundle of juniper branches with blue-grey berries smoulders on a simple dark clay dish on a wooden table. Frost on the logs, an ice window behind. No people's faces, no fire spirit and no hearth in this shot.",
"Extreme macro, 100mm lens. Begin on needles and berries with a thin glowing ember edge, then rise slowly with the smoke, ending on a soft stream of smoke against the dark log wall.",
"The needles smoulder without open flame. Milky smoke unfurls in slow, silky ribbons. For one moment two ribbons curl into a symmetrical lyre-shaped scroll, echoing a carved Sakha ornament in the wall behind, then dissolve naturally. A few golden dust motes drift through the smoke.",
"Cool soft window light from the left catches the smoke from behind; a warm ember glow lights the needles from below. Calm, clean, contemplative.",""),
("Искра сквозь время",35,44,"Но огонь был чем-то большим. Он был сердцем дома. Прошли века. А мы всё так же ищем тепло, которое объединяет нас.",35.4,
"Искра вылетает из трубы, летит сквозь снегопад, и за ней тайга сменяется огнями города.",
"Night above the snow-covered taiga, with the old balagan's chimney below. As the shot develops, the forest gives way to a modern northern city in winter: apartment buildings with warm windows, frosty mist, falling snow.",
"The camera follows one golden spark from close behind, like a companion in flight: up out of the chimney, forward through dense falling snow, then slowly down toward one warm modern window with frost patterns on the glass. 28mm lens, a single smooth, unbroken flight that slows at the end.",
"The spark rises from the chimney and drifts through the snowfall, trailing a fine honey-gold thread of light. A thick curtain of snow fully covers the frame for a moment; when it clears, the treetops have become city rooftops. The spark slows, hovers before the frosted window, touches the glass and passes through as a soft point of light. The final frame is a warm golden blur.",
"Deep blue moonlit night. The spark is the brightest point and lights nearby snowflakes amber. City windows glow softly, with no neon.",""),
("Свой огонь",44,52,"Может быть, сегодня нам стоит чаще зажигать огонь. Ради тишины. Ради близких. Ради добрых мыслей.",44.4,
"Современный дом. Искра опускается на спичку, женщина зажигает свечу, и её лицо теплеет.",
"A quiet modern home on a winter evening: light oak table, milk-white linen, a large window with blue dusk and falling snow outside. A Sakha woman in her early thirties, dark hair loosely tied, wearing a simple cream wool sweater, sits at the table. In front of her stands the exact candle from the reference photo: a tall, slightly tapered clear glass tumbler filled with creamy white wax, ONE wide flat wooden wick in the centre, small green juniper sprigs lying on the wax around it, a layer of green sprigs in the clear base. Keep its shape and black label print unchanged.",
"Start as a close-up of her hands and a wooden match, then tilt slowly up to her face in a gentle medium close-up, with the candle flame soft in the lower foreground. 65mm lens, slow and smooth.",
"A tiny golden spark drifts in from the window and lands on the match head just as it flares. Her fingers hold the match steadily and bring it to the wide wooden wick; a low broad flame spreads along it and grows calm. She lowers the match, breathes out, closes her eyes for a moment, and then looks at the flame with a quiet smile.",
"Blue dusk from the window on one side, a growing amber glow from the flame on the other. As the candle catches, warm light spreads over her face and the room.",""),
("Настоящая свеча",52,60,"ОЙУУР от MICHIK. Пусть в вашем доме всегда горит свой огонь.",53.0,
"Реальная свеча OIU:R на деревянном столе, логотип и фраза над ней. Огонь спокойно горит до конца.",
"Premium product shot. The exact candle from the reference photo stands on a dark warm wooden surface: a tall, slightly tapered clear glass tumbler filled with creamy white wax, ONE wide flat wooden wick in the centre, small green juniper sprigs lying on the wax around it, a layer of green sprigs in the clear base. Do not change its shape, proportions, label, lettering or single wick. One small juniper sprig lies out of focus beside it. Background: deep northern blue with a softly blurred frosted window. Clean empty space above the candle for titles to be added later.",
"Very slow push-in, no more than five percent in total, eye level with the label, 85mm lens. The candle stays centred and perfectly still.",
"Only the flame and the light move: the flame sways gently and steadies, warm light breathes on the wood, a faint wisp of haze and three or four golden particles drift upward and fade.",
"A soft large key light from the left keeps the label readable, a thin cool blue rim light from behind, and an amber glow from the flame.",""),
]
def prompt(s):
    n,a,b,vo,t,ru,env,cam,mov,lig,el=s
    p=["Setting: "+env]
    if el:p.append(el)
    p+=["Camera: "+cam,"Action: "+mov,"Light: "+lig,STYLE,NEG]
    return "\n\n".join(p)
VOICE="""[softly] [warmly] Говорят, давным-давно, когда зимы были длинными, а ночи — бесконечными, у каждого дома был свой хранитель. [pause]
Его звали Уот Иччитэ… хозяин огня. [short pause] Седовласый старец жил в домашнем очаге и берёг семью. [pause]
Перед дальней дорогой его просили хранить дом. За едой огонь первым принимал угощение. [short pause] Люди верили: огонь слышит добрые слова. [pause]
А ароматный дым можжевельника сопровождал обряд арчы — очищение дома. [pause]
[softly] Но огонь был чем-то большим. Он был сердцем дома. [pause]
Прошли века… А мы всё так же ищем тепло, которое объединяет нас. [pause]
[warmly] Может быть, сегодня нам стоит чаще зажигать огонь. Ради тишины. Ради близких. Ради добрых мыслей. [long pause]
Ойуур от Мичик. [pause] Пусть в вашем доме всегда горит свой огонь."""
MUSIC="Slow cinematic score for a winter fairytale, about 60 BPM, 65 seconds. Begins almost silent: a low warm drone and soft bowed strings. A sparse, original, simple jaw harp texture appears twice, distant and gentle. Felt piano and warm cellos enter as the hearth comes alive. The strings open wider in the middle, then fall away to one held note. Ends on a quiet, resolved warm chord with a long tail. Instrumental only, no vocals, no throat singing, no drums, no imitation of any existing traditional song."
SHEET=ELD.replace(" (match the reference image exactly)","")
e=html.escape
def copy(txt,i,label): return f'<div class="code"><button id="c{i}" data-t="p{i}">Копировать</button><h4>{label}</h4><pre id="p{i}">{e(txt)}</pre></div>'
V='<video controls loop playsinline preload="metadata" poster="kadry/scena-1.jpg" src="scena-1.mp4"></video><p class="small">Готовая сцена: 9 секунд, без звука. Дом вышел слегка округлым, а балаган обычно прямоугольный. Покажите его знатоку.</p>'
sc=''
for i,s in enumerate(S,1):
    p=prompt(s); nw=len(p.split()); syl=len(re.findall('[аеёиоуыэюя]',s[3],re.I)); d=syl/4.6
    if i==7: d+=.8
    end=s[4]+d
    print(i,nw,round(end,1),s[2]); assert end<s[2]+.1 and nw<=300
    note={3:'Кадр длится 11 секунд. Если генератор даёт максимум 8, сделайте два дубля одного промпта: общий план и крупный план старца. Стык поставьте на 22-й секунде.',
          6:'Прикрепите файл svecha-oiur.jpg как референс. Фитиль один, широкий и деревянный. Если этикетка исказится, оставьте в кадре только руки, пламя и лицо, а свечу покажите в седьмой сцене.',
          7:'Сцена уже собрана из вашего фото, видео ниже, в разделе «Финал». Промпт нужен, только если захотите другой вариант.'}.get(i,'')
    sc+=f'''<article id="s{i}"><header><b>{s[1]}–{s[2]} с</b><h3>{i}. {s[0]}</h3></header>
<div class="two"><div><p>{s[5]}</p><blockquote>{s[3]}</blockquote><p class="small">Голос: {s[4]:.1f}–{end:.1f} с</p>{f'<p class="note">{note}</p>' if note else ''}{V if i==1 else ''}</div>
{copy(p,i,'Промпт сцены')}</div></article>'''
bar=''.join(f'<a href="#s{i}" style="flex:{s[2]-s[1]}"><b>{s[2]-s[1]}</b><span>{s[0]}</span></a>' for i,s in enumerate(S,1))
doc=f'''<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Пока горит огонь</title>
<meta name="claude:search" content="Рабочая книга анимационного фильма «Пока горит огонь» для свечи ОЙУУР бренда MICHIK: концепция, персонаж, раскадровка, семь промптов для генерации видео, озвучка, монтаж и финальный кадр. Тёмно-синяя страница с портретом старца, промпты копируются кнопкой. Storyboard, production bible.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Onest:wght@400;600&family=Spectral:wght@300;400&display=swap">
<style>
:root{{color-scheme:dark;--bg:#14243a;--deep:#0d1929;--milk:#f3ecdf;--honey:#e9b562;--wood:#4a3325;--soft:#c3cbd6}}
*{{box-sizing:border-box;min-width:0}}html{{scroll-padding-top:64px}}
body{{margin:0;background:var(--bg);color:var(--milk);font:16px/1.6 Onest,system-ui,sans-serif;overflow-x:clip}}
section,.hero div{{padding:clamp(32px,5vw,64px) max(5vw,16px,calc((100vw - 1180px)/2))}}
.hero{{background:#1d2838}}.hero img{{display:block;width:100%;max-height:72vh;object-fit:cover;object-position:50% 0}}.hero div{{padding-block:28px 40px}}
h1,h2,h3{{font-family:Spectral,Georgia,serif;font-weight:300;line-height:1.1;margin:0;text-wrap:balance}}
h1{{font-size:clamp(36px,6vw,52px)}}h2{{font-size:clamp(28px,4vw,38px);margin-bottom:20px}}h3{{font-size:26px}}h4{{margin:0;font-size:15px}}
p,li{{max-width:68ch}}p{{margin:12px 0}}ul,ol{{padding-left:20px}}li{{margin:8px 0}}a{{color:var(--honey)}}
.deep{{background:var(--deep)}}.wood{{background:var(--wood)}}.small{{font-size:14px;color:var(--soft)}}
nav{{display:flex;gap:4px 22px;overflow-x:auto;background:var(--deep);padding:0 max(5vw,16px,calc((100vw - 1180px)/2))}}nav a{{flex:none;padding:12px 0;text-decoration:none}}
@media(min-width:900px){{nav{{position:sticky;top:0;z-index:2}}}}
.bar{{display:flex;gap:3px;margin:24px 0 8px}}.bar a{{background:var(--honey);color:#1b1408;text-decoration:none;padding:12px 8px;font-size:13px;line-height:1.25}}.bar b{{display:block;font:300 28px Spectral,serif}}
.two{{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:20px 40px;align-items:start}}
article{{padding:36px 0;border-top:1px solid #ffffff2b}}article header{{display:flex;flex-wrap:wrap;gap:4px 20px;align-items:baseline;margin-bottom:8px}}header b{{color:var(--honey);min-width:84px}}
blockquote{{margin:16px 0;font:400 20px/1.45 Spectral,serif}}.note{{background:#ffffff14;padding:12px 14px;font-size:15px}}
.code{{background:var(--deep);padding:14px 16px;margin:4px 0}}.deep .code{{background:#1b2d46}}.code button{{float:right;min-height:44px;padding:0 16px;border:0;background:var(--honey);color:#1b1408;font:600 15px Onest,sans-serif;cursor:pointer}}.code h4{{line-height:44px}}
pre{{clear:both;white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.55 Onest,sans-serif;margin:10px 0 0;max-height:340px;overflow:auto}}
button:focus-visible,a:focus-visible{{outline:3px solid var(--milk);outline-offset:2px}}
.sw{{display:flex;flex-wrap:wrap;margin:20px 0}}.sw span{{flex:1 1 130px;padding:44px 12px 10px;font-size:14px}}
table{{border-collapse:collapse;width:100%}}td,th{{text-align:left;vertical-align:top;padding:10px 14px 10px 0;border-bottom:1px solid #ffffff2b}}th{{color:var(--honey);font-weight:600}}td:first-child{{width:26%}}
video{{display:block;width:100%;max-width:400px;margin:auto}}
@media(max-width:760px){{.two{{grid-template-columns:minmax(0,1fr)}}.bar{{flex-direction:column}}.bar a{{flex:none!important;display:flex;gap:12px;align-items:baseline}}.bar b{{width:36px;font-size:22px}}}}
</style></head><body>
<div class="hero"><img src="personazh.jpg" alt="Уот Иччитэ: портрет и три ракурса в полный рост"><div><h1>Пока горит огонь</h1>
<p>Семь сцен, 60 секунд, вертикальный кадр 9:16. Один старец, один огонь и одна искра, которая пролетает из древнего очага к свече ОЙУУР.</p>
<p><b>Sora закрыта.</b> Сайт и приложение отключены 26 апреля 2026 года, API — 24 сентября (<a href="https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-app-discontinuation">сообщение OpenAI</a>). Промпты ниже подходят для Kling 3, Seedance 2.5 и Veo 3.1. Начните с Kling: он умеет запоминать персонажа по нескольким изображениям.</p></div></div>
<nav aria-label="Разделы"><a href="#idea">Концепция</a><a href="#hero">Старец</a><a href="#scenes">Семь сцен</a><a href="#make">Как собрать</a><a href="#sound">Голос и звук</a><a href="#final">Финал</a><a href="#check">Проверить</a></nav>
<section id="idea"><h2>Огонь меняет форму, но не смысл</h2>
<div class="two"><div><p>Зритель следит за одним светом. Сначала это окно в снегах, потом очаг, искра, спичка и пламя свечи. В каждой сцене есть только один тёплый источник, а вокруг него — северная синева. Поэтому свеча в финале воспринимается как продолжение истории.</p>
<p>Свечу мы не выдаём за древнюю традицию. Между очагом и свечой в фильме проходят века, и голос прямо об этом говорит.</p></div>
<ul><li><b>Сказочность держится на сдержанности.</b> Волшебное происходит один раз за сцену, медленно и без вспышек.</li><li><b>Семья не видит старца.</b> Она чувствует тепло. Старца видит только зритель.</li><li><b>Можжевельник — отдельная глава.</b> Там другое время суток и другой свет, старца и очага в кадре нет. Так два обычая не смешиваются.</li></ul></div>
<div class="sw"><span style="background:#0f2440">Северный синий #0F2440</span><span style="background:#f3ecdf;color:#222">Молочный #F3ECDF</span><span style="background:#c9772b;color:#160c02">Янтарный #C9772B</span><span style="background:#d9a441;color:#160c02">Золотистый #D9A441</span><span style="background:#e9b562;color:#160c02">Медовый #E9B562</span><span style="background:#6b4a33">Тёплое дерево #6B4A33</span></div>
<p>Синий занимает около двух третей кадра в сценах на улице. Золотой — самый яркий, но самый маленький акцент.</p></section>
<section id="hero" class="wood"><h2>Уот Иччитэ</h2><div class="two"><div>
<p>Художественный образ духа-хозяина огня. Он спокоен, говорит взглядом и двигается вдвое медленнее людей.</p>
<ul><li><b>Главная примета:</b> длинная узкая борода, гладкая, как дым. Её кончик светится мёдом и рассыпается искрами.</li><li><b>Лицо:</b> черты саха, высокие скулы, янтарные глаза с отражением пламени, бронзовая кожа, едва заметная улыбка.</li><li><b>Волосы:</b> белые, прямые, зачёсаны назад, до лопаток. Головного убора нет.</li><li><b>Одежда:</b> молочное расклешённое пальто из замши, соболиная опушка, одна полоса медовой вышивки, кожаный пояс с серебряными пластинами.</li><li><b>В огне:</b> виден по грудь, ниже — живое пламя. Очаг он не покидает.</li><li><b>Никогда:</b> посох, бубен, корона, красный цвет, пышная кудрявая борода.</li></ul></div>
{copy(SHEET,8,'Описание старца')}</div>
<p>Картинка наверху страницы — готовый референс: портрет, фас, три четверти, профиль. Загружайте её в каждую сцену со старцем и не меняйте описание ни на слово.</p></section>
<section id="film"><h2>Готовый фильм</h2><video controls playsinline preload="metadata" poster="kadry/film.jpg" src="poka-gorit-ogon-film.mp4"></video><p>60 секунд, 1080×1920, с голосом, музыкой и звуками. Сцены подогнаны под паузы рассказчицы, поэтому их длительность немного отличается от плана ниже.</p></section>
<section id="scenes"><h2>Семь сцен и промпты</h2><div class="bar">{bar}</div><p class="small">Цифры — длительность в секундах. Генерируйте клипы на 1–2 секунды длиннее: запас нужен для переходов.</p>{sc}</section>
<section id="make" class="deep"><h2>Как собрать фильм</h2><div class="two"><div><h3>Генерация</h3><ol>
<li>Создайте в генераторе персонажа из листа старца. В Kling это раздел Elements.</li><li>Для каждой сцены сначала сделайте неподвижный первый кадр 9:16 по тому же промпту. Для сцен 2 и 3 приложите лист старца.</li><li>Сравните шесть кадров рядом. Проверьте бороду, пальто, форму очага, оттенок синего. Исправляйте на этом шаге: картинка намного дешевле видео.</li><li>Оживите кадры в режиме «изображение в видео», по 3–4 дубля на сцену.</li><li>Встроенный звук клипов отключите: у семи дублей он будет разным.</li></ol></div>
<div><h3>Непрерывность</h3><ul><li>Последний кадр сцены 2 возьмите первым референсом очага для сцены 3.</li><li>Дом в сценах 1 и 5 один и тот же: используйте кадр из сцены 1.</li><li>На все клипы положите общую цветокоррекцию: тени в синий, света в медовый, насыщенность минус 10–15%, лёгкое зерно.</li><li>Если лицо старца «поплыло», замените дубль. Монтажом это не спрятать.</li></ul></div></div>
<h3 style="margin-top:28px">Переходы</h3><table><tr><th>Стык</th><th>Что делать</th></tr>
<tr><td>1 → 2,<br>9 с</td><td>Свет окна заполняет кадр и становится пламенем очага. Наплыв 12 кадров.</td></tr>
<tr><td>2 → 3,<br>17 с</td><td>Прямая склейка на моргании старца.</td></tr>
<tr><td>3 → 4,<br>28 с</td><td>Уход в тёмно-синий на 8 кадров. Пауза показывает, что началась другая глава.</td></tr>
<tr><td>4 → 5,<br>35 с</td><td>Белёсый дым можжевельника растворяется в снежной дымке. Наплыв 14 кадров, затем из трубы дома вылетает искра.</td></tr>
<tr><td>5 → 6,<br>44 с</td><td>Золотое размытие искры переходит в вспышку спички. Склейка на звуке чирканья.</td></tr>
<tr><td>6 → 7,<br>52 с</td><td>Совместите пламя по центру обоих кадров. Мягкий наплыв 16 кадров.</td></tr></table></section>
<section id="sound"><h2>Голос и звук</h2><div class="two"><div>
<p>Ваш полный текст при таком спокойном чтении займёт около FULL секунд, поэтому в минуту он не помещается. Для ролика я сократил его примерно на треть. Мысли и порядок сохранены. Полный текст пригодится для длинной версии на сайт или YouTube.</p>
<p>Голос для пробы — <b>Svetlana – Natural &amp; Expressive Voice</b> в ElevenLabs: зрелая рассказчица с бабушкиной теплотой. Модель Eleven v4 понимает пометки в скобках.</p>
<p><b>Для живого диктора:</b> говорите тихо и близко к микрофону, как ребёнку перед сном. Конец фраз опускайте. На названии свечи не усиливайте голос.</p>
<p class="small">Тайминги рассчитаны при темпе 4,6 слога в секунду. После записи голоса подгоните склейки под него, а не наоборот. Проверьте произношение «Уот Иччитэ», «арчы» и «Ойуур» с носителем языка.</p></div>
{copy(VOICE,9,'Текст для озвучки')}</div>
<table><tr><th>Время</th><th>Звук</th></tr><tr><td>0–9 с</td><td>Зимний ветер, скрип деревьев. Музыка едва слышна. К концу издалека проступает треск дров.</td></tr><tr><td>9–17 с</td><td>Ветер исчезает. Огонь близко: треск, низкое мягкое дыхание пламени. Тихий звон, когда старец открывает глаза.</td></tr><tr><td>17–28 с</td><td>Дрова, шорох одежды, стук деревянной миски. Пламя вздыхает, приняв угощение. Вступают виолончели.</td></tr><tr><td>28–35 с</td><td>Почти тишина: тлеют иглы, тонкий воздушный шорох дыма.</td></tr><tr><td>35–44 с</td><td>Полёт: лёгкий звон искры, снег, музыка раскрывается. Перед окном всё стихает.</td></tr><tr><td>44–52 с</td><td>Чирканье спички, фитиль занялся, выдох. Музыка — одна нота.</td></tr><tr><td>52–60 с</td><td>Тихий огонь свечи. На 57-й секунде последний звон, затем только потрескивание.</td></tr></table>
<p><b>Баланс:</b> голос — главный. Под ним музыка тише примерно на 16–20 дБ, эффекты на 12–16 дБ. Звон используйте не больше четырёх раз, иначе он станет назойливым.</p>
{copy(MUSIC,10,'Промпт для музыки')}</section>
<section id="final" class="deep"><h2>Титры и последний кадр</h2><div class="two"><video controls loop playsinline preload="metadata" poster="final-kadr.jpg" src="final-7-svecha.mp4"></video>
<div><table><tr><th>Время</th><th>Надпись</th></tr><tr><td>2,0–5,5 с</td><td>«Пока горит огонь» — в верхней трети, по небу. Появляется за 20 кадров, без анимации букв.</td></tr><tr><td>53,0 с</td><td>Логотип MICHIK, проявление за 18 кадров.</td></tr><tr><td>54,5 с</td><td>«Пусть в вашем доме<br>всегда горит свой огонь» — вместе с голосом.</td></tr><tr><td>57–60 с</td><td>Ничего не меняется. Горит только пламя.</td></tr></table>
<p><b>Сцена готова:</b> 8 секунд, 1080×1920, без звука. Стакан, воск, фитиль и этикетка взяты из вашего фото, я изменил свет и отражения в прозрачной части стекла. Фон создан нейросетью, пламя нарисовано программно. Вторая версия, без титров, лежит в папке проекта.</p><ul><li>Шрифт Spectral Light, 66 px при ширине 1080, цвет #F3ECDF, без тени и обводки.</li><li>Логотип в титре снят с этикетки, поэтому линии чуть неровные. Для чистовой версии нужен исходный файл: SVG, PDF или PNG.</li><li>Низ кадра перекрывает интерфейс Instagram, поэтому все титры стоят над свечой.</li><li>Цену, призыв «купить» и ссылку перенесите в описание поста. В кадре они разрушат сказку.</li><li>Добавьте обычные субтитры: многие смотрят без звука. Одна-две строки над нижней зоной, в финале их уберите.</li></ul>
</div></div></section>
<section id="check"><h2>Что проверить до публикации</h2><ul>
<li><b>Имя духа.</b> В источниках пишут «Хатан Тэм<b>иэ</b>рийэ», в брифе было «Тэмирийэ». При этом исследователи спорят, имя это или эпитет (<a href="https://cyberleninka.ru/article/n/semanticheskiy-analiz-imeni-duha-ognya-v-tekstah-yakutskogo-folklora">статья о семантике имени</a>). Поэтому в фильме звучит только «Уот Иччитэ».</li>
<li><b>Облик.</b> Седобородый старик и «кормление» огня в источниках есть (<a href="https://ru.wikipedia.org/wiki/%D0%AF%D0%BA%D1%83%D1%82%D1%81%D0%BA%D0%B0%D1%8F_%D0%BC%D0%B8%D1%84%D0%BE%D0%BB%D0%BE%D0%B3%D0%B8%D1%8F">обзор якутской мифологии</a>). Искры в бороде, янтарные глаза и молочное пальто — наша художественная фантазия.</li>
<li><b>Арчы и можжевельник.</b> Надёжного источника именно о можжевельнике в обряде арчы у саха я не нашёл: поиск выдавал в основном соседние народы. Сцена опирается на ваш текст. На вашей этикетке тоже упомянут можжевельник (кытыан). Всё равно покажите сцену знатоку традиции.</li>
<li><b>Название.</b> На стакане написано «OIU:R», а в тексте «ОЙУУР». Чтобы зритель узнал свечу в магазине, укажите оба написания в описании поста.</li>
<li><b>Этикетка.</b> По-якутски «свеча» пишется «чүмэчи», через «ү», а на стакане напечатано «чумэчи». Проверьте это перед следующим тиражом. В видео этикетка показана как есть.</li>
<li><b>Орнамент и костюм.</b> Вышивку на листе старца нарисовала нейросеть, местами она похожа на европейский завиток. Попросите мастера по якутскому орнаменту дать настоящий рисунок и замените его в референсе. Сапоги с каблуком тоже неточны, поэтому ноги в кадре не показываем.</li>
<li><b>Ледяное окно.</b> Лёд вместо стекла в зимнем балагане описан в <a href="https://conf.msu.ru/archive/Lomonosov_2015/data/6976/uid82793_report.pdf">докладе МГУ</a>. Это красивая и достоверная деталь первой сцены.</li>
<li><b>Права.</b> Перед рекламой проверьте, что ваши тарифы в сервисах видео, голоса и музыки разрешают коммерческое использование.</li></ul></section>
<script>{{for(const b of document.querySelectorAll('[data-t]'))b.onclick=async()=>{{const p=document.getElementById(b.dataset.t);try{{await navigator.clipboard.writeText(p.textContent);b.textContent='Скопировано'}}catch{{getSelection().selectAllChildren(p);b.textContent='Выделено'}}setTimeout(()=>b.textContent='Копировать',1800)}}}}</script></body></html>'''
full="""Говорят, давным-давно, когда зимы были длинными, а ночи — бесконечными, у каждого дома был свой хранитель. Его звали Уот Иччитэ — хозяин огня. В народных преданиях Саха его представляли седовласым старцем. Он жил в домашнем очаге и был покровителем семьи. Когда человек отправлялся в дальнюю дорогу, он просил огонь хранить его дом. Когда семья собиралась за едой, огонь первым принимал угощение. А когда в доме рождалась новая семья, зажигался новый очаг. Люди верили: огонь слышит добрые слова, принимает благопожелания и связывает человека с миром духов. Для очищения пространства использовали можжевельник — его ароматный дым сопровождал обряд арчы. Но огонь был чем-то большим, чем пламя и дым. Он был сердцем дома. Прошли века. Мы больше не сидим у древних очагов. Но всё так же ищем тепло, которое объединяет нас. И, может быть, сегодня нам стоит чаще зажигать огонь в собственном доме. Не только ради света. Ради тишины. Ради близких. Ради добрых мыслей и пожеланий. ОЙУУР от MICHIK. Пусть в вашем доме всегда горит свой огонь."""
syl=lambda t:len(re.findall('[аеёиоуыэюя]',t,re.I))
fs=syl(full); print('full',fs,fs/4.6,'short',sum(syl(s[3]) for s in S))
doc=doc.replace('FULL',str(round((fs/4.6+12)/5)*5))
open(OUT+'index.html','w').write(doc)
t='\n\n'.join(f'=== СЦЕНА {i}. {s[0]} ({s[2]-s[1]} с) ===\n\n{prompt(s)}' for i,s in enumerate(S,1))
open(OUT+'prompty.txt','w').write(t+'\n\n=== ОЗВУЧКА ===\n\n'+VOICE+'\n\n=== МУЗЫКА ===\n\n'+MUSIC+'\n')
