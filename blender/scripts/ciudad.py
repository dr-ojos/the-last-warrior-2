"""Distrito de la Luna Roja. Coordenadas de juego en metros, fachadas hacia +Z."""
import bpy, os, json, random
from math import sin, cos, pi, atan, tau, hypot
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(1986)
R, elegir = rng.uniform, rng.choice
with open('three/src/combate/barrio.json') as f:
    barrio = json.load(f)
    via,ancho = barrio['via'],barrio['semiancho']

# Colores lineales. Las piezas emisivas se agrupan aparte para la luz nocturna.
tinta=(.028,.024,.043)
hierro=(.105,.135,.18)
madera=(.19,.069,.038)
laca=(.48,.044,.023)
teja=(.078,.102,.164)
cemento=(.31,.285,.32)
oro=(.65,.34,.102)
ambar=(1,.36,.094)
papel=(1,.67,.33)
rojo=(1,.036,.012)
celeste=(.039,.78,1)
rosa=(1,.012,.195)
violeta=(.32,.09,1)

def tono(c,v):
    return tuple(k*v for k in c)

mats=[]
for nombre in ('Distrito','Luminarias'):
    mat=bpy.data.materials.new(nombre)
    mat.use_nodes=True
    n=mat.node_tree
    nodo=n.nodes.new('ShaderNodeVertexColor')
    nodo.layer_name='Color'
    bs=n.nodes.get('Principled BSDF')
    n.links.new(nodo.outputs['Color'],bs.inputs['Base Color'])
    if mats:
        n.links.new(nodo.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=1
    mats.append(mat)
capas=[([],[],[],[]),([],[],[],[])]
id_farola=0
luces=[]
rotulos=[]
vidrios={}

def origen(x=0,z=0,a=0):
    global X,Z,A,S,C
    X,Z,A,S,C=x,z,a,sin(a),cos(a)
origen()

def mundo(x,y,z):
    return X+C*x+S*z,y,Z-S*x+C*z

def luz(x,y,z,c,r):
    luces.append([*mundo(x,y,z),*c,r])

def cartel(x,y,z,w,h,t,c,a=0):
    rotulos.append([*mundo(x,y,z),A+a,w,h,t,*c])

def cerrar(nombre):
    o=None
    for k,(vs,fs,cs,ids) in enumerate(capas):
        if not vs:continue
        m=bpy.data.meshes.new(('luz_' if k else '')+nombre)
        m.from_pydata(vs,[],fs)
        m.update()
        if any(ids):
            atributo=m.attributes.new('_FAROLA','FLOAT','POINT')
            atributo.data.foreach_set('value',ids)
        if k and vidrios:
            # UV local y tipo de carpintería. Los otros emisores quedan a cero.
            valores=[0.]*(3*len(vs))
            for indice,coordenadas in vidrios.items():
                valores[3*indice:3*indice+3]=coordenadas
            m.attributes.new('_CRISTAL','FLOAT_VECTOR','POINT').data.foreach_set('vector',valores)
            vidrios.clear()
        col=m.color_attributes.new('Color','FLOAT_COLOR','POINT')
        col.data.foreach_set('color',cs)
        m.color_attributes.active_color=col
        m.color_attributes.render_color_index=0
        m.materials.append(mats[k])
        o=bpy.data.objects.new(m.name,m)
        bpy.context.collection.objects.link(o)
        vs.clear();fs.clear();cs.clear();ids.clear()
    return o

def volumen(base,tapa,c,lit=False):
    vs,fs,cs,ids=capas[int(lit)]
    ids.extend([id_farola]*(len(base)+len(tapa)))
    i=len(vs)
    n=len(base)
    for cara,f in [(base,1 if lit else .54),(tapa,1)]:
        for p in cara:
            x,y,z=mundo(*p)
            vs.append((x,-z,y))
            cs.extend((*tono(c,f),1))
    for j in range(n):
        u,v=i+(j-1)%n,i+j
        fs.append((u,v,v+n,u+n))
    fs.extend([tuple(reversed(range(i,i+n))),tuple(range(i+n,i+2*n))])

def caja(x,y,z,w,h,d,c,lit=False):
    b=[(x+i*w/2,y,z+j*d/2) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]
    volumen(b,[(u,y+h,v) for u,_,v in b],c,lit)

def tubo(a,b,r,c,lit=False,n=8,r2=None):
    a,b=Vector(a),Vector(b)
    t=(b-a).normalized()
    u=t.orthogonal().normalized()
    v=t.cross(u)
    q=[u*cos(j*tau/n)+v*sin(j*tau/n) for j in range(n)]
    volumen([a+r*d for d in q],[b+(r2 or r)*d for d in q],c,lit)

def poste(x,y,z,r,h,c,lit=False,n=10):
    tubo((x,y,z),(x,y+h,z),r,c,lit,n)

def tejado(w,y,d,h,santuario=False):
    # Faldones de teja, limatesas y extremos levantados. En la galería
    # las cuatro esquinas se curvan hacia arriba a lo largo del alero.
    m=12 if santuario else 4
    def p(i,j,s):
        f=i*2/m-1
        return (w*.5*f*(1-j*.33), y+h*j**1.55+abs(f)**4*(.72 if santuario else .14)*(1-j*.65),s*d*(1-j)/2)
    for s in [-1,1]:
        for i in range(m):
            for k in range(3):
                q=[p(i,k/3,s),p(i+1,k/3,s),p(i+1,(k+1)/3,s),p(i,(k+1)/3,s)]
                if s<0:q.reverse()
                volumen([(a,b-.15,c) for a,b,c in q],q,tono(teja,.88+.08*k))
            a,b=p(i,0,s),p(i+1,0,s)
            tubo(a,b,.113,teja)
            if santuario:
                tubo((a[0],a[1]-.144,a[2]),(b[0],b[1]-.144,b[2]),.037,rojo,True)
        for i in [0,m]:
            for k in range(3):tubo(p(i,k/3,s),p(i,(k+1)/3,s),.13,hierro)
        for i in range(int(w*4)):
            a=p((i+.5)*m/int(w*4),0,s)
            tubo(a,p((i+.5)*m/int(w*4),1/3,s),.045,teja,False,6)
    tubo((-w*.36,y+h,0),(w*.36,y+h,0),.18,teja)
    if santuario:
        for s in (-1,1):
            tubo((s*w*.32,y+h,0),(s*w*.38,y+h+.6,0),.155,oro,False,8,.027)

def farol(x,y,z):
    poste(x,y-.42,z,.14,.84,tinta)
    for i,(a,b) in enumerate([(.125,.205),(.205,.238),(.238,.238),(.238,.205),(.205,.125)]):
        h=y-.35+.14*i
        primer=len(capas[1][0])
        tubo((x,h,z),(x,h+.14,z),a,(1,.09,.018),True,12,b)
        for j in range(24):vidrios[primer+j]=(j%12/12,(i+j//12)/5,3)
        poste(x,h,z,a+.004,.014,madera,False,12)
    luz(x,y,z,rojo,1.75)

def ventana(x,y,z,w,h,color,moderna=False):
    caja(x,y-.09,z,w+.18,h+.18,.16,tinta)
    vs,fs,cs,ids=capas[1]
    inicio=len(vs)
    for u,v in [(0,0),(1,0),(1,1),(0,1)]:
        a,b,d=mundo(x+w*(u-.5),y+v*h,z+.107)
        vidrios[len(vs)]=(u,v,2 if moderna else 1)
        vs.append((a,-d,b))
        cs.extend((*color,1))
        ids.append(0)
    fs.append(tuple(range(inicio,inicio+4)))
    mat=hierro if moderna else madera
    caja(x,y-.087,z+.122,w+.263,.082,.295,mat)
    caja(x,y+h+.015,z+.106,w+.246,.082,.236,mat)
    for lado in [-1,1]:
        caja(x+lado*(w/2+.039),y,z+.091,.083,h,.174,mat)
    n=max(2,int(w/(1.16 if moderna else .393)))
    for i in range(n+1):
        caja(x-w/2+w*i/n,y,z+.14,.062 if i%3==0 else .032,h,.081,mat)
    for t in ([.774] if moderna else [.278,.694]):
        caja(x,y+h*t,z+.146,w,.038,.064,mat)
# Escaparates en huecos de la fachada y seda sobre varillas. Una malla por atlas.
arte={'tiendas':([],[],[]),'estandartes':([],[],[])}
def lamina(tipo,k,x,y,z,w,h):
    vs,fs,uv=arte[tipo]
    tela=tipo=='estandartes'
    columnas,filas=(10,14) if tela else (1,1)
    n=len(vs)
    for j in range(filas+1):
        for i in range(columnas+1):
            u,v=i/columnas,j/filas
            pliegue=(1-v)*(.08*sin(14*u+3*v+k)+.09*sin(6*v+X)) if tela else 0
            a,b,c=mundo(x+w*(u-.5),y+v*h,z+pliegue)
            vs.append((a,-c,b))
            if tela:uv.append((.25*k+.005+.239*u,.012+.973*v))
            else:uv.append((.5*(k%2)+.005+.49*u,.5*(1-k//2)+.005+(.368 if k==3 else .49)*v))
            if i and j:
                q=n+j*(columnas+1)+i
                fs.append((q-columnas-2,q-columnas-1,q,q-1))

def exporta_arte():
    for tipo,(vs,fs,uv) in arte.items():
        m=bpy.data.meshes.new(tipo)
        m.from_pydata(vs,[],fs)
        m.update()
        capa=m.uv_layers.new(name='UVMap')
        for v in m.loops:capa.data[v.index].uv=uv[v.vertex_index]
        mat=bpy.data.materials.new(tipo)
        mat.use_nodes=True
        nodos=mat.node_tree
        tex=nodos.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(os.path.abspath('three/public/ciudad/'+tipo+'.png'))
        tex.image.pack()
        nodos.links.new(tex.outputs['Color'],nodos.nodes.get('Principled BSDF').inputs['Base Color'])
        m.materials.append(mat)
        o=bpy.data.objects.new(tipo,m)
        bpy.context.collection.objects.link(o)

def seda(x,y,z,w,h,k):
    tubo((x-w*.61,y+h,z),(x+w*.61,y+h,z),.05,oro)
    for sign in [-1,1]:
        poste(x+sign*w*.53,y+h,z,.036,.32,hierro)
    lamina('estandartes',k,x,y,z,w,h)

def puesto(x,w,k,variante=0):
    # Entramado, dintel, mostrador y taburetes de los locales abiertos.
    caja(x,.135,.24,w+.18,2.61,.42,tinta)
    lamina('tiendas',k,x,.16,.456,w,2.55)
    fachadas.entrada(x,w,k,variante)
    for s in [-1,1]:
        caja(x+s*(w*.5+.05),.13,.52,.12,2.73,.21,madera if k%2==0 else hierro)
        caja(x+s*w*.495,.21,.575,.022,2.43,.03,oro if k%2==0 else teja)
    caja(x,2.705,.53,w+.26,.15,.42,madera if k%2==0 else hierro)
    if k==3:
        caja(x,2.888,1.058,w*.918,.785,.105,tinta)
        cartel(x,3.275,1.122,w*.887,.728,'ゲームセンター',rosa)
    if k==0:
        caja(x,1.03,.688,w*.57,.108,.59,madera)
        for a in [-.68,0,.68]:
            poste(x+a,.15,1.26,.069,.53,hierro)
            poste(x+a,.66,1.26,.235,.095,laca)
            poste(x+a,.12,1.26,.189,.07,tinta)
    elif k==2:
        for a in [-.66,.66]:
            poste(x+a,.13,1.03,.34,.79,tono(madera,1.42),False,16)
            for alto in [.21,.48,.83]:poste(x+a,alto,1.03,.35,.047,oro,False,16)
    luz(x,1.66,1.01,[ambar,celeste,rojo,rosa][k],5.71)

def lateral_local(w,profundo,h,moderna,c):
    # La medianera que da a una bocacalle se ve de frente al girar.
    x,z,a=X,Z,A
    for signo in [-1,1]:
        origen(*[mundo(signo*w*.5,0,-profundo/2)[k] for k in (0,2)],a+signo*pi/2)
        t=profundo*.4
        caja(0,.08,.03,profundo,.52,.1,hierro)
        for u in [-t,t]:
            poste(u,.14,.14,.067,h,hierro if moderna else madera,False,6)
            for y in [.49,1.77,2.96]:poste(u,y,.14,.094,.08,oro,False,6)
        for y in range(0,int(h)-2,3):
            caja(0,y+2.67,.08,profundo,.14,.24,hierro if moderna else madera)
            ventana(0,y+1.21,.065,profundo*.59,1.13,tono(c,.18 if moderna else .074),moderna)
            if moderna:caja(0,y+2.66,.214,profundo*.83,.042,.04,c,True)
        caja(-t*.5,.42,.18,1.18,.6,.52,cemento)
        for i in range(6):caja(-t*.5,.49+i*.079,.45,.93,.033,.043,hierro)
        if moderna:
            caja(t*.73,1.01,.33,.67,2.51,.19,tinta)
            cartel(t*.73,2.26,.44,.61,2.29,'電脳',c)
        else:
            seda(t*.66,.32,.39,.74,2.26,int(abs(x+z))%4)
        origen(x,z,a)

def vivienda(w,moderna,nombre,neon):
    pisos=rng.randint(3,5) if moderna else elegir([1,2,2,2])
    if S<-.8:pisos=1
    h=pisos*3.12
    local=S>.7 and (moderna or int(Z)%4!=0) and not (moderna and 92<Z<112)
    detalle=(int(Z/7)+int(X))%2
    tipo=(1 if moderna else 0)+2*detalle
    if local:
        puesto(-.145*w,.567*w,tipo,int(abs(X+Z))%4)
        if tipo%2:neon=celeste if tipo==1 else rosa
        if int(Z)%3!=1:
            seda(w*.311,.365,.98,1.04,2.17,(int(Z/9)+1)%4)
    pared=elegir([hierro,teja,cemento]) if moderna else elegir([madera,(.53,.395,.31),(.31,.21,.16)])
    caja(0,0,-3.4,w,h,6.8,pared)
    caja(0,.09,0,w,.34,.22,hierro)
    for i in range(pisos):
        y=i*3.12
        caja(0,y+2.88,0,w,.24,.34,tinta)
        for x in [-w*.485,0,w*.485]:caja(x,y,.07,.17,3.09,.17,hierro if moderna else madera)
        for s in [-1,1]:
            puerta=s<0 and not i
            c=tono(elegir([celeste,papel,violeta]) if moderna else ambar,R(.08,.31) if not i or R(0,1)<.54 else .021)
            ventana(s*.24*w,y+(.22 if puerta else .75),.095,w*.398,2.26 if puerta else 1.54,c,moderna)
            if puerta:
                caja(-.24*w,.12,.42,w*.448,.1,.78,cemento)
                if not moderna:
                    for j in range(5):
                        x=-w*.24+(j-2)*w*.079
                        caja(x,1.89+R(0,.05),.46,w*.075,.56,.048,laca if nombre else teja)
                        caja(x,1.94,.493,w*.071,.03,.02,oro)
        if local and not i and not moderna:
            # Segunda línea de madera bajo las tejas.
            caja(0,2.84,.43,w,.13,1.01,madera)
        if moderna:
            caja(0,y+2.66,.31,w,.18,.85,hierro)
            if i<2 or i==pisos-1:caja(0,y+2.65,.752,w,.053,.04,neon,True)
            if i and i%2:
                caja(0,y+.03,.46,w,.14,1.05,teja)
                for j in range(19):caja(w*(j/18-.5),y+.14,.95,.038,.89,.04,hierro)
                caja(0,y+1,.95,w,.066,.09,hierro)
        elif not i:
            q=[(-w/2,2.63,1.19),(w/2,2.63,1.19),(w/2,3.18,-.04),(-w/2,3.18,-.04)]
            volumen([(x,v-.1,z) for x,v,z in q],q,teja)
            for j in range(int(w*5)):
                x=j/5-w/2
                tubo((x,2.63,1.19),(x,3.18,0),.051,teja,False,6)
            for j in range(int(w*2)):
                caja(j*.5-w/2+.2,2.46,.55,.095,.13,1.1,madera)
            cantidad=elegir([1,2,4])
            for j in range(1 if local else cantidad):farol(w*.425-j*.61,2.02,1.23)
        else:
            for j in range(int(w*6)):caja(j/6-w/2,y+.53,.42,.046,1.6,.055,madera)
            caja(0,y+.49,.37,w,.11,.43,madera)
    if moderna:
        caja(0,h,-3.4,w+.24,.36,7.14,cemento)
        caja(-.18*w,h,-3,2.8,1.5,3,hierro)
        caja(.415*w,3,.28,.088,h-3,.09,neon,True)
    else:
        origen(X-3.4*S,Z-3.4*C,A)
        tejado(w+.43,h+.17,8.8,1.67)
        origen(X+3.4*S,Z+3.4*C,A)
    if nombre:
        lateral_local(w,6.8,h,moderna,neon if moderna else ambar)
    # Zócalo de tablas y máquina de bebidas junto a la entrada.
    for j in range(14):
        caja(w*(.045+j*.027),.28,.18,.04,.46,.062,madera if not moderna else hierro)
    if moderna and S>0 and not local:
        x=-w*.37
        caja(x,.14,.74,1.16,1.98,.88,laca)
        caja(x,.93,1.19,1.02,1.05,.04,tono(celeste,.38),True)
        caja(x,.39,1.19,.82,.22,.056,tinta)
        for j in range(3):
            caja(x,.91+j*.34,1.24,1.04,.047,.084,hierro)
            for k in range(6):
                u=x-.41+k*.163
                poste(u,.98+j*.34,1.22,.052,.19,[rojo,ambar,celeste,papel][(j+k)%4],True)
        luz(x,1.54,1.32,celeste,2.2)
    if local and tipo in (0,2):
        for j in range(4):
            x=-w*.387+j*.41
            poste(x,.16,1.99,.042,.63,madera)
            poste(x,.73,1.99,.07,.087,oro)
        caja(-w*.387+.612,.63,1.99,1.47,.074,.08,madera)
    # Bajante, compresor de climatización, rejilla y conducciones.
    x=w*.427
    poste(x,.1,.43,.07,h,hierro)
    if local and int(Z)%3!=1:
        caja(x,.13,.34,.36,.36,.38,hierro)
    elif int(Z)%3==1:
        caja(x-.68,.18,.51,1.04,.72,.54,cemento)
        tubo((x-.76,.54,.79),(x-.76,.54,.82),.298,tinta,False,16)
        for j in range(10):caja(x-.76,.26+.062*j,.83,.6,.022,.035,hierro)
    elif int(Z)%3==2:
        caja(x-1.23,.14,.78,2.01,.39,.59,madera)
        caja(x-1.23,.53,.78,1.94,.03,.52,tinta)
        for k in range(11):
            a=x-.4-.163*k
            h=.96+.33*sin(k*23+X)
            tubo((a,.54,.78),(a,h,.78),.023,(.21,.28,.145))
            for j in range(7):
                b=h-.052*j
                t=j*2.4+k
                tubo((a,b,.78),(a+.23*cos(t),b+.138,.78+.23*sin(t)),.066,(.084,.195,.12),False,4,.003)
    else:
        for k in range(3):
            a=x-.45-.53*k
            caja(a,.15,.67,.47,.65,.51,teja)
            caja(a,.8,.67,.5,.051,.55,hierro)
            caja(a,.59,.94,.32,.11,.022,oro if k==1 else cemento)
    if nombre and S>0:
        alto=3.54 if moderna else 2.42
        x=.355*w
        y=3.2+alto/2
        for v in (-1,1):caja(x,y+v*alto*.39,.9,.12,.096,1.95,hierro)
        caja(x,3.2,1.56,.26,alto,1.06,tinta)
        for s in (-1,1):
            cartel(x+s*.139,y,1.56,1.05,alto,nombre,neon,s*pi/2)
        luz(x,y,1.83,neon,5)
        if moderna and tipo!=3:
            cartel(-w*.15,3.28,.8,w*.62,.868,nombre,neon)
            luz(-w*.15,3,.89,neon,4.5)
        elif w>5 and not local:
            caja(-w*.24,2.245,1.21,2.52,.66,.105,tinta)
            cartel(-w*.24,2.575,1.27,2.42,.614,nombre,neon)
    luz(0,1.5,.61,neon if moderna else ambar,4)

farolas=[]
def farola():
    global id_farola
    id_farola=len(farolas)+1
    # Fuste de fundición, molduras de latón y tirantes dobles en arco.
    fundicion=(.064,.085,.116)
    laton=(.54,.31,.107)
    globo=(1,.804,.52)
    z=2.32
    perfil=[(0,.25),(.19,.25),(.24,.207),(.34,.195),(.97,.155),
            (1.05,.172),(1.14,.118),(4.49,.082),(4.58,.119),(4.72,.118),
            (4.81,.085),(5.86,.085),(5.93,.144),(6.02,.087),(6.21,.012)]
    for j,((a,r),(b,t)) in enumerate(zip(perfil,perfil[1:])):
        tubo((0,a,0),(0,b,0),r,laton if j in (1,4,8,11) else fundicion,False,12,t)
    for a in [.31,1.19,4.76,5.88]:poste(0,a,0,.199 if a<1 else .121,.038,laton,False,12)
    for a in [.68,.81]:poste(0,a,0,.187,.057,tono(ambar,.58),True)
    for i in range(10):
        t=i*tau/10
        poste(.105*cos(t),1.21,.105*sin(t),.017,3.31,hierro,False,5)
    for j in range(12):
        def punto(i):
            a=i*pi/24
            return (0,4.48+1.4*sin(a),1.53*(1-cos(a)))
        tubo(punto(j),punto(j+1),.077,hierro)
    tubo((0,5.89,-.26),(0,5.89,z),.073,fundicion)
    tubo((0,5.86,0),(0,5.47,.47),.04,laton)
    tubo((0,5.89,z),(0,5.53,z),.076,laton)
    for j in range(16):
        a,b=j*tau/16,(j+1)*tau/16
        tubo((0,5.53+.197*sin(a),.807+.197*cos(a)),(0,5.53+.197*sin(b),.807+.197*cos(b)),.029,laton,False,6)
    # Sombrerete de chapa, visera y difusor de vidrio facetado visto también desde arriba.
    foco=[(4.93,.082),(5.01,.195),(5.18,.343),(5.32,.339),(5.34,.496),
          (5.41,.512),(5.46,.391),(5.61,.178),(5.7,.102)]
    for j,((a,r),(b,t)) in enumerate(zip(foco,foco[1:])):
        c=[laton,globo,globo,papel,laton,fundicion,hierro,laton][j]
        tubo((0,a,z),(0,b,z),r,c,j in (1,2,3),16,t)
    poste(0,5.405,z,.515,.036,papel,True,16)
    for j in range(8):
        a=j*pi/4
        tubo((.19*cos(a),5, z+.19*sin(a)),(.38*cos(a),5.34,z+.38*sin(a)),.014,fundicion,False,5)
        tubo((.172*cos(a),5.63,z+.172*sin(a)),(.454*cos(a),5.44,z+.454*sin(a)),.017,laton,False,5)
    farolas.append([*mundo(0,5.12,z),S,C])
    luz(0,5.14,z,papel,7)
    id_farola=0

def cable(a,b,flecha):
    p=a
    for j in range(1,13):
        t=j/12
        q=tuple(u+t*(v-u)-(4*t*(1-t)*flecha if i==1 else 0) for i,(u,v) in enumerate(zip(a,b)))
        tubo(p,q,.021,tinta,False,5)
        p=q

comercios=['月光','居酒屋','電脳','未来','酒場','夜市','温泉','珈琲','東京','一番街','雷神','入口','食堂','旅館','花火','新宿']
rejillas=[]

# Galerías y zaguanes de las calles secundarias. Origen en el centro del
# borde de la calzada, eje local +Z hacia la calle y -Z hacia la manzana.
def expendedora(x,frente):
    caja(x,.15,.86,1.29,2.08,.8,frente)
    caja(x,1.05,1.282,1.13,1.05,.05,tinta)
    caja(x,2.121,1.259,1.327,.118,.316,hierro)
    caja(x,2.109,1.373,1.103,.027,.057,tono(papel,.56),True)
    for s in [-1,1]:
        caja(x+.594*s,.238,1.283,.047,1.881,.094,fachadas.aluminio)
        caja(x+.493*s,.135,.921,.14,.049,.711,tinta)
    for j in range(3):
        y=1.11+.32*j
        caja(x,y,1.33,1.09,.047,.12,hierro)
        caja(x,y+.039,1.385,1.086,.009,.015,tono(papel,.47),True)
        for k in range(7):
            u=x+(k-3)*.146
            bebida=elegir([celeste,papel,rojo,ambar])
            alto=.176+.029*((j+k)%2)
            poste(u,y+.046,1.348,.051,alto,tono(bebida,.73),False,8)
            poste(u,y+.089,1.348,.054,.071,tono(bebida,.54),True,8)
            poste(u,y+.046+alto,1.348,.033,.023,fachadas.aluminio,False,8)
            caja(u,y+.024,1.398,.033,.012,.016,celeste if j==0 else rojo,True)
    caja(x,.348,1.284,.926,.321,.054,hierro)
    caja(x,.389,1.319,.813,.206,.034,tinta)
    caja(x,.571,1.355,.824,.061,.078,fachadas.aluminio)
    for k in range(5):caja(x,.192+.031*k,1.275,.651,.016,.047,tinta)
    caja(x+.42,.81,1.32,.22,.29,.12,hierro)
    caja(x+.42,.93,1.39,.16,.052,.02,celeste,True)
    tubo((x+.42,.85,1.387),(x+.42,.85,1.412),.045,fachadas.aluminio,False,10)
    caja(x+.42,.843,1.426,.061,.012,.014,tinta)
    cartel(x-.19,.84,1.29,.68,.25,'冷茶',papel)
    luz(x,1.4,1.67,celeste,3.25)

def galeria(x,z,ang,largo,estilo,bajo,variante):
    if largo<2:return
    origen(x,z,ang)
    n=max(1,round(largo/6.6))
    paso=largo/n
    for j in range(n):
        dx=(j+.5)*paso-largo/2
        origen(x+cos(ang)*dx-sin(ang)*.72,z-sin(ang)*dx-cos(ang)*.72,ang)
        w=paso-.12
        cyber=estilo in ('arcade','estacion','avenida')
        mercado=estilo in ['mercado','pasaje']
        c=elegir([violeta,rosa,celeste]) if cyber else elegir([ambar,rojo,papel])
        pisos=(rng.randint(4,7) if cyber else elegir([2,3,3,4])) if not bajo else (2 if cyber else 1)
        h=3.18*pisos
        pared=elegir([teja,hierro,cemento]) if cyber else elegir([madera,(.39,.24,.17),(.37,.32,.26)])
        pared=tono(pared,[.82,1.24,.92,1.09][variante])
        caja(0,0,-2.32,w,h,4.64,pared)
        caja(0,.08,0,w,.34,.19,hierro)
        caja(0,2.85,.21,w,.28,.66,tinta)
        for k in [-1,1]:
            caja(k*(w*.5-.1),.13,.1,.17,h-.13,.19,hierro if cyber else madera)
        tipo=None
        if w>4.6 and (mercado or cyber or j%2==0):
            rng.randint(0,1)  # Mantener la secuencia de la manzana.
            tipo=(1 if cyber else 0)+2*((variante%2+int(estilo in ('bano','estacion')))%2)
            puesto(-w*.105,w*.59,tipo,variante)
            if variante==1:expendedora(.305*w,laca if cyber else cemento)
            else:seda(.32*w,.32,.74,.99,2.28,rng.randint(0,3))
        else:
            ventana(0,.46,.04,w*.83,1.94,tono(ambar,R(.06,.23)))
            for k in range(6):
                caja(w*(k-2.5)*.136,1.85,.36,w*.127,.76,.07,teja if j%2 else laca)
            caja(0,.13,.45,w*.84,.19,.94,madera)
        for k in range(1,pisos):
            fachadas.planta(w,k,estilo,variante,c,tono(c,R(.028,.20)))
        if cyber:
            caja(0,h,-2.2,w+.15,.24,5.14,hierro)
            caja(0,h+.24,-2,2.4,1.13,2.18,teja)
            caja(.45*w,.32,.23,.057,h-.33,.08,c,True)
            for altura in ([2.74,3.08] if variante%2 else [2.885]):
                caja(0,altura,.61,w,.044,.06,tono(c,.68),True)
            nombre=elegir(['電脳商店','ゲーム館','中央電器','音楽堂','未来商会','新宿電気'])
            if tipo!=3:
                caja(-.08*w,2.939,.881,w*.584,.862,.144,tinta)
                cartel(-.08*w,3.372,.962,w*.563,.766,nombre if tipo!=1 else ['電脳商店','電気市場','中央電器','電脳通信'][variante],c)
        else:
            fachadas.visera(w,variante,mercado or estilo=='pasaje')
            caja(0,h,-2.1,w+.17,.22,5.32,teja)
            if variante%2:
                caja(0,h+.22,-2,w*.78,.81,3.41,madera)
                caja(0,h+1,-2,w*.86,.13,3.9,teja)
            else:
                ox,oz,a=X,Z,A
                origen(ox-2.08*S,oz-2.08*C,a)
                tejado(w+.19,h+.278,5.65,1.26)
                origen(ox,oz,a)
            if mercado or j%2==0:
                farol(w*.39,1.91,1.34)
                nombre=elegir(['うどん','夜市','酒場','寿司','そば','珈琲'])
                if tipo==0:nombre=['らーめん','麺屋','中華そば','麺処'][variante]
                if tipo==2:nombre=['居酒屋','酒場','地酒','酒処'][variante]
                caja(-.09*w,2.599,1.425,2.536,.687,.11,fachadas.nogal)
                cartel(-.09*w,2.938,1.489,2.41,.579,nombre,papel)
            elif estilo=='bano':
                cartel(0,2.94,1.4,1.3,.79,'ゆ',celeste)
        if cyber:
            # Directorios verticales y cajas de luz adosadas a los pilares.
            rotulo=elegir(['夜間食堂','映画劇場','電気街','音楽堂','東京駅前','漫画喫茶','中央銀行','遊技場','百貨店'])
            alto=min(6.8,h-1.68)
            lateral=w*.41
            caja(lateral,1.5,.93,1.03,alto,.42,tinta)
            cartel(lateral,1.5+alto*.5,1.16,.97,alto-.1,rotulo,c)
            if len(rotulo)<4:
                for y in [1.98,alto+1.02]:
                    for t in [-1,0,1]:caja(lateral,y+.092*t,1.18,.43-.09*abs(t),.023,.027,c,True)
            for signo in [-1,1]:
                caja(lateral+.512*signo,1.49,1.147,.054,alto,.095,fachadas.aluminio)
            if variante==3:fachadas.compresor(-.324*w,3.994,.331)
            for y in (1.5,1.5+alto):
                caja(lateral,y,1.12,1.07,.052,.1,c,True)
            if variante in (0,2) and pisos>=3:
                caja(0,4.04,.71,w*.64,2.12,.17,tinta)
                cartel(0,5.1,.82,w*.62,2.02,elegir(['新宿','銀座','映画','秋葉原','東京','渋谷','電車']),elegir([celeste,ambar,papel,rosa]))
            if estilo=='avenida':
                for k in (0,1,2):
                    caja(-w*.42,.72+k*.56,.61,.8,.5,.24,hierro)
                    cartel(-w*.42,.97+k*.56,.75,.77,.46,['駅','地下','入口'][k],papel)
                caja(0,3.88,.48,w*.68,.085,.06,celeste,True)
            luz(lateral,2.75,1.52,c,5.1)
        if (j==0 or j==n-1) and estilo in ('pasaje','bano','estacion','avenida','arcade'):
            lateral_local(w,4.64,h,cyber,c if cyber else ambar)
        if cyber:
            # Condensadores, persianas de ventilación y canaletas de azotea.
            for u in [-.76,.76]:
                caja(u,h+1.37,-2,1.11,.23,1.14,hierro)
                poste(u,h+1.61,-2,.46,.044,tinta,False,12)
                for k in range(7):caja(u,h+1.66,-2+.116*(k-3),.81,.028,.034,teja)
            for k in range(2):
                tubo((-w*.4,h+.31,-.41+k*.14),(w*.4,h+.31,-.41+k*.14),.062,hierro,False,6)
            poste(w*.37,h+.22,-3.6,.051,2.23,hierro,False,6)
            poste(w*.37,h+2.45,-3.6,.062,.11,rojo,True,6)
        # Apliques flanqueando la zona de paso y placa del edificio.
        if variante in (0,2) and not cyber:
            farol(-w*.386,1.88,1.298)
        elif cyber:
            caja(-w*.412,2.541,.462,.51,.193,.506,tinta)
            caja(-w*.412,2.529,.58,.394,.023,.202,tono(papel,.71),True)
            luz(-w*.412,2.41,.67,papel,2.35)
        # Bajantes, abrazaderas y cajas de acometida.
        poste(-w*.436,.15,.28,.067,h,hierro,False,6)
        for y in [.5,2.26]:poste(-w*.436,y,.28,.086,.06,oro,False,6)
        caja(-w*.399,.69,.28,.35,.57,.23,teja)
        luz(0,2.33,1.1,c,4.48)
    cerrar('galeria_'+estilo)

import sys
sys.path.insert(0,os.path.dirname(__file__))
import fachadas
from manzanas import construir as construir_manzanas
construir_manzanas()

# Puerta de entrada y pabellón del fondo.
def puerta(grande):
    w=13 if grande else (ancho+.42)*2.5
    for s in [-1,1]:
        x=s*w*.4
        poste(x,0,0,.54,1,hierro)
        poste(x,.84,0,.39,6.43,laca)
        for y in [1,1.24,4.8,6.1]:poste(x,y,0,.43,.12,oro)
        if grande:
            for j in range(3):
                caja(x,j*3+6,0,1,.16,1.2,madera)
        farol(x-s*.8,4.62,.47)
    caja(0,5.04,0,w+.56,.35,.55,laca)
    caja(0,5.43,0,w-.74,.048,.5,rojo,True)
    caja(0,6.36,0,w+1.4,.36,.95,laca)
    caja(0,5.16,.45,1.66,1.56,.25,tinta)
    cartel(0,5.92,.59,1.52,1.43,'闘',ambar)
    if not grande:
        cartel(-w*.403,3.06,.51,1.07,3.41,'闘技場',rojo)
        cartel(w*.403,3.06,.51,1.07,3.41,'闘技場',rojo)
        tejado(w+2.2,6.95,3.65,1.05,True)
        return
    caja(0,.05,-1.5,w,.47,4.7,hierro)
    caja(0,.52,-2,w,5.76,3.3,madera)
    for i in range(3):
        y=6.6+i*3.75
        d=w-i*2
        caja(0,y,-2.21,d,3.06,6.31,madera)
        for j in [-1,1]:
            ventana(d*.33*j,y+.43,1,d*.24,1.98,ambar)
            for k in range(3):farol(j*(d*.46-k*.73),y+1.88,1.63)
        caja(0,y+.23,1.18,d+1,.26,1.99,laca)
        tejado(d+4,y+3.16,7.4,1.84,True)
    for j in [-1,1]:
        seda(j*5.02,1.19,1.55,1.78,5.25,2)
        for k in range(5):
            farol(j*(2.13+k*.52),4.38,.58)
    for j in range(9):
        caja((j-4)*.32,.56,-.19,.17,4.46,.22,oro if j in (0,4,8) else laca)
    for x in [-3.6,-2.1,2.1,3.6]:
        ventana(x,1.17,-.22,1.13,2.93,tono(rojo,.63))
    poste(0,18.58,0,.13,3.17,oro)
    for j in range(7):poste(0,18.9+j*.31,0,.6-j*.067,.09,oro)
    cartel(0,9.71,4,5.62,5.62,'紋',rojo)
    luz(0,9.72,4.12,rojo,13)

origen(0,23.5)
puerta(False)
cerrar('portal')
origen(0,-26)
puerta(True)
cerrar('torreon')
for i in range(1,16):
    if i in (1,8,15):continue
    a=tau*i/16
    origen(sin(a)*24,cos(a)*24,pi+a)
    for j in range(6):
        z=3.4-.83*j
        caja(0,-.05,z,8.41+j*.33,.42+j*.38,.85,hierro)
        caja(0,.31+j*.38,z+.416,8.08+j*.33,.066,.065,cemento)
    caja(0,0,-4.33,10.25,6.5,5.64,madera if i%3 else hierro)
    ventana(0,3.22,-1.43,8.93,2.13,tono(ambar if i%3 else celeste,.45))
    for x in [-4.67,0,4.67]:
        poste(x,2,-.54,.18,4.38,laca)
    for j in range(4):farol(-3.3+j*2.2,5.25,-.15)
    caja(0,5.82,-.32,9.8,.28,1,madera)
    caja(0,2.69,-.38,9.8,.13,.19,laca)
    for j in range(28):caja(-4.76+j*.35,2.15,-.38,.06,.66,.09,laca)
    caja(0,.26,3.85,8.095,.052,.06,rojo,True)
    luz(0,1,3.79,rojo,5)
    for j in [-1,1]:
        seda(j*3.94,2.64,.27,1.26,3.1,(i//2+1)%4)
    if i%3:
        origen(X-3*S,Z-3*C,A)
        tejado(10.02,6.37,8.1,1.76)
    else:
        cartel(0,6.1,.26,6.32,1.53,comercios[i],celeste)
        luz(0,6.1,.44,celeste,8)
        farola()
    if i in (2,14):
        # Laterales de la boca de acceso.
        sign=1 if i==2 else -1
        origen(sign*13.3,19.96,pi)
        caja(0,0,0,9.42,3.64,2.88,madera)
        ventana(0,.83,1.46,7.84,2,tono(ambar,.22))
        tejado(10.31,3.85,4.6,1.24)
        for k in [-1,1]:farol(k*3.75,3.12,1.82)
    if i%4==3:cerrar('gradas')
cerrar('gradas')

# Torres a distintas distancias, antenas, luces de posición y anuncios altos.
def torre(w,h):
    c=elegir([celeste,violeta,rosa])
    caja(0,0,-5,w,h,10,tono(teja,R(.28,1)))
    for k in range(6):
        caja(w*(k-2.5)*.18,.1,.055,.17,h,.21,hierro)
    for k in range(int(h/2.9)):
        caja(0,k*2.9-.13,.08,w,.23,.28,tinta)
    
    caja(0,h,-5,w*.6,2,6,hierro)
    if R(0,1)<.53:
        poste(0,h,-5,.13,8,hierro)
        poste(0,h+8,-5,.18,.37,rojo,True)
    if R(0,1)<.66:
        caja(.44*w,5,.14,.15,h-5,.24,c,True)
        caja(0,h-.4,.12,w,.14,.14,c,True)
    for j in range(2,int(h/2.9)):
        y=j*2.9
        for k in range(5):
            if R(0,1)<.45:continue
            caja(w*(k-2)*.176,y,.058,w*.103,R(.31,.88),.12,tono(elegir([papel,c,celeste]),R(.044,.29)),True)
    if R(0,1)<.53:
        nombre=elegir(comercios)
        if Z<12 and int(abs(X))%3!=0:
            ancho_tela=min(w*.62,h*.23)
            lamina('estandartes',int(abs(X))%4,0,6,.32,ancho_tela,ancho_tela*3.06)
        else:cartel(-w*.24,h*.61,.23,w*.34,12,nombre,c)

for i in range(34):
    a=(i+R(-.19,.19))*tau/34
    if cos(a)>.46 or sin(a)>.5:continue
    r=R(34,57)
    origen(sin(a)*r,cos(a)*r,pi+a)
    torre(R(8,15),R(21,71))
    if i%6==0:cerrar('horizonte')
cerrar('horizonte')
for x,a in [(-34,pi/2),(236,-pi/2)]:
    for z in range(45,150 if x<0 else 280,14):
        origen(x+R(-5,5),z,a)
        torre(R(10,16),R(19,59))
    cerrar('horizonte')
for x in range(59,218,14):
    origen(x,-19,0)
    torre(R(10,16),R(19,55))
cerrar('horizonte')
# El arrabal se construye después de las manzanas para conservar su semilla.
from suburbio import construir
construir(barrio)
origen()
fondo=barrio['suburbio']['camino'][-1][0]+24
caja(96,-.21,(fondo-50)/2,320,.21,fondo+50,hierro)
suelo=cerrar('asfalto')
# Marcadores en el propio GLB para que el rotulado y la luz sigan a su fachada.
suelo['farolas']=json.dumps(farolas)
suelo['rejillas']=json.dumps(rejillas)
# Segmentos en coordenadas de juego para reflejar los locales de enfrente.
# Se toman después de instanciar y estrechar las galerías de las esquinas.
vitrinas=[]
vertices,_,coordenadas=arte['tiendas']
for i in range(0,len(vertices),4):
    x,z,_=vertices[i]
    u,v,_=vertices[i+1]
    a,b=coordenadas[i]
    vitrinas.append([x,-z,u,-v,int(a>.5)+2*int(b<.5)])
suelo['vitrinas']=json.dumps(vitrinas)
suelo['luces']=json.dumps(luces)
suelo['rotulos']=json.dumps(rotulos,ensure_ascii=False)
exporta_arte()
base=os.path.abspath('salida/entornos/ciudad')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=base+'.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=base+'.glb',export_vertex_color='ACTIVE',export_animations=False,export_extras=True,export_attributes=True)
from flora import prepara_fbx
prepara_fbx()
bpy.ops.export_scene.fbx(filepath=base+'.fbx',object_types={'MESH'},mesh_smooth_type='FACE',path_mode='COPY',embed_textures=True,colors_type='LINEAR',bake_anim=False,axis_forward='-Z',axis_up='Y')
print('ARENA',base,sum(len(o.data.loop_triangles) for o in bpy.data.objects),'triángulos')
