"""Detalles locales. La dirección positiva de Z da a la calle."""
from math import sin,cos,pi,tau
from __main__ import (caja, poste, tubo, volumen, ventana, cartel, luz, tono, farol,
                      hierro, teja, tinta, papel, celeste, oro, madera, cemento, laca, ambar)

laton=(.53,.31,.126)
aluminio=(.39,.448,.49)
nogal=(.265,.098,.049)
jade=(.06,.214,.188)
marfil=(.697,.56,.388)

def maceta(x,y,z,w):
    caja(x,y,z,w,.189,.296,nogal)
    caja(x,y+.167,z,w+.047,.035,.34,laton)
    caja(x,y+.2,z,w-.039,.012,.28,tinta)
    for i in range(13):
        a=i*2.4
        u=x+w*(i/13-.46)
        tubo((u,y+.2,z),(u+.13*sin(a),y+.34+.17*cos(a*2),z+.15*cos(a)),
             .062,[(.095,.238,.126),(.19,.326,.114),(.035,.15,.12)][i%3],False,4,.005)

def compresor(x,y,z):
    caja(x,y,z,1.05,.683,.422,cemento)
    caja(x,y+.673,z,1.12,.043,.46,aluminio)
    tubo((x-.126,y+.344,z+.211),(x-.126,y+.344,z+.235),.282,tinta,False,16)
    for i in range(6):
        a=tau*i/6
        tubo((x-.126,y+.344,z+.24),(x-.126+.226*cos(a),y+.344+.226*sin(a),z+.24),.023,
             hierro,False,4,.054)
    for i in range(8):caja(x-.126,y+.092+i*.071,z+.254,.59,.015,.027,aluminio)
    for i in range(4):caja(x+.325,y+.14+i*.061,z+.221,.206,.022,.015,hierro)
    caja(x+.331,y+.51,z+.223,.167,.052,.021,jade)
    for b in [-1,1]:
        caja(x+.384*b,y-.043,z,.065,.061,.496,hierro)
        tubo((x+.384*b,y-.266,z-.198),(x+.384*b,y-.052,z+.163),.024,hierro,False,5)

def baranda(x,y,z,w,material):
    caja(x,y,z/2,w,.146,z+.065,material)
    caja(x,y+.145,z,w,.046,.092,tinta)
    caja(x,y+.994,z,w,.063,.107,material)
    n=max(4,round(w/.36))
    for j in range(n+1):
        caja(x+w*(j/n-.5),y+.185,z,.058 if j%4==0 else .027,.82,.056,material)
    for s in [-1,1]:caja(x+s*w/2,y+.994,z/2,.062,.063,z,material)

def planta(w,k,estilo,variante,c,color):
    y=3.18*k
    moderna=estilo in ('arcade','estacion','avenida')
    mat=hierro if moderna else nogal
    tipo=(variante+['arcade','estacion','avenida','pasaje','mercado','bano'].index(estilo))%4
    # Las oficinas altas alternan bandas acristaladas con miradores salientes.
    if moderna and tipo in (0,2):
        caja(0,y+.019,.14,w,.202,.51,teja)
        if tipo==0:
            ventana(-w*.029,y+.34,.083,w*.825,2.39,color,True)
            for i in range(5):
                x=w*(i*.207-.444)
                caja(x,y+.19,.267,.085,2.67,.516,aluminio if i%2 else hierro)
                caja(x,y+.19,.534,.042,2.67,.021,tinta)
            caja(0,y+2.772,.12,w,.218,.61,hierro)
            if k%3==1:caja(0,y+2.75,.414,w*.83,.038,.028,tono(c,.62),True)
        else:
            for s in [-1,1]:
                x=s*.209*w
                d=.52 if (s+k)%3 else .24
                caja(x,y+.326,d*.5,w*.386,2.392,d,tinta)
                ventana(x,y+.408,d,w*.36,2.14,color,True)
                for a in [.249,2.677]:caja(x,y+a,d*.5,w*.398,.117,d+.433,aluminio)
            caja(0,y,.115,.149,3.16,.39,hierro)
            caja(0,y+.42,.33,.041,1.72,.047,c,True)
        return
    # Viviendas con carpintería de madera, persianas y balcones habitados.
    if tipo==1:
        ventana(-.112*w,y+.649,.069,w*.559,1.864,color,moderna)
        for i in range(9):caja(w*.3,y+.68+i*.185,.17,w*.208,.134,.16,mat)
        baranda(-w*.104,y+.123,.765,w*.64,mat)
        if k<=3:
            if k%2:compresor(.313*w,y+.593,.305)
            else:maceta(-.234*w,y+.29,.468,1.69)
    elif tipo==3:
        for s in [-1,1]:
            ventana(s*w*.214,y+.647,.06,w*.336,1.956,color,moderna)
            caja(s*w*.214,y+2.743,.232,w*.398,.143,.672,mat)
            if (s+k)%3:
                baranda(s*w*.214,y+.276,.793,w*.38,mat)
            else:
                for i in range(7):caja(w*(s*.214-.138+i*.046),y+.513,.347,.049,2.18,.155,mat)
        if k==2:maceta(.21*w,y+.418,.499,1.794)
    else:
        ventana(0,y+.541,.08,w*.774,1.936,color)
        if tipo==0:baranda(0,y+.133,.73,w*.828,mat)
        else:
            caja(0,y+.448,.321,w*.856,.158,.695,mat)
            for i in range(18):caja(w*(i/17-.5)*.81,y+.59,.39,.058,1.97,.098,mat)
            caja(0,y+2.533,.233,w*.862,.136,.662,mat)
    if moderna and k%2:caja(-w*.09,y+.162,.795,w*.614,.034,.026,tono(c,.72),True)

def visera(w,variante,mercado):
    # Bordes ondulados y costuras de lona, o zinc con remate de tejas.
    tela=variante in (1,3) and mercado
    base=[teja,jade,teja,laca][variante]
    n=12 if tela else 9
    for i in range(n):
        a,b=w*(i/n-.5),w*((i+1)/n-.5)
        col=marfil if tela and i%3==0 else tono(base,.86+.067*(i%3))
        q=[(a,2.58,1.37),(b,2.58,1.37),(b,3.17,-.1),(a,3.17,-.1)]
        volumen([(u,v-.069,r) for u,v,r in q],q,col)
        if tela:
            borde=[(a+(b-a)*j/6,2.418-.121*sin(j*pi/6),1.37) for j in range(7)]
            borde.extend([(b,2.58,1.37),(a,2.58,1.37)])
            volumen([(u,v,r-.035) for u,v,r in borde],borde,col)
            tubo((a,2.59,1.37),(a,3.18,-.1),.016,marfil,False,5)
        else:
            caja((a+b)/2,2.387,1.338,b-a,.192,.081,nogal)
            for j in range(3):
                u=a+(b-a)*j/3
                tubo((u,2.576,1.42),(u,3.167,-.05),.054,teja,False,6)
    for s in [-1,1]:
        tubo((s*w*.465,2.065,.07),(s*w*.465,2.505,1.25),.038,laton,False,6)

def entrada(x,w,k,variante):
    # Plano de vidrio retrasado respecto al carril y las hojas correderas.
    metal=k%2
    mat=hierro if metal else nogal
    caja(x,.128,.737,w+.294,.081,.886,teja)
    caja(x,.206,.831,w+.17,.022,.063,laton if not metal else aluminio)
    if metal:
        for s in [-1,1]:
            u=x+s*w*.31
            caja(u,.211,.521,.059,2.415,.113,aluminio)
            caja(u,.211,.59,.031,2.415,.043,tinta)
            a=x+s*.092
            caja(a,1.016,.637,.027,.56,.048,aluminio)
            for y in [1.035,1.517]:caja(a,y,.566,.035,.036,.168,hierro)
        caja(x,.224,.531,.044,2.38,.086,hierro)
        for y in [.248,2.596]:
            caja(x,y,.604,w,.065,.082,aluminio)
        # Marquesina en voladizo con luminarias empotradas y aletas.
        d=[.882,1.24,.972,1.095][variante]
        caja(x,2.712,d*.5,w+.476,.175,d,teja)
        caja(x,2.754,d,w+.52,.084,.056,hierro)
        for i in [-1,0,1]:
            poste(x+w*i*.301,2.666,d-.102,.124,.052,tinta)
            poste(x+w*i*.301,2.657,d-.102,.085,.016,tono(celeste if k==1 else papel,.61),True)
        for j in range(5):
            caja(x+w*.5+.147+j*.08,.31,.304,.036,2.309,.507,hierro)
        if variante%2==0:
            # Expositor refrigerado de calle con estantes, tiras y latas.
            u=x+w*.477
            caja(u,.22,.761,.55,1.249,.465,teja)
            caja(u,.327,.996,.478,1.017,.02,tinta)
            for i in range(3):
                y=.366+.313*i
                caja(u,y,1.067,.474,.033,.207,aluminio)
                for j in [-1,0,1]:
                    poste(u+.148*j,y+.034,1.073,.052,.19,[celeste,papel,laca][i+j-1],False,7)
                    poste(u+.148*j,y+.217,1.073,.046,.016,aluminio,False,7)
            caja(u,1.37,1.007,.417,.033,.022,celeste,True)
    else:
        # Noren, cordón de suspensión y cenefa de hilo dorado.
        tubo((x-w*.47,2.346,.817),(x+w*.47,2.346,.817),.034,laton)
        for j in range(5):
            u=x+w*(j-2)*.149
            y=1.978+.051*sin(j*3+variante)
            col=[jade,nogal,laca,teja][variante]
            caja(u,y,.818,w*.142,2.377-y,.052,col)
            caja(u,y+.047,.85,w*.137,.027,.012,laton)
            tubo((u,y+.19,.855),(u,y+.19,.866),.081,marfil,False,12)
            tubo((u,y+.19,.866),(u,y+.19,.879),.059,col,False,12)
        if k==0:
            for i in [-1,0,1]:
                poste(x+i*.704,1.143,.822,.089,.093,marfil,False,10)
                poste(x+i*.704,1.225,.822,.096,.02,nogal,False,10)
        else:
            for i in [-1,1]:
                for j in range(3):
                    a=x+i*.66+(j-1)*.152
                    poste(a,.92,1.02,.057,.212,jade,False,7)
                    poste(a,1.126,1.02,.026,.105,laton,False,7)
        if variante%2==0:maceta(x+w*.471,.22,.903,.719)
    for s in [-1,1]:
        caja(x+s*w*.5,.177,.59,.079,.346,.247,laton if not metal else hierro)

def casa(w,k):
    # Apliques, tablillas y ménsulas bajo el alero de la galería.
    for j in range(15):
        u=(j/14-.5)*w
        caja(u,3.119,.57,.107,.128,1.24,nogal)
    for s in [-1,1]:
        for y in [.612,2.765]:caja(1.1*s,y,.69,.205,.092,.204,laton)
        for j in range(3):caja(s*w*.305,.625+j*.085,.113,w*.317,.068,.119,nogal)
        if (k+s)%3!=0:
            u=s*w*.418
            caja(u,1.477,.437,.307,.62,.325,nogal)
            caja(u,1.532,.611,.228,.501,.048,tono(papel,.59),True)
            for y in [1.616,1.925]:caja(u,y,.641,.287,.023,.026,nogal)
            luz(u,1.771,.71,papel,2.26)
        if k%3!=2:
            maceta(s*(w*.291),.59,.677,1.22)
    caja(1.077,1.438,.795,.26,.461,.068,laton)
    cartel(1.077,1.668,.835,.231,.406,['月','花','竹','松'][k%4],papel)
    for s in [-1,1]:
        caja(s*.124,1.245,.418,.036,.488,.042,laton)
        for y in [1.264,1.712]:caja(s*.124,y,.367,.047,.032,.14,laton)
    if k%3==2:
        for j in range(17):
            caja(w*.304,2.782-j*.062,.344,w*.306,.043,.053,marfil)
        caja(w*.304,1.736,.343,w*.319,.067,.077,nogal)
    if k%2==0:
        tubo((-w*.466,3.106,.972),(-w*.466,.689,.972),.034,hierro)
        for y in [.791,2.511]:poste(-w*.466,y,.972,.059,.063,laton)
