"""Acera continua de la unión de calles. Los cruces no llevan barreras."""
import bpy
import numpy as np
from math import atan2,pi,tau,hypot,sin,cos
from __main__ import (origen,caja,poste,tubo,volumen,farola,farol,cartel,luz,cerrar,
                      madera,cemento,tinta,hierro,teja,papel,oro,rojo,ambar,celeste,rosa,
                      laca,tono,galeria,arte,luces,rotulos,vivienda,rejillas,farolas,R,elegir,cable)
from trazado import red,guardar

def contornos(red_vial):
    # Campo de distancias a los ejes en metros. Isolíneas a nivel del bordillo.
    escala=1.5
    campo=np.full((414,525),100.)
    tipos=np.zeros(campo.shape,dtype=int)
    estilos=[]
    def disco(z,x,r,k):
        i,j=(x+30)*escala,(z+30)*escala
        n=int((r+14)*escala)
        a,b=max(0,int(i)-n),max(0,int(j)-n)
        zona=campo[a:int(i)+n,b:int(j)+n]
        y,u=np.indices(zona.shape)
        d=np.hypot(y+a-i,u+b-j)/escala-r
        tipos[a:int(i)+n,b:int(j)+n][d<zona]=k
        np.minimum(d,zona,out=zona)
    for c in red_vial['calles']:
        estilos.append(c['tipo'])
        for a,b in zip(c['puntos'],c['puntos'][1:]):
            for j in range(3):
                disco(a[0]+(b[0]-a[0])*j/3,a[1]+(b[1]-a[1])*j/3,c['radio'],len(estilos)-1)
        disco(*c['puntos'][-1],c['radio'],len(estilos)-1)
    for p in red_vial['plazas']:
        estilos.append('arcade' if p['id']=='neon' else 'mercado')
        disco(p['z'],p['x'],p['radio'],len(estilos)-1)
    def libre(x,z):
        return campo[round((x+30)*escala),round((z+30)*escala)]
    def curvas(nivel):
        d=campo-nivel
        dentro=d<0
        lineas={}
        for i,j in np.argwhere((dentro[1:,1:]!=dentro[:-1,:-1]) | (dentro[1:,:-1]!=dentro[:-1,1:]) | (dentro[1:,1:]!=dentro[1:,:-1])):
            pts=[]
            v=[(i,j),(i+1,j),(i+1,j+1),(i,j+1),(i,j)]
            for a,b in zip(v,v[1:]):
                if dentro[a]==dentro[b]:continue
                t=d[a]/(d[a]-d[b])
                pts.append(tuple(round((a[k]+t*(b[k]-a[k]))/escala-30,4) for k in [0,1]))
            for a,b in zip(pts[::2],pts[1::2]):
                lineas.setdefault(a,[]).append(b)
                lineas.setdefault(b,[]).append(a)
        while lineas:
            p=next(iter(lineas))
            camino=[]
            while p in lineas:
                camino.append(p)
                vecinos=lineas.pop(p)
                p=next((q for q in vecinos if q in lineas),camino[0])
            if len(camino)<14:continue
            puntos=np.array(camino)
            for i in range(2):
                puntos=(np.roll(puntos,1,0)+2*puntos+np.roll(puntos,-1,0))/4
            yield puntos
    for borde in curvas(.03):
        origen()
        # Muestrear a distancia uniforme sin las esquinas del reticulado.
        q=np.vstack([borde,borde[0]])
        arcos=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        def punto(s):
            s%=arcos[-1]
            i=np.searchsorted(arcos,s,'right')-1
            return q[i]+(q[i+1]-q[i])*(s-arcos[i])/max(.0001,arcos[i+1]-arcos[i])
        def normal(s,p,radio):
            dx,dz=punto(s+radio)-punto(s-radio)
            n=np.array([-dz,dx])/max(.001,hypot(dx,dz))
            return n if libre(*(p+n*1.2))>libre(*(p-n*1.2)) else -n
        def tramo(x,z):
            return (z>25 or x>35) and (z<147 or x>29)
        largo=arcos[-1]
        n=round(largo/1.15)
        acera=[]
        for i in range(n):
            s=i*largo/n
            p=punto(s)
            acera.append((p,normal(s,p,1.6)))
        for j,(p,u) in enumerate(acera):
            if not tramo(*p):continue
            q1,v=acera[(j+1)%n]
            def losa(a,b,y,c):
                pts=[p+a*u,q1+a*v,q1+b*v,p+b*u]
                if (q1[0]-p[0])*u[1]-(q1[1]-p[1])*u[0]>0:pts.reverse()
                volumen([(x,-.05,z) for x,z in pts],[(x,y,z) for x,z in pts],c)
            losa(.09,3.24,.128,tono(cemento,R(.58,.93)))
            losa(0,.16,.159,hierro)
            if j%24==0:cerrar('bordillo')
        cerrar('bordillo')
        for i in range(round(largo/8.3)):
            s=(i+.5)*largo/round(largo/8.3)
            p=punto(s)
            if not tramo(*p):continue
            u=normal(s,p,4.1)
            x,z=p+u*2.58
            estilo=estilos[tipos[round((p[0]+30)*escala),round((p[1]+30)*escala)]]
            yield x,z,atan2(-u[0],-u[1]),estilo,libre

def construir():
    datos=red()
    guardar(datos)
    solares=list(contornos(datos))
    # Se reutilizan las mallas locales en Blender, GLB y FBX. Cada instancia
    # tiene sus propios carteles, puntos de luz y paños en el atlas compartido.
    catalogo={}
    def modelo(estilo,bajo,k):
        clave=(estilo,bajo,k)
        if clave in catalogo:return catalogo[clave]
        anteriores=set(bpy.data.objects)
        l,r=len(luces),len(rotulos)
        inicio={n:tuple(map(len,a)) for n,a in arte.items()}
        galeria(0,0,0,8.2,estilo,bajo,k)
        objetos=[o for o in bpy.data.objects if o not in anteriores]
        laminas={}
        for n,(vs,fs,uv) in arte.items():
            i,j,v=inicio[n]
            laminas[n]=(vs[i:],[[k-i for k in f] for f in fs[j:]],uv[v:])
            del vs[i:],fs[j:],uv[v:]
        catalogo[clave]=(objetos,luces[l:],rotulos[r:],laminas)
        del luces[l:],rotulos[r:]
        return catalogo[clave]
    casas=[]
    postes=[]
    for i,(x,z,a,t,libre) in enumerate(solares):
        s,c=sin(a),cos(a)
        def pos(u,v):return x+c*u+s*v,z-s*u+c*v
        def sitio(u,v):return libre(*pos(u,v))
        if i%4==2 and sitio(0,2.07)>.07 and all(hypot(x-u,z-v)>14 for u,v in postes):
            origen(*pos(0,2.05),a)
            farola()
            postes.append((x,z))
            cerrar('alumbrado')
        # En una esquina cerrada, estrechar la fachada o rematar con un muro.
        ancho=8.2
        for w in (8.2,6.4,4.8):
            if min(sitio(u,v) for u in [-w/2,0,w/2] for v in [.95,-2,-4.8])>.45:break
            ancho=w-1.6
        if ancho<4 or any(hypot(x-u,z-v)<5 for u,v in casas):
            if sitio(0,0)>1.05:
                origen(x,z,a)
                caja(0,0,-.55,4.3,2.23,1.1,madera)
                caja(0,2.23,-.55,4.6,.17,1.38,teja)
                for j in [-1,1]:poste(j*1.77,.12,.09,.083,2.21,laca)
                cerrar('tapia')
            continue
        casas.append((x,z))
        if t=='bano' and i%3==1 and ancho>7 and min(sitio(u,-7) for u in (-4,0,4))>1:
            origen(x,z,a)
            vivienda(8.05,False,elegir(['月光','食堂','珈琲','酒場']),ambar)
            cerrar('posada')
            continue
        estilo=t
        modelos,ll,rr,laminas=modelo(estilo,s<-.43,i%4)
        f=ancho/8.2
        for o in modelos:
            copia=o.copy()
            copia.location=(x,-z,0)
            copia.rotation_euler.z=a
            copia.scale.x=f
            bpy.context.collection.objects.link(copia)
        origen(x,z,a)
        for u,y,v,r,g,b,d in ll:luz(u*f,y,v,(r,g,b),d)
        for u,y,v,ang,w,h,n,r,g,b in rr:cartel(u*f,y,v,w*f,h,n,(r,g,b),ang)
        for n,(vs,fs,uv) in laminas.items():
            av,af,au=arte[n]
            k=len(av)
            for u,v,y in vs:
                px,pz=pos(u*f,-v)
                av.append((px,-pz,y))
            af.extend([tuple(k+t for t in cara) for cara in fs])
            au.extend(uv)
    for objetos,*_ in catalogo.values():
        for o in objetos:bpy.data.objects.remove(o,do_unlink=True)
    # Remates con un portón y un rótulo propio, visibles al final de los nueve fondos.
    fondos={'bonsai':'盆栽','gatos':'猫','muros':'城壁','vapor':'湯','carpas':'鯉','azoteas':'屋上','dojo':'道場','cuervos':'烏','ceramica':'陶芸'}
    for calle in datos['calles']:
        puntos=calle['puntos']
        z,x=puntos[len(puntos)//2]
        r=calle['radio']
        if calle['b'] in fondos:
            b,u=puntos[-1]
            a,v=puntos[-2]
            ang=atan2(v-u,a-b)
            origen(u-(r+.8)*sin(ang),b-(r+.8)*cos(ang),ang)
            caja(0,.11,0,4.5,3.24,.27,madera)
            for lado in [-1,1]:
                poste(lado*2.08,.1,.19,.15,3.46,laca)
                farol(lado*1.65,2.1,.56)
                caja(lado*.93,.19,.16,1.81,2.52,.12,hierro)
                for j in range(8):caja(lado*(.12+j*.22),.2,.25,.14,2.48,.08,madera)
            caja(0,3.38,0,5.07,.25,1.18,teja)
            cartel(0,2.99,.26,1.4,.52,fondos[calle['b']],ambar)
            luz(0,2,.73,ambar,5.3)
            cerrar('porton_'+calle['b'])
        if calle['tipo'] in ['pasaje','mercado','arcade'] and r<6:
            for j in range(8,len(puntos)-5,12):
                z,x=puntos[j]
                dz,dx=puntos[j+1]
                origen(x,z,atan2(dx-x,dz-z))
                for lado in [-1,1]:poste(lado*(r+.35),.12,0,.059,4.86,hierro)
                cable((-r-.35,4.81,0),(r+.35,4.81,0),.84)
                for k in range(-3,4):
                    if calle['tipo']=='arcade':
                        caja(k*r*.28,3.68+.066*k*k,0,.69,.079,.075,celeste if k%2 else rosa,True)
                    else:farol(k*r*.28,3.57+.066*k*k,0)
        cerrar('registros')
    from vehiculos import aparcar,equipamiento
    aparcar(datos['vehiculos'])
    equipamiento(datos['vehiculos'],solares[0][-1],rejillas,farolas)
    mobiliario(datos,solares[0][-1])
    print('DISTRITO',len(casas),'fachadas',len(postes),'farolas')

def mobiliario(datos,libre):
    # Señales en las aceras de los cruces ortogonales, fuera de las plazas.
    esquinas={}
    for c in datos['calles']:
        (z,x),(b,a)=c['puntos'][0],c['puntos'][-1]
        if min(abs(z-b),abs(x-a))>.01 or c['radio']<4:continue
        for id,p in [(c['a'],(z,x)),(c['b'],(b,a))]:
            punto=esquinas.setdefault(id,[p,0,0,0])
            punto[1 if x==a else 2]=max(punto[1 if x==a else 2],c['radio'])
            punto[3]+=1
    for id,((z,x),rx,rz,n) in esquinas.items():
        if n<3 or min(rx,rz)==0 or any(p['id']==id for p in datos['plazas']):continue
        principal=id in ('central','forja','mercado','opera','telas','aduana')
        for lado in [-1,1]:
            for arco in ([1,-1] if principal else [1]):
                px=x+lado*(rx+.91)
                pz=z+lado*arco*(rz+.91)
                if libre(px,pz)<.38:continue
                origen(px,pz,atan2(-lado,0) if arco==1 else (pi if lado<0 else 0))
                poste(0,.1,0,.104,5.61,hierro,False,8)
                for y in [.2,.51,4.53,5.32]:poste(0,y,0,.146,.115,cemento,False,8)
                tubo((0,5.25,0),(0,5.25,3.6),.071,hierro)
                tubo((0,4.5,0),(0,5.25,1.65),.042,hierro)
                caja(0,4.64,2.79,.48,.61,1.63,tinta)
                for i,color in enumerate([(.018,1,.52),ambar,rojo]):
                    for s in [-1,1]:
                        v=2.29+.5*i
                        activo=i==(2 if arco==1 else 0)
                        tubo((s*.23,4.94,v),(s*.29,4.94,v),.184,color if activo else tono(color,.067),True,12)
                        caja(s*.34,5.16,v,.29,.039,.4,hierro)
                caja(0,2.49,.22,.34,.74,.39,tinta)
                caja(0,2.57,.43,.24,.24,.028,rojo,True)
                caja(0,3.46,.65,.15,.68,1.89,(.03,.11,.44))
                cartel(.09,3.8,.65,1.78,.59,'中央通' if id=='central' else '一丁目',(.36,.76,1),pi/2)
                for k in range(3):
                    u=-.32-k*1.05
                    poste(u,.12,0,.046,.79,hierro,False,6)
                    poste(u,.75,0,.054,.08,papel,False,6)
                for y in [.43,.85]:tubo((-.32,y,0),(-2.42,y,0),.041,hierro,False,6)
        cerrar('semaforos')
    # Núcleos de oficinas, áticos y patios técnicos en los solares profundos.
    # El campo de distancias reserva el espacio de las fachadas y el de las vías.
    for x in range(-10,220,10):
        for z in range(1,279,10):
            if (x<39 and z>142) or (x<36 and z<27):continue
            if libre(x,z)<12:continue
            h=elegir([10,14,18,21,26,31])
            origen(x,z)
            caja(0,0,0,9.88,h,9.88,elegir([teja,cemento,hierro]))
            caja(0,h,0,10.05,.32,10.05,hierro)
            caja(-1,h+.32,-1,4,1.65,5,teja)
            for j in [-1,1]:
                caja(2.7,h+.32,j*1.8,2,.86,2.8,hierro)
                poste(2.7,h+1.18,j*1.8,.81,.06,tinta,False,12)
            for i in range(4):
                origen(x,z,i*pi/2)
                for y in range(4,h-1,3):
                    caja(0,y,4.961,9.3,1.54,.07,tinta)
                    for j in range(-2,3):
                        if R(0,1)<.55:continue
                        caja(j*1.86,y+.11,5.01,1.67,1.29,.045,tono(elegir([papel,celeste,ambar]),R(.04,.26)),True)
            poste(-2,h+1,-2,.064,4.6,hierro,False,6)
            poste(-2,h+5.6,-2,.09,.17,rojo,True,6)
        cerrar('oficinas')
