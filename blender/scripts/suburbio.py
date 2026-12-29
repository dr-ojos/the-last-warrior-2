"""Arrabal de la Luna. Usa el taller de geometría de ciudad.py en la misma exportación."""
import bpy
from mathutils import Vector
from flora import Flora, radial
from fachadas import casa as detalle_casa
from __main__ import mundo
from math import pi, tau, sin, cos, atan2, hypot, ceil
import json
from random import Random
from __main__ import (origen, caja, tubo, poste, cerrar, ventana, tejado, farol, farola,
                      cartel, luz, tono, volumen, laca, madera, oro, hierro, teja, cemento,
                      tinta, papel, ambar, rojo, celeste)

azar = Random(217)
R = azar.uniform
piedra = (.37,.39,.45)
jade = (.035,.29,.26)
crema = (.66,.49,.32)
brasa = (1,.19,.016)


def linterna(x,z):
    for y,r,h in [(0,.39,.16),(.16,.27,.12),(.28,.16,.65),(.93,.34,.13)]:
        poste(x,y,z,r,h,piedra,False,8)
    caja(x,1.06,z,.39,.43,.39,papel,True)
    for i in [-1,1]:
        for j in [-1,1]:
            caja(x+i*.2,1.06,z+j*.2,.064,.43,.064,hierro)
    tubo((x,1.49,z),(x,1.82,z),.61,teja,False,8,.16)
    poste(x,1.78,z,.11,.24,oro)
    luz(x,1.27,z,ambar,4.8)


def templo(z):
    # Pórtico abierto con celosías, escalones de granito y campana de bronce.
    origen(1,z,pi/2)
    caja(0,0,-2.5,13.4,.8,7.6,piedra)
    for i in range(5):
        caja(0,.16*i,2.3-.31*i,5.68,.16,.5,tono(piedra,1.2))
    caja(0,.77,-2.4,13.7,.15,7.68,madera)
    caja(0,.92,-3.43,12.42,3.8,5.24,madera)
    for s in [-1,1]:
        for i in [0,1]:
            ventana(s*(3.16+1.78*i),1.15,-.8,1.56,2.72,tono(ambar,.64))
        for i in range(4):
            x=s*(3.24+i*.92)
            poste(x,.91,1.26,.087,.86,laca)
            poste(x,1.76,1.26,.11,.14,oro)
        for y in [1.17,1.66]:
            caja(s*4.88,y,1.26,3.88,.092,.12,laca)
        for x in [s*2.32,s*5.93]:
            poste(x,.91,.5,.226,3.94,laca,False,16)
            for y in [1,1.23,3.98,4.28]:
                poste(x,y,.5,.25,.083,oro,False,16)
            for i in range(3):
                caja(x,4.1+.17*i,.51,.76+.41*i,.16,.81+.31*i,laca if i!=1 else jade)
        for x in [3.08,4.09,5.1]:
            farol(x*s,3.57,1.12)
        caja(s*.99,.93,-.67,1.95,3.43,.21,laca)
        for i in range(5):
            caja(s*(.19+.387*i),1,-.53,.047,3.3,.079,madera)
        for y in [1.21,3.91]:
            caja(s*.99,y,-.47,1.95,.11,.11,oro)
        linterna(3.78*s,2.36)
    caja(0,4.52,0,13.43,.33,2.52,laca)
    caja(0,4.66,1.28,13.54,.069,.09,oro)
    cartel(0,2.74,-.41,2.12,2.12,'紋',papel)
    for j in range(2):
        a,b=3.5+j*.32,3.82+j*.32
        tubo((0,a,.79),(0,b,.79),.43-.13*j,oro,False,16,.3-.13*j)
    tubo((0,3.47,.79),(0,1.64,.79),.057,crema)
    poste(0,1.54,.79,.11,.25,oro)
    luz(0,2,1.64,ambar,8.6)
    origen(-1.2,z,pi/2)
    tejado(15.7,5.03,9.4,2.28,True)
    caja(0,6.36,0,8.3,1.36,3.22,laca)
    ventana(0,6.81,1.63,7.78,.73,ambar)
    tejado(11.3,7.93,6,1.82,True)
    poste(0,9.68,0,.081,2.21,oro)
    for j in range(6):
        poste(0,9.95+j*.24,0,.4-.047*j,.1,oro)
    cerrar('templo')


def forja():
    # Hogar de ladrillo, carbón vivo, campana y chimenea.
    for j in range(5):
        for i in range(5):
            caja(-2.7+.53*i,.18*j,1.19,.51,.175,1.46,tono(cemento,R(.4,.87)))
    for s in [-1,1]:
        caja(-1.64+s*1.11,.9,1.1,.38,1.37,1.33,hierro)
    caja(-1.64,.91,1,1.94,1.41,.16,brasa,True)
    for j in range(78):
        x,z=R(-2.48,-.8),R(1.09,1.83)
        poste(x,.9,z,R(.045,.123),R(.06,.23),azar.choice([rojo,ambar,papel,tinta]),j%4!=0,6)
    caja(-1.64,2.24,1.12,2.8,.24,1.83,hierro)
    caja(-1.64,2.28,2.05,2.82,.046,.042,brasa,True)
    caja(-1.64,2.48,.76,1.1,4.49,.96,hierro)
    for y in [5.92,6.6,6.91]:
        caja(-1.64,y,.76,1.25,.12,1.07,oro)
    luz(-1.64,1.34,1.98,brasa,8.8)
    # Yunque con bigornia cónica, martillo y hojas en distintos estados de temple.
    poste(.66,.01,2.03,.46,.61,madera,False,14)
    for y in [.12,.53]:
        poste(.66,y,2.03,.47,.055,hierro,False,14)
    for y,w,h in [(.61,.88,.14),(.75,.55,.24),(.99,1.3,.19)]:
        caja(.67,y,2.03,w,h,.42,hierro)
    tubo((.04,1.07,2.03),(-.49,1.14,2.03),.154,hierro,False,10,.022)
    tubo((.25,1.23,2.07),(1.09,1.25,2.19),.04,madera)
    caja(.33,1.19,2.07,.18,.16,.35,cemento)
    for x in [1.79,3.44]:
        caja(x,.04,1.05,.126,1.92,.41,madera)
    for i in range(4):
        y=.57+i*.37
        tubo((1.51,y,1.32),(2.15,y,1.32),.059,oro)
        caja(2.17,y-.12,1.32,.049,.29,.2,oro)
        tubo((2.17,y,1.32),(3.87,y+.14,1.32),.06,brasa if i==2 else piedra,i==2,6,.015)


def mercado():
    # Noren, toldo tejido, cajas de fruta, botellas y rollos de seda.
    for i in range(13):
        x=(i-6)*.54
        c=jade if i%3 else crema
        q=[(x-.27,2.67,2.1),(x+.27,2.67,2.1),(x+.27,3.32,.15),(x-.27,3.32,.15)]
        volumen([(a,b-.05,d) for a,b,d in q],q,c)
        caja(x,2.36+.049*cos(i*2),2.1,.53,.36,.066,c)
    for x in [-3.4,3.4]:
        poste(x,0,2,.057,2.69,madera)
        farol(x,2.06,2.17)
    caja(0,0,1.34,6.1,.76,1.09,madera)
    caja(0,.76,1.34,6.37,.09,1.22,crema)
    for i,c in enumerate([rojo,ambar,(.44,.62,.086)]):
        x=-2.5+i*1.19
        caja(x,.85,1.43,1.14,.21,.85,madera)
        for j in range(12):
            poste(x+(j%4-1.5)*.25,1.05,1.43+(j//4-1)*.25,.118,R(.13,.23),tono(c,R(.62,1)),False,8)
    for i in range(5):
        x=.68+i*.48
        poste(x,.85,1.24,.17,.91,azar.choice([crema,jade,laca,oro]),False,12)
        poste(x,1.76,1.24,.068,.04,madera)
        poste(x,1.27,1.24,.18,.082,oro)
    for i in range(6):
        x=.49+i*.45
        poste(x,.85,1.72,.114,.31,teja)
        poste(x,1.16,1.72,.063,.143,oro)
    luz(0,1.96,2.18,(.2,.88,.69),6.3)


def casa(z,herrero):
    origen(.81,z,pi/2)
    caja(0,0,-2.9,10.8,3.67,5.8,madera)
    for s in [-1,1]:
        ventana(s*4.42,.72,.01,1.47,2.29,ambar if herrero else papel)
        for x in [3.61,5.24]:
            caja(x*s,0,.28,.15,3.6,.19,madera)
        farol(s*5.06,2.64,1.04)
    ventana(0,.49,.04,6.82,2.53,tono(ambar,.37) if herrero else tono(papel,.65))
    caja(0,3.34,.49,11.22,.25,1.08,madera)
    # Rótulo colgado por delante del alero para que se lea desde la cámara elevada.
    for x in [-1.03,1.03]:
        tubo((x,3.64,1.38),(x,3.45,2.16),.038,oro)
    caja(0,2.61,2.18,2.59,.96,.12,oro)
    cartel(0,3.09,2.26,2.48,.89,'鍛冶' if herrero else '商店',ambar if herrero else celeste)
    if herrero:
        forja()
    else:
        mercado()
        caja(0,3.6,-2.68,8.67,2.85,4.62,crema)
        ventana(0,4.1,-.31,7.72,1.81,tono(ambar,.55))
        caja(0,4,.16,8.7,.18,.98,madera)
        for i in range(22):
            caja((i-10.5)*.38,4.12,.59,.056,.8,.052,madera)
        caja(0,4.88,.6,8.64,.1,.13,madera)
        origen(-1.45,z,pi/2)
        tejado(10.88,6.43,7.45,1.83)
    origen(-1.45,z,pi/2)
    tejado(12,3.69,7.56,1.66)
    cerrar('herreria' if herrero else 'comerciante')


# Conserva la secuencia de las parcelas y luminarias al cambiar la vegetación.
# Las formas nuevas usan el generador independiente de flora.py.
def reserva(n):
    for _ in range(n):
        azar.random()


def arce(x,z,escala,flor=False):
    angulo=R(0,tau)
    reserva(8*(2+29*25))
    o=Flora().arbol('cerezo' if flor else 'arce',escala)
    o.location=(x,-z,.38 if flor else 0)
    o.rotation_euler.z=angulo
    return o


def entrada(z):
    origen(8,z)
    for s in [-1,1]:
        x=6.36*s
        caja(x,0,0,1.39,1.2,1.53,piedra)
        caja(x,1.2,0,.82,5.34,.82,laca)
        for y in [1.2,1.58,4.76,5.65]:
            caja(x,y,0,.9,.095,.92,oro)
        for i in range(3):
            farol(s*(4.56+i*.56),4.35,.38)
        caja(13*s,0,0,12,4.23,1.16,hierro)
        caja(13*s,4.21,0,12,.3,1.74,teja)
        caja(13*s,4.12,.6,12,.08,.11,celeste,True)
        cartel(x,3.12,.47,.76,2.63,'赤月街',papel)
    caja(0,5.05,0,14.81,.39,.66,madera)
    caja(0,5.56,0,15,.69,.87,laca)
    caja(0,5.38,.42,14.84,.063,.13,rojo,True)
    cartel(0,5.64,.57,1.89,1.89,'紋',rojo)
    tejado(16.64,6.42,4,1.73,True)
    cerrar('puerta_distrito')


def jardin(fin):
    # Cantos de río, juncos y faroles en las orillas del estanque.
    origen()
    orillas=[Flora(),Flora()]
    for i in range(176):
        z=R(153,180) if i%2 else R(fin-47,fin+6)
        x=R(-14,-1.9) if z<fin else R(-10,20)
        if z>177 and z<fin and x>-6.3:
            continue
        r=R(.32,1.55)
        h=R(.17,.94)
        base=[(x+r*cos(k*tau/7),0,z+.76*r*sin(k*tau/7)) for k in range(7,0,-1)]
        volumen(base,[(x+(u-x)*.62,h*R(.59,1.23),z+(w-z)*.71) for u,y,w in base],tono(hierro,R(.56,1.39)))
        for j in range(12):
            a=R(0,tau)
            u,v=x+r*cos(a),z+.74*r*sin(a)
            t=R(.47,1.53)
            reserva(1)
            if j%3==0:
                orillas[i%2].pasto((u,0,v),t)
    for plantas in orillas:
        plantas.cerrar('juncos')
    for x,z in [(-3,161),(-4,173),(2,fin+3),(11,fin+3),(17,fin+2)]:
        linterna(x,z)
    cerrar('jardin')


def construir(barrio):
    datos=barrio['suburbio']
    fin=datos['camino'][-1][0]
    inicio_barrio=datos['cruces'][0]['z']-datos['cruces'][0]['plaza']
    fin_barrio=datos['cruces'][-1]['z']+datos['cruces'][-1]['plaza']+1
    templo(datos['templo']['z'])
    casa(datos['herrero']['z'],True)
    casa(datos['comerciante']['z'],False)
    inicio,x=barrio['via'][-1]
    perfil=[[inicio,x,barrio['semiancho']],*datos['camino']]
    entrada(datos['entrada'])
    # Pretil bajo junto a la cámara. Del otro lado, tapia con cubierta de teja.
    for (a,x,r),(b,u,t) in zip(perfil,perfil[1:]):
        for s in [-1,1]:
            def orilla(z):
                return x+s*r+(u-x+s*(t-r))*(z-a)/(b-a)
            for z in range(a,b):
                origen()
                borde=orilla(z+.5)
                alto=.47 if s>0 else 1.77
                if 180<=z<fin_barrio or (s<0 and z>=inicio_barrio):
                    continue
                for h,c in [(0,cemento),(alto,teja)]:
                    v=[(orilla(z+j)+s*.38+i*(.38 if h else .26),h,z+j) for i,j in [(-1,1),(1,1),(1,0),(-1,0)]]
                    volumen(v,[(x,y+(.13 if h else alto),z) for x,y,z in v],tono(c,R(.67,1)))
                if z%3==0:
                    poste(borde+s*.38,alto,z+.5,.13,.46,madera)
                    poste(borde+s*.38,alto+.46,z+.5,.15,.07,oro)
                if z%6==1 and z>155:
                    linterna(borde+s*.55,z+.5)
    origen(9.5,fin+1,pi)
    caja(0,0,0,23,2.15,.61,cemento)
    caja(0,2.12,0,23,.2,1.21,teja)
    for x in range(-9,11,3):
        caja(x,0,.33,.19,2.2,.18,madera)
        farol(x,1.61,.71)
    cerrar('tapia')
    for z,x in [(157,13.1),(171,12.34),(fin-37,15.66),(fin-21,15.66),(fin-7,15.66)]:
        origen(x,z,-pi/2)
        farola()
    cerrar('faroles_arrabal')
    arboles=residencial(datos)
    for x,z,h in [(1,fin,1.23),(.5,fin-16,.94),(-1,fin-30,.74),(-2,176,1.11),(-2,167,1.09),(-4,158,1.36),(17,fin+4,1.31)]:
        plantar(arboles[2 if z==167 else 0],x,z,h)
    jardin(fin)
    barrios(arboles)
    origen()
    # Hojarasca por remolinos cerca del bordillo, con claros en el centro.
    for inicio in range(154,fin,24):
        hojas=Flora()
        for i in range(15):
            z=R(inicio,min(inicio+24,fin))
            if 180<z<540:continue
            eje,r=calzada(perfil,z)
            x=eje+azar.choice([-1,1])*r*(1-R(0,1)**3)
            for _ in range(azar.randint(4,13)):
                hojas.caida((x+R(-.48,.48),R(.006,.015),z+R(-1.1,1.1)),R(0,tau),R(.08,.21))
        hojas.cerrar('hojarasca')


def mata(x,y,z,r,c,altura=.72):
    def anillo(rad,h):
        return [(x+r*rad*cos(i*tau/7),y+r*altura*(h+R(-.08,.08)),z+r*rad*sin(i*tau/7)) for i in range(7,0,-1)]
    medio=anillo(1,.44)
    volumen(anillo(.71,.05),medio,tono(c,.66))
    volumen(medio,anillo(.52,1),c)


def pino():
    reserva(14*(2+13*25))
    return Flora().arbol('pino')


def plantar(modelo,x,z,h):
    # Copias enlazadas. Cada árbol comparte la misma malla en GLB y Blender.
    o=modelo.copy()
    bpy.context.collection.objects.link(o)
    o.location=(x,-z,0)
    o.scale=(h,h,h*R(.89,1.23))
    o.rotation_euler.z=R(0,tau)


def hogar(x,z,lado,k,arboles):
    # Fachada retirada del camino. Todo queda detrás de la cerca de la parcela.
    fondo=R(5.1,6.26)
    origen(x-lado*fondo,z,lado*pi/2)
    w=R(8.1,9.92)
    alto=k%3==1 and lado>0
    pared=[crema,(.31,.23,.16),(.47,.44,.4),madera][k%4]
    caja(0,.03,-2.66,w,.53,5.32,cemento)
    caja(0,.56,-2.66,w,2.69,5.32,pared)
    caja(0,.39,.51,w+.23,.19,1.14,madera)
    for i in range(2):
        caja(0,.17*i,1.54-.31*i,2.24,.18,.53,piedra)
    for s in [-1,1]:
        ventana(s*w*.301,.91,.04,w*.29,1.87,tono(papel if k%2 else ambar,R(.15,.63)))
        for u in [1.1,w*.486]:
            caja(u*s,.53,.69,.14,2.59,.14,madera)
        for i in range(6):
            caja(s*(w*.45-.12*i),.62,.29,.074,2.33,.06,madera)
        caja(s*.48,.58,.07,.93,2.32,.13,madera)
        ventana(s*.48,1.26,.19,.71,1.38,tono(ambar,.33))
        caja(s*.17,1.31,.34,.066,.39,.053,oro)
    caja(0,2.96,.75,w+.12,.27,.31,madera)
    detalle_casa(w,k)
    if k%2:
        farol(1.5,2.35,.95)
    luz(-1,1.87,1.08,ambar,5.4)
    if alto:
        caja(0,3.39,-2.6,w-1.4,2.66,4.52,pared)
        ventana(0,4.16,-.31,w-2.2,1.45,tono(ambar,.32))
        caja(0,4,.06,w-1.22,.17,.83,madera)
        for i in range(21):
            caja((i-10)*(w-1.32)/20,4.1,.4,.061,.79,.06,madera)
        caja(0,4.87,.4,w-1.12,.085,.1,madera)
    origen(x-lado*(fondo+2.4),z,lado*pi/2)
    tejado(w+1.25,3.3,7.43,1.48)
    if alto:
        tejado(w+.07,6.1,6.52,1.82)
    origen(x,z,lado*pi/2)
    caja(0,.005,-fondo/2-.15,11.96,.075,fondo+.1,(.07,.135,.064))
    seto=Flora()
    for i in range(7):
        poste(.2*sin(i*2.3),.079,-.46-i*(fondo-1.86)/7,.41,.05,tono(piedra,R(.55,.97)),False,7)
    for s in [-1,1]:
        caja(3.61*s,0,-.29,4.64,.32,.28,hierro)
        for y in [.46,.88]:
            caja(3.61*s,y,-.29,4.67,.082,.1,madera)
        for i in range(14):
            caja(s*(1.35+.346*i),.31,-.29,.12,.73,.11,madera)
        caja(1.24*s,0,-.29,.24,1.34,.24,cemento)
        caja(1.24*s,1.34,-.29,.33,.12,.33,teja)
        for i in range(13):
            u,v=s*R(1.27,5.34),R(-3.5,-.97)
            r=R(.42,.93)
            reserva(1)
            seto.mata(mundo(u,.07,v),r,r*R(.86,1.35),i%3==0)
            reserva(21 if i%3 else 42)
        # Piedras verticales junto al seto.
        mata(4.8*s,.06,-1.87,.61,cemento,2.39)
    linterna(-1.64,-1.12)
    seto.cerrar('azaleas')
    cerrar('casa_jardin')
    plantar(arboles[k%3],x-2.67*lado,z+3.33,R(.67,.96))
    plantar(arboles[1],x-3.32*lado,z-3.37,R(.53,.84))


def plazoleta(r,x,arboles,pabellon):
    z=r['z']
    # Los dos edificios miran a la plaza desde el lateral del pasaje.
    s=1 if pabellon else -1
    origen(x-3.32,z+s*6.62,pi/2)
    caja(0,0,0,5.65,.38,5.42,piedra)
    for t in [-1,1]:
        for j in [-1,1]:
            poste(2.17*t,.37,2.07*j,.16,3.19,madera if pabellon else laca)
            poste(2.17*t,.35,2.07*j,.25,.45,cemento)
        caja(0,3.33,2.07*t,5.58,.23,.23,madera)
        farol(1.69*t,2.79,2.29)
    if pabellon:
        for t in [-1,1]:
            caja(t*1.98,.46,0,.64,.42,3.72,madera)
            caja(t*1.98,.87,0,.88,.08,3.88,laca)
        caja(0,.39,-2.06,4.12,2.87,.24,madera)
        ventana(0,.98,-1.89,3.74,2.02,tono(papel,.69))
        poste(0,.4,0,.36,.52,madera)
        poste(0,.92,0,1,.1,oro,False,16)
    else:
        caja(0,.38,-.41,3.68,2.99,3.02,piedra)
        caja(0,.46,1.14,2.56,2.71,.17,laca)
        cartel(0,1.94,1.26,1.83,1.83,'紋',papel)
        for t in [-1,1]:
            caja(1.4*t,.4,1.26,.25,3.13,.19,madera)
            linterna(t*2.36,2.69)
    tejado(6.95,3.71,6.66,1.69,not pabellon)
    luz(0,2,2.68,ambar,6.7)
    cerrar('pabellon' if pabellon else 'santuario_piedra')
    origen()
    for t in [-1,1]:
        for u in [-2,2]:
            for v in [-1.42,1.42]:
                caja(u+v,.04,z+8.48*t,.19,.47,.56,hierro)
            for j in [-1,0,1]:
                caja(u,.51,z+8.48*t+.22*j,3.34,.077,.2,madera)
        linterna(4.07,z+8.56*t)
        linterna(x-.59,z+t*3.97)
        plantar(arboles[0 if t==s else 1],3.06,z+t*10.5,1.02)
    cerrar('bancos')
    plantar(arboles[0],x-3.14,z-s*6.68,1.21)


def residencial(datos):
    lateral=datos['lateral']
    x=lateral['x']
    calles=datos['cruces']
    izq=datos['bordePlaza']
    inicio=calles[0]['z']-calles[0]['plaza']
    arboles=[arce(0,0,.94),pino(),arce(0,0,.78)]
    for i,o in enumerate(arboles):
        o.location=(-23,-(inicio-1+42*i),0)
    for j,(a,b) in enumerate(zip(calles,calles[1:])):
        desde=a['z']+max(a['plaza'],a['radio'])
        hasta=b['z']-max(b['plaza'],b['radio'])
        for i in range(2):
            z=desde+(i+.5)*(hasta-desde)/2
            k=j*2+i
            hogar(5,z,1,k,arboles)
            hogar(x-lateral['radio'],z,1,k+2,arboles)
            hogar(14,z,-1,k+1,arboles)
    for i,r in enumerate(calles):
        z=r['z']
        if r['plaza']:
            plazoleta(r,izq,arboles,i==2)
        else:
            for s in [-1,1]:
                plantar(arboles[1],-8,z+s*5,.81)
        origen()
        for s in [-1,1]:
            for u in [-12.8,-7.3,-2,3]:
                if r['plaza'] and u>izq:
                    continue
                linterna(u,z+s*(r['radio']+.56))
        cerrar('pasaje')
    for i,j in enumerate(datos['jardines']):
        isla(j,i==1,arboles)
    # La calle continúa por el norte hacia los zorros, sólo se cierra junto al templo.
    z=calles[-1]['z']+4.32
    origen(x,z)
    caja(0,0,0,9,1.71,.27,madera)
    caja(0,1.71,0,9.61,.18,.63,teja)
    for i in range(3):
        plantar(arboles[i],x+4*(i-1),z+3,R(.91,1.31))
    for j in range(2):
        a,b=calles[j]['z']+3.5,calles[j+1]['z']-3.5
        origen(x+lateral['radio']+.33,(a+b)/2,pi/2)
        caja(0,.02,0,b-a,1.47,.31,cemento)
        caja(0,1.49,0,b-a,.16,.58,teja)
        for i in range(6):
            plantar(arboles[1],x+6.1,a+2.1+i*4.9,R(.47,.97))
    cerrar('cercas')
    for i in range(12):
        plantar(arboles[1 if i%4 else 0],-31+R(-2,1),inicio+1+i*7.8,R(.9,1.69))
    for i in range(2,11):
        z=inicio+2+i*8.4
        plantar(arboles[1],17.5,z,R(.43,.79))
    for z in [20,36,51,68,84]:
        origen(14.58,inicio+z,-pi/2)
        farola()
    for z in [10,28,44,60,77]:
        origen(x-lateral['radio']-.53,inicio+z,pi/2)
        farola()
    cerrar('alumbrado_jardines')
    return arboles


def isla(j,flor,arboles):
    # Descentrado para que el cruce se pueda hacer en línea recta en ambos sentidos.
    x,z,r=j['x'],j['z'],j['radio']
    origen(x,z)
    seto=Flora()
    poste(0,0,0,r,.31,hierro,False,32)
    poste(0,.31,0,r-.21,.08,(.14,.23,.08) if flor else crema,False,32)
    for i in range(24):
        a=i*tau/24
        b=a+tau/24-.012
        v=[(u*cos(t),.29,u*sin(t)) for u,t in [(r,a),(r-.23,a),(r-.23,b),(r,b)]]
        volumen(v,[(u,.52,w) for u,_,w in v],tono(piedra,R(.69,1.03)))
        if flor or i%4==0:
            seto.mata(mundo(1.46*cos(a),.36,1.46*sin(a)),R(.31,.51),.51,i%4==0)
            reserva(22)
    if flor:
        for i in range(9):
            a=i*tau/9
            u,v=1.64*cos(a),1.64*sin(a)
            caja(u,.56,v,.18,.44,.18,papel,True)
            luz(u,.79,v,ambar,2.81)
        luz(0,2.13,0,(1,.27,.39),6.46)
    else:
        for u,v,h in [(-.6,-.53,2.72),(.06,-.42,1.83),(.62,.19,1.08),(-.62,.63,.82)]:
            mata(u,.35,v,.49,tono(piedra,.63),h)
        linterna(.49,-1.09)
    seto.cerrar('azaleas')
    cerrar('isla_cerezo' if flor else 'rocalla')
    if flor:
        arce(x,z,.88,True)
        petalos=Flora()
        viento=Random(551)
        for _ in range(39):
            a=viento.uniform(0,tau)
            d=viento.uniform(r+.13,4.48)
            for j in range(viento.randint(5,21)):
                u=x+cos(a)*d+viento.uniform(-.49,.49)
                v=z+sin(a)*d+viento.uniform(-.87,.87)
                if (u-x)**2+(v-z)**2>r*r:
                    petalos.caida((u,.008+j*.0005,v),viento.uniform(0,tau),viento.uniform(.038,.11),True)
        petalos.cerrar('petalos')
    else:
        plantar(arboles[1],x-.66,z+.51,.65)
    # Faroles de papel sobre el límite del patio. La cuerda se curva entre postes.
    origen()
    s=1 if flor else -1
    def punto(i):
        return (-5.56,3.88-.76*sin(pi*i/12),z-3.4*s-8.13+16.26*i/12)
    for i in [0,12]:
        u,y,v=punto(i)
        poste(u,0,v,.094,4.04,madera)
        poste(u,4,v,.126,.16,oro)
    for i in range(12):
        tubo(punto(i),punto(i+1),.033,tinta,False,6)
        if i%2:
            u,y,v=punto(i)
            farol(u,y-.41,v)
    cerrar('faroles_plaza')


def calzada(perfil,z):
    for (a,x,r),(b,u,t) in zip(perfil,perfil[1:]):
        if z<=b:
            f=(z-a)/(b-a)
            return x+(u-x)*f,r+(t-r)*f
    return perfil[-1][1:]


def bambusal():
    cañas=Flora()
    for i in range(15):
        x,z=R(-1.67,1.67),R(-1.78,1.78)
        h=R(4.2,9.34)
        c=tono((.81,1,.83),R(.54,1.13))
        dx=R(-.19,.19)
        for j in range(12):
            y=h*j/12
            p=Vector((x+dx*y,y,z))
            q=p+Vector((dx,1,0))*h/12
            radio=.088-.004*j
            cañas.rama([p,q], [radio,radio+.006],7,c,13)
            if j<5:continue
            a=R(0,tau)
            v=p+radial(a,.75,.39)
            cañas.rama([p,v],[.027,.009],4,c,13)
            for _ in range(6):
                b=a+R(-1.58,1.58)
                cañas.brote(v,12,b,R(.71,1.21),R(.41,.85),.36*cos(b-a)-.24,.21)
    return cañas.cerrar('bambu')


def pagoda(x,z,pisos):
    origen(x,z,pi/2)
    caja(0,0,0,4.47,.69,4.55,piedra)
    for j in range(pisos):
        w=3.76-j*.43
        y=.69+j*2.12
        caja(0,y,0,w,1.89,w,madera)
        ventana(0,y+.43,w/2,w*.75,.9,tono(ambar,.57))
        for s in [-1,1]:
            poste(s*(w/2-.04),y,w/2,.13,1.72,laca)
        tejado(w+2.04,y+1.83,w+2.04,1.21,True)
    poste(0,y+2.86,0,.083,2.54,oro)
    for j in range(6):
        poste(0,y+3.11+j*.32,0,.45-.052*j,.083,oro)
    luz(0,1.36,2,ambar,6.4)
    cerrar('pagoda')


def barrios(arboles):
    """La misma red que usa el juego. Dejar bocas abiertas en todos los cruces."""
    with open('three/src/combate/arrabal.json') as f:
        red=json.load(f)
    nodos=red['nodos']
    curvas=[]
    for c in red['sendas']:
        puntos=[nodos[c['a']],*c['via'],nodos[c['b']]]
        for (z,x),(v,u) in zip(puntos,puntos[1:]):
            d=hypot(u-x,v-z)
            curvas.append((x,z,(u-x)/d,(v-z)/d,d,c['radio'],c['nombre']))
    plazas=[(*nodos[c['id']],c['radio']) for c in red['patios']]
    def libre(u,v,m):
        for x,z,dx,dz,d,r,_ in curvas:
            if abs(x-u)>d+r+m or abs(z-v)>d+r+m:continue
            t=max(0,min(d,(u-x)*dx+(v-z)*dz))
            if (u-x-t*dx)**2+(v-z-t*dz)**2<(r+m)**2:return False
        return all((u-x)**2+(v-z)**2>=(r+m)**2 for z,x,r in plazas)

    # Las parcelas quedan retiradas del agua. Reservar el espacio de los jardines.
    parcelas=[]
    for x,z,n in [(-16.6,393,4),(15.8,216,4),(59.7,468,3),(133.9,465,2)]:
        for i in range(n):
            v=z+12.5*i
            hogar(x,v,1,i,arboles)
            parcelas.append((x-6,v))
    for x,z,h in [(34,534,2),(53,507,3),(176,474,3),(-31,253,2),(157,394,2)]:
        pagoda(x,z,h)
        parcelas.append((x,z))
    # Dojo abierto al patio y casa de té.
    for x,z,a in [(-54,235,pi/2),(202,412,-pi/2)]:
        origen(x,z,a)
        caja(0,0,0,13,.52,6,piedra)
        caja(0,.51,0,13,.18,6.31,madera)
        caja(0,.65,-1,12,3.4,3.7,crema)
        for i in [-4,0,4]:
            ventana(i,.81,.91,3.65,2.83,ambar)
            farol(i,3.19,2.9)
        for i in [-6,-2,2,6]:
            poste(i,.52,2.6,.19,3.7,laca)
        tejado(15,4.06,7.7,2.2,True)
        cerrar('sala')
        parcelas.append((x,z))
    # Fin del patio. Un murete y dos hileras de faroles enmarcan la elección.
    origen(5,539.6)
    caja(0,0,0,19,.74,.51,piedra)
    caja(0,.74,0,19,.12,.65,teja)
    for i in range(-9,10,3):
        poste(i,0,0,.14,1.24,laca)
        poste(i,1.24,0,.17,.12,oro)
        if i%2:farol(i,1.74,0)
    for x in [-2,6,13,20]:
        plantar(arboles[0 if x==6 else 1],x,535,.95)
    cerrar('muro_santuario')
    # Arcos de faroles sobre los accesos al mercado y la aldea, fuera de las colisiones.
    for x,z,r in [(6,287,4.2),(64,482,4.3),(-12,421,4.6),(-12,398,4.6)]:
        origen(x,z)
        for s in [-1,1]:
            poste(s*(r+.3),0,0,.13,4.6,laca)
        for j in range(12):
            def punto(k):
                return ((r+.3)*(k/6-1),4.51-.63*sin(pi*k/12),0)
            tubo(punto(j),punto(j+1),.036,tinta,False,6)
            if j%2:
                u,h,v=punto(j)
                farol(u,h-.44,v)
    cerrar('guirnaldas')
    bambu=bambusal()
    bambu.location=(77,-458,0)
    for i,(x,z,dx,dz,d,r,nombre) in enumerate(curvas):
        # Muestrear cada borde en el espacio del mundo, incluyendo los tramos oblicuos.
        n=ceil(d)
        puente='Puente' in nombre or 'Pasarela' in nombre
        rojo=nombre=='Puente bermellón'
        for lado in [-1,1]:
            nx,nz=lado*dz,-lado*dx
            origen()
            plantas=Flora()
            for j in range(n):
                t=(j+.5)*d/n
                u=x+dx*t+nx*(r+.27)
                v=z+dz*t+nz*(r+.27)
                if (v>542 and u<15) or not libre(u,v,.18):continue
                def punto(s,h):
                    return u+s*dx,h,v+s*dz
                a,b=punto(-.51,0),punto(.51,0)
                alto=.97 if puente else .61
                tubo(a,b,.19,hierro,False,6)
                c=laca if rojo else madera
                for h in ([.39,.68,alto] if puente else [alto]):
                    tubo(punto(-.51,h),punto(.51,h),.073,c,False,6)
                if j%2==0:
                    poste(u,0,v,.091,alto+.13,c,False,6)
                    poste(u,alto+.13,v,.112,.06,oro,False,6)
                if puente:
                    if j%4==0:
                        caja(u,1.17,v,.32,.54,.32,papel,True)
                        caja(u,1.71,v,.46,.09,.46,teja)
                        luz(u,1.45,v,ambar,4.34)
                    continue
                if any(abs(u-a)<6.8 and abs(v-b)<6.4 for a,b in parcelas):continue
                if j%8==1 and lado<0:linterna(u,v)
                if j%2==0:
                    plantas.mata((u+nx*.89,0,v+nz*.89),R(.45,1.2),R(.46,1.21),j%6==0)
                plantas.pasto((u+nx*.44,0,v+nz*.44),R(.45,.89))
                if j%5==2:
                    k=R(3.4,5.6)
                    a,b=u+k*nx,v+k*nz
                    if libre(a,b,2.6) and not any(abs(a-q)<6.5 and abs(b-w)<6.4 for q,w in parcelas):
                        modelo=bambu if 'bambú' in nombre else arboles[1 if 'Pinar' in nombre else azar.randrange(3)]
                        plantar(modelo,a,b,R(.67,1.27) if nx<.6 else R(.45,.83))
            plantas.cerrar('sotobosque')
            cerrar('ribera')
        for j in range(6,n,16):
            u=x+dx*j+dz*(r+.67)
            v=z+dz*j-dx*(r+.67)
            if not libre(u,v,.46) or v>542 and u<15:continue
            origen(u,v,atan2(-dz,dx))
            farola()
        cerrar('farola_ribera')
    for z,x,r in plazas:
        origen()
        for j in range(16):
            a=j*tau/16
            u,v=x+(r+.52)*cos(a),z+(r+.52)*sin(a)
            if not libre(u,v,.42):continue
            linterna(u,v)
            luz(u,1.2,v,ambar,5.4)
            if j%2==0 and libre(u+cos(a)*3,v+sin(a)*3,2):
                plantar(arboles[j%3],u+cos(a)*3,v+sin(a)*3,.82)
        cerrar('faroles_patio')
