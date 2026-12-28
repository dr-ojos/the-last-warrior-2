"""La Calzada del Abismo. Regenerar con sh taller.sh senda, sin tocar ocaso."""
import bpy, os, json, random
from math import cos, sin, tau, pi
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(7039)
R = rng.uniform
with open('three/src/combate/senda.json') as f:
    perfil = json.load(f)  # z, centro, cota, semiancho
def perfil_en(z):
    for a,b in zip(perfil,perfil[1:]):
        if z<=b[0]:
            t = (z-a[0])/(b[0]-a[0])
            return tuple(u+(v-u)*t for u,v in zip(a[1:],b[1:]))
    return perfil[-1][1:]

gris=(.27,.255,.284)
cal=(.43,.394,.387)
pizarra=(.118,.103,.137)
oro=(.72,.37,.093)
bronce=(.39,.162,.05)
acero=(.067,.087,.124)
def tono(c,v):
    return tuple(x*v for x in c)
mat=bpy.data.materials.new('Cantera volcánica')
mat.use_nodes=True
n=mat.node_tree
nodo=n.nodes.new('ShaderNodeVertexColor')
nodo.layer_name='Color'
n.links.new(nodo.outputs['Color'],n.nodes.get('Principled BSDF').inputs['Base Color'])
V,F,C=[],[],[]
def fila(pts,c):
    i=len(V)
    for x,y,z in pts:
        V.append((x,-z,y))
        C.extend((*c,1))
    return list(range(i,len(V)))
def une(a,b):
    for j in range(len(a)):
        F.append((a[j-1],a[j],b[j],b[j-1]))
def cuerpo(a,b):
    une(a,b)
    F.extend([a[::-1],b])
def cierra(nombre,centro=(0,0,0)):
    if not V:return
    x,y,z=centro
    m=bpy.data.meshes.new(nombre)
    m.from_pydata([(a-x,b+z,c-y) for a,b,c in V],[],F)
    m.update()
    col=m.color_attributes.new('Color','FLOAT_COLOR','POINT')
    col.data.foreach_set('color',C)
    m.color_attributes.active_color=col
    m.color_attributes.render_color_index=0
    m.materials.append(mat)
    o=bpy.data.objects.new(nombre,m)
    o.location=(x,-z,y)
    bpy.context.collection.objects.link(o)
    V.clear();C.clear();F.clear()
    return o
def bloque(x,y,z,w,h,d,c):
    pts=[(x+i*w/2,z+j*d/2) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]
    cuerpo(fila([(u,y,v) for u,v in pts],tono(c,.51)),fila([(u,y+h,v) for u,v in pts],c))
def relieve(pts,z,d,c):
    cuerpo(fila([(x,y,z-d/2) for x,y in pts],tono(c,.55)),fila([(x,y,z+d/2) for x,y in pts],c))
def torno(x,y,z,filas,n=12,estria=0,rotura=0):
    a=None
    for i,(h,r,c) in enumerate(filas):
        pts=[]
        for j in range(n):
            t=tau*j/n
            q=r*(1-estria*(j%2))
            dh=rotura*(sin(t)*.74+R(-.24,.24)) if i==len(filas)-1 else 0
            pts.append((x+q*cos(t),y+h+dh,z-q*sin(t)))
        b=fila(pts,c)
        if a:une(a,b)
        else:F.append(b[::-1])
        a=b
    F.append(a)
def arco(x,y,z,r,d,c,partido=False):
    for j in range(21):
        if partido and 4<j<14:continue
        a,b=j*pi/21,(j+1)*pi/21
        def p(t,q):return x+q*cos(t),y+q*sin(t)
        h=r+.68+(.31 if j==10 else R(-.05,.04))
        relieve([p(a,r),p(a,h),p(b,h),p(b,r)],z,d+R(-.09,.1),tono(c,R(.59,1.01)))
def columna(x,y,z,h,r,rota=False):
    bloque(x,y,z,2.98*r,.27,2.98*r,pizarra)
    torno(x,y,z,[(.27,r*1.36,gris),(.47,r*1.3,cal),(.55,r,bronce),(.66,r,gris)])
    n=max(1,round(h/1.42))
    paso=(h-.7)/n
    for i in range(n):
        a=.66+i*paso
        q=r*(1-.16*i/n)
        torno(x,y,z,[(a,q*.96,pizarra),(a+.06,q,gris),(a+paso,q,tono(cal,R(.49,.92)))],28,.112,.72 if rota and i==n-1 else 0)
    if not rota:
        torno(x,y,z,[(h-.12,r*.91,oro),(h+.07,r,bronce),(h+.44,r*1.41,cal)])
        bloque(x,y+h+.43,z,r*3.25,.29,r*3.25,gris)

# La losa exterior, el núcleo de mampostería y la cornisa comparten el perfil
# roto. La merma máxima se limita al margen exterior de la zona de juego.
faros=(38,53,68,85,101,117,133,150)
fractura=random.Random(147)
Q=fractura.uniform
apoyos=(*faros,*range(38,162,8),81)
desgaste={}
for s in (-1,1):
    for i in range(15,163):
        grieta=max(0,sin(i*.42+s*2.4)+.45*sin(i*.83+s))
        desgaste[s,i]=Q(-.2,.17)+grieta*.38
def perdida(s,z):
    i=min(161,int(z))
    q=desgaste[s,i]+(desgaste[s,i+1]-desgaste[s,i])*(z-i)
    # Conservar la base de los braseros y contrafuertes.
    apoyo=min(abs(z-v) for v in apoyos)
    q=min(q,-.22+max(0.,apoyo-.56)*1.1)
    return max(-.26,min(.48,q)) * min(1.,max(0.,(z-17)/16))

# Losas trapezoidales. En cada orilla las fracturas atraviesan el canto,
# con esquinas arrancadas y caras de rotura inclinadas hacia el vacío.
for a,b in zip(perfil,perfil[1:]):
    if a[0]<15: continue
    for i in range(a[0],b[0]):
        x,y,w=perfil_en(i)
        n=max(4,round(w*1.44))
        cortes=[-1]+[(j+R(-.19,.19))*2/n-1 for j in range(1,n)]+[1]
        for j in range(n):
            color=tono(gris,R(.52,1.18))
            lado=-1 if j==0 else 1 if j==n-1 else 0
            perfil_losa=[(j,1,0),(j+1,1,0),(j+1,0,0),(j,0,0)]
            if lado and i>=19:
                m=.58 if i<35 else 1.
                t=Q(.26,.74)
                d=fractura.choice([.02,.1,.22,.35])*m
                labio=[(1,Q(.02,.24)*m),(.88,Q(0,.04)),(t+.072,d),
                       (t-.066,d*.51),(.12,Q(-.07,.04)),(0,Q(.01,.25)*m)]
                if lado==1:
                    perfil_losa=[(j,1,0)]+[(n,t,c) for t,c in labio]+[(j,0,0)]
                else:
                    perfil_losa=[(1,1,0),(1,0,0)]+[(0,t,c) for t,c in reversed(labio)]
            def capa(sep,h,c):
                pts=[]
                for k,t,danio in perfil_losa:
                    z=i+t+sep*(1-2*t)
                    cx,cy,an=perfil_en(z)
                    u=cx+cortes[k]*an
                    if k in (0,n):
                        u-=lado*(perdida(lado,z)+danio*(1. if h>-.02 else .69))
                    pts.append((u+(sep if k==j else -sep),cy+h-.28*danio,z))
                return fila(pts,c)
            base=capa(.003,-.31,pizarra)
            medio=capa(.005,-.054 if lado else -.026,tono(color,.57))
            tapa=capa(R(.022,.049),R(-.005,.009),color)
            une(base,medio);une(medio,tapa);F.append(tapa)
        def nucleo(h,retranqueo,c):
            pts=[]
            for s,t in [(-1,1),(1,1),(1,0),(-1,0)]:
                cx,cy,an=perfil_en(i+t)
                u=an-perdida(s,i+t)-retranqueo
                pts.append((cx+s*u,cy+h,i+t))
            return fila(pts,c)
        cuerpo(nucleo(-1.58,.56,pizarra),nucleo(-.078,.28,tono(acero,.25)))
    cierra('calzada')

# Sillares de la orilla: las caras rotas cambian de profundidad, las hiladas
# se desplazan entre sí y se pierden tramos completos de la moldura.
def sillar(s,z,largo,ancho,saliente,h,alto,c):
    giro=Q(-.12,.12)
    inclinacion=Q(-.11,.11)
    puntas=[(0,.16),(0,.87),(.19,1),(.81,1),(1,.77),(1,.18),(.76,0),(.21,0)]
    forma=[(u+Q(-.07,.07),v+Q(-.075,.075),Q(-.09,.07)) for u,v in puntas]
    def nivel(f,escala,color):
        pts=[]
        for u,v,r in forma:
            a=(u-.5)*ancho*escala
            b=(v-.5)*largo*escala
            q=z+b+a*giro
            x,y,w=perfil_en(q)
            k=saliente-ancho*.5+a-b*giro
            pts.append((x+s*(w-perdida(s,q)+k),y+h+f*alto+b*inclinacion+f*r,q))
        return fila(pts if s>0 else pts[::-1],color)
    base=nivel(0,.96,tono(c,.42))
    bisel=nivel(.81,1,tono(c,.71))
    tapa=nivel(1,Q(.71,.93),c)
    une(base,bisel);une(bisel,tapa);F.extend([base[::-1],tapa])
for s in (-1,1):
    for i in range(23,162):
        z=i+.5
        if Q(0,1)<.87:
            sillar(s,z,Q(.89,1.15),.74,Q(-.09,.21),-.91,Q(.54,.78),tono(gris,Q(.43,1.03)))
        if Q(0,1)<.66:
            sillar(s,i,Q(.76,1.23),.86,Q(-.33,.04),Q(-1.86,-1.42),.92,tono(gris,Q(.38,.81)))
        if i<35:continue
        roto=perdida(s,z)
        if roto<.23 and Q(0,1)>.22:
            sillar(s,z,Q(.68,1.14),Q(.43,.69),Q(.01,.29),-.32,Q(.39,.65),tono(cal,Q(.47,.99)))
        if roto<.11 and min(abs(z-v) for v in apoyos)>1 and Q(0,1)<.36:
            sillar(s,z,Q(.6,.94),.58,.12,-.15,Q(.44,.88),tono(gris,Q(.62,1.21)))
cierra('orillas')
# Contrafuertes, arcos de la ruta y balcones en ruinas.
for z in range(38,162,8):
    x,y,w=perfil_en(z)
    for s in (-1,1):
        # Alternar ménsulas truncadas con pilas que se pierden en el vacío.
        if z%16==6:
            bloque(x+s*(w-1.16),y-122,z,2.25,121,3.26,pizarra)
            for h in (9,21,39):
                bloque(x+s*(w-1.16),y-h,z,2.71,.48,3.58,gris)
        else:
            bloque(x+s*(w-1.16),y-w-4,z,2.22,w+3,3.12,pizarra)
            bloque(x+s*(w-1.16),y-w-4.14,z,2.45,.47,3.45,gris)
        bloque(x+s*(w-1.16),y-3,z,2.95,1.77,3.67,gris)
        # La vista desde +X exige mantener baja toda la orilla cercana.
        if s<0 and z in (46,70,110,118,134,158):
            columna(x-w-.47,y-.09,z,R(2.3,6.9),R(.48,.71),True)
        if s>0 and z in (54,126,158):
            columna(x+w+.48,y-.09,z,1.54,.56,True)
    arco(x,y-2.9-w,z,w-.8,2.81,gris)
cierra('pilares')
# Un único umbral quebrado. Solo se conserva en pie el montante lejano.
x,y,w=perfil_en(81)
u=x-w-.67
bloque(u,-2,81,2.3,9.65,2.86,gris)
for frente in (1,-1):
    columna(u,0,81+1.56*frente,6.94,.65)
for j in range(7):
    bloque(u,j*1.09,81,2.42,.13,2.95,tono(cal,.72))
bloque(u,7.65,81,2.94,.48,3.58,cal)
columna(u,8.07,81,4.4,.75,True)
for k in range(5):
    a,b=pi-k*pi/21,pi-(k+1)*pi/21
    def punto(t,r):return (x+r*cos(t),7.65+r*sin(t))
    relieve([punto(b,w),punto(b,w+.72),punto(a,w+.72),punto(a,w)],81,2.14,cal)
    relieve([punto(b,w-.09),punto(b,w+.04),punto(a,w+.04),punto(a,w-.09)],81,2.44,oro)
columna(x+w+.48,0,81,1.65,.69,True)
cierra('umbral')
# Púas de bronce que se hunden en la ranura al vencer al centinela.
bloque(x,-.055,81,8.67,.082,.53,acero)
cierra('ranura')
for j in range(-8,9):
    u=-24+j*.522
    h=1.86+1.08*(1-abs(j)/8)
    torno(u,0,81,[(-.26,.104,acero),(h-.64,.115,bronce),(h-.58,.165,oro),(h,.008,oro)],8)
for y in (.23,1.21):
    bloque(-24,y,81,9.06,.15,.28,bronce)
for j in range(2):
    q=1.09-j*.31
    for a in range(4):
        def punta(t,d):return -24+cos(t*pi/2)*d,1.42+sin(t*pi/2)*d
        relieve([punta(a,q-.13),punta(a,q),punta(a+1,q),punta(a+1,q-.13)],81.22,.22,oro)
cierra('rastrillo')
# Faros de piedra y cobre. La llama se añade en Three.js.
for z in faros:
    x,y,w=perfil_en(z)
    for s in (-1,1):
        u=x+s*(w-.18)
        torno(u,y,z,[(-.6,.7,pizarra),(.19,.67,gris),(.28,.61,oro),(.38,.46,bronce),
          (.98,.31,acero),(1.07,.48,oro),(1.19,.6,bronce),(1.31,.69,bronce),(1.335,.735,oro),
          (1.415,.735,oro),(1.44,.656,bronce),(1.407,.594,acero),(1.32,.548,acero)],24)
        cierra('faro',centro=(u,y,z))
# Valles y agujas de basalto, con terrazas y santuarios lejanos.
def risco(x,z,r,h):
    n=rng.randint(7,12)
    forma=[R(.72,1.13) for _ in range(n)]
    a=None
    for y,k,t in [(-139,1.36,.62),(-26,1.05,.72),(h-3,.93,.67),(h,.77,.91)]:
        pts=[]
        for i,q in enumerate(forma):
            b=i*tau/n
            pts.append((x+r*k*q*cos(b),y+R(-1.6,.3),z-r*k*q*sin(b)))
        b=fila(pts,tono(gris,t*R(.5,1.15)))
        if a:une(a,b)
        a=b
    F.append(a)
# Basamento de la cara que se descubre al aproximarse desde el sur.
for i in range(39):
    a=pi*i/38
    x,z=29.9*cos(a),29.9*sin(a)
    risco(x,z,5.5,-.22)
    for j in range(3):
        risco(1.13*x+R(-1,1),1.13*z+R(-1,1),R(1.32,4.21),R(-4.4,-1.2))
for z in [96,155]:
    x,y,w=perfil_en(z)
    risco(x,z,w*1.43,y-1.03)
    for j in range(16):
        a=j*tau/16
        risco(x+w*cos(a),z+w*sin(a),R(1,3.1),y-R(.85,3.13))
for lado in (-1,1):
    for k in range(25):
        z=R(32,192)
        x=perfil_en(min(z,162))[0]+lado*R(110,139)
        r=R(3,13)
        h=R(-6,29)
        risco(x,z,r,h)
        for _ in range(8):
            a=R(0,tau)
            risco(x+r*.76*cos(a),z+r*.76*sin(a),r*R(.12,.51),h-R(0,10))
        if k%4==0:
            for j in range(-2,3):
                columna(x+j*1.76,h-1.3,z,R(2,6.1),.44,True)
cierra('desfiladero')
# Espadas votivas de los colosos, clavadas en peñascos a ambos lados del paso.
for x,z,h,angulo in [(-43,115,27,.27),(1,103,34,-.29),(-33,53,22,.32),(12,60,18,-.38)]:
    risco(x,z,7.43,-2)
    cierra('roca')
    def espada(pts,d,c,dz=0):
        relieve([(x+a*cos(angulo)-b*sin(angulo),b*cos(angulo)+a*sin(angulo)) for a,b in pts],z+dz,d,c)
    for s in (-1,1):
        espada([(0,-12),(s*1.78,-12),(s*2.19,h-3),(s*3.16,h),(0,h)],1.38,acero)
        espada([(s*1.78,-12),(s*2.16,-12),(s*2.54,h-3),(s*3.16,h),(s*2.15,h-3)],1.4,cal)
        espada([(s*.35,-8),(s*.54,-8),(s*.72,h-3),(s*.32,h-1)],1.48,bronce)
        espada([(0,h-1.7),(s*6.7,h+.18),(s*9.1,h+3.7),(s*4.1,h+1.93),(0,h+1.4)],2.48,bronce)
        espada([(s*.32,h-.3),(s*6.7,h+.52),(s*8.4,h+3),(s*5.1,h+1.16)],2.69,oro)
    espada([(-.84,h),(.84,h),(.66,h+7),(-.66,h+7)],1.65,acero)
    for i in range(9):
        y=h+1+i*.69
        espada([(-.91,y),(.91,y),(.91,y+.19),(-.91,y+.19)],1.86,oro)
    for y,r in [(h,2.4),(h+7.65,1.65)]:
        for k,c in enumerate([oro,acero,(.19,.85,.78)]):
            a=r*(1-.33*k)
            espada([(-a,y),(0,y-a*1.34),(a,y),(0,y+a*1.34)],2.89+.21*k,c)
    cierra('espada')
# Pendones hendidos y ceñidos a un asta lateral.
for z in (81,):
    x,y,w=perfil_en(z)
    for s in (-1,):
        a=x+s*(w+2.85)
        t=y+(10.42 if z==81 else 7.03)
        bloque(a,t,z,4.69,.18,.22,oro)
        cierra('asta')
        uv=[]
        for i in range(24):
            for j in range(17):
                u,v=j/16,i/23
                v-=v**6*(.13*sin(j*19)**4+(.21 if j in (1,6,12) else 0))
                fila([(a+(u-.5)*2.67+v*v*.49,t-v*6.1,z+.18*sin(u*14+v*6)+v*v*.66)],(.24,.008,.02))
                uv.append((u,v))
                if i*j:
                    b=len(V)-1
                    F.append((b-18,b-1,b,b-17))
        o=cierra('pendon')
        o.data.uv_layers.new(name='Tela').data.foreach_set('uv',[q for l in o.data.loops for q in uv[l.vertex_index]])
# Desprendimientos y fragmentos acumulados en los recodos, fuera del paso.
for _ in range(82):
    z=R(37,160)
    s=rng.choice([-1,1])
    for _ in range(rng.randint(4,14)):
        v=z+R(-1.16,1.16)
        x,y,w=perfil_en(v)
        d=R(.02,.137)
        u=x+s*(w-max(.07,perdida(s,v))-R(.15,.94))
        torno(u,y,v,[(-.047,d,pizarra),(d*R(.29,.88),d*.69,tono(gris,R(.62,1.38)))],5,.23,.038)
cierra('cascotes')
# La vía que se hundió bajo la calzada. Se modela a lo largo de X y se gira
# al fondo del desfiladero. Las pilas atraviesan el último banco de niebla.
def viaducto(x,z,cota,angulo,vanos,paso,brechas):
    r=(paso-2.6)*.5
    for j in range(vanos+1):
        u=j*paso
        caida=R(.9,4.1) if j-1 in brechas and j in brechas else 0.
        bloque(u,-105,0,2.76,105-caida,3.25,pizarra)
        for nivel in (0,-17,-35):
            if nivel==0 and caida: continue
            bloque(u,nivel-.56,0,3.81,.45,4.35,gris)
            bloque(u,nivel-.11,0,3.42,.21,3.93,cal)
            for s in (-1,1):
                bloque(u,nivel-15,s*1.68,1.18,14.5,.64,tono(gris,.62))
        if not caida:
            bloque(u,0,0,2.6,r+.76,3.1,gris)
            bloque(u,r+.76,0,3.2,.46,3.61,cal)
            if j%3==1:
                for k in (-1,1):
                    columna(u,r+1.19,k*.96,R(2.4,6.),.54,True)
            elif j in brechas or j-1 in brechas:
                columna(u,r+1.17,0,R(3.,8.),.92,True)
        if j==vanos:continue
        centro=u+.5*paso
        for h in [0,-17]:
            if h==0 and (caida or j in brechas and j+1 in brechas):continue
            roto=j in brechas and (not h or j%2)
            arco(centro,h,0,r,3.02,gris,roto)
            if roto:continue
            for k in range(11):
                a=(k-5)*r/5.5
                bajo=(r*r-a*a)**.5+.24
                bloque(centro+a,h+bajo,0,r/5.45,r+.86-bajo,2.71,tono(gris,R(.53,.88)))
            if not h:
                bloque(centro,r+.84,0,paso,.43,3.55,cal)
                for k in range(6):
                    if R(0,1)<.38:continue
                    bloque(u+(k+.5)*paso/6,r+1.23,1.42,paso/6-.06,R(.22,.69),.38,gris)
    for i,(u,v,h) in enumerate(V):
        V[i]=(x+u*sin(angulo)-v*cos(angulo),-z+u*cos(angulo)+v*sin(angulo),cota+h)
    cierra('viaducto')

# Los vanos rotos forman ventanas a un nivel todavía más bajo.
viaducto(-76,187,-38,.125,6,11.4,{1,4})
viaducto(-84,111,-44,.21,7,10.6,{0,3,4})
viaducto(-19,187,-63,-.065,11,13.6,{1,2,6,9})
viaducto(-105,202,-70,.10,12,14.8,{0,4,5,9})

# Restos de santuarios en espolones separados de los acueductos.
for x,z,y,giro in [(-49,122,-20,.32),(-46,66,-23,-.27),(-47,154,-18,.48),
                     (-22,76,-42,-.43),(-19,130,-36,.34),(-65,92,-36,.09)]:
    lado=R(3.6,5.2)
    torno(0,0,0,[(-105,lado*1.65,pizarra),(-14,lado,gris),(-2,lado*.88,pizarra)],9,.09)
    for h,r in [(-2.2,1.58),(-1.6,1.81),(-1.13,1.66),(-.65,1.84)]:
        bloque(0,h,0,r*lado,.67,r*lado,gris if h<-.5 else cal)
    # El pavimento se desprende por las esquinas. El lintel conserva
    # solo algunos de sus dentículos y sillares de coronación.
    paso=lado*.322
    for i in range(6):
        for j in range(6):
            if i in (0,5) and j in (0,5) and Q(0,1)<.64:continue
            bloque((i-2.5)*paso,0,(j-2.5)*paso,paso-.047,Q(.15,.22),paso-.047,tono(gris,Q(.48,1.24)))
    for j in range(18):
        bloque(Q(-.88,.88)*lado,.17,Q(-.35,.35)*lado,Q(.12,.72),Q(.09,.47),Q(.22,.57),tono(gris,Q(.52,1.15)))
    for fila_z in (-1,1):
        for k in range(-1,2):
            intacta=fila_z==1 and k>=0
            columna(k*lado*.64,.21,fila_z*lado*.65,6.5 if intacta else R(1.1,6.1),.56,not intacta)
    bloque(lado*.32,7.32,lado*.65,lado*1.28,.59,1.55,gris)
    for k in range(12):
        if Q(0,1)>.23:
            bloque(lado*(.32+(k-5.5)*.105),7.72,lado*.65,lado*.071,.29,1.82,cal)
    for k in range(5):
        u=lado*(.32+(k-2)*.275)
        bloque(u,7.94,lado*.65,lado*.275-.04,.32,1.92,tono(cal,Q(.57,1.12)))
        if Q(0,1)>.42:
            bloque(u,8.26,lado*.65,lado*.275-.08,Q(.15,.74),1.4,gris)
    for i,(u,v,h) in enumerate(V):
        V[i]=(x+u*cos(giro)-v*sin(giro),-z+u*sin(giro)+v*cos(giro),y+h)
    cierra('santuario_hundido')

# Oclusión estática local de juntas y basamentos.
from mathutils.bvhtree import BVHTree
objetos=[o for o in bpy.context.scene.objects if o.name.startswith(('calzada','orillas','umbral','pilares','faro','roca'))]
pts,caras=[],[]
for o in objetos:
    n=len(pts)
    pts.extend(v.co+o.location for v in o.data.vertices)
    caras.extend(tuple(n+i for i in f.vertices) for f in o.data.polygons)
arbol=BVHTree.FromPolygons(pts,caras)
rayos=[Vector((cos(i*2.4),sin(i*2.4),.22+.11*i)).normalized() for i in range(9)]
for o in objetos:
    col=o.data.color_attributes['Color']
    colores=[]
    for v in o.data.vertices:
        p=o.location+v.co+.032*v.normal
        sombra=0
        for r in rayos:
            d=arbol.ray_cast(p,(r+v.normal*.78).normalized(),3.35)[3]
            if d is not None:sombra+=1-d/3.35
        c=col.data[v.index]
        colores.extend((*tono(c.color[:3],max(.17,1-.133*sombra)),1))
    col.data.foreach_set('color',colores)
base=os.path.abspath('salida/entornos/senda')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=base+'.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=base+'.glb',export_vertex_color='ACTIVE',export_animations=False)
bpy.ops.export_scene.fbx(filepath=base+'.fbx',object_types={'MESH'},mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,axis_forward='-Z',axis_up='Y')
print('ARENA',base,sum(len(o.data.loop_triangles) for o in bpy.data.objects),'triángulos')
