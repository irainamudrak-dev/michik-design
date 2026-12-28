// Новогодняя открытка MICHIK, A6 (105x148 мм), вылет 3 мм. Запуск: node make_card.js (нужен playwright)
// Ёлочные шары в оттенках красного на золотых нитях.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const W=105,H=148,B=3,CX=W/2;
const CREAM='#FBEBDB',GOLD='#E9BE7E';
const mix=(a,b,t)=>'#'+[1,3,5].map(i=>Math.round(parseInt(a.substr(i,2),16)*(1-t)+parseInt(b.substr(i,2),16)*t).toString(16).padStart(2,'0')).join('');
// шар: x, y центра, радиус, цвет, вид (rib — рёбра, band — золотой поясок, plain — гладкий)
let id=0;
function ball(x,y,r,c,kind,top=-B){
  const k='b'+id++, dark=mix(c,'#2A0008',.62), light=mix(c,'#FFE9DC',.5); let d='';
  if(kind==='rib')for(const q of [0,.36,.68,.9])d+=`<ellipse rx="${r*q||.01}" ry="${r}" fill="none" stroke="${mix(c,'#2A0008',.55)}" stroke-width=".22" opacity=".6"/><ellipse cx=".2" rx="${r*q||.01}" ry="${r}" fill="none" stroke="${light}" stroke-width=".16" opacity=".55"/>`;
  if(kind==='band')for(const [o,w] of [[-.17,.2],[0,.75],[.17,.2]])d+=`<path d="M${-r} ${r*(o-.04)}Q0 ${r*(o+.3)} ${r} ${r*(o-.04)}" fill="none" stroke="${GOLD}" stroke-width="${w}"/>`;
  return `<defs><radialGradient id="${k}" cx=".36" cy=".3" r=".78"><stop offset="0" stop-color="${light}"/><stop offset=".28" stop-color="${c}"/><stop offset="1" stop-color="${dark}"/></radialGradient>
  <radialGradient id="${k}s" cx=".36" cy=".3" r=".78"><stop offset=".45" stop-color="#2A0008" stop-opacity="0"/><stop offset="1" stop-color="#2A0008" stop-opacity=".5"/></radialGradient><clipPath id="${k}c"><circle r="${r}"/></clipPath></defs>
  <path d="M${x} ${top}V${y-r-1.9}" stroke="${GOLD}" stroke-width=".17"/>
  <g transform="translate(${x} ${y})" filter="url(#sh)"><circle cy="${-r-1.5}" r=".6" fill="none" stroke="${GOLD}" stroke-width=".25"/><rect x="${-r*.17}" y="${-r-.9}" width="${r*.34}" height="1.5" rx=".25" fill="url(#cap)"/>
  <circle r="${r}" fill="url(#${k})"/><g clip-path="url(#${k}c)">${d}<circle r="${r}" fill="url(#${k}s)"/></g>
  <ellipse cx="${-r*.36}" cy="${-r*.44}" rx="${r*.2}" ry="${r*.12}" transform="rotate(-38 ${-r*.36} ${-r*.44})" fill="#fff" opacity=".5" filter="url(#soft)"/></g>`;
}
const BALLS=[[14,41,6.8,'#F2B297','plain'],[34.5,28,7.4,'#6E0A1A','band'],[52,20,3.6,GOLD,'plain'],[90,39,8.2,'#E4604F','rib'],[5.8,92,3.4,GOLD,'plain'],
  [24,72,11.6,'#D32A30','rib'],[62.5,53,13,'#7A0B1C','rib'],[80,86,10.6,'#F6D9C4','band'],[46,93,8.4,'#DF5247','plain']];
const svg=(body,defs='')=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${-B} ${-B} ${W+2*B} ${H+2*B}"><defs>
<radialGradient id="bg" gradientUnits="userSpaceOnUse" cx="${CX}" cy="58" r="105"><stop offset="0" stop-color="#C81C2A"/><stop offset=".55" stop-color="#A81020"/><stop offset="1" stop-color="#7F0917"/></radialGradient>
<filter id="sh" x="-60%" y="-60%" width="220%" height="220%"><feDropShadow dx=".9" dy="1.8" stdDeviation="1.7" flood-color="#2A0006" flood-opacity=".45"/></filter>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation=".35"/></filter><linearGradient id="cap"><stop offset="0" stop-color="#F6D9A4"/><stop offset="1" stop-color="#B5813F"/></linearGradient>
<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="4" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 .9  0 0 0 0 .85  .9 0 0 0 -.38"/></filter></defs>
${body}</svg>`;
const full=f=>`<rect x="${-B}" y="${-B}" width="${W+2*B}" height="${H+2*B}" ${f}/>`;
const T=(x,y,s,f,t,c,e='')=>`<text x="${x}" y="${y}" font-size="${s}" font-family="${f}" fill="${c}" ${e}>${t}</text>`;
const mid='text-anchor="middle"';
const front={art:full('fill="url(#bg)"')+BALLS.map(a=>ball(...a)).join('')+full('filter="url(#paper)" opacity=".14"'),
 text:T(CX,126.5,12.6,'Spectral','С Новым годом',CREAM,mid)+T(CX+.6,138.6,3.1,'Onest','MICHIK',CREAM,mid+' font-weight="500" letter-spacing="1.2"')};
const row=[[15.2,24,3.2,'#6E0A1A','band'],[24.5,31,4,'#D32A30','rib'],[33.5,19,2.6,GOLD,'plain'],[42,27,3.4,'#F2B297','plain']].map(a=>ball(...a)).join('');
const wish=['Пусть в новом году будет много тёплых','вечеров, любимых людей рядом','и горячего чая в большой чашке.'];
const back={art:full('fill="#FBEBDB"')+row,
 text:wish.map((l,i)=>T(12,52+i*6.8,4.75,'Spectral',l,'#7F0B1B')).join('')+T(12,136,3.1,'Onest','MICHIK','#7F0B1B','font-weight="500" letter-spacing="1.2"')};
const face=(n,f)=>`@font-face{font-family:${n};src:url(data:font/ttf;base64,${fs.readFileSync(path.join(__dirname,'fonts',f)).toString('base64')});font-weight:100 900}`;
const css=face('Spectral','Spectral-Light.ttf')+face('Onest','Onest.ttf')+'*{margin:0}svg{display:block}';
(async()=>{
 const b=await chromium.launch(),out=n=>path.join(__dirname,n),pw=W+2*B,ph=H+2*B;
 const p=await b.newPage({viewport:{width:pw*8,height:ph*8},deviceScaleFactor:3}); // 24 px/мм ≈ 610 dpi
 const show=async h=>{await p.setContent(`<style>${css}svg{width:${pw*8}px}</style>${h}`);await p.evaluate(()=>document.fonts.ready)};
 const pages=[];
 for(const [n,s] of [['1-lico',front],['2-oborot',back]]){
  await show(svg(s.art+s.text)); await p.screenshot({path:out(n+'.png'),clip:{x:B*8,y:B*8,width:W*8,height:H*8}});
  await show(svg(s.art)); const j=(await p.screenshot({type:'jpeg',quality:95})).toString('base64');
  pages.push(`<div>${svg(`<image x="${-B}" y="${-B}" width="${pw}" height="${ph}" href="data:image/jpeg;base64,${j}"/>`+s.text)}</div>`);
 }
 await p.setContent(`<style>${css}@page{size:${pw}mm ${ph}mm;margin:0}div{width:${pw}mm;height:${ph}mm;overflow:hidden;break-after:page}div:last-child{break-after:auto}svg{width:100%;height:100%}</style>${pages.join('')}`);
 await p.evaluate(()=>document.fonts.ready);
 await p.pdf({path:out('otkrytka-pechat.pdf'),preferCSSPageSize:true,printBackground:true});
 await b.close();
})();
