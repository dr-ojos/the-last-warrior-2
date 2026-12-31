// Compara un modelo con la lámina que calca. Las dos imágenes se llevan antes a 941 píxeles de ancho, la medida de recursos/laminas/<nombre>.json.
//   node herramientas/superpone.mjs <lamina> <modelo> <salida> x,y,ancho,alto ...   -> <salida>0.png, 1...: lámina | modelo | uno sobre otro
//   node herramientas/superpone.mjs --rejilla <imagen> <salida.png> x y ancho alto anchoFinal   -> ampliación con los píxeles numerados, para leer contornos
import s from 'sharp'
if (process.argv[2] === '--rejilla') { process.argv.splice(2, 1)
const [,,i,o,x,y,w,h,W]=process.argv; const k=W/w; let g='';for(let a=Math.ceil(x/20)*20;a<+x+ +w;a+=20)g+=`<path d="M${(a-x)*k} 0V${h*k}" stroke="#f00" stroke-opacity=".28"/><text x="${(a-x)*k+2}" y="12" font-size="12" fill="#f0f">${a}</text>`;for(let a=Math.ceil(y/20)*20;a<+y+ +h;a+=20)g+=`<path d="M0 ${(a-y)*k}H${W}" stroke="#f00" stroke-opacity=".28"/><text x="2" y="${(a-y)*k-2}" font-size="12" fill="#f0f">${a}</text>`;
await s(i).extract({left:+x,top:+y,width:+w,height:+h}).resize(+W,Math.round(h*k),{kernel:'cubic'}).composite([{input:Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${Math.round(h*k)}">${g}</svg>`)}]).png().toFile(o);
} else {
const [,,foto,mod,out,...r]=process.argv; const m=await s(foto).metadata(), W=941,H=Math.round(941*m.height/m.width)
for (const [i,q] of r.entries()){const [x,y,w,h]=q.split(',').map(Number),e={left:x,top:y,width:w,height:h},o=[900,Math.round(900*h/w)]
const A=await s(await s(foto).resize(W,H,{fit:'fill'}).flatten({background:'#fff'}).png().toBuffer()).extract(e).resize(...o,{fit:'fill',kernel:'lanczos3'}).png().toBuffer(),B=await s(await s(mod).resize(W,H,{fit:'fill'}).flatten({background:'#fff'}).png().toBuffer()).extract(e).resize(...o,{fit:'fill',kernel:'lanczos3'}).png().toBuffer()
const M=await s(B).ensureAlpha(.5).png().toBuffer(),C=await s(A).composite([{input:M}]).png().toBuffer()
await s({create:{width:2720,height:o[1],channels:3,background:'#fff'}}).composite([{input:A,left:0,top:0},{input:B,left:910,top:0},{input:C,left:1820,top:0}]).png().toFile(out+i+'.png')}
}
