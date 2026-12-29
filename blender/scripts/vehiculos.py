"""Vehículos urbanos en metros. Modelos locales compartidos, frente en +Z."""
from math import pi, tau, sin, cos, atan2, sqrt
import bpy
from mathutils import Vector
from __main__ import (origen,caja,tubo as cilindro,capas,poste,tono,cerrar,cartel,
                      tinta,hierro,cemento,papel,celeste,rojo,ambar)

goma=(.018,.021,.028)
cristal=(.023,.068,.112)
metal=(.45,.51,.56)
pinturas=[(.73,.76,.77),(.13,.19,.26),(.11,.32,.46),(.65,.045,.055),(.92,.46,.095),(.105,.37,.33)]

# Las curvas se calculan una vez por modelo. Se sueldan sólo dentro de
# cada paño para conservar los filos de chapa, juntas y aros mecanizados.
lisos=[]
def tubo(a,b,r,c,lit=False,n=8,r2=None):
    inicio=len(capas[0][1])
    cilindro(a,b,r,c,lit,n,r2)
    if not lit and n>=8:lisos.extend(range(inicio,inicio+n))

def superficie(filas,c,invertir=False,cerrada=False,lit=False):
    vs,fs,cs,ids=capas[int(lit)]
    i=len(vs)
    n=len(filas[0])
    for k,fila in enumerate(filas):
        for x,y,z in fila:
            vs.append((x,-z,y))
            cs.extend((*c,1))
            ids.append(0)
        if not k:continue
        for j in range(n if cerrada else n-1):
            a,b=i+j,i+(j+1)%n
            cara=(a,b,b+n,a+n)
            if not lit:lisos.append(len(fs))
            fs.append(cara[::-1] if invertir else cara)
        i+=n

def linea(puntos,r,c,lit=False,n=6):
    # Transporte del marco entre secciones. Evita saltos de luz y juntas
    # transversales en gomas, montantes y molduras.
    secciones=[]
    for j,p in enumerate(puntos):
        eje=(Vector(puntos[min(j+1,len(puntos)-1)])-Vector(puntos[max(j-1,0)])).normalized()
        u=(eje.orthogonal() if j==0 else u-eje*eje.dot(u)).normalized()
        v=eje.cross(u)
        secciones.append([Vector(p)+r*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)])
    superficie(secciones,c,False,True,lit)

def serie(n):return [i/n for i in range(n+1)]

def ovalo(x,y,z,rx,ry,rz,c,n=14,lit=False):
    superficie([[(x+rx*cos(a)*cos(b),y+ry*sin(a),z+rz*cos(a)*sin(b))
                 for b in [j*tau/n for j in range(n)]]
                for a in [(t-.5)*3.12 for t in serie(8)]],c,True,True,lit)

def torno(x,y,z,perfil,c,n=28):
    # Perfil axial de izquierda a derecha, radio medido desde el cubo.
    superficie([[(x+d,y+r*sin(a),z+r*cos(a)) for a in [j*tau/n for j in range(n)]]
                for d,r in perfil],c,True,True)

def anillo(x,y,z,r,grosor,c,n=24):
    torno(x,y,z,[(-grosor*cos(a),r+grosor*sin(a)) for a in [tau*t for t in serie(8)]],c,n)

def guardabarros(z,r,ancho,c,a,b):
    superficie([[(ancho*u,(r-.055)+(r-.024*u*u)*sin(t),z+(r-.024*u*u)*cos(t))
                  for u in [-1,-.8,-.45,0,.45,.8,1]] for t in [a+(b-a)*u for u in serie(18)]],c)

def rueda(x,y,z,r,bici=False,auto=False):
    if bici:
        anillo(x,y,z,r-.022,.022,goma,32)
        anillo(x,y,z,r-.049,.012,metal,32)
    else:
        ancho=.109 if auto else .078
        radio=.222 if auto else .194
        perfil=[(-1,.012),(-1,.05),(-.96,.082),(-.8,.101),(-.46,.11),(0,.113),(.46,.11),(.8,.101),(.96,.082),(1,.05),(1,.012)]
        torno(x,y,z,[(u*ancho,r-.113+v) for u,v in perfil],goma,32)
        torno(x,y,z,[(-ancho,radio),(-ancho+.015,radio-.023),(ancho-.015,radio-.023),(ancho,radio)],hierro)
        for s in [-1,1]:
            if auto and x*s<0:continue
            u=x+s*ancho
            anillo(u,y,z,radio-.005,.012,metal,32)
            anillo(u,y,z,radio+.035,.003,hierro,32)
            d=x+s*(ancho-.043)
            tubo((d-.005,y,z),(d+.005,y,z),.155,hierro,False,24)
            anillo(d+s*.009,y,z,.13,.009,metal)
            ovalo(d+s*.017,y+.018,z-.138,.016,.07,.029,(.57,.043,.018),10)
            tubo((u,y,z),(u+s*.009,y,z),.047,hierro,False,12)
            for i in range(5):
                a=tau*i/5+.25
                for b in [-.14,.14]:
                    tubo((u-s*.009,y+.044*sin(a),z+.044*cos(a)),
                         (u-s*.006,y+(radio-.01)*sin(a+b),z+(radio-.01)*cos(a+b)),.021,metal,False,5,.012)
            tubo((u,y,z),(u+s*.013,y,z),.026,metal,False,12)
        if auto:return
    tubo((x-.09,y,z),(x+.09,y,z),.03 if bici else .05,hierro,False,12)
    if bici:
        for j in range(18):
            a=j*tau/18
            tubo((x+.021*(-1)**j,y,z),(x,y+sin(a)*(r-.049),z+cos(a)*(r-.049)),.004,metal,False,4)

def bici(c):
    for z in [-.55,.55]:rueda(0,.342,z,.342,True)
    for a,b in [((.34,-.55),(.29,-.06)),((.34,-.55),(.77,-.23)),((.29,-.06),(.85,-.25)),
                ((.29,-.06),(.71,.38)),((.77,-.23),(.8,.36)),((.34,.55),(.97,.32))]:
        tubo((0,*a),(0,*b),.023,c,False,8)
    tubo((0,.75,-.22),(0,.94,-.29),.018,metal)
    ovalo(0,.953,-.29,.094,.046,.143,goma)
    guardabarros(-.55,.397,.036,hierro,.33,2.96)
    guardabarros(.55,.397,.036,c,.51,2.54)
    for t in [-1,1]:
        tubo((.047,.34+.031*t,-.55),(.047,.29+.094*t,-.06),.007,hierro)
        tubo((.042*t,.34,.55),(.042*t,.746,.419),.014,metal)
    linea([(.21,1.078,.346),(.18,.99,.407),(.09,.812,.402),(0,.654,.437)],.008,goma)
    ovalo(0,.677,.703,.044,.041,.047,metal)
    ovalo(0,.677,.732,.038,.035,.03,tono(papel,.29),10,True)
    tubo((0,.95,.32),(0,1.08,.36),.017,metal)
    tubo((-.29,1.08,.36),(.29,1.08,.36),.017,metal)
    anillo(.046,.29,-.06,.094,.012,metal,12)
    for s in [-1,1]:
        tubo((s*.21,1.08,.36),(s*.3,1.08,.31),.025,goma)
        tubo((s*.06,.29,-.06),(s*.06,.29+s*.13,-.06),.013,metal)
        caja(s*.115,.29+s*.13,-.06,.11,.024,.063,goma)
        tubo((s*.1,.35,-.55),(s*.1,.72,-.61),.011,metal)
    for x in [-.108,-.041,.041,.108]:
        tubo((x,.738,-.765),(x,.738,-.324),.011,hierro)
    for z in [-.765,-.324]:tubo((-.11,.738,z),(.11,.738,z),.014,metal)
    caja(0,.694,-.775,.09,.045,.02,tono(rojo,.48),True)
    # Cesta de alambre y caballete.
    caja(0,.735,.608,.35,.026,.29,hierro)
    for i in range(3):
        y=.76+.09*i
        for s in [-1,1]:
            tubo((-.18,y,.61+.15*s),(.18,y,.61+.15*s),.008,metal,False,4)
            tubo((.18*s,y,.46),(.18*s,y,.76),.008,metal,False,4)
    for x in [.045*j for j in range(-4,5)]:
        for z in [.46,.76]:tubo((x,.73,z),(x,.97,z),.005,hierro,False,4)
    tubo((0,.29,-.15),(.21,.01,-.27),.014,metal)
    # Aro de aparcamiento al lado de la rueda trasera.
    for z in [-.74,-.14]:
        poste(.28,0,z,.027,.68,metal,False,8)
        poste(.28,.54,z,.029,.052,ambar,False,8)
    tubo((.28,.67,-.74),(.28,.67,-.14),.029,metal)

def moto(c):
    for z in [-.686,.686]:rueda(0,.326,z,.326)
    guardabarros(.686,.381,.107,c,.63,2.98)
    guardabarros(-.686,.381,.099,hierro,.08,2.89)
    # Chasis tubular, horquilla invertida, muelles y mandos.
    for s in [-1,1]:
        x=s*.114
        tubo((x,.326,.686),(x,1.044,.348),.027,metal)
        tubo((x,.612,.552),(x,.999,.37),.04,(.72,.413,.132))
        tubo((x,.326,-.686),(x,.36,.11),.046,hierro)
        tubo((x,.326,-.686),(x,.71,-.4),.023,metal)
        for i in range(8):
            a=(i+1)/10
            p=(x,.326+.384*a,-.686+.286*a)
            tubo(p,(x,p[1]+.016,p[2]+.012),.041,goma)
        linea([(x,.35,-.14),(x,.62,-.41),(x,.76,-.83)],.036,c)
        linea([(x,.35,-.14),(x,.29,.14),(x,.85,.35),(x,.68,-.41)],.041,hierro)
        linea([(x,1.01,.35),(.23*s,1.092,.314),(.374*s,1.08,.226)],.019,metal)
        tubo((.257*s,1.09,.296),(.374*s,1.08,.226),.031,goma)
        tubo((s*.21,1.08,.324),(s*.31,1.25,.38),.012,metal)
        ovalo(.31*s,1.26,.39,.081,.045,.034,goma)
        ovalo(.31*s,1.26,.375,.073,.038,.026,metal)
        tubo((s*.1,.86,.487),(s*.203,.857,.509),.016,hierro)
        ovalo(.203*s,.857,.509,.051,.035,.046,hierro,12)
        ovalo(.203*s,.857,.523,.046,.029,.041,tono(ambar,.62),12,True)
        ovalo(.217*s,.866,.549,.017,.009,.016,papel,10,True)
        linea([(x,.47,.17),(x,.36,.27),(x,.239,.205),(s*.19,.213,-.012)],.029,metal)
        tubo((x,.35,-.16),(.24*s,.35,-.16),.022,goma)
        tubo((s*.19,.22,.01),(s*.259,.46,-.79),.041,metal)
        tubo((s*.23,.333,-.36),(s*.27,.484,-.844),.075,hierro,False,14,.09)
        tubo((s*.27,.484,-.844),(s*.272,.491,-.866),.081,metal,False,14)
        tubo((s*.272,.491,-.866),(s*.274,.499,-.871),.061,goma,False,14)
    ovalo(0,.453,-.039,.23,.181,.231,hierro)
    tubo((-.219,.426,-.066),(.219,.426,-.066),.122,metal,False,20)
    tubo((-.225,.426,-.066),(.225,.426,-.066),.096,hierro,False,20)
    for j in range(6):caja(0,.52+.032*j,.061,.354,.017,.224,metal)
    # Depósito, colín, silla en dos alturas y faro con bisel.
    ovalo(0,.74,-.57,.183,.112,.379,c,20)
    ovalo(0,.809,-.561,.171,.084,.302,goma,20)
    ovalo(0,.762,-.263,.184,.071,.302,goma,20)
    ovalo(0,.833,.111,.241,.203,.318,c,26)
    for b in [-1,1]:
        # Filete marfil sobre el depósito y rodilleras de caucho.
        ovalo(b*.204,.778,.034,.036,.071,.133,goma)
        for a,col in [(.355,(.85,.69,.427)),(.42,hierro)]:
            linea([(b*.242*cos(a)*cos(t),.833+.204*sin(a),.111+.32*cos(a)*sin(t))
                   for t in [-1.18+2.38*f for f in serie(15)]],.005,col)
        ovalo(b*.235,.854,.143,.012,.041,.055,metal)
        ovalo(b*.244,.854,.143,.008,.031,.044,hierro)
        linea([(b*.18,1.072,.32),(b*.194,1.,.392),(b*.196,.851,.428),(b*.18,.718,.366),(b*.144,.604,.156)],.01,goma)
        for j in range(4):tubo((b*.218,.41+.062*sin(j*pi/2),-.066+.062*cos(j*pi/2)),
            (b*.233,.41+.062*sin(j*pi/2),-.066+.062*cos(j*pi/2)),.011,metal,False,6)
    poste(0,1.029,.11,.072,.014,metal,False,16)
    poste(0,1.04,.11,.049,.007,hierro)
    tubo((0,.89,.423),(0,.89,.58),.121,goma,False,24,.144)
    tubo((0,.89,.58),(0,.89,.61),.144,metal,False,24,.132)
    # Reflector de vidrio estriado sobre una parábola de aluminio.
    for r,z,col in [(.119,.614,(.18,.156,.116)),(.105,.618,(.66,.51,.26)),
                    (.097,.622,(.27,.218,.137)),(.086,.628,(.47,.366,.19)),
                    (.064,.632,(.71,.61,.428)),(.045,.635,(1,.9,.655))]:
        tubo((0,.89,z-.005),(0,.89,z),r,col,True,28)
    for j in range(-4,5):
        x=.02*j
        d=sqrt(.095**2-x*x)
        tubo((x,.89-d,.636),(x,.89+d,.636),.002,tono(papel,.53),True,4)
    for j in [-1,0,1]:
        linea([(.119*t,.89+.051*j,.613+.034*sqrt(max(0,1-t*t))) for t in [2*f-1 for f in serie(8)]],.005,hierro)
    tubo((0,.962,.387),(0,1.08,.337),.066,hierro,False,16)
    tubo((0,1.08,.337),(0,1.088,.333),.057,cristal,False,16)
    ovalo(0,.75,-.94,.132,.038,.03,tono(rojo,.65),14,True)
    caja(0,.591,-.953,.17,.109,.016,cemento)
    tubo((-.13,.36,-.15),(-.34,.008,-.26),.021,metal)


def auto(tipo,c):
    van=tipo=='furgon'
    corto=tipo=='compacto'
    l=2.14 if van else 1.82 if corto else 2.24
    w=.852 if corto else .88
    h=1.94 if van else 1.52 if corto else 1.41
    frente=l-(.63 if van else .96 if corto else 1.19)
    fondo=-l+(.19 if van or corto else .75)
    tras=fondo+(.14 if van else .32 if corto else .56)
    nariz=frente-(.43 if van else .65)
    ejes=[-l+.72,l-.69]
    techo=w-(.122 if van else .208)
    cintura=1.013 if van else .949 if corto else .899
    def alzada(z):
        borde=max(0,(abs(z)-l+.195)/.195)
        return cintura-.068*borde**3-(.138 if van else .211)*max(0,(z-frente)/(l-frente))**1.55-.042*max(0,(fondo-z)/(fondo+l))**2
    def ancho(z):
        esquina=max(0,(abs(z)-l+.315)/.315)
        return w-.188*esquina**3-.024*cos(z*1.87)
    def arco(z):
        d=min(abs(z-e) for e in ejes)
        return .175 if d>.383 else .332+sqrt(max(0,.383**2-d*d))
    def lado(s,z,t):
        y=arco(z)+(alzada(z)-arco(z))*t
        x=ancho(z)-.068*(1-t)**6*max(0,1-(arco(z)-.175)*7)+.016*sin(2*pi*t)-.063*t**8
        return (x*s,y,z)
    def chapa(u,z):
        return (u*(ancho(z)-.063),alzada(z)+.047*(1-u*u)+.014*sin(3.9*u)**6+.023*(1-u**12),z)
    zs=sorted(set([-l+2*l*t for t in serie(38)]+[e+.3831*s for e in ejes for s in [-1,1]]+
                  [e+.383*cos(pi*t) for e in ejes for t in serie(16)]+[s*(l-d) for d in [.024,.068,.136] for s in [-1,1]]+[frente,fondo]))
    us=[2*t-1 for t in serie(20)]
    superficie([[chapa(u,z) for u in us] for z in zs],c,True)
    for s in [-1,1]:
        superficie([[lado(s,z,t) for t in [0,.07,.17,.4,.62,.72,.79,.87,.94,1]] for z in zs],c,s<0)
        for e in ejes:
            rueda(s*(w-.116),.335,e,.334,auto=True)
            # Paso de rueda con retorno hacia el hueco interior.
            puntos=[lado(s,e-.383*cos(pi*t),0) for t in serie(20)]
            puntos=[(s*(ancho(z)-.004),y,z) for _,y,z in puntos]
            superficie([puntos,[(x-.22*s,y-.018,z) for x,y,z in puntos]],goma,s<0)
            linea(puntos,.018,hierro if van else c)
        caja(s*(w-.087),.157,.01,.146,.082,ejes[1]-ejes[0]-.75,goma)
        tubo((s*(w-.024),.238,ejes[0]+.37),(s*(w-.024),.238,ejes[1]-.37),.015,hierro)
        # Laterales de cristal con unión curvada al pilar del parabrisas.
        def ventana(t,v):
            z=fondo+(tras-fondo)*v+t*((frente-fondo)*(1-v)+(nariz-tras)*v)
            x=(ancho(z)-.063)*(1-v)+techo*v+.039*sin(pi*v)
            return s*x,cintura+v*(h-.097-cintura),z
        for a,b,material in [(0,.095,c),(.095,.444,cristal),(.444,.478,goma),(.478,.94,cristal),(.94,1,c)]:
            superficie([[ventana(a+t*(b-a),v) for t in serie(7)] for v in serie(7)],material,s>0)
        for v in [0,1]:
            linea([ventana(t,v) for t in serie(15)],.021,goma)
            if not v:linea([(x+s*.013,y+.009,z) for x,y,z in [ventana(t,v) for t in serie(15)]],.009,metal)
        for t in [.095,.461,.94]+([.254] if van else []):
            linea([ventana(t,v) for v in serie(6)],.018 if t==.254 else .011,goma)
        for t in [.12,.46,.94]:
            z=fondo+(frente-fondo)*t
            linea([(x+s*.004,y,b) for x,y,b in [lado(s,z,u) for u in serie(14)]],.0065,goma,False,4)
            if t!=.94:
                x,y,z=lado(s,z+.16,.8)
                ovalo(x,y,z,.032,.028,.109,goma,10)
                ovalo(x+s*.018,y+.007,z,.03,.018,.097,metal,10)
        if van:
            tubo((s*w,.732,-1.74),(s*w,.732,-.23),.021,hierro)
        z=frente-.32
        tubo((s*(w-.098),cintura,z-.062),(s*(w+.048),cintura+.075,z),.034,goma)
        ovalo(s*(w+.069),cintura+.091,z,.128,.068,.089,c)
        ovalo(s*(w+.069),cintura+.09,z-.042,.11,.051,.059,metal)
        # Parabrisas y luneta, abombados en ambos ejes.
        z0,z1=(frente,nariz) if s>0 else (fondo,tras)
        def luna(u,v):
            x,y,z=chapa(u,z0)
            k=1-u*u
            return (x*(1-v)+techo*u*v,y*(1-v)+(h-.097+.041*k)*v+.024*k*sin(pi*v),
                    z*(1-v)+z1*v+s*.061*k*sin(pi*v))
        superficie([[luna(u,v) for u in us] for v in serie(9)],cristal,s<0)
        for v in [0,1]:linea([luna(u,v) for u in us],.018,goma)
        for b in [-1,1]:linea([luna(b,v) for v in serie(9)],.041,c)
        if s>0:
            for a in [-.84,.015]:
                linea([(x,y+.013,z+.011) for x,y,z in [luna(a+.713*t,.093+.044*t) for t in serie(6)]],.011,goma)
                linea([(x,y+.004,z) for x,y,z in
                       [chapa((1 if a>0 else -1)*(.81-.12*(q-frente)/(l-frente)),q) for q in zs if q>=frente]],.006,goma)
        # Los paragolpes siguen el perfil del lateral. Ópticas empotradas y
        # firmas de luz finas, con el mismo radio que el frontal.
        def morro(u,t,d=0):
            x,y,z=lado(1,s*l,t)
            relieve=(.047*(1-u*u)+.014*sin(3.9*u)**6+.023*(1-u**12))*t**8
            return (x*u,y+relieve,z+s*(d+.116*(1-u*u)*sin(t*pi)**.67))
        superficie([[morro(u,t) for u in us] for t in [0,.07,.16,.38,.63,.79,.87,.94,1]],c,s<0)
        def banda(a,b,base,alto,col,d,lit=False,sube=0):
            superficie([[morro(a+(b-a)*t,base+sube*t+v*alto,d) for t in serie(10)] for v in serie(3)],col,(b<a)==(s>0),False,lit)
        banda(-1,1,.006,.115,goma,.006)
        banda(-.89,.89,.113,.02,metal,.01)
        banda(-.64,.64,.18,.21,goma,.006)
        if s>0:
            banda(-.53,.53,.46,.362,goma,.007)
            for j in range(5):banda(-.52,.52,.49+.069*j,.019,hierro,.012)
            banda(-.62,.62,.816,.033,metal,.015)
        else:
            banda(-.7,.7,.565,.213,goma,.009)
            banda(-.65,.65,.701,.026,tono(rojo,.26),.015,True)
        for b in [-1,1]:
            banda(.486*b,.986*b,.532,.252,goma,.013,False,.096)
            banda(.518*b,.966*b,.565,.176,cristal if s>0 else (.41,.008,.004),.021,False,.096)
            banda(.52*b,.97*b,.68,.054,(.53,.75,.86) if s>0 else rojo,.029,True,.096)
            banda(.889*b,.965*b,.655,.097,tono(ambar,.68),.03,True,.013)
            if s>0:
                for j in [.57,.72]:
                    x,y,z=morro(b*j,.661,.024)
                    ovalo(x,y,z,.037,.021,.014,(.44,.53,.71),10,True)
                banda(.697*b,.97*b,.188,.183,goma,.017,False,.034)
            # El intermitente continúa alrededor de la aleta.
            linea([(x+b*.004,y,z) for x,y,z in [lado(b,s*(l-.015-.205*t),.764+.056*t) for t in serie(6)]],
                  .012,tono(ambar if s>0 else rojo,.47),True)
            if s>0:
                ovalo(b*.506,.31,l+.062,.055,.03,.026,metal)
            else:
                tubo((b*.46,.225,-l),(b*.46,.225,-l-.112),.049,metal,False,14)
                tubo((b*.46,.225,-l-.112),(b*.46,.225,-l-.118),.04,goma,False,14)
        ovalo(0,.175+(alzada(l*s)-.175)*.72,s*(l+.118),.059,.033,.016,metal)
        caja(0,.321,s*(l+.121),.39,.167,.036,goma)
        caja(0,.335,s*(l+.142),.362,.142,.013,metal if not corto else (.91,.58,.084))
        for j in range(4):caja(.067*(j-1.5),.361,s*(l+.155),.036,.063,.011,tinta)
    caja(0,.162,0,1.44,.14,2*l-.42,goma)
    # Corona del techo y marco del vidrio panorámico.
    def cubierta(u,t,d=0):
        return (u*techo,h-.097+.041*(1-u*u)+(.056+.025*u*u)*sin(pi*t)**.54-.074*abs(u)**12*sin(pi*t)+d,tras+t*(nariz-tras))
    ts=[0,.015,.044,.1,.21,.34,.5,.66,.79,.9,.956,.985,1]
    superficie([[cubierta(u,t) for u in us] for t in ts],c,True)
    for s in [-1,1]:
        superficie([[(s*techo,h-.097,tras+t*(nariz-tras)) for t in ts],[cubierta(s,t) for t in ts]],c,s>0)
        linea([cubierta(.941*s,t) for t in ts],.011,hierro)
    if van:
        for i in range(-3,4):linea([cubierta(i*.25,t) for t in ts[2:-2]],.017,c)
        for s in [-1,1]:
            for t in [.19,.83]:poste(.56*s,h-.033,tras+t*(nariz-tras),.035,.109,goma)
            tubo((s*.56,h+.066,tras+.212),(s*.56,h+.066,nariz-.212),.03,metal)
        for t in [.19,.83]:
            z=tras+t*(nariz-tras)
            tubo((-.627,h+.104,z),(.627,h+.104,z),.025,hierro)
    elif not corto:
        for ancho_luna,a,b,d,col in [(.761,.255,.821,.006,goma),(.72,.28,.798,.011,cristal)]:
            superficie([[cubierta(u*ancho_luna,a+(b-a)*t,d) for u in us] for t in serie(9)],col,True)
    else:
        linea([(x,y+.011,z-.07) for x,y,z in [cubierta(u,.026) for u in us]],.042,c)


def aparcar(vehiculos):
    # Las copias enlazadas conservan las mallas en los tres formatos de salida.
    modelos={}
    for v in vehiculos:
        k=(v['tipo'],v['color'])
        if k not in modelos:
            origen()
            lisos.clear()
            anteriores=set(bpy.data.objects)
            t,i=k
            if t=='bici':bici(pinturas[i])
            elif t=='moto':moto(pinturas[i])
            else:auto(t,pinturas[i])
            cerrar('vehiculo_'+t)
            modelos[k]=[o for o in bpy.data.objects if o not in anteriores]
            # Una malla compartida por modelo y pintura, con acabado por vértice.
            # Código 0 para laca, 1 para vidrio, 2 para metal y 3 para goma.
            tipo_color={tuple(round(x*f,4) for x in color):codigo
                        for color,codigo in [(cristal,1),(metal,2),(hierro,2),(goma,3),(tinta,3)]
                        for f in [1,.54]}
            for o in modelos[k]:
                if o.name.startswith('luz_'):continue
                m=o.data
                for j in lisos:m.polygons[j].use_smooth=True
                colores=m.color_attributes['Color'].data
                valores=[float(tipo_color.get(tuple(round(x,4) for x in v.color[:3]),0)) for v in colores]
                m.attributes.new('_ACABADO','FLOAT','POINT').data.foreach_set('value',valores)
                m.update()
        for o in modelos[k]:
            m=o.copy()
            m.location=(v['x'],-v['z'],0)
            m.rotation_euler.z=atan2(v['dx'],v['dz'])
            bpy.context.collection.objects.link(m)
    for lista in modelos.values():
        for o in lista:bpy.data.objects.remove(o,do_unlink=True)

def equipamiento(vehiculos,libre,rejillas,farolas):
    tubo=cilindro
    # El sentido de la marcha deja el bordillo en el +X local del vehículo.
    puestos=[]
    for i,v in enumerate(vehiculos):
        x,z=v['x'],v['z']
        a=atan2(v['dx'],v['dz'])
        d=.42+v['ancho']/2
        # Banco, contenedores y cuadros eléctricos en la franja de servicios.
        u,b=x+cos(a)*(d+.94),z-sin(a)*(d+.94)
        if libre(u,b)<.48 or any((u-q)**2+(b-p)**2<5**2 for q,p in puestos):continue
        if any((u-q+dx*2.32)**2+(b-p+dz*2.32)**2<2.4**2 for q,y,p,dx,dz in farolas):continue
        puestos.append((u,b))
        origen(u,b,a-pi/2)
        k=i%5
        if k==0:
            poste(0,.13,0,.047,2.95,metal)
            caja(0,2.29,0,.66,.79,.087,(.018,.088,.47))
            cartel(0,2.693,.052,.593,.709,'P',(.45,.78,1))
            caja(0,1.58,0,.51,.41,.097,cemento)
            cartel(0,1.78,.062,.48,.37,'60分',papel)
            caja(.63,.13,0,.23,1.21,.3,hierro)
            caja(.63,1.24,0,.36,.39,.38,cemento)
            caja(.63,1.39,.2,.26,.105,.017,cristal)
            caja(.63,1.511,.2,.39,.027,.104,hierro)
            for j in range(3):
                caja(.54+j*.09,1.31,.198,.051,.034,.02,metal)
            caja(.63,1.408,.213,.16,.009,.008,tono(celeste,.57),True)
            caja(.63,.52,.152,.17,.44,.021,cemento)
            caja(.63,.85,.17,.1,.023,.017,goma)
        elif k==1:
            for s,color in [(-1,celeste),(1,ambar)]:
                caja(.253*s,.136,0,.465,.812,.502,hierro)
                caja(.253*s,.945,0,.489,.136,.523,metal)
                for b in [-1,1]:
                    poste(.253*s+.204*b,.15,.238,.019,.79,metal,False,6)
                for j in range(3):caja(.253*s,.237+.068*j,.256,.297,.018,.02,goma)
                caja(.253*s,.798,.256,.311,.098,.015,goma)
                caja(.253*s,.646,.256,.35,.056,.016,tono(color,.42),True)
        elif k==2:
            for s in [-.7,.7]:caja(s,.135,0,.095,.47,.49,hierro)
            for j in range(4):caja(0,.557,j*.132-.2,1.97,.073,.116,(.38,.181,.085))
            for j in range(3):caja(0,.681+j*.132,-.22,1.97,.107,.073,(.33,.153,.073))
            for s in [-.75,.75]:caja(s,.53,-.23,.062,.51,.061,hierro)
            for s in [-.757,.757]:
                brazo=[(s,.56,.17),(s,.774,.17),(s,.806,.121),(s,.806,-.189)]
                for p0,p1 in zip(brazo,brazo[1:]):tubo(p0,p1,.023,metal)
                for j in range(4):poste(s,.629,j*.132-.2,.013,.007,metal)
        elif k==3:
            caja(0,.13,0,.91,1.31,.51,hierro)
            caja(0,1.44,0,1,.071,.57,metal)
            for s in [-1,1]:
                poste(.373*s,.189,.26,.021,1.213,metal)
            caja(.314,.824,.29,.028,.172,.05,metal)
            for j in range(8):caja(0,.33+j*.065,.268,.692,.027,.026,tinta)
            caja(-.17,1.09,.266,.28,.161,.021,(.79,.51,.09))
            for j in range(3):caja(.22,.94+j*.115,.267,.15,.067,.02,cemento)
        else:
            for u in [-.65,.65]:
                caja(u,.137,0,.416,.052,.416,goma)
                for j,col in enumerate([rojo,papel,rojo,papel,rojo]):
                    tubo((u,.18+j*.123,0),(u,.303+j*.123,0),.176-j*.029,col,False,12,.147-j*.029)
        if i%3==0:
            # La rejilla queda a ras de la cuneta, fuera del paso de peatones.
            r=d-.19
            px,pz=x+cos(a)*r,z-sin(a)*r
            origen(px,pz,a)
            caja(0,.004,0,.312,.01,.764,tinta)
            for j in range(10):caja(0,.015,.073*(j-4.5),.289,.01,.026,hierro)
            if i%2==0:rejillas.append([px,pz])
        if i%12==0:cerrar('accesorios_acera')
    cerrar('accesorios_acera')
