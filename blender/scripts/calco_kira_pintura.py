import os, sys; R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,R+'/blender/scripts'); sys.dont_write_bytecode=True
import calco_lamina as c
c.pintura(R+'/salida/fichas/kira-lamina.png', R+'/recursos/laminas/kira_pintura.png', [(495,1000,.16),(470,1300,.16),(480,1200,.14),(520,1500,.16),(520,950,.14),(440,1560,.14),(330,1000,.1),(230,1150,.12),(700,1050,.12),(262,745,.12)], recorta=[[(320,1395),(357,1395),(357,1430),(354,1445),(351,1468),(344,1500),(344,1532),(351,1556),(355,1560),(355,1619),(375,1625),(431,1624),(432,1672),(320,1672)],[(450,1400),(408,1400),(411,1440),(421,1462),(421,1518),(416,1530),(424,1572),(433,1605),(433,1622),(560,1640),(560,1400)],[(690,1604),(720,1604),(719,1562),(724,1572),(730,1595),(733,1608),(760,1611),(822,1609),(830,1672),(690,1672)],[(355,856),(372,858),(371,880),(370,900),(372,940),(355,940)]])
# el contorno de la cabeza trae luz del fondo: se recorta un poco por dentro, y la oreja no tiñe el pelo
import bpy,numpy as np
q=R+'/recursos/laminas/kira_pintura.png'; im=bpy.data.images.load(q); w,h=im.size; X=np.array(im.pixels[:],np.float32).reshape(h,w,4)[::-1].copy(); al=X[:840,:,3].copy(); ox,oy=np.meshgrid(np.arange(w)/2,np.arange(840)/2); al[(ox>416)&(ox<436.5)&(oy>301)&(oy<347)]=0
C=X[:840,:,:3]; al[(C.min(-1)>.70)&(C.max(-1)-C.min(-1)<.15)&((oy<330)|((oy<415)&(ox>498)))]=0; al[(C.min(-1)>.42)&(C.max(-1)-C.min(-1)<.30)&(oy>400)&(oy<455)&(ox<480)]=0; al[(C.mean(-1)>.40)&(C.min(-1)>.26)&(C.min(-1)>.60*C.max(-1))&(oy>280)&(oy<326)&(ox>450)&((ox<492)|((ox>519)&(ox<530)&(oy>293)))]=0; al[(C.min(-1)>.24)&(oy>326)&(oy<368)&(((ox>445)&(ox<463))|((ox>524)&(ox<540)))]=0; al[(C.min(-1)>.46)&(oy>380)&(oy<500)&(ox<640)&~((ox>474)&(ox<502)&(oy<432))]=0      # brillos blancos de los hombros: ya los pone la luz      # frente entre los mechones      # fondo encerrado entre trenza y cabeza
al[(C.min(-1)>.42)&(ox>434)&(ox<452)&(oy>335)&(oy<425)]=0      # piel y fondo que asoman por dentro del mechón
n=al.copy()
for _ in range(6): m=n.copy(); m[1:]=np.minimum(m[1:],n[:-1]); m[:-1]=np.minimum(m[:-1],n[1:]); m[:,1:]=np.minimum(m[:,1:],n[:,:-1]); m[:,:-1]=np.minimum(m[:,:-1],n[:,1:]); n=m
k=np.clip((424-oy)/10,0,1); X[:840,:,3]=al*(1-k)+n*k
# reflejos claros del peto: pintados en otra postura parecen bultos
def borra(a,n):
    for _ in range(n): c=np.pad(a,[(1,1),(1,1)]+[(0,0)]*(a.ndim-2),'edge'); a=(c[1:-1,1:-1]+c[:-2,1:-1]+c[2:,1:-1]+c[1:-1,:-2]+c[1:-1,2:])/5
    return a
qx,qy=np.meshgrid(np.arange(w)/2,np.arange(840,1160)/2); D=X[840:1160,:,:3]; cae=lambda v,a,b,m: np.clip((v-a)/m,0,1)*np.clip((b-v)/m,0,1)
f=np.clip((D[...,1:].max(-1)-.20)/.22,0,1)*np.clip((D[...,0]-.36)/.14,0,1)*cae(qx,440,618,14)*cae(qy,448,575,14); f=borra(f,3); D[...,1:]*=(1-.66*f)[...,None]; D[...,0]*=1-.18*f
m=borra(cae(qx,466,522,7)*cae(qy,492,521,7),4)[...,None]; D[:]=D*(1-m)+borra(D.copy(),160)*m
im.alpha_mode='CHANNEL_PACKED'; s=bpy.data.images.new('s',w,h,alpha=True); s.alpha_mode='CHANNEL_PACKED'; s.pixels=X[::-1].ravel(); s.filepath_raw=q; s.file_format='PNG'; s.save()
