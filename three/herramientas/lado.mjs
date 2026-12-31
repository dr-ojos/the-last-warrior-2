// Pone vistas pequeñas de una lámina junto a las del modelo, a la misma altura, y una sobre otra.
//   node herramientas/lado.mjs <lamina> <salida.png> <alto> x,y,ancho,alto=<vista.png> ...
import s from 'sharp'
const [,,foto,out,alto,...r]=process.argv, H=+alto, p=[]; let X=0
const cabe=async b=>{const {data,info}=await s(b).trim({threshold:22}).resize({height:H}).png().toBuffer({resolveWithObject:true});return {b:data,w:info.width}}
for(const q of r){const [caja,mod]=q.split('='),[left,top,width,height]=caja.split(',').map(Number)
const A=await cabe(await s(foto).extract({left,top,width,height}).flatten({background:'#fff'}).png().toBuffer()),B=await cabe(await s(mod).flatten({background:'#eeecec'}).png().toBuffer()),W=Math.max(A.w,B.w)
p.push({input:A.b,left:X,top:0},{input:B.b,left:X+A.w+20,top:0}); const M=await s(B.b).ensureAlpha(.5).png().toBuffer(); const o=X+A.w+B.w+40; p.push({input:A.b,left:o+Math.round((W-A.w)/2),top:0},{input:M,left:o+Math.round((W-B.w)/2),top:0}); X=o+W+40}
await s({create:{width:X,height:H,channels:3,background:'#fff'}}).composite(p).png().toFile(out)
