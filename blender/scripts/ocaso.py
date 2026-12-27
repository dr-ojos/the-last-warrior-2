"""Explanada del ocaso. Metros, Z arriba, el sol hacia +Y. Regenerar con sh taller.sh ocaso."""
import bpy
import math
import os
import random
from math import pi, tau, sin, cos, tan

bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(216)
R = rng.uniform
pizarra = (.202, .169, .164)
sillar = (.39, .332, .299)
moldura = (.52, .454, .408)
basalto = (.085, .068, .105)
bronce = (.53, .255, .075)

def tono(c, f):
    return tuple(x*f for x in c)

def material(nombre, rugosidad):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value = rugosidad
    at = nt.nodes.new('ShaderNodeVertexColor')
    at.layer_name = 'Color'
    nt.links.new(at.outputs['Color'], bs.inputs['Base Color'])
    return m

piedra = material('Cantera', .88)
mojado = material('Pizarra húmeda', .24)
V, F, C = [], [], []

def sector(a, radio):
    global cs, sn, fondo
    cs, sn, fondo = cos(a), sin(a), radio

def punto(x, y, z):
    return (x*cs + (fondo+y)*sn, (fondo+y)*cs - x*sn, z)

def fila(pts, color):
    k = len(V)
    V.extend(punto(*p) for p in pts)
    C.extend([(*color, 1)] * len(pts))
    return list(range(k, len(V)))

def une(a, b):
    for i in range(len(a)):
        F.append((a[i-1], a[i], b[i], b[i-1]))

def cierre(nombre, mat=piedra, centro=(0,0,0)):
    if not V: return
    m = bpy.data.meshes.new(nombre)
    x,y,z = centro
    m.from_pydata([(u-x,v-y,w-z) for u,v,w in V], [], F)
    m.update()
    c = m.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    c.data.foreach_set('color', [x for v in C for x in v])
    m.color_attributes.active_color = c
    m.color_attributes.render_color_index = 0
    m.materials.append(mat)
    obj = bpy.data.objects.new(nombre, m)
    obj.location = centro
    bpy.context.collection.objects.link(obj)
    V.clear()
    F.clear()
    C.clear()
    return obj

# El desgaste no cambia la distribución de elementos elegida con la semilla principal.
daño = random.Random(538)
D = daño.uniform
def bloque(x,y,z,w,d,h,c=sillar):
    # Sillares con cantos arrancados. Dos cortes distintos dejan una faceta oblicua.
    if min(w,d,h) >= .18 and max(w,d,h)<6.5 and z>-.3:
        limite = min(.26, w*.29, d*.29, h*.46)
        esquinas = [limite*(.04+.94*daño.random()**1.7) for _ in range(4)]
        def contorno(altura,valor):
            pts=[]
            for (i,j),q in zip([(-1,-1),(1,-1),(1,1),(-1,1)],esquinas):
                a,b=q*D(.26,1.23), q*D(.23,1.3)
                u,v=x+i*w/2,y+j*d/2
                par=[(u,v-j*a,altura),(u-i*b,v,altura)]
                pts.extend(par if i*j==1 else par[::-1])
            return fila(pts,tono(c,valor))
        a=contorno(z,.51)
        b=contorno(z+h,D(.73,1.04))
        une(a,b)
        F.extend([a[::-1],b])
        return
    t = [(x+i*w/2,y+j*d/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    a = fila([(u,v,z) for u,v in t], tono(c,.63))
    b = fila([(u,v,z+h) for u,v in t], c)
    une(a,b)
    F.extend([a[::-1], b])

def torno(x,y,perfil,n=12,estrias=0,rotura=0):
    prev = None
    for j,(z,r,c) in enumerate(perfil):
        pts = []
        for i in range(n):
            a = tau*(i+.5)/n
            q = r * (1-estrias*(i%2))
            if estrias and n>=24:
                q *= D(.955,1.01)
                if daño.random()<.047: q *= D(.68,.9)
            dh = rotura*(.52*cos(a)+R(-.29,.29)) if j == len(perfil)-1 else 0
            pts.append((x+q*cos(a),y+q*sin(a),z+dh))
        cur = fila(pts,c)
        if prev is None:
            F.append(cur[::-1])
        else:
            une(prev,cur)
        prev = cur
    F.append(cur)

# Cada losa tiene bisel y esquinas mordidas. Los huecos descansan sobre un lecho mate.
sector(0,0)
torno(0,0,[(-2,21,basalto),(-.05,21,tono(basalto,.16))],128)
radios = [0,1.25,1.53,2.69,3.87,4.18,5.45,6.7,7.94,8.28,9.55,10.72,11.91,12.28,13.5,14.8,15.84,16.20,17.46,18.68,19.84,21]
for j,(a,b) in enumerate(zip(radios,radios[1:])):
    cenefa = b-a < .5
    n = max(6, round(pi*(a+b)/(1.04 if cenefa else 1.68)))
    fase = R(0,tau)
    for i in range(n):
        t = fase+tau*i/n
        h = R(-.006,.005)
        c = tono(pizarra,R(.58,.85) if cenefa else R(.79,1.24))
        mordidas = [R(.008,.117) if R(0,1)<.78 else .005 for _ in range(4)]
        def borde(sep,z,color):
            lo,hi = a+sep,b-sep
            p,q,r,s = mordidas
            pts = [(hi-p,sep),(hi,sep+p)]
            pts.extend((hi,tau*hi*k/(n*5)) for k in range(1,5))
            pts.extend([(hi,tau*hi/n-sep-q),(hi-q,tau*(hi-q)/n-sep)])
            if a:
                pts.extend([(lo+r,tau*(lo+r)/n-sep),(lo,tau*lo/n-sep-r)])
                pts.extend((lo,tau*lo*k/(n*5)) for k in range(4,0,-1))
                pts.extend([(lo,sep+s),(lo+s,sep)])
            else:
                pts.append((.04,.02))
            return fila([(d*cos(t+u/d),d*sin(t+u/d),z) for d,u in pts],color)
        base = borde(.009,-.07,tono(c,.12))
        filo = borde(.009,h-.016,tono(c,.46))
        tapa = borde(.024,h,c)
        une(base,filo)
        une(filo,tapa)
        F.append(tapa)
cierre('suelo',mojado)

# Gradas de acceso y cimientos bajo las galerías.
for i in range(64):
    sector(tau*i/64,0)
    if i in (60,61,62,63,0):
        bloque(0,19.95,-4,2.19,8.1,3.98,basalto)
        continue
    for k in range(5):
        r = 16.26+k*.61
        bloque(0,r,-2.5,2*r*tan(pi/64),.68,2.5+.165*(k+1),tono(sillar,R(.57,.9)))
    bloque(0,22,-4,2*24*tan(pi/64),6.7,4.82,basalto)
    bloque(0,19.2,.76,1.9,1.2,.16,moldura)
cierre('graderio')

# Dovelas y tímpanos. El polígono se ve desde el interior de la plaza (hacia +Y).
def extruye(xz,y,d,c):
    a = fila([(x,y,z) for x,z in xz],c)
    b = fila([(x,y+d,z) for x,z in xz],tono(c,.74))
    F.extend([a,b[::-1]])
    une(b,a)

def arco(x,y,z,r,ancho,d,n,rotos=0,relleno=False):
    for i in range(n):
        if rotos and i < n-rotos:
            continue
        a,b = pi*(i-.017)/n,pi*(i+1.017)/n
        clave = i == n//2
        def p(t,q):
            return (x+q*cos(t),z+q*sin(t))
        h = r+ancho+.035
        r0 = r
        r += D(-.082,.099)
        y0 = y
        y += D(-.12,.12)
        q = h+(.14 if clave else 0)
        extruye([p(a,r),p(a,q),p(b,q),p(b,r)],y-(.12 if clave else 0),d,tono(moldura,R(.67,1.08)))
        r,y = r0,y0
        if relleno and not rotos:
            u,v = p(a,h),p(b,h)
            extruye([v,u,(u[0],z+h+.2),(v[0],z+h+.2)],y+.19,d-.26,tono(sillar,R(.65,.94)))

def pilar(x,y,z,alto,r,roto=False):
    inicio = len(V)
    bloque(x,y,z,2.94*r,2.94*r,.25,basalto)
    bloque(x,y,z+.25,2.68*r,2.68*r,.19,moldura)
    torno(x,y,[(z+.44,1.34*r,sillar),(z+.56,1.29*r,moldura),(z+.69,r,sillar),
               (z+.74,1.09*r,bronce),(z+.81,1.09*r,basalto)])
    m = max(1,round((alto-1.44)/1.24))
    paso = (alto-(.82 if roto else 1.42))/m
    for k in range(m):
        a = z+.806+k*paso
        c = tono(moldura,R(.7,.98))
        q = r*(1-.09*k/m)
        torno(x,y,[(a,q*.975,tono(c,.56)),(a+.032,q,c),(a+paso-.031,q-.009,c),
                   (a+paso+.022,q-.025,tono(c,.72))] if not roto else
                  [(a,q,tono(c,.66)),(a+paso+.022,q-.012,c)],32,.088,.57 if roto and k==m-1 else 0)
    if not roto:
        a = z+alto
        torno(x,y,[(a-.64,r,basalto),(a-.52,1.1*r,bronce),(a-.47,r,sillar),
                   (a-.27,r*1.35,moldura),(a-.2,r*1.38,sillar)])
        bloque(x,y,a-.2,3*r,3*r,.2,moldura)
    inclina = D(-.145,.145) if roto else D(-.019,.019)
    for i in range(inicio,len(V)):
        u,v,t = V[i]
        V[i] = (u+cs*(t-z)*inclina,v-sn*(t-z)*inclina,t)

N = 28
radio = 23.5
w = 2*radio*tan(pi/N)
pisos = [0,0,0,0,0,2,1,0,0,0,3,2,0,0,0,0,0,2,0,0,1,0,0,0,2,2,0,0]
derrumbes = {(24,1),(10,2),(5,1),(20,0)}
for i,niveles in enumerate(pisos):
    sector(tau*i/N,radio)
    # Un extremo de galería conserva sólo el arranque del arco.
    for k in range(max(niveles,pisos[i-1])):
        z = .82+k*5.56
        x = -w/2
        for j in range(6):
            bloque(x,0,z+.44*j,1.36+R(-.08,.08),2.12+R(-.11,.12),.433,tono(sillar,R(.58,1)))
        bloque(x,0,z+2.64,1.68,2.44,.26,moldura)
        pilar(x,-1.15,z,2.9,.37)
        if k < niveles:
            if (i,k) in derrumbes:
                arco(0,-1.06,z+2.9,1.97,.49,2.12,13,rotos=2 if i%2==0 else 4)
                continue
            arco(0,-1.06,z+2.9,1.97,.49,2.12,13,relleno=True)
            for lado in (-1,1):
                bloque(lado*(w/2-.06),0,z+2.9,.43,1.92,2.62,sillar)
            bloque(0,0,z+5.49,w+.24,2.62,.19,basalto)
            bloque(0,0,z+5.59,w+.32,2.85,.14,moldura)
            for j in range(9):
                bloque((j-4)*w/9,-1.1,z+5.19,.25,.42,.31,sillar)
        else:
            if k == pisos[i-1]-1 and i!=26:
                arco(0,-1.06,z+2.9,1.97,.49,2.12,13,rotos=4)
    for j in range(7):
        if not niveles or (i,niveles-1) in derrumbes:
            continue
        for k in range(rng.choice([0,1,1,2,3,4])):
            bloque((j-3)*w/7,0,.82+5.56*niveles+(.19 if niveles else 0)+k*.34,w/7-.012,1.7,.333,tono(sillar,R(.57,.88)))
    if i%4==3:
        cierre('galeria')

# Restos de la columnata más próxima, aislados para poder ocultarlos al acercar la cámara.
for i,h in enumerate([2.4,7.9,7.9,3.8,6.4,1.6,8.2,4.7,2.3,6.5,6.5,2.8,8.6,3.9,7.6,1.7]):
    sector(tau*(i+.53)/16,14.9)
    if i in (0,1,2,4,6,8,11,13,14,15): continue
    pilar(0,0,0,h,.575,h<6)
    if i == 9:
        sector(tau*(i+1.03)/16,14.9*cos(pi/16))
        for k in range(4):
            bloque(0,0,h+k*.21,7.2-k*.08,1.48+.2*(k%2),.21, [basalto,moldura,sillar,moldura][k])
        sector(tau*(i+.53)/16,14.9)
    cierre('columna',centro=punto(0,0,0))

# Piedra desprendida en las gradas y en la base de las columnas.
for j in range(258):
    a = rng.randrange(16)+.53+R(-.44,.44)
    d = R(13.3,19.7)
    if a < .67 or a>14.92: continue
    sector(tau*a/16,d)
    z = max(0,min(5,math.floor((d-16)/.61)+1))*.165
    r = .04+R(0,1)**3*(.56 if d>15 else .32)
    torno(0,0,[(z-.12,r*.85,basalto),(z+r*.27,r,tono(sillar,.51)),
               (z+r*.68,r*.68,tono(sillar,R(.52,1.05)))],rng.randint(4,7),.21,r*.55)
cierre('escombros')

# Hiedra y helechos. Hojas con nervadura y puntas desiguales.
def hiedra(x0,y0,z0,n):
    for j in range(n):
        x = x0+R(-1.38,1.38)
        y = y0+R(-.15,.17)
        z = z0+R(-.21,.22)
        verde = tono((.077,.18,.103),R(.46,1.3))
        largo = rng.randint(4,28)
        for l in range(largo):
            r = R(.13,.31)*(1-.66*l/largo)
            c = tono(verde,R(.5,1.39))
            dx = r*R(-1.22,1.22)
            f = fila([(x,y,z),(x-r*.58,y-.09,z-r*.29),(x+dx,y-.17,z-1.42*r),
                      (x+r*.68,y-.12,z-r*.42),(x,y-.23,z-r*.59)],c)
            for a,b in [(0,1),(1,2),(2,3),(3,0)]:
                F.append((f[a],f[b],f[4]))
            z -= r*.76
            x += R(-.082,.082)
for i,n in enumerate(pisos):
    sector(tau*i/N,radio)
    for k in range(n):
        if (i,k) not in derrumbes and R(0,1)>.39:
            hiedra(R(-1.7,1.7),-1.72,1.04+(k+1)*5.56,18)
for i in (2,14):
    sector(tau*i/N,22.4)
    for x in ([5.8,3.6,-1.65] if i==2 else [-.3,1.7,5.6]):
        hiedra(x,-2.99,11.93,19)
cierre('hiedra')

# Hierba que ha echado raíces en las juntas del graderío.
for _ in range(200):
    d = R(13.9,19.4)
    angulo = R(0,tau)
    if angulo < .72 or angulo>5.83: continue
    sector(angulo,d)
    z = max(0,min(5,math.floor((d-16)/.61)+1))*.165
    for j in range(19):
        x,y = R(-.64,.64),R(-.16,.16)
        dx,h = R(-.32,.32),R(.12,.54)
        pts = [(x-.035,y,z-.05),(x+.035,y,z-.05),(x+dx,y+R(-.23,.23),z+h)]
        f = fila(pts,tono((.17,.23,.103),R(.3,1.15)))
        F.extend([f,f[::-1]])
cierre('hierbas')

# Herrajes de los estandartes y braseros.
laton = (.92,.50,.145)
verdigris = (.083,.123,.146)
def disco(x,y,z,r,d,c,n=32):
    extruye([(x+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)],y,d,c)

def puentes():
    # Acueductos a tres distancias, todos con bóvedas abiertas.
    for y,x0,n,alt,pend in [(97,-68,17,2.3,.05),(57,-46,7,-.28,-.14),(61,0,9,-1.8,.29)]:
        sector(0,y)
        for j in range(n):
            x = x0+j*6
            h = alt+j*pend
            if j==0 or j==n-1 or (y==97 and j in (5,6,12)):
                continue
            if j==n-2 or (y==97 and j in (4,11)):
                bloque(x+3,0,-23,1.34,2.45,23+h-2.72,sillar)
                bloque(x+3,0,h-3.1,1.72,2.84,.47,moldura)
            bloque(x-3,0,-23,1.34,2.45,23+h-2.72,sillar)
            bloque(x-3,0,h-3.1,1.72,2.84,.47,moldura)
            arco(x,-1.0,h-2.8,2.37,.46,2.,9,relleno=True)
            bloque(x,0,h+.13,6.04,2.7,.62,moldura)
            if rng.random()<.4:
                bloque(x-3,0,h+.71,.86,1.,R(.61,2.87),sillar)
    cierre('acueductos')
puentes()

# Estandartes. El color codifica la coordenada horizontal y la caída en la tela
# mediante UV para que el borde superior siga cosido al travesaño con el viento.
def pendon(a,dist,x,z,ancho,largo):
    sector(a,dist)
    bloque(x,0,z,ancho+.49,.13,.16,bronce)
    for s in (-1,1):
        disco(x+s*(ancho*.5+.25),-.16,z+.08,.155,.32,laton,10)
    cierre('travesano')
    uv = []
    cols,filas = 32,32
    for k in range(filas+1):
        v = k/filas
        for j in range(cols+1):
            u = j/cols
            corte = .16*abs(u*2-1)+.14*(sin(j*1.6)**4)+(.19 if j in (4,15,26) else 0)
            t = v-corte*v**6
            px = x+(u-.5)*ancho + 1.3*t*t
            py = -.11-.18*sin(u*11+t*7)-.06*sin(u*22-t*8)-t*t*.71
            fila([(px,py,z-t*largo)], (.54,.014,.022))
            uv.append((u,t))
            if k*j:
                b = len(V)-1
                F.append((b-cols-2,b-1,b,b-cols-1))
    o = cierre('pendon')
    capa = o.data.uv_layers.new(name='Tela')
    capa.data.foreach_set('uv',[v for l in o.data.loops for v in uv[l.vertex_index]])
pendon(-tau*3.5/N,21.45,0,11.7,2.25,6.32)
pendon(tau*2/N,19.28,5.48,11.68,2.12,7.2)
for i in (5,10,17):
    pendon(tau*(i-.5)/N,21.62,0,1.0+min(pisos[i],2)*5.56,1.74,4.87)

# Cuencos abiertos de bronce repujado, sobre plintos de granito.
for i in range(7):
    a = tau*i/7+.204
    sector(a,13.60)
    torno(0,0,[(0,.92,basalto),(.13,.94,sillar),(.19,.82,bronce),(.28,.74,basalto),
        (.49,.66,verdigris),(.54,.67,laton),(.63,.56,basalto),(.72,.51,bronce),
        (.89,.78,verdigris),(1.,.84,bronce),(1.05,.88,laton),(1.09,.78,basalto),(.88,.46,basalto)],24)
    for j in range(18):
        sector(a+tau*j/18,0)
        cx,cy = -13.60*sin(tau*j/18),13.60*cos(tau*j/18)
        extruye([(cx-.116,.36),(cx,.231),(cx+.116,.36),(cx,.505)],cy-.78,.15,laton)
        disco(cx,cy-.81,.92,.058,.13,laton,6)
    sector(a,13.60)
    cierre('brasero',centro=punto(0,0,0))

# Derrumbe de la columnata occidental. Los tambores conservan acanaladuras y anillos.
for j in range(5):
    sector(-1.07+R(-.19,.14),R(15.4,17.68))
    largo = R(1.7,3.55)
    torno(0,0,[(0,.78,sillar),(.17,.76,moldura),(.24,.69,bronce),
               (.29,.72,sillar),(largo,.65,moldura)],32,.105,.32)
    o = cierre('tambor',centro=punto(0,0,0))
    o.location.z = R(.61,1.38)
    o.rotation_euler = (R(-.16,.16),R(.93,1.92),R(-.61,1.35))
    with bpy.context.temp_override(object=o,active_object=o,selected_editable_objects=[o]):
        bpy.ops.object.transform_apply(location=False,rotation=True,scale=False)

# Pórticos del ágora. Las fachadas descansan en la grada exterior y miran al centro.
for idx in (2, 14):
    sector(tau*idx/N,22.4)
    for j in range(4):
        bloque(0,.5,.8+j*.25,16.8-j*.48,7.4-j*.65,.26,tono(moldura,.72+j*.07))
    if idx==2:
        # Receso profundo tras el pronaos y un dintel sobre el umbral.
        for lado in (-1,1):
            for j in range(11):
                bloque(lado*3.8,.38,1.8+j*.77,5.3,.92,.79,tono(sillar,R(.36,.63)))
            bloque(lado*1.42,-.23,1.8,.56,.42,5.74,moldura)
        bloque(0,.24,7.54,3.2,1.4,2.72,basalto)
        bloque(0,.85,1.8,4,.35,6.25,tono(basalto,.23))
        for k in range(-5,7):
            bloque(k+.48,1.3,10.12,1.02,5.13,.54,basalto)
        # Un muro interior en sombra cierra las juntas y queda a la vista en la brecha.
        bloque(0,1.01,1.85,12.47,.25,8.46,tono(basalto,.47))
        for lado in (-1,1):
            bloque(lado*1.52,-.44,1.86,.23,.33,5.58,tono(moldura,.78))
            for k in range(3):
                bloque(lado*1.52,-.45,7.12+k*.15,.48+.1*k,.44,.148,moldura)
        bloque(0,-.48,7.57,3.76,.66,.28,moldura)
    for j in range(6):
        x = (j-2.5)*2.68
        caida = {2:{0:3.34, 3:1.69},14:{0:1.72,1:5.71,4:3.1}}[idx].get(j)
        pilar(x,-1.55,1.8,caida or 8.45,.69,bool(caida))
        if j not in (1,4):
            pilar(x,2.3,1.8,R(2.7,6.9),.69,True)
    for j in range(12):
        x = (j-5.5)*1.33
        if j < (2 if idx==2 else 4): continue
        bloque(x,-1.56,10.25,1.32,2.08,.49,tono(moldura,R(.63,1)))
        bloque(x,-1.56,10.74,1.32,1.86,.75,tono(sillar,R(.51,.95)))
        if rng.random()>.18:
            for k in (-1,0,1):
                bloque(x+k*.17,-2.58,10.8,.12,.28,.64,moldura)
    for j in range(-5 if idx==2 else -3,8):
        bloque(j+.5,-1.56,11.49,1.,2.55,.25,moldura)
        if j not in (-4,4,7):
            bloque(j+.5,-1.56,11.74,.994,2.75,.14,basalto)
    for j in range(-9,9):
        x,u = j*.9,(j+1)*.9
        if j < (-5 if idx==2 else -2) or j>=8:
            continue
        a,b = 14.65-abs(x)*.34,14.65-abs(u)*.34
        # Una ala hundida en el norte. Del otro frontón solo queda la pendiente derecha.
        if idx==14 and j<1:
            if j==-2: continue
            a,b=D(12.,12.16),D(12.25,12.83)
        elif (idx==2 and j in (-5,-4,-3,6,7)) or (idx==14 and j in (1,2,7)):
            a,b = 11.93+D(.05,.63),11.93+D(.05,.56)
            extruye([(x,11.73),(u,11.73),(u,b),(x+.51,a+.33),(x,a)],-2.35,1.62,tono(sillar,R(.42,.68)))
            continue
        if (idx==2 and j==-2) or (idx==14 and j==3):
            extruye([(x,11.73),(u,11.73),(u,b),(x+.27,a-.29),(x,a-.8)],-2.35,1.62,sillar)
            continue
        extruye([(x,11.73),(u,11.73),(u,b),(x,a)],-2.35,1.62,tono(sillar,R(.48,.69)))
        extruye([(x,a),(u,b),(u,b+.31),(x,a+.31)],-2.97,2.63,moldura)
    # Bajorrelieve de ramas de laurel, dispuesto según la pendiente del frontón.
    for lado in (-1,1):
        if idx==14: continue
        for j in range(4 if lado>0 else 1):
            x = lado*(1.36+j*.37)
            h = 12.05+.018*j
            t = 1.46-j/10
            extruye([(x-.2,h),(x+.2,h),(x+.2,h+.045),(x-.2,h+.045)],-2.54,.24,bronce)
            for signo in (1,-1):
                dx = signo*.18*t
                extruye([(x,h),(x+dx+.087*t,h+.32*t),(x+2*dx,h+.78*t),(x+dx-.087*t,h+.28*t)],-2.56,.29,moldura)
    for j in range(12 if idx==2 else 0):
        a = tau*j/12
        def rayo(q,t):
            return (q*cos(t),13.08+q*sin(t))
        extruye([rayo(.25,a-.22),rayo(1.08 if j%2==0 else .72,a),rayo(.25,a+.22)],-2.57,.26,bronce)
    # Dinteles partidos y bloques de cornisa arrastrados hacia la escalinata.
    for j in range(52):
        x = D(-7.4,-4.36) if j<32 else D(.21,2.58)
        y = D(-4.61,-1.84)
        z = max(.81,min(1.76,1.69+(y+2.19)*.66))
        r = D(.18,1.09) * (1. if j<32 else .73)
        inicio = len(V)
        bloque(x,y,z-.19,r*1.72,r*1.18,r*.86,tono(sillar,D(.39,1.08)))
        a = D(-.86,.86)
        for l in range(inicio,len(V)):
            u,v,t = V[l]
            px,py,_ = punto(x,y,z)
            V[l]=(px+(u-px)*cos(a)-(v-py)*sin(a),py+(u-px)*sin(a)+(v-py)*cos(a),t+.31*(u-px))
    cierre('portico')

# Muros de las cellas. El de poniente se ha desplomado casi por completo.
for idx in (2,14):
    sector(tau*idx/N,22.4)
    for j in range(-7,8):
        h = (rng.randint(10,14) if idx==2 else rng.randint(4,10)) - max(0,5-abs(j))*2
        for k in range(max(0,h)):
            bloque(j*.95+(k%2)*.17,1.42,1.79+k*.59,.94,1.27,.58,tono(sillar,R(.48,.86)))
cierre('cella')

# Laderas escalonadas bajo los cimientos, cipreses y columnas partidas en la lejanía.
for i in range(80):
    if i in (74,75,76,77,78,79,0,1): continue
    sector(tau*i/80,35)
    torno(0,0,[(-35,12,basalto),(-6,9,sillar),(-2.6,6,basalto)],9,.14,3)
for i in range(9):
    sector(R(.88,tau-.99),R(49,77))
    h = R(-9,-3)
    r = R(2,5)
    torno(0,0,[(-26,r*2.6,basalto),(h-3,r*1.56,basalto),(h,r*1.12,sillar)],9,.11,1.8)
    if i%3==0:
        for j in range(5):
            x = (j-2)*r*.39
            alto = R(1,5) if j == 0 else 5.3
            torno(x,0,[(h-1,.46,basalto),(h+alto,.34,sillar)],8)
            bloque(x,0,h+alto,.97,.97,.31,moldura)
        bloque(.20*r,0,h+5.6,r*1.64,1.36,.84,sillar)
    else:
        for j in range(4):
            x = R(-r*.81,r*.81)
            t = R(2,8)
            torno(x,0,[(h-1,.75,basalto),(h+t*.32,1.04,basalto),(h+t*.79,.53,basalto),(h+t,.028,sillar)],8,.27)
cierre('acropolis')
# Molduras geométricas de los pórticos y restos de friso bajo los dinteles.
for idx in (2,14):
    sector(tau*idx/N,22.4)
    for j in range(11):
        x = (j-5)*1.33
        if j<(2 if idx==2 else 4) or rng.random() < .35:
            continue
        extruye([(x-.28,11.1),(x,10.82),(x+.28,11.1),(x,11.38)],-2.61,.14,basalto)
        extruye([(x-.18,11.1),(x,10.92),(x+.18,11.1),(x,11.28)],-2.67,.14,bronce)
    for j in range(36):
        if j<(8 if idx==2 else 14) or j>34 or daño.random()<.32:
            continue
        x = (j-17.5)*.43
        bloque(x,-2.57,11.88,.22,.42,.24,tono(moldura,R(.7,1)))
    for j in range(6):
        x = (j-2.5)*2.68
        if j in ((0,3) if idx==2 else (0,1,4)): continue
        for lado in [-1,1]:
            # Volutas sobre el ábaco.
            cx = x+lado*.68
            for k in range(12):
                def voluta(q,l):
                    t = l*tau/12
                    return (cx+q*cos(t),9.98+q*sin(t))
                extruye([voluta(.115,k),voluta(.248,k),voluta(.248,k+1),voluta(.115,k+1)],-2.66,.44,tono(moldura,.92))
    for k in range(48 if idx==2 else 0):
        a,b = tau*k/48,tau*(k+.93)/48
        def corona(q,t):
            return (q*cos(t),13.08+q*sin(t))
        extruye([corona(1.09,a),corona(1.14,a),corona(1.14,b),corona(1.09,b)],-2.48,.15,bronce)
cierre('relieves')

# Arces azotados por el viento. Ramificaciones cónicas y hojas lobuladas en racimos.
from mathutils import Vector, Matrix
def rama(raiz,punta,r,s):
    eje=(punta-raiz).normalized()
    normal=eje.orthogonal().normalized()
    radio=eje.cross(normal)
    anillos=[]
    for p,q in [(raiz,r),(punta,s)]:
        anillos.append(fila([tuple(p+q*(normal*cos(tau*i/6)+radio*sin(tau*i/6))) for i in range(6)],(.073,.036,.047)))
    une(*anillos)

def copa(p):
    for _ in range(34):
        x,y,z=p+Vector((R(-.68,.68),R(-.56,.56),R(-.31,.32)))
        a=R(0,tau)
        hojas=[]
        r=R(.095,.26)
        color=tono(rng.choice([(.66,.043,.024),(.48,.014,.033),(.9,.104,.016)]),R(.36,1.1))
        for i in range(10):
            b=a+i*tau/10
            q=r*(.39 if i%2 else 1.)
            hojas.append((x+cos(b)*q,y+sin(b)*q*.7,z+sin(b)*q*.74-q*.22))
        F.append(fila(hojas,color))

def tronco(p,d,r,n):
    q=p+d
    rama(p,q,r,r*.59)
    if n==0:
        copa(q)
        return
    for i in range(3):
        w=Vector((R(-.8,.91),R(-.8,.8),R(-.42,.72)))
        tronco(q,d*.53+w*(.37+.34*n),r*.53,n-1)
for a,h in [(1.04,6.7),(-1.35,4.7),(2.43,5.1),(-2.12,4.9)]:
    sector(a,19.84)
    tronco(Vector((0,0,.74)),Vector((-1.66,.28,h)),.51,3)
cierre('follaje')

# Hierbas largas, espigas y matas contra la base de los sillares.
for j in range(150):
    a=R(.1,tau-.44)
    sector(a,R(13.65,15.92))
    for i in range(12):
        x=R(-.38,.38)
        y=R(-.21,.21)
        h=R(.21,.87)
        dx=R(-.47,.47)
        c=tono((.24,.21,.079),R(.4,1.18))
        f=fila([(x-.026,y,0),(x+.026,y,0),(x+.017+dx*.3,y,h*.74),
                (x+dx,y+.02,h),(x-.017+dx*.3,y,h*.74)],c)
        F.append(f)
        if i%5==0:
            F.append(fila([(x+dx-.045,y,h-.14),(x+dx+.045,y,h-.1),(x+dx+.09,y,h+.11)],(.64,.44,.18)))
cierre('hierbas')

# Toda la corona arquitectónica se aleja sin mover los acueductos.
# Conservamos la densidad y la escala de las losas del centro.
for pieza in bpy.context.scene.objects:
    if pieza.name.startswith(('acueductos','suelo','acropolis')):
        continue
    pieza.location *= 1.3125
    pieza.data.transform(Matrix.Diagonal((1.3125,1.3125,1.25,1.)))

# Desplazamiento continuo en metros. Los bordes contiguos comparten las mismas fisuras.
from mathutils.noise import noise
for pieza in bpy.context.scene.objects:
    if not pieza.name.startswith(('graderio','columna','portico','galeria','cella','tambor','relieves')):
        continue
    for v in pieza.data.vertices:
        p = v.co+pieza.location
        escala = .49 if pieza.name.startswith(('graderio','relieves')) else 1.
        v.co.x += escala*(.094*noise(p*.88)+.034*noise(p*3.5))
        v.co.y += escala*(.107*noise(p*.77)+.046*noise(p*4.6))
        v.co.z += escala*(.105*noise(p*.6)+.048*noise(p*4.9))
    pieza.data.update()

# Canto picado de los sillares. El bisel real recibe luz tanto en el juego como en el FBX.
for o in list(bpy.context.scene.objects):
    if o.name.startswith(('columna','galeria','portico','cella','graderio')):
        mod = o.modifiers.new('Canto gastado','BEVEL')
        mod.width = .026
        mod.segments = 1
        mod.angle_limit = .8
        mod.use_clamp_overlap = True
        mod.harden_normals = True
        with bpy.context.temp_override(object=o,active_object=o):
            bpy.ops.object.modifier_apply(modifier=mod.name)

# Oclusión estática por vértice en los huecos, calculada contra toda la arquitectura.
# Se graba en Color para conservarla sin luces ni texturas auxiliares en ambos motores.
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
objetos = [o for o in bpy.context.scene.objects if not o.name.startswith(('acropolis','acueductos','hierbas','hiedra','pendon','follaje'))]
verts,caras = [],[]
for o in objetos:
    base = len(verts)
    verts.extend(o.location+v.co for v in o.data.vertices)
    caras.extend(tuple(base+i for i in f.vertices) for f in o.data.polygons)
arbol = BVHTree.FromPolygons(verts,caras)
rayos = [Vector((cos(i*2.4)*math.sqrt(1-((i+.5)/14)**2),sin(i*2.4)*math.sqrt(1-((i+.5)/14)**2),(i+.5)/14)) for i in range(14)]
for o in objetos:
    colores = o.data.color_attributes['Color'].data
    print('ARENA AO',o.name,len(o.data.vertices),flush=True)
    resultado = []
    for v in o.data.vertices:
        normal = v.normal.copy()
        pos = o.location + v.co + .032*normal
        sombra = 0
        for d in rayos:
            r = (d+normal*.84).normalized()
            if normal.dot(r)<.025:
                continue
            dist = arbol.ray_cast(pos,r,4.2)[3]
            if dist is not None:
                sombra += (1-dist/4.2)**1.36
        ao = max(.14, 1.-sombra*.089) if o.name != "suelo" else max(.27, 1.-sombra*.068)
        c = colores[v.index]
        resultado.extend((*(x*ao for x in c.color[:3]),1))
    colores.foreach_set('color',resultado)

base = os.path.abspath('salida/entornos/ocaso')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=base+'.blend', compress=True)
bpy.ops.export_scene.gltf(filepath=base+'.glb', export_vertex_color='ACTIVE', export_animations=False)
bpy.ops.export_scene.fbx(filepath=base+'.fbx', object_types={'MESH'}, mesh_smooth_type='FACE', colors_type='LINEAR', bake_anim=False, axis_forward='-Z', axis_up='Y')
print('ARENA', base, sum(len(o.data.loop_triangles) for o in bpy.data.objects), 'triángulos')
