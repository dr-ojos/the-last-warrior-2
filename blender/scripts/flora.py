"""Vegetación del distrito y del Ocaso. Un material recortado para copa y tronco.
Todas las entradas están en coordenadas del juego, con Y vertical, en metros."""
import os
from math import tau, cos, sin
from random import Random
import bpy
from mathutils import Vector

azar = Random(4096)
R = azar.uniform

def radial(a, r, y=0):
    return Vector((r*cos(a), y, r*sin(a)))

def material():
    mat=bpy.data.materials.get('Flora')
    if mat:
        return mat
    mat=bpy.data.materials.new('Flora')
    mat.use_nodes=True
    nodos=mat.node_tree
    bs=nodos.nodes.get('Principled BSDF')
    tex=nodos.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('recursos/vegetacion/flora.png'))
    tex.image.pack()
    tinte=nodos.nodes.new('ShaderNodeVertexColor')
    tinte.layer_name='Color'
    mezcla=nodos.nodes.new('ShaderNodeMixRGB')
    mezcla.blend_type='MULTIPLY'
    mezcla.inputs[0].default_value=1
    nodos.links.new(tex.outputs['Color'],mezcla.inputs[1])
    nodos.links.new(tinte.outputs['Color'],mezcla.inputs[2])
    nodos.links.new(mezcla.outputs[0],bs.inputs['Base Color'])
    corte=nodos.nodes.new('ShaderNodeMath')
    corte.operation='GREATER_THAN'
    corte.inputs[1].default_value=.36
    nodos.links.new(tex.outputs['Alpha'],corte.inputs[0])
    nodos.links.new(corte.outputs[0],bs.inputs['Alpha'])
    bs.inputs['Roughness'].default_value=.72
    return mat

def prepara_fbx():
    # El exportador FBX reconoce enlaces directos, sin los nodos de mezcla del GLB.
    nodos=material().node_tree
    bs=nodos.nodes.get('Principled BSDF')
    tex=next(n for n in nodos.nodes if n.type=='TEX_IMAGE')
    for origen,destino in [('Color','Base Color'),('Alpha','Alpha')]:
        nodos.links.new(tex.outputs[origen],bs.inputs[destino])


class Flora:
    def __init__(self):
        self.vertices=[]
        self.caras=[]
        self.color=[]
        self.uv=[]

    def punto(self,p,k,u,v,c):
        x,y,z=p
        self.vertices.append((x,-z,y))
        # El canal de corteza necesita margen opaco en las costuras de las ramas.
        margen=.047 if k in (11,13) else .008
        self.uv.append(((k%4+margen+u*(1-2*margen))/4,1-(k//4+1-margen-v*(1-2*margen))/4))
        self.color.extend((*c,1))

    def cerrar(self,nombre):
        if not self.vertices:
            return
        m=bpy.data.meshes.new(nombre)
        m.from_pydata(self.vertices,[],self.caras)
        m.update()
        m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
        capa=m.uv_layers.new(name='UVMap')
        capa.data.foreach_set('uv',[f for v in m.loops for f in self.uv[v.vertex_index]])
        col=m.color_attributes.new('Color','FLOAT_COLOR','POINT')
        col.data.foreach_set('color',self.color)
        m.color_attributes.active_color=col
        m.color_attributes.render_color_index=0
        m.materials.append(material())
        o=bpy.data.objects.new(nombre,m)
        bpy.context.collection.objects.link(o)
        self.vertices.clear()
        self.caras.clear()
        self.color.clear()
        self.uv.clear()
        return o

    def rama(self,puntos,radios,n=6,tinte=(.78,.73,.75),k=11):
        # Transportar el marco de un nudo al siguiente evita retorcer la corteza.
        u=(puntos[1]-puntos[0]).orthogonal().normalized()
        f=[R(.8,1.16) for i in range(n)]
        for j,(p,r) in enumerate(zip(puntos,radios)):
            eje=(puntos[min(j+1,len(puntos)-1)]-puntos[max(j-1,0)]).normalized()
            v=eje.cross(u).normalized()
            u=v.cross(eje)
            for i in range(n+1):
                a=tau*i/n
                luz=f[i%n]*(.76 if j==0 else 1)
                q=p+(u*cos(a)+v*sin(a))*r*f[i%n]
                self.punto(q,k,i/n,j/(len(puntos)-1),[luz*t for t in tinte])
                b=len(self.vertices)-1
                if i and j:
                    self.caras.append((b-n-2,b-n-1,b,b-1))

    def brote(self,p,k,a,largo,ancho,subida,curva,tinte=(1,1,1)):
        # La nervadura se curva bajo su peso. Luz creciente hacia las puntas.
        transversal=radial(a+tau/4,ancho/2,R(-.16,.16)*ancho)
        luz=R(.71,1.12)
        for t in (0,.5,1):
            eje=p+radial(a,largo*t,subida*t+4*curva*t*(1-t))
            c=[v*luz*(.36+.71*t) for v in tinte]
            for i in (0,1):
                self.punto(eje+transversal*(2*i-1),k,i,t,c)
            b=len(self.vertices)-1
            if t:
                self.caras.append((b-3,b-2,b,b-1))

    def mata(self,centro,r,alto,flor=False):
        p=Vector(centro)
        for i in range(12):
            a=i*2.4+R(-.33,.33)
            d=R(.58,1.11) if i<8 else R(.08,.52)
            k=5 if flor and i%3==0 else 4
            self.brote(p,k,a,r*d,r*R(.73,1.31),alto*(1-.62*d)*R(.83,1.32),.18*r)
        for i in range(5):
            a=R(0,tau)
            self.brote(p+radial(a,.82*r),azar.choice([6,7]),a,r*.42,r*.57,r*R(.32,.79),.14*r)

    def pasto(self,centro,h):
        p=Vector(centro)
        for i in range(4):
            a=R(0,tau)
            self.brote(p,[7,14,6,14][i],a,R(.15,.63)*h,h*.77,h*R(.63,1.12),h*.09)

    def caida(self,p,a,r,flor=False):
        p=Vector(p)
        t=radial(a+tau/4,r*(.31 if flor and sin(a)>-.6 else .5))
        for i,j in [(0,0),(1,0),(1,1),(0,1)]:
            self.punto(p+t*(2*i-1)+radial(a,r*(j-.5)),10 if flor else 8,i,j,(1,.89,.83))
        n=len(self.vertices)
        self.caras.append((n-4,n-3,n-2,n-1))

    def copa(self,p,k,a,r):
        # Capas bajas colgantes y renuevos verticales, con claros entre las ramas.
        pino=k==3
        for i in range(9 if pino else 13):
            b=a+2.4*i+R(-.33,.33)
            d=R(.67,1.28) if i<8 else R(.24,.81)
            h=(.63-.57*d+R(-.26,.33)) if pino else (.96-1.08*d+R(-.41,.39))
            c=(.78,1,.96) if pino else (1,.92,.98)
            factor=R(.61,.97) if i<8 else R(.86,1.28)
            # Los ramilletes más finos rompen el borde de las ramas en flor.
            celda=15 if k==2 and i%3 else k
            # Dos abanicos cruzan el eje del penacho para cubrir el nudo visto desde arriba.
            origen=p
            if i in (5,7):
                origen=p-radial(b,r*.44,-.035)
                d,h,factor=1.09,.12,1.06
            self.brote(origen,celda,b,r*d,r*R(.74,1.26),r*h,.19*r,[v*factor for v in c])

    def arbol(self,tipo,escala=1):
        pino=tipo=='pino'
        flor=tipo=='cerezo'
        k=3 if pino else 2 if flor else 0
        curvatura=R(.16,.31)
        paso=R(.78,1.15)
        tronco=[Vector((0,-.05,0)),Vector((0,.32,0))]
        for i in range(9):
            tronco.append(Vector((curvatura*sin(i*paso)+.048*i,.94+i*.635,.135*cos(i*paso+.63))))
        radios=[.46,.34,.28,.246,.214,.18,.144,.109,.087,.061,.018]
        guia=[]
        grosor=[]
        for i in range(1,len(tronco)):
            a,b=tronco[i-1:i+1]
            tangente=(b-tronco[max(0,i-2)]+a-tronco[min(i+1,len(tronco)-1)])*.0625
            guia.extend((a,(a+b)*.5+tangente))
            grosor.extend((radios[i-1],(radios[i-1]+radios[i])*.5))
        self.rama([*guia,tronco[-1]],[*grosor,radios[-1]],12)
        for i in range(7):
            a=tau*i/7+R(-.28,.28)
            self.rama([tronco[1],radial(a,.38,.07),radial(a+.22,R(.54,.88),-.066)],[.17,.118,.017])
            if flor:
                for j in range(4):
                    self.brote(radial(a,.36,.011),14,a+j*.36,.4,.36,.17,.062)
            else:
                self.pasto(radial(a,R(.41,.76),.018),R(.22,.51))
        for i in range(13 if pino else 10):
            a=i*2.4+R(-.34,.34)
            f=i/(12 if pino else 9)
            base=tronco[3+int(6*f)]
            largo=(2.37-1.79*f if pino else 2.85-1.97*f)*R(.77,1.18)
            h=R(.39,.85) if pino else R(1.12,1.88)-.55*f
            if flor:
                largo*=1.26
                h+=.26
            codo=base+radial(a-.24,largo*.42,h*.76)
            q=base+radial(a,largo,h)
            # La rama sale gruesa de la horquilla y se aplana al alcanzar la copa.
            inicio=(base+codo)*.5+radial(a+1.5,.069,.126)
            final=(q+codo)*.5+radial(a-.89,.069,-.083)
            self.rama([base,inicio,codo,final,q],
                      [.139-.068*f,.104-.048*f,.072-.032*f,.047-.018*f,.021],7)
            for j in range(3 if pino else 5):
                b=a+j*2.4
                origen=q if j<3 else codo
                v=origen+radial(b,R(.32,.76),R(.04,.48) if pino else R(.15,.79))
                self.rama([origen,v],[.039,.008],4)
                color=1 if k==0 and azar.random()<(.67 if escala<.85 else .19) else k
                self.copa(v,color,b,R(.58,.91) if pino else R(.73,1.17))
        self.copa(tronco[-1],k,0,1.02)
        o=self.cerrar('follaje_'+tipo)
        if escala!=1:
            for v in o.data.vertices:
                v.co*=escala
        return o
