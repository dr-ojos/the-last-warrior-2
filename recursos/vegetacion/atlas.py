"""Atlas botánico original. Ejecutar con Python, Pillow y NumPy para repintarlo."""
from math import sin, cos, tau, pi
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw
import numpy as np

azar = Random(166)
R = azar.uniform
S = 384
atlas = Image.new('RGBA', (4*S, 4*S))

def tono(c, f):
    return tuple(min(255, int(k*f)) for k in c)

def punto(p, a, r, t=0):
    return (p[0]+r*sin(a)+t*cos(a), p[1]-r*cos(a)+t*sin(a))

def trazo(p, a, r, c, pts):
    dibujo.polygon([punto(p,a,r*x,r*y) for x,y in pts], c)

def arce(p,a,r,c):
    for i in [-3,3,-2,2,-1,1,0]:
        b=a+.62*i
        h=r*(1-.158*abs(i))
        trazo(p,b,h,c,[(0,0),(.32,-.2),(.63,-.24),(.56,-.16),(.79,-.14),
                       (.74,-.09),(1,0),(.71,.15),(.66,.12),(.56,.23),(.27,.19)])
        trazo(p,b,h,tono(c,.77),[(0,0),(.26,-.21),(.6,-.23),(.57,-.15),(.89,-.06),(.54,.02)])
        dibujo.line([p,punto(p,b,h*.75)],tono((255,170,93),.8),max(1,int(r*.014)))

def flor(p,a,r,c):
    for j in range(5):
        b=a+j*tau/5
        trazo(p,b,r,c,[(0,0),(.64,-.48),(.92,-.39),(1,-.12),(.84,0),(.99,.18),
                       (.88,.43),(.59,.49),(.26,.27)])
        trazo(p,b,r,tono(c,.84),[(0,0),(.68,-.28),(.34,0),(.69,.14),(.32,.21)])
    x,y=p
    dibujo.ellipse((x-.25*r,y-.25*r,x+.25*r,y+.25*r),(212,66,81))
    for i in range(7):
        x,y=punto(p,i*.9,r*.29)
        dibujo.ellipse((x-1,y-1,x+1,y+1),(255,212,131))

def hoja(p,a,r,c):
    trazo(p,a,r,c,[(0,0),(.26,-.22),(.63,-.27),(.82,-.19),(1,0),(.74,.23),(.42,.27)])
    trazo(p,a,r,tono(c,.67),[(0,0),(.26,-.22),(.62,-.27),(1,0),(.43,.04)])
    dibujo.line([p,punto(p,a,r*.85)],tono(c,1.23),max(1,int(r*.025)))

def rama(k):
    # Nervios principales en abanico, con haces de acículas o pecíolos secundarios.
    p=(250,483)
    for i in [0,6,1,5,2,4,3]:
        a=(i-3)*.316+R(-.1,.1)
        largo=R(335,395)-abs(i-3)*36
        trazo(p,a,largo,(100,57,46),[(0,-.02),(1,0),(0,.018)])
        for j in range(11):
            f=.25+.072*j
            b=a+(-1 if j%2 else 1)*R(.53,1.28)
            u=punto(p,a,largo*f)
            v=punto(u,b,(1-f*.66)*R(52,111))
            dibujo.line([u,v],(114,73,45),4)
            luz=R(.72,1.14)*(.74+.31*f)
            if k<2:
                c=azar.choice([(244,58,22),(213,34,39),(255,106,27),(246,68,24)] if not k else
                              [(247,79,19),(255,140,23),(252,111,28),(230,50,14)])
                arce(v,b+R(-1,1),R(28,55),tono(c,luz))
            elif k==2:
                for m in range(4):
                    flor(punto(v,m*1.62,R(4,27)),b+m,R(12,27),
                         tono(azar.choice([(255,197,210),(255,225,220),(255,144,167)]),luz))
            elif k==3:
                for m in range(32):
                    d=b+R(-1.31,1.31)
                    c=tono(azar.choice([(51,133,103),(94,167,103),(33,117,104),(122,173,104)]),luz*R(.7,1.19))
                    trazo(v,d,R(21,69),c,[(0,-.036),(.56,-.069),(1,.06),(.43,.048)])
            else:
                for m in range(4):
                    hoja(punto(u,b,m*11),b+(-1)**m*R(.3,1.2),R(31,62),
                         tono(azar.choice([(95,153,59),(145,188,73),(48,134,78)]),luz))
                if k==5 and j>5 and R(0,1)<.48:
                    for m in range(3):
                        flor(punto(v,m*2,R(11,20)),m,R(16,32),tono((249,66,106),luz))

def hierba():
    for i in range(48):
        p=(R(158,342),485)
        a=R(-.53,.53)
        h=R(172,455)*(1-.68*abs(a))
        c=tono(azar.choice([(151,187,87),(94,152,79),(196,185,89)]),R(.6,1.19))
        curva=[(f/8,.38*a*(f/8)**2) for f in range(9)]
        trazo(p,a,h,c,curva+[(x,y-.049*(1-x)) for x,y in curva[::-1]])
        trazo(p,a,h,tono(c,.57),curva+[(x,y+.027*(1-x)) for x,y in curva[::-1]])
        if i%8==2:
            for j in range(30):
                trazo(punto(p,a,h*(.72+.009*j),a*h*.34),a+R(-.46,.46),R(12,38),
                      tono((254,221,161),R(.64,1.05)),[(0,0),(.62,-.16),(1,0),(.45,.12)])

def helecho():
    for j in range(22):
        f=j/22
        p=(243+41*f*f,483-421*f)
        dibujo.line([p,(243+41*(f+.05)**2,462-421*f)],(175,197,98),5)
        for s in [-1,1]:
            a=s*(1.39-.81*f)
            h=R(160,209)*(1-f*f)*(.42+.58*min(1,f*6))
            c=tono((85,175,91),R(.68,1.2))
            dibujo.line([p,punto(p,a,h)],c,4)
            for i in range(18):
                hoja(punto(p,a,h*i/18),a+(-1)**i*.79,h*(.145-.09*i/18),c)

def bambu():
    p=(251,478)
    for j in range(5):
        a=(j-2)*.43
        h=R(295,383)-47*abs(j-2)
        trazo(p,a,h,(101,139,69),[(0,-.016),(1,0),(0,.013)])
        for i in range(8):
            b=a+(-1)**i*R(.24,.91)
            q=punto(p,a,(.21+i*.107)*h)
            c=tono(azar.choice([(74,155,93),(112,178,82),(183,202,104)]),R(.57,1.06))
            r=R(98,173)
            trazo(q,b,r,c,[(0,0),(.29,-.094),(.58,-.094),(1,.091),(.53,.044),(.32,.078)])
            trazo(q,b,r,tono(c,.59),[(0,0),(.29,-.094),(.58,-.094),(.89,.041),(.49,-.022)])

def cana():
    y,x=np.mgrid[:500,:500]
    brillo=.85+.12*np.sin(x*.057)+.14*g.random(500)+.09*g.random(x.shape)
    brillo+=.19*np.exp(-((y-48)/30)**2)-.52*np.exp(-((y-34)/6)**2)
    return Image.fromarray(np.clip(brillo[:,:,None]*[106,164,78],0,255).astype('uint8')).convert('RGBA')

def corteza():
    y,x=np.mgrid[:500,:500]
    def ruido(w,h):
        return np.array(Image.fromarray(g.random((h,w)).astype('f')).resize((500,500),Image.Resampling.BICUBIC))
    u=x+25*ruido(11,5)+11*ruido(36,13)+4*ruido(80,48)
    t=.44*ruido(28,7)+.31*ruido(81,12)+.19*ruido(240,38)+.16*ruido(500,500)
    t=t[y,u.astype(int)%500]
    t+=.52*(t-np.roll(t,3,1))-.19*(t<.37)
    return Image.fromarray(np.clip(t[:,:,None]*[182,130,108]+[23,17,22],0,255).astype('uint8')).convert('RGBA')

g=np.random.default_rng(123)
for k in range(16):
    img=Image.new('RGBA',(500,500))
    dibujo=ImageDraw.Draw(img)
    if k<=5: rama(k)
    if k==6: hierba()
    if k==7: helecho()
    if k==8:
        dibujo.line([(250,473),(250,242)],(150,48,26),8)
        arce((250,242),0,221,(255,85,27))
    if k==9:
        p=(250,438)
        for j in [-2,2,-1,1,0]:
            a=.59*j
            h=399-74*abs(j)
            trazo(p,a,h,tono((79,167,83),R(.68,1.17)),[(0,0),(.5,-.42),(1,0),(.54,.4)])
            dibujo.line([p,punto(p,a,h*.86)],(163,195,112),6)
    if k==10:
        # Pétalo suelto del cerezo con escotadura y base carmín.
        trazo((250,470),0,429,(255,194,204),[(0,0),(.37,-.29),(.76,-.36),
              (.93,-.26),(1,-.1),(.91,0),(.99,.09),(.95,.26),(.71,.33),(.29,.22)])
        trazo((250,470),0,429,(244,143,173),[(0,0),(.37,-.29),(.76,-.36),(.49,-.19),(.21,.04)])
    if k==11: img=corteza()
    if k==12: bambu()
    if k==13: img=cana()
    if k==14:
        for i in range(81):
            a=R(-.99,.99)
            p=(R(150,350),467)
            h=R(165,395)
            c=tono(azar.choice([(40,123,83),(106,159,70),(159,174,69)]),R(.66,1.09))
            trazo(p,a,h,c,[(0,-.022),(.49,-.044),(.77,-.027),(1,.147),(.73,.026),(.47,.02),(0,.021)])
    if k==15:
        for i in range(6):
            a=(i-2.5)*.34
            p=(245,473)
            h=R(242,401)-21*abs(i-2)
            trazo(p,a,h,(101,60,61),[(0,-.017),(1,0),(0,.017)])
            for j in range(12):
                q=punto(p,a,h*R(.36,1.06),R(-52,52))
                flor(q,R(0,tau),R(19,41),tono((255,197,209),R(.78,1.21)))
    # Margen transparente y dilatación del color para los mipmaps.
    r=img.getbbox()
    img=img.crop(r).resize((S-16,S-16),Image.Resampling.LANCZOS)
    datos=np.array(img)
    color=datos[:,:,:3]
    lleno=datos[:,:,3]>70
    for i in range(5):
        for eje,signo in [(0,1),(0,-1),(1,-1),(1,1)]:
            borde=~lleno & np.roll(lleno,signo,eje)
            color[borde]=np.roll(color,signo,eje)[borde]
            lleno|=borde
    atlas.paste(Image.fromarray(datos),((k%4)*S+8,(k//4)*S+8))
atlas.save(Path(__file__).with_name('flora.png'))
