"""Explanada del ocaso. Metros, Z arriba, el sol hacia +Y. Regenerar con sh taller.sh ocaso."""
import bpy
import math
import os
import random
from math import pi, tau, sin, cos, tan

bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(216)
R = rng.uniform
pizarra = (.102, .108, .155)
sillar = (.29, .255, .29)
moldura = (.40, .35, .34)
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

def bloque(x,y,z,w,d,h,c=sillar):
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
torno(0,0,[(-2,16,basalto),(-.05,16,tono(basalto,.16))],128)
radios = [0,1.25,1.53,2.69,3.87,4.18,5.45,6.7,7.94,8.28,9.55,10.72,11.91,12.28,13.5,14.8,16]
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
        a,b = pi*(i+.012)/n,pi*(i+.988)/n
        clave = i == n//2
        def p(t,q):
            return (x+q*cos(t),z+q*sin(t))
        h = r+ancho
        q = h+(.14 if clave else 0)
        extruye([p(a,r),p(a,q),p(b,q),p(b,r)],y-(.12 if clave else 0),d,tono(moldura,R(.67,1.08)))
        if relleno and not rotos:
            u,v = p(a,h),p(b,h)
            extruye([v,u,(u[0],z+h+.2),(v[0],z+h+.2)],y+.19,d-.26,tono(sillar,R(.65,.94)))

def pilar(x,y,z,alto,r,roto=False):
    bloque(x,y,z,2.94*r,2.94*r,.25,basalto)
    bloque(x,y,z+.25,2.68*r,2.68*r,.19,moldura)
    torno(x,y,[(z+.44,1.34*r,sillar),(z+.56,1.29*r,moldura),(z+.69,r,sillar),
               (z+.74,1.09*r,bronce),(z+.81,1.09*r,basalto)])
    m = max(1,round((alto-1.44)/1.24))
    paso = (alto-(.82 if roto else 1.42))/m
    for k in range(m):
        a = z+.82+k*paso
        c = tono(moldura,R(.7,.98))
        q = r*(1-.09*k/m)
        torno(x,y,[(a,q,tono(c,.59)),(a+paso+.001,q-.012,c)],24,.086,.6 if roto and k==m-1 else 0)
    if not roto:
        a = z+alto
        torno(x,y,[(a-.61,r,basalto),(a-.52,1.1*r,bronce),(a-.47,r,sillar),
                   (a-.27,r*1.35,moldura),(a-.2,r*1.38,sillar)])
        bloque(x,y,a-.2,3*r,3*r,.2,moldura)

N = 28
radio = 23.5
w = 2*radio*tan(pi/N)
pisos = [0,0,0,0,3,2,2,1,0,2,3,2,2,0,0,0,3,2,0,1,2,0,0,0,3,2,1,0]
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
            arco(0,-1.06,z+2.9,1.97,.49,2.12,13,relleno=True)
            for lado in (-1,1):
                bloque(lado*(w/2-.06),0,z+2.9,.43,1.92,2.62,sillar)
            bloque(0,0,z+5.49,w+.24,2.62,.19,basalto)
            bloque(0,0,z+5.59,w+.32,2.85,.14,moldura)
            for j in range(9):
                bloque((j-4)*w/9,-1.1,z+5.19,.25,.42,.31,sillar)
        else:
            if k == pisos[i-1]-1:
                arco(0,-1.06,z+2.9,1.97,.49,2.12,13,rotos=4)
    for j in range(7):
        if not niveles and i in (0,1,2,3,13,14,15,21,22,23):
            continue
        for k in range(rng.choice([0,1,1,2,3,4])):
            bloque((j-3)*w/7,0,.82+5.56*niveles+(.19 if niveles else 0)+k*.34,w/7-.012,1.7,.333,tono(sillar,R(.57,.88)))
    if i%4==3:
        cierre('galeria')

# Restos de la columnata más próxima, aislados para poder ocultarlos al acercar la cámara.
for i,h in enumerate([2.4,7.9,7.9,3.8,6.4,1.6,8.2,4.7,2.3,6.5,6.5,2.8,8.6,3.9,7.6,1.7]):
    sector(tau*(i+.53)/16,14.9)
    pilar(0,0,0,h,.575,h<6)
    if i in (1,9):
        sector(tau*(i+1.03)/16,14.9*cos(pi/16))
        for k in range(4):
            bloque(0,0,h+k*.21,7.2-k*.08,1.48+.2*(k%2),.21, [basalto,moldura,sillar,moldura][k])
        sector(tau*(i+.53)/16,14.9)
    cierre('columna',centro=punto(0,0,0))

# Piedra desprendida en las gradas y en la base de las columnas.
for j in range(440):
    a = rng.randrange(16)+.53+R(-.44,.44)
    d = R(13.3,19.7)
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
        if R(0,1)>.39:
            hiedra(R(-1.7,1.7),-1.72,1.04+(k+1)*5.56,18)
for i in (2,14,22):
    sector(tau*i/N,22.4)
    for x in ([5.8,3.6] if i==2 else [-6,-2,4.5]):
        hiedra(x,-2.99,11.93,19)
cierre('hiedra')

# Hierba que ha echado raíces en las juntas del graderío.
for _ in range(200):
    d = R(13.9,19.4)
    sector(R(0,tau),d)
    z = max(0,min(5,math.floor((d-16)/.61)+1))*.165
    for j in range(19):
        x,y = R(-.64,.64),R(-.16,.16)
        dx,h = R(-.32,.32),R(.12,.54)
        pts = [(x-.035,y,z-.05),(x+.035,y,z-.05),(x+dx,y+R(-.23,.23),z+h)]
        f = fila(pts,tono((.17,.23,.103),R(.3,1.15)))
        F.extend([f,f[::-1]])
cierre('hierbas')

# Estandartes con bordes de hilo de oro, rasgados en tiras.
for i in [4,6,10,12,16,17,20,24,25,26]:
    sector(tau*(i-.5)/N,radio)
    z = .82+min(pisos[i],2)*5.56
    largo = R(3.4,5.3)
    bloque(0,-1.73,z,1.91,.11,.11,bronce)
    for j in range(12):
        x = (j-6)*.12
        def tela(t,h):
            return (t,-1.76-.22*h-.08*sin(9*t+h*4)-.16*h*sin(7*h),z-h*largo)
        punta = R(.79,.95)-.13*abs(x)
        for k in range(12):
            u,v = k/12,(k+1)/12 if k<11 else punta
            if k/12>punta:
                break
            col = bronce if j in (1,10) or k==1 else (.39,.012,.043)
            f = fila([tela(x,u),tela(x,min(v,punta)),tela(x+.12,min(v,punta+.045)),tela(x+.12,u)],col)
            F.extend([f,f[::-1]])
cierre('estandartes')

# Faroles de piedra con cubierta a cuatro aguas.
for i in range(12):
    sector(tau*(i+.48)/12,13.25)
    bloque(0,0,0,.87,.87,.14,basalto)
    torno(0,0,[(.14,.43,sillar),(.31,.23,moldura),(.78,.18,basalto),
               (.96,.46,sillar),(1.04,.44,basalto)],8)
    for x in [-.235,.235]:
        for y in [-.235,.235]:
            bloque(x,y,1.04,.064,.064,.56,basalto)
    torno(0,0,[(1.59,.72,basalto),(1.67,.79,moldura),(1.8,.39,basalto),(1.99,.14,sillar)],4)
    torno(0,0,[(1.96,.1,bronce),(2.06,.14,bronce),(2.25,.01,bronce)],8)
    cierre('farol',centro=punto(0,0,0))
    bloque(0,0,1.05,.415,.415,.53,(1,.52,.12))
    cierre('ascua',centro=punto(0,0,1.32))

# Pórticos del ágora. Las fachadas descansan en la grada exterior y miran al centro.
for idx in (2, 14, 22):
    sector(tau*idx/N,22.4)
    for j in range(4):
        bloque(0,.5,.8+j*.25,16.8-j*.48,7.4-j*.65,.26,tono(moldura,.72+j*.07))
    for j in range(6):
        x = (j-2.5)*2.68
        pilar(x,-1.55,1.8,8.45,.69)
        if j not in (1,4):
            pilar(x,2.3,1.8,R(2.7,6.9),.69,True)
    for j in range(12):
        x = (j-5.5)*1.33
        bloque(x,-1.56,10.25,1.32,2.08,.49,tono(moldura,R(.63,1)))
        bloque(x,-1.56,10.74,1.32,1.86,.75,tono(sillar,R(.51,.95)))
        if rng.random()>.18:
            for k in (-1,0,1):
                bloque(x+k*.17,-2.58,10.8,.12,.28,.64,moldura)
    bloque(0,-1.56,11.49,16.4,2.55,.25,moldura)
    bloque(0,-1.56,11.74,16.72,2.75,.14,basalto)
    for j in range(-9,9):
        x,u = j*.9,(j+1)*.9
        if j == -9 or (idx == 14 and j < -2) or (idx == 22 and j > 1):
            continue
        a,b = 14.65-abs(x)*.34,14.65-abs(u)*.34
        extruye([(x,11.88),(u,11.88),(u,b),(x,a)],-2.35,1.62,tono(sillar,R(.48,.69)))
        extruye([(x,a),(u,b),(u,b+.31),(x,a+.31)],-2.97,2.63,moldura)
    for j in range(12):
        a = tau*j/12
        def rayo(q,t):
            return (q*cos(t),13.08+q*sin(t))
        extruye([rayo(.25,a-.22),rayo(1.08 if j%2==0 else .72,a),rayo(.25,a+.22)],-2.57,.26,bronce)
    cierre('portico')

# Muros de las cellas. El de poniente se ha desplomado casi por completo.
for idx in (2,14,22):
    sector(tau*idx/N,22.4)
    for j in range(-7,8):
        h = (rng.randint(10,14) if idx==2 else rng.randint(4,10)) - max(0,5-abs(j))*2
        for k in range(max(0,h)):
            bloque(j*.95+(k%2)*.17,1.42,1.79+k*.59,.94,1.27,.58,tono(sillar,R(.48,.86)))
cierre('cella')

# Laderas escalonadas bajo los cimientos, cipreses y columnas partidas en la lejanía.
for i in range(80):
    sector(tau*i/80,31)
    torno(0,0,[(-35,12,basalto),(-6,9,sillar),(-2.6,6,basalto)],9,.14,3)
for i in range(34):
    sector(R(.28,tau-.35),R(39,68))
    h = R(-3,6)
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
for idx in (2,14,22):
    sector(tau*idx/N,22.4)
    for j in range(11):
        x = (j-5)*1.33
        if rng.random() < .21:
            continue
        extruye([(x-.28,11.1),(x,10.82),(x+.28,11.1),(x,11.38)],-2.61,.14,basalto)
        extruye([(x-.18,11.1),(x,10.92),(x+.18,11.1),(x,11.28)],-2.67,.14,bronce)
    for j in range(36):
        if (idx==14 and j<15) or (idx==22 and j>21):
            continue
        x = (j-17.5)*.43
        bloque(x,-2.57,11.88,.22,.42,.24,tono(moldura,R(.7,1)))
    for j in range(6):
        x = (j-2.5)*2.68
        for lado in [-1,1]:
            # Volutas sobre el ábaco.
            cx = x+lado*.68
            for k in range(12):
                def voluta(q,l):
                    t = l*tau/12
                    return (cx+q*cos(t),9.98+q*sin(t))
                extruye([voluta(.115,k),voluta(.248,k),voluta(.248,k+1),voluta(.115,k+1)],-2.66,.44,tono(moldura,.92))
    for k in range(48):
        a,b = tau*k/48,tau*(k+.93)/48
        def corona(q,t):
            return (q*cos(t),13.08+q*sin(t))
        extruye([corona(1.09,a),corona(1.14,a),corona(1.14,b),corona(1.09,b)],-2.48,.15,bronce)
cierre('relieves')

# Canto picado de los sillares. El bisel real recibe luz tanto en el juego como en el FBX.
for o in list(bpy.context.scene.objects):
    if o.name.startswith(('columna','galeria','portico','cella','graderio','farol')):
        mod = o.modifiers.new('Canto gastado','BEVEL')
        mod.width = .035 if not o.name.startswith('farol') else .016
        mod.segments = 1
        mod.angle_limit = .8
        mod.use_clamp_overlap = False
        mod.harden_normals = True
        with bpy.context.temp_override(object=o,active_object=o):
            bpy.ops.object.modifier_apply(modifier=mod.name)

# Oclusión estática por vértice en los huecos, calculada contra toda la arquitectura.
# Se graba en Color para conservarla sin luces ni texturas auxiliares en ambos motores.
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
objetos = [o for o in bpy.context.scene.objects if not o.name.startswith(('acropolis','ascua','hierbas','hiedra'))]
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
        ao = max(.27, 1.-sombra*.068)
        c = colores[v.index]
        resultado.extend((*(x*ao for x in c.color[:3]),1))
    colores.foreach_set('color',resultado)

base = os.path.abspath('salida/entornos/ocaso')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=base+'.blend', compress=True)
bpy.ops.export_scene.gltf(filepath=base+'.glb', export_vertex_color='ACTIVE', export_animations=False)
bpy.ops.export_scene.fbx(filepath=base+'.fbx', object_types={'MESH'}, mesh_smooth_type='FACE', colors_type='LINEAR', bake_anim=False, axis_forward='-Z', axis_up='Y')
print('ARENA', base, sum(len(o.data.loop_triangles) for o in bpy.data.objects), 'triángulos')
