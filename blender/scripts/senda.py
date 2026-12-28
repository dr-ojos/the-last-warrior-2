"""La Calzada del Abismo. Regenerar con sh taller.sh senda, sin tocar ocaso."""
import bpy, os, json, random
from math import cos, sin, tau, pi, ceil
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
verde=(.059,.109,.077)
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

# Losas trapezoidales encajadas en las curvas y las pendientes del perfil común.
for a,b in zip(perfil,perfil[1:]):
    if a[0]<18: continue
    for i in range(a[0],b[0]):
        x,y,w=perfil_en(i)
        n=max(4,round(w*1.44))
        cortes=[-1]+[(j+R(-.19,.19))*2/n-1 for j in range(1,n)]+[1]
        for j in range(n):
            color=tono(gris,R(.52,1.18))
            def capa(sep,h,c):
                pts=[]
                for k,t in [(j,1),(j+1,1),(j+1,0),(j,0)]:
                    z=i+t+sep*(1-2*t)
                    cx,cy,an=perfil_en(z)
                    u=cx+cortes[k]*an
                    pts.append((u+(sep if k==j else -sep),cy+h,z))
                return fila(pts,c)
            base=capa(.003,-.26,pizarra)
            medio=capa(.005,-.026,tono(color,.63))
            tapa=capa(R(.022,.049),R(-.005,.009),color)
            une(base,medio);une(medio,tapa);F.append(tapa)
        x1,y1,w1=perfil_en(i+1)
        cuerpo(fila([(x1-w1,y1-1.58,i+1),(x1+w1,y1-1.58,i+1),(x+w,y-1.58,i),(x-w,y-1.58,i)],pizarra),
               fila([(x1-w1,y1-.06,i+1),(x1+w1,y1-.06,i+1),(x+w,y-.06,i),(x-w,y-.06,i)],tono(acero,.25)))
        for signo in (-1,1):
            if i<35:continue
            for ancho,prof,h,c in [(.45,.12,.075,cal),(.072,.48,.015,bronce)]:
                def franja(q):
                    pts=[]
                    for l,t in [(-1,1),(1,1),(1,0),(-1,0)]:
                        cx,cy,an=perfil_en(i+t)
                        pts.append((cx+signo*(an-prof)+l*ancho/2,cy+q,i+t))
                    return fila(pts,c)
                cuerpo(franja(-.24),franja(h))
            if i%2==0 and R(0,1)>.36:
                bloque(x+signo*(w-.1),y,i+.5,.52,R(.24,.73),R(.71,1.4),tono(gris,R(.57,.87)))
    cierra('calzada')
# Contrafuertes, arcos de la ruta y balcones en ruinas.
for z in range(38,162,8):
    x,y,w=perfil_en(z)
    for s in (-1,1):
        bloque(x+s*(w-1.16),y-40,z,2.25,39,3.26,pizarra)
        bloque(x+s*(w-1.16),y-3,z,2.95,1.77,3.67,gris)
        if 82<z<113 or z in (46,78,118,150): continue
        columna(x+s*(w+.35),y-.09,z,R(1.6,9.4),R(.43,.77),True)
    arco(x,y-2.9-w,z,w-.8,2.81,gris)
cierra('pilares')
for z in (42,81,117,149):
    x,y,w=perfil_en(z)
    h=7.65 if z==81 else 5.85
    for lado in (-1,1):
        u=x+lado*(w+.68)
        bloque(u,y-2,z,2.14,h+2,2.86,gris)
        for frente in (1,-1):
            columna(u,y,z+1.56*frente,h-.71,.65)
        for j in range(7):
            bloque(u,y+j*h/7,z,2.42,.13,2.95,tono(cal,.72))
        bloque(u,y+h,z,2.94,.48,3.58,cal)
        if z==81:
            columna(u,y+h+.42,z,5.48,.77,True)
    arco(x,y+h,z,w,2.14,cal,z==117)
    if z!=117:
        for k in range(19):
            a,b=k*pi/19,(k+1)*pi/19
            def p(t,r):return (x+r*cos(t),y+h+r*sin(t))
            relieve([p(a,w-.1),p(a,w+.03),p(b,w+.03),p(b,w-.1)],z,2.49,oro)
        for s in (-1,1):
            bloque(x+s*(w+.62),y+h+.48,z,2.28,.54,2.97,bronce)
        relieve([(x-.56,y+h+w+.43),(x,y+h+w-.84),(x+.56,y+h+w+.43),(x,y+h+w+2.01)],z,2.59,oro)
    cierra('umbral')
# Reja de bronce que se levanta al caer el centinela.
for j in range(-8,9):
    x=-24+j*.522
    h=7.67+(4.35**2-(j*.522)**2)**.5
    torno(x,0,81,[(0,.02,oro),(.53,.145,oro),(.76,.095,bronce),(h+.14,.094,acero)],8)
for y in (1.35,5.1,7.32):
    bloque(-24,y,81,9.06,.17,.28,bronce)
for j in range(2):
    q=1.81-j*.31
    for a in range(4):
        def punta(t,d):return -24+cos(t*pi/2)*d,3.3+sin(t*pi/2)*d
        relieve([punta(a,q-.13),punta(a,q),punta(a+1,q),punta(a+1,q-.13)],81.22,.22,oro)
cierra('rastrillo')
# Faros de piedra y cobre. La llama se añade en Three.js.
for z in (38,51,67,85,95,108,121,131,145,157):
    x,y,w=perfil_en(z)
    for s in (-1,1):
        u=x+s*(w-.18)
        torno(u,y,z,[(-.6,.7,pizarra),(.19,.67,gris),(.28,.61,oro),(.38,.46,bronce),
          (.98,.31,acero),(1.07,.48,oro),(1.19,.6,bronce),(1.37,.72,oro),(1.39,.64,acero)],10)
        cierra('faro',centro=(u,y,z))
# Valles y agujas de basalto, con terrazas y santuarios lejanos.
def risco(x,z,r,h):
    n=rng.randint(7,12)
    forma=[R(.72,1.13) for _ in range(n)]
    a=None
    for y,k,t in [(-56,1.48,.62),(-18,1.1,.72),(h-3,.93,.67),(h,.77,.91)]:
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
for z in [45,96,155]:
    x,y,w=perfil_en(z)
    risco(x,z,w*1.43,y-1.03)
    for j in range(16):
        a=j*tau/16
        risco(x+w*cos(a),z+w*sin(a),R(1,3.1),y-R(.85,3.13))
for lado in (-1,1):
    for k in range(25):
        z=R(32,192)
        x=perfil_en(min(z,162))[0]+lado*R(28,86)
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
for z in (42,81,117,149):
    x,y,w=perfil_en(z)
    for s in (-1,1):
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
# Arces, matas de espigas y raíces en las islas.
def rama(p,v,r,k):
    q=p+v
    a=v.orthogonal().normalized()
    b=v.normalized().cross(a)
    def seccion(u,w):
        return fila([tuple(u+w*(a*cos(i*tau/7)+b*sin(i*tau/7))) for i in range(7)],(.075,.036,.052))
    une(seccion(p,r),seccion(q,r*.67))
    if k:
        for i in range(3):
            rama(q,v*.56+Vector((R(-1.33,1.33),R(-.81,.63),R(-1.22,1.22)))*(.55+k*.47),r*.57,k-1)
    else:
        for _ in range(38):
            x,y,z=q+Vector((R(-1.01,1.01),R(-.46,.46),R(-.97,.97)))
            a=R(0,tau)
            r=R(.12,.41)
            pts=[]
            for t in range(10):
                u=t*tau/10
                d=r*(.42 if t%2 else 1)
                pts.append((x+d*cos(u),y+d*sin(u+a),z+d*sin(u)))
            F.append(fila(pts,tono(rng.choice([(.65,.021,.027),(.97,.092,.014),(.34,.009,.028)]),R(.3,.96))))
for z,s in [(44,1),(49,-1),(92,-1),(104,1),(145,-1),(154,1)]:
    x,y,w=perfil_en(z)
    rama(Vector((x+s*(w+.52),y-1.82,z)),Vector((s*1.65,7.54,-1.44)),.72,3)
    cierra('arce')
for j in range(295):
    z=R(36,161)
    x,y,w=perfil_en(z)
    x+=rng.choice([-1,1])*(w-R(.18,.56))
    for i in range(13):
        u=x+R(-.32,.32)
        v=z+R(-.46,.46)
        F.append(fila([(u-.04,y-.05,v),(u+.04,y-.05,v),(u+R(-.32,.32),y+R(.13,.71),v+.16)],tono(verde,R(.51,2.61))))
cierra('hierba')
# Oclusión estática local de juntas y basamentos.
from mathutils.bvhtree import BVHTree
objetos=[o for o in bpy.context.scene.objects if o.name.startswith(('calzada','umbral','pilares','faro','roca'))]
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
