"""Red transitable del distrito. Coordenadas (Z, X) en metros, como barrio.json.
Los tramos comparten extremos. Los puntos interiores controlan la curva."""
from math import hypot, ceil
import json

# El norte del plano se corresponde con X decreciente, el este con Z decreciente.
# Dos tramas de calles a los lados de la estación y un ensanche junto al canal.
nodos = {
    'puerta':(148,8), 'estacion':(110,8), 'correo':(73,8),
    'darsena':(266,55), 'seda':(219,49), 'santuario':(161,49),
    'mercado':(110,49), 'libreria':(73,49),
    'muelle':(266,92), 'aduana':(219,92), 'telas':(161,92),
    'central':(110,92), 'cine':(73,92),
    'canal':(266,134), 'bronce':(219,134), 'reloj':(161,134),
    'forja':(110,134), 'opera':(73,134), 'kabuki':(36,134), 'este':(0,134),
    'puente':(239,178), 'motor':(193,178), 'radio':(161,178),
    'neon':(110,178), 'taller':(73,178), 'patio':(36,178), 'noche':(0,178),
    'inicio':(266,207), 'almacen':(266,178),
    'local':(193,207), 'sur':(110,207), 'arcade':(36,207),
    'museo':(0,83), 'mascaras':(36,83), 'bano':(36,44), 'ryokan':(0,44),
    'luna':(36,0), 'arena':(14,0),
    'bonsai':(110,-14), 'gatos':(135,72), 'muros':(184,112),
    'vapor':(238,69), 'carpas':(239,150), 'azoteas':(161,193),
    'dojo':(9,207), 'cuervos':(51,104), 'ceramica':(53,44),
}
# Las plazas son ensanches transitables. Las calzadas no llevan pedestales.
plazas = [
    ('estacion','Plaza de la Estación',11), ('seda','Plaza de los Faroles',11),
    ('canal','Plaza del Canal',12), ('reloj','Plaza de la Campana',12),
    ('kabuki','Plaza del Teatro',11), ('neon','Plaza del Neón',12),
]
calles=[]
def eje(cadena,radio,tipo,nombre):
    ids=cadena.split()
    for a,b in zip(ids,ids[1:]):
        calles.append((a,b,radio,tipo,nombre,[]))

# Las avenidas atraviesan varias manzanas.
eje('inicio local',7.2,'avenida','Avenida del Puerto')
eje('inicio almacen',5.6,'estacion','Calle de los Almacenes')
eje('almacen puente',5.6,'estacion','Calle del Muelle')
eje('puerta estacion correo',7,'avenida','Avenida de la Luna Roja')
eje('seda santuario mercado libreria',5.2,'mercado','Mercado de los Faroles')
eje('muelle aduana telas central cine',7.6,'avenida','Avenida de la Estación')
eje('canal bronce reloj forja opera kabuki este',6.7,'estacion','Gran vía de la Forja')
eje('puente motor radio neon taller patio noche',6,'arcade','Calle Eléctrica')
eje('local sur arcade',3.8,'pasaje','Calle de los Caldereros')
eje('estacion mercado central forja neon sur',7.5,'avenida','Bulevar Central')
eje('correo libreria cine',3.7,'pasaje','Pasaje de los Izakaya')
eje('cine opera taller',5.2,'arcade','Paseo de las Pantallas')
eje('santuario telas reloj radio',4.3,'mercado','Calle del Bronce')
eje('seda aduana bronce',5.8,'estacion','Calle de la Aduana')
eje('darsena muelle canal',5.2,'bano','Paseo del Canal')
eje('motor local',4.4,'estacion','Calle del Motor')
eje('arcade patio kabuki',4.8,'arcade','Ronda del Teatro')
eje('kabuki mascaras bano',5.6,'mercado','Calle de las Máscaras')
eje('bano luna',6,'bano','Calle de los Baños')
eje('luna arena',7,'avenida','Paseo del Torii')
eje('noche este museo ryokan',4.5,'estacion','Avenida del Este')
eje('museo mascaras',3.5,'pasaje','Pasaje del Museo')
eje('ryokan bano',4,'bano','Calle de las Posadas')
# El distrito portuario sigue el borde del canal. Dos diagonales cortan la trama.
calles.extend([
    ('darsena','seda',4.6,'mercado','Cuesta de la Seda',[(254,50),(240,49)]),
    ('canal','puente',5.5,'bano','Camino del Agua',[(262,154),(252,169)]),
    ('bronce','motor',4.6,'estacion','Diagonal de la Bolsa',[]),
    ('aduana','santuario',3.4,'pasaje','Pasaje de los Tejidos',[]),
    ('reloj','neon',4.1,'arcade','Diagonal del Neón',[]),
    ('estacion','bonsai',3.3,'bano','Rincón del Bonsái',[]),
    ('mercado','gatos',3,'pasaje','Callejón de los Gatos',[(126,65),(135,66)]),
    ('reloj','muros',3.1,'pasaje','Patio de las Murallas',[]),
    ('muelle','vapor',3.5,'estacion','Callejón del Vapor',[(248,71)]),
    ('puente','carpas',3.1,'mercado','Patio de las Carpas',[]),
    ('radio','azoteas',3.2,'arcade','Fondo de las Azoteas',[]),
    ('arcade','dojo',3.3,'bano','Callejón del Dōjō',[]),
    ('mascaras','cuervos',3.1,'pasaje','Callejón de los Cuervos',[(52,86)]),
    ('bano','ceramica',3.1,'bano','Patio de la Cerámica',[]),
])

def curva(puntos):
    """Catmull-Rom muestreada una sola vez para el suelo, la física y las fachadas."""
    if len(puntos)==2:
        (z,x),(b,a)=puntos
        n=ceil(hypot(b-z,a-x)/2)
        return [[round(z+(b-z)*i/n,3),round(x+(a-x)*i/n,3)] for i in range(n+1)]
    p=[puntos[0],*puntos,puntos[-1]]
    salida=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        n=ceil(hypot(c[0]-b[0],c[1]-b[1])/2)
        for j in range(n):
            t=j/n
            salida.append([round(v+.5*t*((w-u)+t*((2*u-5*v+4*w-y)+t*(3*(v-w)+y-u))),3)
                           for u,v,w,y in zip(a,b,c,d)])
    return salida+[p[-2]]

def estacionamiento(vias):
    """Reserva bandas junto al bordillo en tramos rectos. La geometría y la
    colisión comparten el centro, el eje longitudinal y las dimensiones."""
    from random import Random
    azar=Random(171)
    salida=[]
    medidas={'sedan':(4.48,1.88),'compacto':(3.64,1.8),'furgon':(4.28,1.84),
             'moto':(2.12,.88),'bici':(1.88,.7)}
    for calle in vias:
        (z,x),(b,a)=calle['puntos'][0],calle['puntos'][-1]
        largo=hypot(a-x,b-z)
        r=calle['radio']
        if r<4.3 or largo<32 or (x!=a and z!=b) or calle['a']=='luna':continue
        if any(abs((u-z)*(a-x)-(v-x)*(b-z))>.01 for u,v in calle['puntos']):continue
        dx,dz=(a-x)/largo,(b-z)/largo
        def reserva(tipo,t,lado,color):
            l,w=medidas[tipo]
            retiro=r-w/2-.42
            px=round(x+t*dx+lado*dz*retiro,3)
            pz=round(z+t*dz-lado*dx*retiro,3)
            for otra in vias:
                if otra==calle:continue
                limite=otra['radio']+l/2+3.3
                if any((pz-u)**2+(px-v)**2<limite**2 for u,v in otra['puntos']):return
            if any(hypot(px-o['x'],pz-o['z'])<(l+o['largo'])/2+.7 for o in salida):return
            salida.append(dict(tipo=tipo,x=px,z=pz,dx=int(dx*lado),dz=int(dz*lado),
                               largo=l,ancho=w,color=color))
        if calle['a']=='inicio' and calle['b']=='local':
            for i,(tipo,t,lado) in enumerate([('sedan',12.6,1),('bici',16.6,1),('bici',19.35,1),
                                              ('moto',29.15,1),('furgon',24,1),('compacto',35,-1),
                                              ('moto',44,-1),('sedan',53,1)]):
                reserva(tipo,t,lado,[0,1,2,3,1,4,0,2][i])
            continue
        lado=azar.choice([-1,1])
        for sign in [lado,-lado]:
            if sign!=lado and azar.random()<.42:continue
            t=azar.uniform(16,19)
            while t<=largo-15:
                tipo=azar.choice(['sedan','compacto','furgon','sedan','moto','bici'] if r>=5 else ['moto','bici'])
                reserva(tipo,t,sign,azar.randrange(6))
                if tipo=='bici' and t+3<=largo-15:reserva(tipo,t+2.85,sign,azar.randrange(6))
                t+=azar.uniform(8,17)
    return salida

def red():
    vias=[]
    for a,b,r,t,n,c in calles:
        puntos=curva([nodos[a],*c,nodos[b]])
        vias.append(dict(a=a,b=b,radio=r,tipo=t,nombre=n,puntos=puntos))
    patios=[]
    for k,n,r in plazas:
        z,x=nodos[k]
        patios.append(dict(id=k,nombre=n,z=z,x=x,radio=r))
    return dict(calles=vias,plazas=patios,vehiculos=estacionamiento(vias))

def guardar(datos):
    with open('three/src/combate/calles.json','w') as f:
        f.write('{\n')
        for clave in datos:
            if clave!='calles':f.write(',\n')
            f.write('  "'+clave+'": [\n    '+',\n    '.join(json.dumps(v,ensure_ascii=False,separators=(',',':')) for v in datos[clave])+'\n  ]')
        f.write('\n}\n')

if __name__=='__main__':
    guardar(red())
