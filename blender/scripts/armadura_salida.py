"""Convierte las piezas de armadura_kit.py en objetos con esqueleto, materiales y texturas, y los guarda. Lo llama armadura.py."""
import os, time
import bpy, numpy as np
from armadura_kit import A, MAT, NEON, HOJA, TRAJE, ROSTRO

# color base, metal, aspereza, desgaste del canto, grano (tamaño, fuerza) y trama
ASPECTO = dict(
    placa=((.020, .021, .028), .85, .30, (.20, .21, .26), (420, .05), None), mecanismo=((.0085, .009, .013), .55, .48, (.075, .080, .10), (600, .07), None),
    cuero=((.020, .0165, .024), .10, .46, (.085, .070, .090), (330, .22), 'cuero'), tela=((.018, .0145, .027), 0., .86, (.030, .025, .042), (900, .10), 'tela'),
    mimbre=((.034, .027, .038), 0., .62, (.115, .090, .105), (260, .25), 'mimbre'), traje=((.0065, .0065, .010), .15, .55, (.012, .012, .018), (700, .06), 'traje'), acero=((.030, .20, .21), .9, .16, (.4, .7, .7), (300, .02), None))

ASPECTO.update(piel=((.42, .235, .150), 0., .55, (.46, .27, .18), (300, .05), None), cuerda=((.190, .172, .130), 0., .85, (.30, .275, .21), (500, .20), 'cuerda'), cinta=((.135, .030, .012), 0., .80, (.22, .06, .03), (700, .10), None))
ASPECTO.update(porcelana=((.72, .70, .66), 0., .30, (.80, .78, .74), (500, .02), None), pelo=((.0060, .0060, .0085), 0., .34, (.045, .050, .075), (700, .04), None), carmin=((.42, .022, .018), 0., .62, (.60, .06, .05), (700, .12), None), pintura=((.50, .026, .020), 0., .55, (.50, .026, .020), (700, .02), None), rostro=((.76, .45, .32), 0., .55, (.76, .45, .32), (300, .02), 'piel'))
# el enemigo: laca granate gastada, telas azul noche y cáñamo
ASPECTOS = dict(ronin={}, shinobi=dict(
    placa=((.046, .016, .018), .10, .36, (.17, .105, .095), (420, .06), 'laca'), mecanismo=((.050, .046, .046), .70, .42, (.24, .22, .21), (600, .07), None), cuero=((.050, .026, .021), .05, .42, (.19, .13, .10), (330, .20), 'cuero'),
    tela=((.0125, .0150, .0245), 0., .88, (.034, .038, .052), (900, .10), 'tela'), traje=((.0100, .0120, .0190), 0., .80, (.022, .025, .036), (700, .06), 'traje')),
    # el jefe: laca negra de espejo, latón viejo, kimono carbón y faja azul noche
    kitsune=dict(placa=((.0090, .0095, .0140), .25, .16, (.11, .12, .16), (420, .02), None), mecanismo=((.300, .190, .075), .85, .34, (.62, .46, .24), (600, .06), None), cuero=((.0130, .0150, .0270), 0., .78, (.035, .040, .062), (900, .10), None),
        tela=((.0235, .0230, .0265), 0., .88, (.050, .049, .056), (900, .10), None), traje=((.0075, .0075, .0100), 0., .74, (.018, .018, .024), (700, .06), None), cuerda=((.300, .245, .160), 0., .80, (.42, .36, .26), (500, .20), None), cinta=((.60, .58, .53), 0., .85, (.70, .68, .62), (700, .10), None)),
    # el jefe de la ciudad: acero cepillado, acero oscuro («porcelana»), laca negra, cordón rojo y cinto claro. La luz la pone --color
    kurogane=dict(placa=((.360, .372, .395), .92, .25, (.86, .88, .92), (420, .03), 'acero'), porcelana=((.088, .092, .104), .88, .30, (.42, .44, .48), (420, .04), 'acero'), mecanismo=((.0140, .0145, .0175), .70, .38, (.150, .158, .180), (600, .05), 'acero'), cuero=((.0105, .0108, .0130), .45, .24, (.170, .178, .200), (420, .03), 'acero'),
        tela=((.0105, .0105, .0128), 0., .82, (.026, .026, .032), (900, .10), 'malla'), traje=((.0070, .0070, .0085), 0., .78, (.014, .014, .017), (700, .06), 'malla'), cuerda=((.400, .390, .370), 0., .82, (.58, .57, .55), (700, .10), 'cuerda'), carmin=((.440, .016, .018), 0., .50, (.66, .06, .05), (700, .10), 'cuerda')),
    # Rai, el caballero de SoloWarriors: esmalte marfil, oro («porcelana»), bronce, fondo del labrado («pintura»), seda roja, tela granate («cinta»), malla y forro del escudo («mimbre»)
    rai=dict(placa=((.610, .505, .350), .22, .33, (.84, .75, .58), (420, .03), 'marfil'), porcelana=((.560, .330, .090), .95, .27, (.95, .74, .36), (420, .03), 'acero'), mecanismo=((.190, .105, .040), .90, .34, (.56, .38, .17), (420, .04), 'acero'), pintura=((.052, .024, .010), .35, .58, (.20, .11, .045), (600, .08), None),
        cuero=((.070, .034, .018), 0., .55, (.21, .125, .075), (330, .22), 'cuero'), tela=((.0145, .0135, .0170), 0., .84, (.034, .032, .040), (900, .10), 'malla'), traje=((.040, .040, .046), .80, .42, (.22, .215, .22), (700, .04), 'anillos'), mimbre=((.090, .052, .028), 0., .66, (.20, .13, .08), (300, .12), 'veta'),
        carmin=((.300, .008, .012), 0., .72, (.46, .025, .025), (800, .08), 'seda'), cinta=((.105, .006, .018), 0., .80, (.19, .018, .036), (800, .08), 'seda'), pelo=((.270, .006, .010), 0., .42, (.52, .035, .030), (700, .05), 'mechon'), cuerda=((.130, .070, .032), 0., .75, (.28, .17, .09), (500, .14), 'cuerda')),
    # Ronin (el errante): laca negra gastada, oro viejo, cobre bajo la laca («mecanismo»), kimono azul noche («tela»), hakama casi negra («traje»), bufanda y cordones carmesí, y el mechón gris («mimbre»)
    errante=dict(placa=((.0105, .0110, .0150), .30, .30, (.115, .100, .080), (420, .05), 'laca'), porcelana=((.500, .310, .085), .80, .36, (.86, .64, .28), (420, .05), 'acero'), mecanismo=((.260, .150, .055), .70, .46, (.52, .34, .15), (500, .07), None), tela=((.0105, .0240, .0760), 0., .84, (.030, .058, .150), (900, .08), 'pano'), traje=((.0065, .0110, .0280), 0., .88, (.018, .028, .062), (900, .09), 'pano'),
        carmin=((.330, .0095, .0140), 0., .80, (.50, .030, .034), (800, .09), 'pano'), cuerda=((.440, .016, .016), 0., .70, (.60, .05, .04), (600, .08), 'cuerda'), cinta=((.560, .570, .640), 0., .85, (.74, .75, .80), (800, .06), 'seda'), cuero=((.0170, .0130, .0120), 0., .66, (.070, .052, .042), (330, .18), 'cuero'), mimbre=((.230, .240, .280), 0., .36, (.46, .48, .54), (700, .04), 'melena'),
        pelo=((.0085, .0092, .0150), 0., .30, (.058, .070, .110), (700, .04), 'melena'), piel=((.630, .335, .220), 0., .55, (.630, .335, .220), (300, .02), 'piel')),
    # Ren: abrigo azul marino («tela»), forro azul vivo («carmin»), vivo y arco blancos («cinta»), camiseta («traje»), pantalón («mimbre»), cuero negro, acero y pelo casi negro con el mechón blanco («porcelana»)
    ren=dict(tela=((.0090, .0230, .0530), 0., .72, (.026, .054, .110), (900, .06), 'pano'), carmin=((.0060, .1650, .4200), 0., .72, (.020, .260, .580), (900, .05), 'seda'), cinta=((.640, .650, .720), 0., .70, (.80, .81, .86), (800, .04), 'seda'), traje=((.0210, .0180, .0290), 0., .86, (.046, .040, .060), (900, .07), 'pano'), mimbre=((.0165, .0150, .0210), 0., .84, (.050, .046, .062), (900, .09), 'pano'),
        cuero=((.0105, .0100, .0130), .05, .40, (.075, .070, .088), (330, .16), 'cuero'), mecanismo=((.300, .310, .340), .90, .28, (.72, .74, .80), (420, .03), 'acero'), placa=((.0350, .0370, .0480), .85, .26, (.200, .210, .260), (420, .03), 'acero'), porcelana=((.700, .690, .760), 0., .36, (.88, .87, .93), (700, .04), 'melena'),
        pelo=((.0085, .0090, .0230), 0., .30, (.055, .062, .150), (700, .04), 'melena'), piel=((.800, .480, .340), 0., .55, (.800, .480, .340), (300, .02), 'piel')),
    # Kira: chaqueta carmesí («tela»), bufanda roja («carmin»), pelo blanco («cinta») y violeta («pelo»), pantalón azul noche («mimbre»), top y embozo («traje»), laca oscura («placa») y oro («porcelana»)
    kira=dict(tela=((.250, .0110, .0300), 0., .66, (.420, .040, .075), (900, .06), 'seda'), carmin=((.500, .0170, .0110), 0., .72, (.68, .060, .035), (900, .07), 'pano'), cinta=((.720, .715, .780), 0., .36, (.90, .89, .95), (700, .04), 'melena'), pelo=((.175, .120, .270), 0., .36, (.380, .300, .520), (700, .04), 'melena'), mimbre=((.0110, .0140, .0370), 0., .74, (.034, .042, .088), (900, .07), 'pano'),
        traje=((.0170, .0130, .0250), 0., .80, (.044, .036, .060), (900, .07), 'pano'), placa=((.0230, .0130, .0230), .30, .26, (.130, .080, .100), (420, .03), 'laca'), porcelana=((.600, .345, .085), .80, .32, (.95, .70, .30), (420, .04), 'acero'), mecanismo=((.300, .310, .340), .90, .28, (.72, .74, .80), (420, .03), 'acero'), cuero=((.0165, .0110, .0170), .05, .42, (.085, .062, .080), (330, .16), 'cuero'),
        piel=((.700, .390, .260), 0., .55, (.700, .390, .260), (300, .02), 'piel')),
    # Xiake: paño blanco («cinta»), seda negra, forro y hakama carbón, hilo de oro («porcelana»), laca negra, latón y cordón rojo. «pintura» es la tinta que dibuja el pecho y el filo carmesí
    xiake=dict(cinta=((.760, .745, .760), 0., .82, (.86, .85, .87), (800, .05), 'seda'), tela=((.0150, .0145, .0185), 0., .70, (.050, .048, .060), (800, .06), 'seda'), traje=((.0230, .0225, .0285), 0., .84, (.058, .056, .068), (900, .08), 'pano'), porcelana=((.560, .335, .085), .55, .36, (.86, .62, .24), (500, .03), 'marfil'), mecanismo=((.470, .290, .085), .90, .28, (.82, .60, .26), (420, .03), 'acero'),
        placa=((.0095, .0090, .0120), .30, .20, (.075, .070, .085), (420, .02), None), cuero=((.0130, .0110, .0120), 0., .62, (.060, .050, .048), (330, .16), 'cuero'), cuerda=((.700, .680, .660), 0., .80, (.82, .80, .78), (600, .06), 'seda'), carmin=((.440, .012, .016), 0., .55, (.62, .040, .040), (700, .08), 'seda'), pelo=((.0085, .0100, .0190), 0., .30, (.060, .080, .130), (700, .04), 'melena'), pintura=((.105, .040, .032), 0., .7, (.105, .040, .032), (300, .01), 'piel'), piel=((.760, .450, .320), 0., .55, (.760, .450, .320), (300, .02), 'piel')))
# grupos que se ven de cerca: su textura ocupa más sitio en la imagen
REALCE = dict(kira=dict(pelo=1.3, mascara=1.2, chaqueta=1.15, luna=1.3, faldon=1.05, traje=.8, pernera=.8, bota=.8), ren=dict(pelo=1.3, abrigo=1.15, faldon=1.1, traje=.8, bota=.8, pernera=.85), errante=dict(pelo=1.25, cola_pelo=1.1, peto=1.1, bufanda=1.1, traje=.75, pantalon=.5, faldon=.85, tabi=.6), xiake=dict(haori=1.15, pelo=1.2, traje=.8, kimono=.7, manga=.8, pernera=.7, hakama=.7), rai=dict(casco=1.7, peto=1.15, hombrera=1.2, traje=.8, capa=.7, faldon=.7, pantalon=.6), kurogane=dict(kabuto=1.75, mascara=2.0, peto=1.15, pantalon=.6, cuello=.9))

def lineal(hexa): c = [int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4 for x in c)
class Nodos:
    def __init__(s, arbol): s.t = arbol
    def __call__(s, tipo, entradas=None, sale=0, **props):
        n = s.t.nodes.new('ShaderNode' + tipo)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (entradas or {}).items():
            e = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, e)
            else: e.default_value = v
        return n.outputs[sale]
    def mate(s, op, x, y=0., z=0., limita=False): return s('Math', {0: x, 1: y, 2: z}, operation=op, use_clamp=limita)
    def mezcla(s, f, x, y): return s('Mix', {0: f, 6: x, 7: y}, sale=2, data_type='RGBA')
    def rampa(s, x, a, b, c=0., d=1.): return s('MapRange', {0: x, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP')

def material_rico(nombre):
    """acero, cuero, tela o mimbre con cantos gastados, suciedad y grano. Se hornea a imagen. Devuelve también sus salidas"""
    base, metal, asp, canto, (tam, fuerza), trama = ASPECTO[nombre]; m = bpy.data.materials.new(nombre); m.use_nodes = True; N = Nodos(m.node_tree); m.node_tree.nodes.clear(); m.diffuse_color = (*[min(1, x * 4) for x in base], 1)
    pos = N('TexCoord', sale=3); ruido = lambda e, d=3, r=.55: N('TexNoise', {'Vector': pos, 'Scale': e, 'Detail': d, 'Roughness': r})
    geo = N('NewGeometry', sale=1); bisel = N('Bevel', {'Radius': .0022}, samples=6); liso = N('VectorMath', {0: bisel, 1: geo}, sale=1, operation='DOT_PRODUCT')
    filo = N.rampa(N.mate('ADD', N.mate('SUBTRACT', 1., liso), N.mate('MULTIPLY', N.mate('SUBTRACT', ruido(70), .5), .10)), .035, .16)
    oclu = N('AmbientOcclusion', {'Distance': .05}, sale=1, samples=12); mancha = ruido(9, 5, .62); raya = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Rotation': (.5, .3, .9), 'Scale': (900, 40, 60)}), 'Scale': 1., 'Detail': 2.}); arana = N.rampa(raya, .66, .72)
    claro = N.mezcla(N.rampa(mancha, .30, .72), (*[x * .62 for x in base], 1), (*[x * 1.45 for x in base], 1)); relieve = N.mate('MULTIPLY', ruido(tam, 3), fuerza)
    if trama == 'acero':                                   # chapa cepillada: vetas finas, luz que cae por la plancha, rasguños y mellas oscuras en el filo. Sin nubes
        arriba = N('SeparateXYZ', {0: N('NewGeometry', sale=1)}).node.outputs[2]; veta = lambda e: N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Rotation': (.10, .16, 0), 'Scale': e}), 'Scale': 1., 'Detail': 3., 'Roughness': .6})
        fina, ancha = veta((1500, 1500, 26)), veta((260, 260, 7)); tono = N.mate('ADD', N.rampa(arriba, -.75, .85, .66, 1.16), N.mate('ADD', N.mate('MULTIPLY', N.mate('SUBTRACT', fina, .5), .62), N.mate('MULTIPLY', N.mate('SUBTRACT', ancha, .5), .55)))
        claro = N('Mix', {0: 1., 6: (*base, 1), 7: N('CombineColor', {0: tono, 1: tono, 2: tono})}, sale=2, data_type='RGBA', blend_type='MULTIPLY'); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', fina, .16))
        cruz = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Rotation': (1.1, -.4, .3), 'Scale': (1300, 14, 40)}), 'Scale': 1., 'Detail': 2.}); rasguno = N.mate('MULTIPLY', N.rampa(cruz, .70, .75), N.rampa(mancha, .50, .64)); claro = N.mezcla(N.mate('MULTIPLY', rasguno, .30), claro, (*canto, 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', rasguno, -.16))
    if trama == 'marfil':                                  # esmalte limpio: luz que cae por la plancha y trazos finos de buril. Sin manchas
        arriba = N('SeparateXYZ', {0: N('NewGeometry', sale=1)}).node.outputs[2]; veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Rotation': (.06, .10, 0), 'Scale': (520, 520, 11)}), 'Scale': 1., 'Detail': 3.}); tono = N.mate('ADD', N.rampa(arriba, -.80, .80, .74, 1.08), N.mate('MULTIPLY', N.mate('SUBTRACT', veta, .5), .22))
        claro = N('Mix', {0: 1., 6: (*base, 1), 7: N('CombineColor', {0: tono, 1: tono, 2: tono})}, sale=2, data_type='RGBA', blend_type='MULTIPLY'); trazo = N.mate('MULTIPLY', N.rampa(veta, .66, .72), N.rampa(mancha, .46, .62)); claro = N.mezcla(N.mate('MULTIPLY', trazo, .34), claro, (*[x * v for x, v in zip(base, (.42, .34, .26))], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', trazo, -.14))
    if trama == 'seda':                                    # paño teñido por igual: hilo fino y nada de manchas
        sep = N('SeparateXYZ', {0: pos}).node.outputs; hilo = N.mate('MULTIPLY', N.mate('SINE', N.mate('MULTIPLY', N.mate('ADD', sep[0], sep[1]), 1900.)), N.mate('SINE', N.mate('MULTIPLY', sep[2], 1900.))); claro = N.mezcla(N.rampa(hilo, -.8, .8), (*[x * .95 for x in base], 1), (*[x * 1.05 for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', hilo, .03))
    if trama == 'piel': claro = N('RGB'); claro.default_value = (*base, 1)                       # tono plano: la cara y el pecho van pintados
    if trama == 'melena':                                  # hebras largas, claras a trechos, como las pinta el anime
        veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (330, 330, 9)}), 'Scale': 1., 'Detail': 3., 'Roughness': .6}); claro = N.mezcla(N.rampa(veta, .34, .56), (*[x * .55 for x in base], 1), (*[x * 1.5 for x in base], 1)); claro = N.mezcla(N.mate('MULTIPLY', N.rampa(veta, .60, .66), N.rampa(ruido(7, 2), .48, .62)), claro, (*[min(1, x * 5.5) for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', veta, .22))
    if trama == 'pano':                                    # tela gruesa sin manchas: hilo y un fruncido vertical
        sep = N('SeparateXYZ', {0: pos}).node.outputs; hilo = N.mate('MULTIPLY', N.mate('SINE', N.mate('MULTIPLY', N.mate('ADD', sep[0], sep[1]), 1500.)), N.mate('SINE', N.mate('MULTIPLY', sep[2], 1500.))); veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (60, 60, 5)}), 'Scale': 1., 'Detail': 2.}); claro = N.mezcla(N.rampa(veta, .32, .68), (*[x * .72 for x in base], 1), (*[x * 1.35 for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', hilo, .10))
    if trama == 'mechon': veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (420, 60, 60)}), 'Scale': 1., 'Detail': 2.}); claro = N.mezcla(N.rampa(veta, .35, .65), (*[x * .70 for x in base], 1), (*[x * 1.30 for x in base], 1))   # hebras de seda
    if trama == 'anillos':                                 # cota de malla: filas de anillos trabados
        sep = N('SeparateXYZ', {0: pos}).node.outputs; fila = N.mate('MULTIPLY', sep[2], 150.); par = N.mate('MULTIPLY', N.mate('FLOORED_MODULO', N.mate('FLOOR', fila), 2.), .5); col_ = N.mate('ADD', N.mate('MULTIPLY', N.mate('ADD', sep[0], N.mate('MULTIPLY', sep[1], .9)), 150.), par)
        r_ = N.mate('SQRT', N.mate('ADD', N.mate('POWER', N.mate('SUBTRACT', N.mate('FRACT', fila), .5), 2.), N.mate('POWER', N.mate('SUBTRACT', N.mate('FRACT', col_), .5), 2.))); aro = N.rampa(N.mate('ABSOLUTE', N.mate('SUBTRACT', r_, .36)), .16, .03); claro = N.mezcla(aro, (*[x * .22 for x in base], 1), (*[x * 3.2 for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', aro, .9))
    if trama == 'veta':                                    # tablas forradas: veta larga de la madera
        veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (150, 150, 6)}), 'Scale': 1., 'Detail': 4.}); claro = N.mezcla(N.rampa(veta, .34, .70), (*[x * .50 for x in base], 1), (*[x * 1.5 for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', veta, .30))
    if trama in ('tela', 'traje'):
        esc = 2600 if trama == 'tela' else 1500; x = N('SeparateXYZ', {0: pos}); sep = x.node.outputs; s1 = N.mate('SINE', N.mate('MULTIPLY', N.mate('ADD', sep[0], sep[1]), esc)); s2 = N.mate('SINE', N.mate('MULTIPLY', sep[2], esc)); hilo = N.mate('MULTIPLY', s1, s2); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', hilo, .10 if trama == 'tela' else .16)); claro = N.mezcla(N.rampa(hilo, -.6, .9, 0, .35), claro, (*[min(1, v * 2.4) for v in base], 1))
        if trama == 'tela':                                # brocado tenue, como el pantalón de la lámina
            v = N('TexVoronoi', {'Vector': pos, 'Scale': 26.}, sale=0, feature='F1', distance='MANHATTAN'); dibujo = N.rampa(N.mate('SINE', N.mate('MULTIPLY', v, 42.)), .55, .8, 0, .32); claro = N.mezcla(dibujo, claro, (.020, .042, .055, 1))
    if trama == 'mimbre':
        x = N('SeparateXYZ', {0: pos}); sep = x.node.outputs; ang = N.mate('ARCTAN2', sep[1], sep[0]); r = N.mate('SQRT', N.mate('ADD', N.mate('MULTIPLY', sep[0], sep[0]), N.mate('MULTIPLY', sep[1], sep[1]))); tiras = N.mate('MULTIPLY', N.mate('SINE', N.mate('MULTIPLY', ang, 176.)), N.mate('SINE', N.mate('MULTIPLY', r, 620.))); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', tiras, .55)); claro = N.mezcla(N.rampa(tiras, -.5, .8, 0, .55), claro, (*[v * 2.3 for v in base], 1))
    if trama == 'cuerda': x = N('SeparateXYZ', {0: pos}); sep = x.node.outputs; hebra = N.mate('SINE', N.mate('MULTIPLY', N.mate('ADD', N.mate('ADD', sep[0], sep[1]), sep[2]), 760.)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', hebra, .45)); claro = N.mezcla(N.rampa(hebra, -.9, .3, .55, 0.), claro, (*[v * .42 for v in base], 1))
    if trama == 'laca':                                    # pinceladas verticales de brillo y arañazos claros, como en la lámina
        veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (150, 150, 9)}), 'Scale': 1., 'Detail': 3.}); claro = N.mezcla(N.rampa(veta, .48, .85, 0, .20), claro, (*canto, 1)); claro = N.mezcla(N.mate('MULTIPLY', N.mate('MULTIPLY', arana, N.rampa(mancha, .50, .68)), .55), claro, (*canto, 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', arana, -.12))
    if trama == 'cuero': g = N('TexVoronoi', {'Vector': pos, 'Scale': 420.}, feature='DISTANCE_TO_EDGE'); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', N.rampa(g, 0, .12), .16))
    if trama == 'malla':                                   # tejido técnico: espiga menuda y un acolchado en rombos apenas visible
        sep = N('SeparateXYZ', {0: pos}).node.outputs; d1, d2 = N.mate('ADD', N.mate('ADD', sep[0], sep[1]), sep[2]), N.mate('SUBTRACT', N.mate('ADD', sep[0], sep[1]), sep[2]); hilo = N.mate('MULTIPLY', N.mate('SINE', N.mate('MULTIPLY', d1, 1500.)), N.mate('SINE', N.mate('MULTIPLY', d2, 1500.))); rombo = N.mate('MINIMUM', N.mate('ABSOLUTE', N.mate('SINE', N.mate('MULTIPLY', d1, 125.))), N.mate('ABSOLUTE', N.mate('SINE', N.mate('MULTIPLY', d2, 125.))))
        claro = N.mezcla(N.rampa(hilo, -.5, .9, 0, .55), claro, (*[v * 2.6 for v in base], 1)); claro = N.mezcla(N.rampa(rombo, .02, .16, .70, 0.), claro, (*[v * .30 for v in base], 1)); relieve = N.mate('ADD', relieve, N.mate('ADD', N.mate('MULTIPLY', hilo, .12), N.rampa(rombo, .0, .30, 0, .55)))
    gasta = N.mate('MULTIPLY', filo, N.rampa(mancha, .28, .60, .35, 1.)); color = N.mezcla(gasta, claro, (*canto, 1))
    if metal > .3 and trama != 'acero': color = N.mezcla(N.mate('MULTIPLY', arana, .35), color, (*canto, 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', arana, -.10))
    if trama == 'acero': mella = N.mate('MULTIPLY', N.rampa(ruido(210, 2), .60, .64), N.rampa(filo, .08, .45)); color = N.mezcla(N.mate('MULTIPLY', mella, .85), color, (*[x * .10 for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', mella, -.6))
    if trama == 'piel': color = claro
    sucio = N.rampa(oclu, .25, .95, 1. if trama == 'piel' else .38, 1.); color = N('Mix', {0: 1., 6: color, 7: N('CombineColor', {0: sucio, 1: sucio, 2: sucio})}, sale=2, data_type='RGBA', blend_type='MULTIPLY')
    aspe = N.mate('ADD', asp, N.mate('ADD', N.mate('MULTIPLY', N.mate('SUBTRACT', mancha, .5), .10 if trama in ('seda', 'mechon', 'marfil', 'anillos') else .38), N.mate('MULTIPLY', gasta, -.10))); aspe = N.mate('ADD', aspe, N.mate('MULTIPLY', N.mate('SUBTRACT', 1., sucio), .30)); aspe = N('Clamp', {0: aspe, 1: .06, 2: 1.}); norm = N('Bump', {'Height': relieve, 'Distance': .0011, 'Strength': .8})
    b = N('BsdfPrincipled', {'Base Color': color, 'Metallic': metal, 'Roughness': aspe, 'Normal': norm}); sal = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(b, sal.inputs[0])
    return m, dict(bsdf=b, salida=sal, color=color, orm=N('CombineColor', {0: oclu, 1: aspe, 2: metal}))
def material_luz(nombre, color, fuerza):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*[x * .25 for x in color], 1); b.inputs['Roughness'].default_value = .35; b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = fuerza; m.diffuse_color = (*color, 1); return m

def material_liso(nombre):
    base, metal, asp, *_ = ASPECTO[nombre]; m = bpy.data.materials.new(nombre); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*[x * 1.6 for x in base], 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = asp; return m

def malla(nombre, piezas, mats, nombres, col):
    """una malla con todas las piezas; los grupos de vértices son los huesos"""
    V, F, M, G, k = [], [], [], [], 0; grupos = list(dict.fromkeys(p['G'] for p in piezas))
    for p in piezas: V.append(p['V']); F += [tuple(i + k for i in f) for f in p['F']]; M += p['M']; G += [grupos.index(p['G'])] * len(p['F']); k += len(p['V'])
    V = np.concatenate(V); W = np.concatenate([p['W'] for p in piezas]); me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], F)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', M); t = me.attributes.new('pieza', 'INT', 'FACE'); t.data.foreach_set('value', G); o = bpy.data.objects.new(nombre, me); col.objects.link(o)
    for n in nombres: o.vertex_groups.new(name=n)
    for j in range(W.shape[1]):
        w = np.round(W[:, j], 3)
        for x in np.unique(w[w > 0]): o.vertex_groups[j].add(np.flatnonzero(w == x).tolist(), float(x), 'REPLACE')
    me.validate(); me.update(); return o, grupos
def solo(*obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
def alisa(o):
    solo(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=2e-5); bpy.ops.mesh.tris_convert_to_quads(face_threshold=np.radians(9), shape_threshold=np.radians(35), materials=True, sharp=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=np.radians(42), keep_sharp_edges=False)
    m = o.modifiers.new('normales', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 60; bpy.ops.object.modifier_apply(modifier=m.name)
def separa(o, grupos, col):
    """un objeto por pieza, para poder combinar, cambiar o quitar cada una"""
    r = []; g = np.zeros(len(o.data.polygons), int); o.data.attributes['pieza'].data.foreach_get('value', g)
    for i, n in enumerate(grupos):
        c = o.copy(); c.data = o.data.copy(); c.name = c.data.name = n; col.objects.link(c); solo(c); c.data.polygons.foreach_set('select', g != i); c.data.vertices.foreach_set('select', np.zeros(len(c.data.vertices), bool)); c.data.edges.foreach_set('select', np.zeros(len(c.data.edges), bool)); bpy.context.tool_settings.mesh_select_mode = (False, False, True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); c.data.attributes.remove(c.data.attributes['pieza']); bpy.ops.object.material_slot_remove_unused()
        usados = {x.group for v in c.data.vertices for x in v.groups}
        for vg in [vg for vg in c.vertex_groups if vg.index not in usados]: c.vertex_groups.remove(vg)
        r.append(c)
    bpy.data.objects.remove(o); return r

def desdobla(o, mates, grupos=(), realce={}):
    solo(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(66), island_margin=.0, area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    # traje: va casi todo tapado, ocupa la mitad. Las luces no llevan textura
    mi = np.zeros(len(o.data.polygons), int); o.data.polygons.foreach_get('material_index', mi); uv = o.data.uv_layers.active; co = np.zeros(len(o.data.loops) * 2); uv.data.foreach_get('uv', co); co = co.reshape(-1, 2); ini, tot = np.zeros(len(mi), int), np.zeros(len(mi), int); o.data.polygons.foreach_get('loop_start', ini); o.data.polygons.foreach_get('loop_total', tot); de = np.repeat(mi, tot)
    if realce: g = np.zeros(len(mi), int); o.data.attributes['pieza'].data.foreach_get('value', g); co *= np.repeat(A([realce.get(n[:-2] if n.endswith(('_l', '_r')) else n, 1.) for n in grupos])[g], tot)[:, None]
    co[de == TRAJE] *= .5; co[np.isin(de, (NEON, HOJA))] *= .02; uv.data.foreach_set('uv', co.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0009, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
def proyecta(o, cara):
    """la cara pintada usa su propia imagen: cada punto toma el color que tiene delante"""
    me = o.data; uv = me.uv_layers.active.data; C = [v.co for v in me.vertices]
    for f in me.polygons:
        if f.material_index == ROSTRO:
            for l in f.loop_indices: v = C[me.loops[l].vertex_index]; uv[l].uv = ((v[0] + cara['x']) / (2 * cara['x']), (v[2] - cara['z0']) / (cara['z1'] - cara['z0']))
def hornea(o, ricos, lado, carpeta, nombre):
    e = bpy.context.scene; e.render.engine = 'CYCLES'; pref = bpy.context.preferences.addons['cycles'].preferences
    try:
        pref.compute_device_type = 'METAL'; pref.get_devices(); [setattr(d, 'use', True) for d in pref.devices]; e.cycles.device = 'GPU'
    except Exception as x: print('SIN GPU', x)
    e.render.bake.margin = 6; e.render.bake.use_selected_to_active = False; os.makedirs(carpeta, exist_ok=True); im = {}; solo(o)
    for canal, muestras in (('color', 24), ('orm', 24), ('normal', 8)):
        i = bpy.data.images.new(f'{nombre}_{canal}', lado, lado, alpha=False); i.colorspace_settings.name = 'sRGB' if canal == 'color' else 'Non-Color'; aparte = bpy.data.images.get('aparte') or bpy.data.images.new('aparte', 16, 16); e.cycles.samples = muestras; e.cycles.use_denoising = False; sueltos = []
        for m in o.data.materials:
            t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = aparte if m.name == 'rostro' else i; t.nodes.active = n; [setattr(x, 'select', x == n) for x in t.nodes]; r = ricos.get(m.name)
            if r and canal != 'normal': em = t.nodes.new('ShaderNodeEmission'); t.links.new(r[canal], em.inputs[0]); t.links.new(em.outputs[0], r['salida'].inputs[0]); sueltos.append((t, em))
            sueltos.append((t, n))
        bpy.ops.object.bake(type='NORMAL' if canal == 'normal' else 'EMIT')
        for t, n in sueltos: t.nodes.remove(n)
        for r in ricos.values(): r['bsdf'].id_data.links.new(r['bsdf'], r['salida'].inputs[0])
        i.filepath_raw = os.path.join(carpeta, f'{nombre}_{canal}.png'); i.file_format = 'PNG'; i.save(); im[canal] = i; print(f'  textura {canal}')
    return im
def material_final(m, im, rostro=None):
    """el mismo material, ya con sus imágenes: lo que entienden Three.js y Unreal"""
    if m.name == 'rostro' and rostro: t = m.node_tree; t.nodes.clear(); N = Nodos(t); b = N('BsdfPrincipled', {'Base Color': N('TexImage', {'Vector': N('UVMap')}, image=rostro), 'Roughness': .55}); s = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(b, s.inputs[0]); return
    n = m.name; t = m.node_tree; t.nodes.clear(); N = Nodos(t); uv = N('UVMap'); foto = lambda c: N('TexImage', {'Vector': uv}, image=im[c]); orm = N('SeparateColor', {0: foto('orm')}).node.outputs
    b = N('BsdfPrincipled', {'Base Color': foto('color'), 'Roughness': orm[1], 'Metallic': orm[2], 'Normal': N('NormalMap', {'Color': foto('normal')})}); s = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(b, s.inputs[0])
    g = bpy.data.node_groups.get('glTF Material Output')
    if not g: g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    x = t.nodes.new('ShaderNodeGroup'); x.node_tree = g; t.links.new(orm[0], x.inputs[0])

def luces_de_juego(color):
    """El corrector de tono de los motores lava a blanco un neón muy fuerte. Al exportar va más puro y más bajo; devuelve cómo deshacerlo para el .blend."""
    m0 = min(color); puro = [.6 * (x - m0 * (1 - m0)) for x in color]; antes = []
    for m in bpy.data.materials:
        if m.name not in ('neon', 'neon_hoja') or not m.node_tree: continue
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        for c, v in (('Base Color', (0, 0, 0, 1)), ('Emission Color', (*puro, 1)), ('Emission Strength', 1.)):
            e = b.inputs[c]; antes.append((e, tuple(e.default_value) if c != 'Emission Strength' else e.default_value)); e.default_value = v
    def deshaz():
        for e, v in antes: e.default_value = v
    return deshaz

def exporta(base, obs, anima, imagen='JPEG'):
    solo(*obs); bpy.ops.export_scene.gltf(filepath=base + '.glb', use_selection=True, export_animations=anima, **(dict(export_animation_mode='NLA_TRACKS', export_force_sampling=False) if anima else {}), export_def_bones=False, export_image_format=imagen, export_image_quality=88, export_tangents=False)
    bpy.ops.export_scene.fbx(filepath=base + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True, bake_anim=anima, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=True, primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
def termina(a, raiz, O, K, cuerpo, rig, reloj):
    for m in cuerpo.data.materials: m.name = 'base_' + m.name              # deja libres los nombres de MAT
    color = lineal(a.color); ASPECTO.update(ASPECTOS[a.diseno]); ASPECTO['acero'] = (tuple(.012 + .22 * x for x in color), *ASPECTO['acero'][1:]); nombres = O.cuerpo.nombres; mats, ricos = [], {}
    for n in MAT:
        if n == 'neon': m = material_luz(n, color, 3.2)
        elif n == 'neon_hoja': m = material_luz(n, color, 3.0)
        elif a.sin_hornear and not a.rico: m = material_liso(n)
        else: m, r = material_rico(n); ricos[n] = r
        mats.append(m)
    esc = bpy.context.scene; col = bpy.data.collections.new('Armadura'); esc.collection.children.link(col); base = bpy.data.collections.new('Cuerpo_base'); esc.collection.children.link(base)
    for c in list(cuerpo.users_collection): c.objects.unlink(cuerpo)
    base.objects.link(cuerpo); cuerpo.hide_render = True; cuerpo.hide_viewport = True; esc.frame_set(0)
    rig.data.pose_position = 'REST'; o, grupos = malla('todo', O.piezas, mats, nombres, col); alisa(o); k = None
    if K: k, _ = malla('katana_neon', K.piezas, mats, nombres, col); k.vertex_groups.clear(); alisa(k); k.location = (0, 5, 0)
    arm, per, armas = (os.path.join(a.salida, x) for x in ('armaduras', 'personajes', 'armas')); [os.makedirs(x, exist_ok=True) for x in (arm, per, armas)]
    if not a.sin_hornear:
        solo(o)
        if k: k.data.attributes.remove(k.data.attributes['pieza'])
        desdobla(o, mats, grupos, REALCE.get(a.diseno, {})); cara = getattr(O, 'cara', None); cara and proyecta(o, cara); print(f'DESDOBLADO {time.time() - reloj:.0f} s'); im = hornea(o, ricos, a.textura, os.path.join(arm, a.nombre + '_texturas'), a.nombre)
        for m in mats:
            if m.name in ricos: material_final(m, im, getattr(O, 'rostro', None))
    obs = separa(o, grupos, col)
    for x in obs: x.parent = rig; q = x.modifiers.new('esqueleto', 'ARMATURE'); q.object = rig
    rig.name = a.nombre + '_rig'; rig.data.pose_position = 'POSE'; b = os.path.join(arm, a.nombre)
    if a.sin_hornear:
        if k: bpy.data.objects.remove(k)
        bpy.ops.wm.save_as_mainfile(filepath=b + '_prueba.blend', compress=True); print(f'ARMADURA de prueba en {b}_prueba.blend, {time.time() - reloj:.0f} s'); return
    termina_archivos(a, b, per, armas, arm, obs, k, im, rig, cuerpo, reloj)
def termina_archivos(a, b, per, armas, arm, obs, k, im, rig, cuerpo, reloj):
    for i in im.values(): i.pack()
    deshaz = luces_de_juego(lineal(a.color)); bk = os.path.join(armas, 'katana_neon' if a.nombre == 'ronin' else a.nombre + '_katana')
    if k: k.location = (0, 0, 0); solo(k); bpy.ops.export_scene.gltf(filepath=bk + '.glb', use_selection=True, export_animations=False, export_image_format='NONE'); bpy.ops.export_scene.fbx(filepath=bk + '.fbx', use_selection=True, object_types={'MESH'}, mesh_smooth_type='FACE', bake_anim=False, axis_forward='-Z', axis_up='Y')
    hay_katana = bool(k)
    if k: bpy.data.objects.remove(k)
    for o in obs: o.asset_mark(); o.asset_data.description = f'Pieza de la armadura {a.nombre}'
    exporta(b, [rig] + obs, False); bp = os.path.join(per, a.nombre); exporta(bp, [rig] + obs, True)
    deshaz()
    for x in obs: x.select_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=b + '.blend', compress=True)
    tri = {o.name: sum(len(f.vertices) - 2 for f in o.data.polygons) for o in obs}; print(f'ARMADURA {a.nombre}: {len(obs)} piezas, {sum(tri.values())} triángulos, {time.time() - reloj:.0f} s'); print('PIEZAS ' + ', '.join(f'{n} {t}' for n, t in tri.items()))
    for f in [b + '.blend', b + '.glb', b + '.fbx', bp + '.glb', bp + '.fbx', bk + '.glb', bk + '.fbx'][:None if hay_katana else -2]: print(f'  {f}  {os.path.getsize(f) / 1e6:.1f} MB')
