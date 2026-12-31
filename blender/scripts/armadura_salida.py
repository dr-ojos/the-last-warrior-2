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
    ren=dict(tela=((.0130, .0105, .0190), 0., .50, (.0300, .0170, .1000), (900, .04), 'ocaso'), carmin=((.0800, .0200, .1900), 0., .66, (.1900, .0750, .5200), (900, .05), 'ocaso'), cinta=((.760, .745, .830), 0., .85, (.84, .83, .90), (800, .0), 'pintada'), traje=((.0420, .0410, .0560), 0., .85, (.095, .095, .120), (900, .0), 'pintada'), mimbre=((.0090, .0082, .0110), 0., .70, (.036, .034, .044), (900, .0), 'pintada'),
        cuero=((.0110, .0085, .0095), .05, .24, (.085, .065, .066), (330, .05), 'charol'), mecanismo=((.085, .088, .105), .70, .34, (.32, .33, .38), (420, .03), 'charol'), porcelana=((.0095, .0660, .0980), .30, .32, (.140, .410, .540), (420, .04), 'escama'), pintura=((.090, .380, .420), .10, .34, (.30, .72, .74), (420, .0), 'marfil'), cuerda=((.0800, .0200, .0155), 0., .50, (.240, .080, .055), (330, .08), 'cuero'),
        placa=((.0180, .0900, .4000), 0., .34, (.120, .300, .720), (700, .04), 'mechas'), pelo=((.0085, .0078, .0240), 0., .40, (.105, .080, .270), (700, .04), 'mechas'), piel=((.8470, .5150, .3010), 0., .55, (.8470, .5150, .3010), (300, .02), 'viva')),
    # Kira: chaqueta carmesí («tela»), bufanda roja («carmin»), pelo blanco («cinta») y violeta («pelo»), pantalón azul noche («mimbre»), top y embozo («traje»), laca oscura («placa») y oro («porcelana»)
    # Kira: laca escarlata («placa»), negro técnico, gris de hebillas («mimbre») y rojo oscuro («cuerda»). Lo que enseña la lámina toma su color de ella
    kira=dict(placa=((.330, .0100, .0165), .0, .26, (.62, .085, .095), (420, .02), 'charol'), cuerda=((.095, .0060, .0090), .10, .30, (.30, .045, .055), (420, .02), 'charol'), mecanismo=((.0130, .0130, .0160), .30, .32, (.070, .070, .082), (420, .03), 'charol'), mimbre=((.090, .092, .100), .70, .30, (.36, .36, .38), (420, .03), 'charol'),
        cuero=((.0140, .0135, .0165), .05, .44, (.060, .058, .068), (330, .10), 'tecnica'), traje=((.0135, .0132, .0165), 0., .50, (.036, .036, .044), (700, .04), 'tecnica'), tela=((.0135, .0132, .0165), 0., .50, (.036, .036, .044), (700, .04), 'tecnica'), pelo=((.0480, .0092, .0135), 0., .42, (.330, .095, .092), (700, .02), 'tirante'), cinta=((.330, .0160, .0190), 0., .55, (.44, .04, .04), (900, .03), 'seda'),
        carmin=((.0640, .0105, .0155), 0., .42, (.400, .080, .076), (700, .02), 'trenza'), porcelana=((.78, .74, .74), 0., .40, (.80, .78, .78), (500, .0), 'piel'), pintura=((.85, .42, .46), 0., .35, (.85, .42, .46), (500, .0), 'piel'), piel=((.791, .565, .521), 0., .55, (.791, .565, .521), (300, .01), 'piel')),
    # Ren con la Derkinig: azul («tela») y negro («carmin») de la chaqueta, camiseta («cinta»), pantalón («mimbre»), plata («pintura»), y rojo, negro, violeta y oro de la espada
    derkinig=dict(tela=((.0215, .0315, .1250), 0., .62, (.062, .083, .250), (900, .0), 'tinta'), carmin=((.0072, .0062, .0115), 0., .55, (.045, .040, .066), (900, .0), 'tinta'), cinta=((.0100, .0082, .0140), 0., .50, (.062, .053, .083), (900, .0), 'tinta'), traje=((.0072, .0062, .0115), 0., .60, (.045, .040, .066), (900, .0), 'tinta'), mimbre=((.0150, .0125, .0260), 0., .70, (.040, .034, .062), (900, .0), 'tinta'),
        cuero=((.0070, .0062, .0100), 0., .42, (.085, .074, .112), (330, .03), 'tinta'), mecanismo=((.150, .135, .200), .20, .34, (.62, .58, .70), (420, .02), 'charol'), pintura=((.520, .500, .640), 0., .45, (.80, .78, .90), (420, .0), 'pintada'), pelo=((.840, .775, .870), 0., .62, (.96, .93, .98), (700, .0), 'plata'), piel=((1., .738, .631), 0., .55, (1., .738, .631), (300, .01), 'viva'),
        placa=((.170, .0060, .0100), .10, .32, (.62, .050, .060), (420, .02), 'charol'), cuerda=((.0560, .0440, .0720), .15, .30, (.40, .33, .46), (420, .02), 'charol'), porcelana=((.420, .195, .045), .15, .32, (1., .70, .30), (420, .02), 'charol')),
    # Xiake: paño blanco («cinta»), seda negra, forro y hakama carbón, hilo de oro («porcelana»), laca negra, latón y cordón rojo. «pintura» es la tinta que dibuja el pecho y el filo carmesí
    xiake=dict(cinta=((.760, .745, .760), 0., .82, (.86, .85, .87), (800, .05), 'seda'), tela=((.0150, .0145, .0185), 0., .70, (.050, .048, .060), (800, .06), 'seda'), traje=((.0230, .0225, .0285), 0., .84, (.058, .056, .068), (900, .08), 'pano'), porcelana=((.560, .335, .085), .55, .36, (.86, .62, .24), (500, .03), 'marfil'), mecanismo=((.470, .290, .085), .90, .28, (.82, .60, .26), (420, .03), 'acero'),
        placa=((.0095, .0090, .0120), .30, .20, (.075, .070, .085), (420, .02), None), cuero=((.0130, .0110, .0120), 0., .62, (.060, .050, .048), (330, .16), 'cuero'), cuerda=((.700, .680, .660), 0., .80, (.82, .80, .78), (600, .06), 'seda'), carmin=((.440, .012, .016), 0., .55, (.62, .040, .040), (700, .08), 'seda'), pelo=((.0085, .0100, .0190), 0., .30, (.060, .080, .130), (700, .04), 'melena'), pintura=((.105, .040, .032), 0., .7, (.105, .040, .032), (300, .01), 'piel'), piel=((.760, .450, .320), 0., .55, (.760, .450, .320), (300, .02), 'piel')))
# grupos que se ven de cerca: su textura ocupa más sitio en la imagen
ASPECTOS['verdugo'] = dict(placa=((.026, .022, .021), .55, .50, (.15, .135, .128), (420, .06), 'acero'), mecanismo=((.085, .076, .072), .75, .34, (.42, .38, .35), (420, .06), 'acero'), porcelana=((.50, .40, .30), 0., .62, (.72, .62, .50), (300, .10), None), traje=((.0095, .0080, .0085), .0, .46, (.055, .047, .046), (420, .04), None),
    tela=((.150, .0200, .0165), 0., .82, (.27, .050, .040), (900, .05), 'tinta'), carmin=((.040, .0065, .0070), 0., .85, (.085, .016, .015), (900, .05), 'tinta'), cinta=((.036, .031, .031), 0., .85, (.075, .066, .064), (900, .05), 'tinta'), cuero=((.022, .015, .013), 0., .60, (.080, .058, .048), (330, .14), 'cuero'))
REALCE = dict(derkinig=dict(pelo=1.3, chaqueta=1.15, camiseta=1.1, manga=1.0, cinturon=1.4, arnes=1.2, brazal=1.3, traje=1.05, pernera=.75, bota=.95, muslera=.9), kira=dict(pelo=1.1, cola_trenza1=.9, cola_trenza2=.9, peto=1.35, cuello=1.2, cadera=1.1, cola_cinta1=.5, cola_cinta2=.5, cola_cinta3=.5, traje=1.3, bota=.95, muslo=1.1, espinilla=1.1, rodilla=1.15), ren=dict(pelo=1.3, abrigo=1.1, faldon=1.05, hombrera=1.35, capucha=1.1, cinturon=1.3, traje=.7, bota=.9, pernera=.8), errante=dict(pelo=1.25, cola_pelo=1.1, peto=1.1, bufanda=1.1, traje=.75, pantalon=.5, faldon=.85, tabi=.6), xiake=dict(haori=1.15, pelo=1.2, traje=.8, kimono=.7, manga=.8, pernera=.7, hakama=.7), rai=dict(casco=1.7, peto=1.15, hombrera=1.2, traje=.8, capa=.7, faldon=.7, pantalon=.6), kurogane=dict(kabuto=1.75, mascara=2.0, peto=1.15, pantalon=.6, cuello=.9))

def lineal(hexa): c = [int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4 for x in c)
class Nodos:
    sombra = (.58, .24, .23)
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

Nodos.nudo = (.0700, .0100, 1.7150); Nodos.reflejo = .5
LIMPIO = {}      # material: (oscuro, claro) de sus manchas, para carcasas y esmaltes que no deben verse sucios; lo rellena cada diseño
def material_rico(nombre):
    """acero, cuero, tela o mimbre con cantos gastados, suciedad y grano. Se hornea a imagen. Devuelve también sus salidas"""
    base, metal, asp, canto, (tam, fuerza), trama = ASPECTO[nombre]; m = bpy.data.materials.new(nombre); m.use_nodes = True; N = Nodos(m.node_tree); m.node_tree.nodes.clear(); m.diffuse_color = (*[min(1, x * 4) for x in base], 1)
    pos = N('TexCoord', sale=3); ruido = lambda e, d=3, r=.55: N('TexNoise', {'Vector': pos, 'Scale': e, 'Detail': d, 'Roughness': r})
    geo = N('NewGeometry', sale=1); bisel = N('Bevel', {'Radius': .0022}, samples=6); liso = N('VectorMath', {0: bisel, 1: geo}, sale=1, operation='DOT_PRODUCT')
    filo = N.rampa(N.mate('ADD', N.mate('SUBTRACT', 1., liso), N.mate('MULTIPLY', N.mate('SUBTRACT', ruido(70), .5), .10)), .035, .16)
    oclu = N('AmbientOcclusion', {'Distance': .05}, sale=1, samples=12); mancha = ruido(9, 5, .62); raya = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Rotation': (.5, .3, .9), 'Scale': (900, 40, 60)}), 'Scale': 1., 'Detail': 2.}); arana = N.rampa(raya, .66, .72)
    claro = N.mezcla(N.rampa(mancha, .30, .72), (*[x * LIMPIO.get(nombre, (.62, 1.45))[0] for x in base], 1), (*[x * LIMPIO.get(nombre, (.62, 1.45))[1] for x in base], 1)); relieve = N.mate('MULTIPLY', ruido(tam, 3), fuerza)
    if trama == 'acero':                                   # chapa cepillada: vetas finas, luz que cae por la plancha, rasguños y mellas oscuras en el filo. Sin nubes
        arriba = N('SeparateXYZ', {0: N('NewGeometry', sale=1)}).node.outputs[2]; veta = lambda e: N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Rotation': (.10, .16, 0), 'Scale': e}), 'Scale': 1., 'Detail': 3., 'Roughness': .6})
        fina, ancha = veta((1500, 1500, 26)), veta((260, 260, 7)); tono = N.mate('ADD', N.rampa(arriba, -.75, .85, .66, 1.16), N.mate('ADD', N.mate('MULTIPLY', N.mate('SUBTRACT', fina, .5), .62), N.mate('MULTIPLY', N.mate('SUBTRACT', ancha, .5), .55)))
        claro = N('Mix', {0: 1., 6: (*base, 1), 7: N('CombineColor', {0: tono, 1: tono, 2: tono})}, sale=2, data_type='RGBA', blend_type='MULTIPLY'); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', fina, .16))
        cruz = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Rotation': (1.1, -.4, .3), 'Scale': (1300, 14, 40)}), 'Scale': 1., 'Detail': 2.}); rasguno = N.mate('MULTIPLY', N.rampa(cruz, .70, .75), N.rampa(mancha, .50, .64)); claro = N.mezcla(N.mate('MULTIPLY', rasguno, .30), claro, (*canto, 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', rasguno, -.16))
    if trama == 'charol':                                  # laca brillante: claro arriba, oscuro abajo y un reflejo de ventana de canto limpio
        nor = N('NewGeometry', sale=1); arriba = N('SeparateXYZ', {0: nor}).node.outputs[2]; tono = N.rampa(arriba, -.70, .80, .52, 1.12); claro = N('Mix', {0: 1., 6: (*base, 1), 7: N('CombineColor', {0: tono, 1: tono, 2: tono})}, sale=2, data_type='RGBA', blend_type='MULTIPLY')
        for d, v0, v1, k in (((.36, -.72, .59), .930, .950, .62), ((-.62, -.60, .50), .945, .960, .40), ((.55, .66, .50), .935, .955, .50), ((-.55, .66, .50), .935, .955, .50)): claro = N.mezcla(N.mate('MULTIPLY', N.rampa(N('VectorMath', {0: nor, 1: d}, sale=1, operation='DOT_PRODUCT'), v0, v1), k), claro, (*canto, 1))
    if trama == 'marfil':                                  # esmalte limpio: luz que cae por la plancha y trazos finos de buril. Sin manchas
        arriba = N('SeparateXYZ', {0: N('NewGeometry', sale=1)}).node.outputs[2]; veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Rotation': (.06, .10, 0), 'Scale': (520, 520, 11)}), 'Scale': 1., 'Detail': 3.}); tono = N.mate('ADD', N.rampa(arriba, -.80, .80, .74, 1.08), N.mate('MULTIPLY', N.mate('SUBTRACT', veta, .5), .22))
        claro = N('Mix', {0: 1., 6: (*base, 1), 7: N('CombineColor', {0: tono, 1: tono, 2: tono})}, sale=2, data_type='RGBA', blend_type='MULTIPLY'); trazo = N.mate('MULTIPLY', N.rampa(veta, .66, .72), N.rampa(mancha, .46, .62)); claro = N.mezcla(N.mate('MULTIPLY', trazo, .34), claro, (*[x * v for x, v in zip(base, (.42, .34, .26))], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', trazo, -.14))
    if trama == 'seda':                                    # paño teñido por igual: hilo fino y nada de manchas
        sep = N('SeparateXYZ', {0: pos}).node.outputs; hilo = N.mate('MULTIPLY', N.mate('SINE', N.mate('MULTIPLY', N.mate('ADD', sep[0], sep[1]), 1900.)), N.mate('SINE', N.mate('MULTIPLY', sep[2], 1900.))); claro = N.mezcla(N.rampa(hilo, -.8, .8), (*[x * .95 for x in base], 1), (*[x * 1.05 for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', hilo, .03))
    if trama in ('piel', 'viva'): claro = N('RGB'); claro.default_value = (*base, 1)                       # tono plano: la cara y el pecho van pintados
    if trama == 'melena':                                  # hebras largas, claras a trechos, como las pinta el anime
        veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (330, 330, 9)}), 'Scale': 1., 'Detail': 3., 'Roughness': .6}); claro = N.mezcla(N.rampa(veta, .34, .56), (*[x * .55 for x in base], 1), (*[x * 1.5 for x in base], 1)); claro = N.mezcla(N.mate('MULTIPLY', N.rampa(veta, .60, .66), N.rampa(ruido(7, 2), .48, .62)), claro, (*[min(1, x * 5.5) for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', veta, .22))
    if trama == 'peinado':                                 # como la melena, pero en la cabeza las hebras bajan desde la coronilla
        sep = N('SeparateXYZ', {0: pos}).node.outputs; ang = N.mate('ARCTAN2', sep[0], N.mate('ADD', sep[1], .030)); arco = N('CombineXYZ', {0: N.mate('MULTIPLY', ang, 15.), 1: N.mate('MULTIPLY', sep[2], 2.5), 2: 0.}); suelto = N('Mapping', {'Vector': pos, 'Scale': (330, 330, 9)}); alto_ = N.mate('GREATER_THAN', sep[2], 1.535)
        veta = N('TexNoise', {'Vector': N('Mix', {0: alto_, 4: suelto, 5: arco}, sale=1, data_type='VECTOR'), 'Scale': 1., 'Detail': 3., 'Roughness': .6}); claro = N.mezcla(N.rampa(veta, .34, .60), (*[x * .90 for x in base], 1), (*[x * 1.14 for x in base], 1)); luz_ = N.rampa(N('VectorMath', {0: N('NewGeometry', sale=1), 1: (.10, -.62, .78)}, sale=1, operation='DOT_PRODUCT'), .84, .97); claro = N.mezcla(N.mate('MULTIPLY', luz_, N.rampa(veta, .30, .75, .30, .55)), claro, (*canto, 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', veta, .05))
    if trama in ('tirante', 'trenza'):                     # pelo de Kira: hebras que van hacia el anillo de su lado (`Nodos.nudo`) y luz en franjas anchas y suaves
        nor = N('NewGeometry', sale=1); lum = N('VectorMath', {0: nor, 1: (.42, -.55, .72)}, sale=1, operation='DOT_PRODUCT'); lum = N.mate('MAXIMUM', lum, N.mate('MULTIPLY', N('VectorMath', {0: nor, 1: (-.25, .68, .69)}, sale=1, operation='DOT_PRODUCT'), .95)); sep = N('SeparateXYZ', {0: pos}).node.outputs; lado = N('CombineXYZ', {0: N.mate('ABSOLUTE', sep[0]), 1: sep[1], 2: sep[2]}); d_ = N('VectorMath', {0: lado, 1: Nodos.nudo}, sale=0, operation='SUBTRACT'); dd = N('SeparateXYZ', {0: d_}).node.outputs; ang = N.mate('ARCTAN2', dd[1], N.mate('SUBTRACT', N.mate('MULTIPLY', dd[0], .8), N.mate('MULTIPLY', dd[2], .6)))
        hebra = N('TexNoise', {'Vector': N('CombineXYZ', {0: N.mate('MULTIPLY', ang, 26.), 1: N.mate('MULTIPLY', sep[2], 5.), 2: 0.}), 'Scale': 1., 'Detail': 4., 'Roughness': .65}) if trama == 'tirante' else N.mate('ADD', .55, 0.)      # las hebras de la trenza son surcos de la propia malla
        claro = N.mezcla(N.rampa(lum, -.45, .70), (*[x * .42 for x in base], 1), (*[x * 1.25 for x in base], 1)); claro = N.mezcla(N.mate('MULTIPLY', N.rampa(lum, .52 if trama == 'trenza' else .62, .95), N.rampa(hebra, .38, .66, .15, .85)), claro, (*canto, 1)); claro = N.mezcla(N.rampa(hebra, .48, .34, 0., .55), claro, (*[x * .30 for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', hebra, .10))
    if trama == 'trenza':                                  # cada mechón de la trenza: hebras a lo largo, claro en el lomo y hondo en el cruce
        he, lz = N('Attribute', attribute_name='hebra', sale=1), N('Attribute', attribute_name='luz', sale=2); hebra = N('TexNoise', {'Vector': he, 'Scale': 1., 'Detail': 3., 'Roughness': .6}); claro = N.mezcla(N.rampa(lz, .14, .74), (*[x * .12 for x in base], 1), (*[x * .95 for x in base], 1)); claro = N.mezcla(N.mate('MULTIPLY', N.rampa(lz, .66, 1.), N.rampa(hebra, .30, .66, .45, .85)), claro, (*canto, 1)); claro = N.mezcla(N.rampa(hebra, .46, .30, 0., .26), claro, (*[x * .22 for x in base], 1))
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
    if trama == 'tecnica': sep = N('SeparateXYZ', {0: pos}).node.outputs; hilo = N.mate('MULTIPLY', N.mate('SINE', N.mate('MULTIPLY', N.mate('ADD', sep[0], sep[1]), 1500.)), N.mate('SINE', N.mate('MULTIPLY', sep[2], 1500.))); claro = N.mezcla(N.rampa(N('SeparateXYZ', {0: N('NewGeometry', sale=1)}).node.outputs[2], -.6, .9, 0, .55), claro, (*canto, 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', hilo, .08))      # malla ceñida, lisa, con brillo suave arriba
    if trama == 'malla':                                   # tejido técnico: espiga menuda y un acolchado en rombos apenas visible
        sep = N('SeparateXYZ', {0: pos}).node.outputs; d1, d2 = N.mate('ADD', N.mate('ADD', sep[0], sep[1]), sep[2]), N.mate('SUBTRACT', N.mate('ADD', sep[0], sep[1]), sep[2]); hilo = N.mate('MULTIPLY', N.mate('SINE', N.mate('MULTIPLY', d1, 1500.)), N.mate('SINE', N.mate('MULTIPLY', d2, 1500.))); rombo = N.mate('MINIMUM', N.mate('ABSOLUTE', N.mate('SINE', N.mate('MULTIPLY', d1, 125.))), N.mate('ABSOLUTE', N.mate('SINE', N.mate('MULTIPLY', d2, 125.))))
        claro = N.mezcla(N.rampa(hilo, -.5, .9, 0, .55), claro, (*[v * 2.6 for v in base], 1)); claro = N.mezcla(N.rampa(rombo, .02, .16, .70, 0.), claro, (*[v * .30 for v in base], 1)); relieve = N.mate('ADD', relieve, N.mate('ADD', N.mate('MULTIPLY', hilo, .12), N.rampa(rombo, .0, .30, 0, .55)))
    gasta = N.mate('MULTIPLY', filo, N.rampa(mancha, .28, .60, .35, 1.) if trama not in ('tirante', 'trenza') else 0.); color = N.mezcla(gasta, claro, (*canto, 1))
    if metal > .3 and trama != 'acero': color = N.mezcla(N.mate('MULTIPLY', arana, .35), color, (*canto, 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', arana, -.10))
    if trama == 'acero': mella = N.mate('MULTIPLY', N.rampa(ruido(210, 2), .60, .64), N.rampa(filo, .08, .45)); color = N.mezcla(N.mate('MULTIPLY', mella, .85), color, (*[x * .10 for x in base], 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', mella, -.6))
    if trama == 'escama':                                  # metal pintado de anime: sombra honda, claro arriba y una franja de luz de canto limpio
        nor = N('NewGeometry', sale=1); arriba = N('SeparateXYZ', {0: nor}).node.outputs[2]; veta = N('TexNoise', {'Vector': pos, 'Scale': 38., 'Detail': 3., 'Roughness': .6}); tono = N.mate('ADD', arriba, N.mate('MULTIPLY', N.mate('SUBTRACT', veta, .5), .9)); color = N.mezcla(N.rampa(tono, -.35, .80), (*[x * .26 for x in base], 1), (*[x * 2.3 for x in base], 1))
        for d, v0, v1, k in (((.42, -.68, .60), .965, .980, .42), ((-.42, -.68, .60), .965, .980, .42), ((.50, .62, .60), .960, .975, .45), ((-.50, .62, .60), .960, .975, .45)): color = N.mezcla(N.mate('MULTIPLY', N.rampa(N('VectorMath', {0: nor, 1: d}, sale=1, operation='DOT_PRODUCT'), v0, v1), k), color, (*canto, 1))
        color = N.mezcla(N.mate('MULTIPLY', filo, .75), color, (*canto, 1))
    if trama in ('pintada', 'ocaso'):                      # tela pintada como en la lámina: una sombra y una luz de canto limpio sobre los pliegues
        nor = N('NewGeometry', sale=1); vago = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (22, 22, 9)}), 'Scale': 1., 'Detail': 2., 'Roughness': .5}); da = lambda d: N.mate('ADD', N('VectorMath', {0: nor, 1: d}, sale=1, operation='DOT_PRODUCT'), N.mate('MULTIPLY', N.mate('SUBTRACT', vago, .5), .34)); blanca = max(base) > .3
        claro = N.mezcla(N.mate('MULTIPLY', N.rampa(da((.28, -.62, .73)), .30 if blanca else .10, .36 if blanca else .16), 1.), (*[x * k for x, k in zip(base, (.70, .69, .81) if blanca else (.50, .46, .62))], 1), (*base, 1))
        claro = N.mezcla(N.mate('MULTIPLY', N.rampa(da((.45, -.55, .70)), .74, .98), .0 if blanca else .30), claro, (*[min(1, x * k) for x, k in zip(base, (3.0, 2.8, 3.4))], 1)); color = claro
    if trama == 'tinta':                                   # paño oscuro de cómic: sombra, tono y luz planos, con el canto de cada pliegue nítido
        nor = N('NewGeometry', sale=1); vago = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (26, 26, 10)}), 'Scale': 1., 'Detail': 1.}); da = lambda d: N.mate('ADD', N('VectorMath', {0: nor, 1: d}, sale=1, operation='DOT_PRODUCT'), N.mate('MULTIPLY', N.mate('SUBTRACT', vago, .5), .22))
        color = N.mezcla(N.rampa(da((-.36, -.60, .71)), .02, .05), (*[x * k for x, k in zip(base, (.36, .34, .46))], 1), (*base, 1)); color = N.mezcla(N.mate('MULTIPLY', N.rampa(da((-.42, -.62, .66)), .90, .925), .62), color, (*canto, 1)); color = N.mezcla(N.mate('MULTIPLY', N.rampa(da((.50, .55, .67)), .92, .94), .40), color, (*canto, 1))
    if trama == 'escama':                                  # lo que el dibujo pinta en cada lámina: hondo azul violeta en la raíz, luz celeste cerca del canto
        br = N('Attribute', attribute_name='brillo', sale=2); color = N.mezcla(N.rampa(N.mate('MULTIPLY', br, -1.), .10, .85, 0., .86), color, (.0075, .0125, .0300, 1)); color = N.mezcla(N.rampa(br, .38, .90, 0., .62), color, (.330, .640, .740, 1))
    if trama == 'ocaso':                                   # paño que se vuelve de otro color hacia el bajo (`canto`), con hebras de humo
        alt = N('SeparateXYZ', {0: pos}).node.outputs[2]; humo = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (9, 9, 4)}), 'Scale': 1., 'Detail': 4., 'Roughness': .6}); color = N.mezcla(N.rampa(N.mate('ADD', alt, N.mate('MULTIPLY', N.mate('SUBTRACT', humo, .5), .22)), .50, .86), (*canto, 1), claro)
    if trama == 'plata':                                   # pelo blanco de anime: `brillo` trae la banda de sombra y el canto entintado de cada mechón; de canto limpio, como en la lámina
        br = N('Attribute', attribute_name='brillo', sale=2); color = N.mezcla(N.rampa(br, .53, .57), (*[x * k for x, k in zip(base, (.46, .41, .52))], 1), (*base, 1)); lum = N('VectorMath', {0: N('NewGeometry', sale=1), 1: (-.34, -.52, .78)}, sale=1, operation='DOT_PRODUCT'); color = N.mezcla(N.mate('MULTIPLY', N.rampa(lum, .74, .80), N.rampa(br, .60, .70)), color, (*canto, 1)); color = N.mezcla(N.rampa(br, .10, .20), (.060, .045, .085, 1), color)
    if trama == 'mechas':                                  # pelo de anime: masa oscura, hebra fina y una banda de luz partida por las hebras
        nor = N('NewGeometry', sale=1); veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (240, 240, 16)}), 'Scale': 1., 'Detail': 2., 'Roughness': .5}); arriba = N('SeparateXYZ', {0: nor}).node.outputs[2]
        color = N.mezcla(N.rampa(N.mate('ADD', arriba, N.mate('MULTIPLY', N.mate('SUBTRACT', veta, .5), .8)), -.4, 1.), (*[x * .55 for x in base], 1), (*[x * 1.9 for x in base], 1))
        for d in ((.22, -.50, .84), (-.42, .30, .86)): color = N.mezcla(N.mate('MULTIPLY', N.rampa(N.mate('ADD', N('VectorMath', {0: nor, 1: d}, sale=1, operation='DOT_PRODUCT'), N.mate('MULTIPLY', N.mate('SUBTRACT', veta, .5), .16)), .945, .965), .75), color, (*canto, 1))
    if trama == 'piel': color = claro
    if trama == 'viva': lej = N('Attribute', attribute_name='lejos', sale=2); cp = N('SeparateXYZ', {0: pos}).node.outputs; atras = N.mate('MULTIPLY', N.rampa(cp[1], -.078, -.052), lej); color = N.mezcla(N.mate('MULTIPLY', N.rampa(oclu, .30, .85, .85, 0.), atras), claro, (*[x * y for x, y in zip(base, Nodos.sombra)], 1)); color = N.mezcla(N('Attribute', attribute_name='hueco', sale=2), color, (base[0] * .66, base[1] * .24, base[2] * .23, 1))      # hueco de la oreja y sombra bajo la mandíbula
    sucio = N.rampa(oclu, .25, .95, 1. if trama in ('piel', 'viva') else .38, 1.); sucio = N.mate('SUBTRACT', 1., N.mate('MULTIPLY', N.mate('SUBTRACT', 1., sucio), lej)) if trama == 'viva' else sucio; color = N('Mix', {0: 1., 6: color, 7: N('CombineColor', {0: sucio, 1: sucio, 2: sucio})}, sale=2, data_type='RGBA', blend_type='MULTIPLY')
    aspe = N.mate('ADD', asp, N.mate('ADD', N.mate('MULTIPLY', N.mate('SUBTRACT', mancha, .5), .10 if trama in ('seda', 'mechon', 'marfil', 'anillos') else .38), N.mate('MULTIPLY', gasta, -.10))); aspe = N.mate('ADD', aspe, N.mate('MULTIPLY', N.mate('SUBTRACT', 1., sucio), .30)); aspe = N('Clamp', {0: aspe, 1: .06, 2: 1.}); norm = N('Bump', {'Height': relieve, 'Distance': .0011, 'Strength': .8})
    b = N('BsdfPrincipled', {'Base Color': color, 'Metallic': metal, 'Roughness': aspe, 'Normal': norm, 'Specular IOR Level': 0. if trama in ('tirante', 'trenza') else Nodos.reflejo}); sal = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(b, sal.inputs[0])
    return m, dict(bsdf=b, salida=sal, color=color, orm=N('CombineColor', {0: oclu, 1: aspe, 2: metal}))
def pinta_lamina(o, O, ricos):
    """el color de la lámina del usuario sobre lo que la lámina enseña; en lo demás queda el material de siempre"""
    import calco_lamina as cl
    d = O.lamina; im = cl.tine(o, d['L'], O.cuerpo.nombres, d['imagen'], d.get('espejo', True), d['mates']) if 'escala' not in d else __import__('calco_px').tine(o, d['L'], O.cuerpo.nombres, d)
    for n, r in ricos.items():
        k = d['mates'].get(n, 0)
        if not k: continue
        N = Nodos(r['bsdf'].id_data); foto = lambda c: N('TexImage', {'Vector': N('UVMap', uv_map=c)}, image=im, interpolation='Cubic'); at = lambda c: N('Attribute', attribute_name=c, sale=2)
        # fuera de la figura no se pinta: queda el material
        f1, f2, es = foto('lamina'), foto('lamina2'), at('espejo'); color = N.mezcla(es, f1, f2); mas = N.mate('ADD', N.mate('MULTIPLY', f1.node.outputs['Alpha'], N.mate('SUBTRACT', 1., es)), N.mate('MULTIPLY', f2.node.outputs['Alpha'], es)); vale = N.mate('MULTIPLY', N.mate('MULTIPLY', at('vale'), k), N.rampa(mas, .5, .95)); r['color'] = N.mezcla(vale, r['color'], color); N.t.links.new(r['color'], r['bsdf'].node.inputs['Base Color'])
def pinta_vistas(o, O, ricos):
    """el color de todos los dibujos de la lámina, cada uno donde se ve. Un mapa de clases impide que el color de una pieza manche la de al lado"""
    import calco_lamina as cl
    d = O.dibujos; capas = cl.tine_vistas(o, d['L'], d['pie'], O.cuerpo.nombres, d); im, cla = bpy.data.images.load(d['imagen']), bpy.data.images.load(d['clases']); cla.colorspace_settings.name = 'Non-Color'; cla.alpha_mode = 'CHANNEL_PACKED'; me = o.data; ya, pi = ([i for i, m in enumerate(me.materials) if m.name == n] for n in ('tela', 'piel'))
    fuera = sorted({v for f in me.polygons if f.material_index in ya and f.center[2] < .13 or f.material_index in pi and f.center[2] > 1.5 for v in f.vertices})      # lisos: el azul de las botas, que no casa al milímetro, y la piel de cara y cuello, donde la sombra del pelo dibujado mancha
    for v in capas:
        for i in fuera: me.attributes['v_' + v].data[i].value = 0.
    for n, r in ricos.items():
        k = d['mates'].get(n)
        if not k: continue
        N = Nodos(r['bsdf'].id_data); color = r['color']
        for v in capas:
            if k == 'piel' and v in ('frente', 'espejo', 'atras'): continue      # la sombra del brazo en el dibujo grande cae fuera de sitio: sale una mancha
            uv = N('UVMap', uv_map=v); foto = N('TexImage', {'Vector': uv}, image=im, interpolation='Cubic'); c = N('TexImage', {'Vector': uv}, image=cla, interpolation='Linear'); que = c.node.outputs['Alpha'] if k == 'piel' else N('SeparateColor', {0: c}, sale=dict(azul=0, negro=1, pelo=2)[k]); color = N.mezcla(N.mate('MULTIPLY', N.mate('MULTIPLY', N('Attribute', attribute_name='v_' + v, sale=2), 1. if k != 'pelo' else .7 if v == 'frente' else .12), N.mate('MULTIPLY', N.rampa(que, .30, .95), N('Attribute', attribute_name='v_brazo', sale=2)) if k == 'piel' else N.rampa(que, .30, .95)), color, foto)
        r['color'] = color; N.t.links.new(color, r['bsdf'].node.inputs['Base Color'])
    return capas
def pinta_arma(o, ricos, imagen, marco):
    """el arma teñida con su vista recta de la lámina, igual por las dos caras. `marco`: (y0, z0, y1, z1) del arma en metros que cubre la imagen; z0 es arriba"""
    me = o.data; V = np.array([v.co for v in me.vertices]); y0, z0, y1, z1 = marco; li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); u = me.uv_layers.new(name='recta', do_init=False); u.data.foreach_set('uv', np.stack([(V[li, 1] - y0) / (y1 - y0), 1 - (V[li, 2] - z0) / (z1 - z0)], 1).astype(np.float32).ravel()); t = me.attributes.new('v_recta', 'FLOAT', 'POINT'); t.data.foreach_set('value', np.ones(len(V), np.float32)); im = bpy.data.images.load(imagen)
    for n, r in ricos.items():
        if n not in ('acero', 'cuero', 'placa', 'cuerda', 'porcelana'): continue
        N = Nodos(r['bsdf'].id_data); f = N('TexImage', {'Vector': N('UVMap', uv_map='recta')}, image=im, interpolation='Cubic', extension='EXTEND'); r['color'] = N.mezcla(N.mate('MULTIPLY', N('Attribute', attribute_name='v_recta', sale=2), .92), r['color'], f); N.t.links.new(r['color'], r['bsdf'].node.inputs['Base Color'])
def pinta_arma_px(k, ricos, d):
    """arma trazada sobre la lámina: toma su color donde se ve; la mitad oculta repite la que se ve, girada media vuelta. `d`: lamina, matriz, imagen, ventana (x0, y0, x1, y1),
    cabeza (centro, eje de giro, z desde la que empieza), desde (z del mango a partir de la cual ya no se ve)"""
    me = k.data; V = np.array([v.co for v in me.vertices], float); M = np.asarray(d['matriz']); R, o = M[:3, :3], M[:3, 3]; L = d['lamina']; x0, y0, x1, y1 = d['ventana']; uv = lambda P: (L.proyecta(P @ R.T + o)[:, :2] - [x0, y0]) / [x1 - x0, y1 - y0]; ojo = (L.ojo - o) @ R; cen, eje, zc = d['cabeza']; mango = np.array([0, 0, 1.])
    gira = lambda P, p, e: p + 2 * ((P - p) @ e)[..., None] * e - (P - p); a, bc, bm = uv(V), uv(gira(V, cen, eje)), uv(gira(V, np.zeros(3), mango)); mt = me.materials; val = np.ones(len(me.polygons)); u = np.zeros((len(me.loops), 2)); mi = lambda c, n: n @ (ojo - c) / np.linalg.norm(ojo - c)
    for f in me.polygons:
        c, n = np.array(f.center), np.array(f.normal); mat = mt[f.material_index].name; cab = mat == 'acero' and c[2] > zc; p, e = (cen, eje) if cab else (np.zeros(3), mango); m1, m2 = mi(c, n), mi(gira(c, p, e), 2 * (n @ e) * e - n); ve = mat == 'neon_hoja' or m1 >= m2
        val[f.index] = 1. if mat == 'neon_hoja' else 0. if c[2] < d.get('desde', -9.) else min(1., max(0., (max(m1, m2) - .12) / .25)); b = bc if cab else bm
        for i, j in zip(f.loop_indices, f.vertices): u[i] = a[j] if ve else b[j]
    l = me.uv_layers.new(name='recta', do_init=False); l.data.foreach_set('uv', np.stack([u[:, 0], 1 - u[:, 1]], 1).astype(np.float32).ravel()); t = me.attributes.new('v_recta', 'FLOAT', 'FACE'); t.data.foreach_set('value', val.astype(np.float32)); im = bpy.data.images.load(d['imagen'])
    for n, r in ricos.items():
        if n not in ('acero', 'cuero'): continue
        N_ = Nodos(r['bsdf'].id_data); f = N_('TexImage', {'Vector': N_('UVMap', uv_map='recta')}, image=im, interpolation='Cubic', extension='EXTEND'); r['color'] = N_.mezcla(N_.mate('MULTIPLY', N_('Attribute', attribute_name='v_recta', sale=2), .95), r['color'], f); N_.t.links.new(r['color'], r['bsdf'].node.inputs['Base Color'])
    m = next((x for x in mt if x and x.name == 'neon_hoja'), None)
    if m: N_ = Nodos(m.node_tree); b_ = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); f = N_('TexImage', {'Vector': N_('UVMap', uv_map='recta')}, image=im, extension='EXTEND'); m.node_tree.links.new(f, b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value = 1.15; b_.inputs['Base Color'].default_value = (0, 0, 0, 1); b_.inputs['Specular IOR Level'].default_value = 0
def sin_brillo(m):
    """negros de tinta: con el brillo normal salen grises"""
    if Nodos.reflejo < .1:
        for x in m.node_tree.nodes:
            if x.type == 'BSDF_PRINCIPLED': x.inputs['Specular IOR Level'].default_value = .04
def textura_arma(k, ricos, a, carpeta, k_recta=None):
    """un arma pintada lleva sus propias texturas dentro del archivo: sin ellas llegaría blanca al juego"""
    desdobla(k, k.data.materials[:]); im = hornea(k, ricos, a.textura // 2, os.path.join(carpeta, a.nombre + '_texturas'), a.nombre + '_arma'); fuego = isinstance(getattr(k_recta, 'recta', None), dict)      # la llama sigue leyendo la lámina: conserva sus coordenadas
    fuego or k.data.uv_layers.remove(k.data.uv_layers['recta']); k.data.attributes.remove(k.data.attributes['v_recta']); usados = {p.material_index for p in k.data.polygons}
    for j, m in enumerate(k.data.materials[:]):
        if m.name in ricos and j in usados: m = m.copy(); m.name = 'arma_' + k.data.materials[j].name; material_final(m, im); sin_brillo(m); k.data.materials[j] = m
    for i in im.values(): i.pack()
    k['pintada'] = 1
def material_luz(nombre, color, fuerza):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*[x * .25 for x in color], 1); b.inputs['Roughness'].default_value = .35; b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = fuerza; m.diffuse_color = (*color, 1); return m

def material_liso(nombre):
    base, metal, asp, *_ = ASPECTO[nombre]; m = bpy.data.materials.new(nombre); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*[x * 1.6 for x in base], 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = asp; return m

def malla(nombre, piezas, mats, nombres, col):
    """una malla con todas las piezas; los grupos de vértices son los huesos"""
    V, F, M, G, k = [], [], [], [], 0; grupos = list(dict.fromkeys(p['G'] for p in piezas))
    for p in piezas: V.append(p['V']); F += [tuple(i + k for i in f) for f in p['F']]; M += p['M']; G += [grupos.index(p['G'])] * len(p['F']); k += len(p['V'])
    V = np.concatenate(V); W = np.concatenate([p['W'] for p in piezas]); me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], F)
    for c in {c for p in piezas for c in p.get('at', ())}:     # datos por vértice que pinta el material
        X = [A_ for A_ in (np.asarray(p['at'][c], float) if c in p.get('at', ()) else None for p in piezas) if A_ is not None]; d = X[0].shape[1:]; X = np.concatenate([np.asarray(p['at'][c], float) if c in p.get('at', ()) else np.zeros((len(p['V']), *d)) for p in piezas]); t = me.attributes.new(c, 'FLOAT_VECTOR' if d else 'FLOAT', 'POINT'); t.data.foreach_set('vector' if d else 'value', X.astype(np.float32).ravel())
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
def cose_rostro(o, ancho=.011, radio=.0042):
    """borra la costura de luz entre el parche de la cara y la cabeza: cerca de ella, las dos mallas comparten normales"""
    from mathutils.kdtree import KDTree
    me = o.data; nom = [m.name for m in me.materials]; ro, pi = nom.index('rostro'), nom.index('piel'); mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', mi); vr, vp = (set(v for p in me.polygons if mi[p.index] == k for v in p.vertices) for k in (ro, pi))
    lados = {}
    for p in me.polygons:
        if mi[p.index] == ro:
            for e in p.edge_keys: lados[e] = lados.get(e, 0) + 1
    borde = {v for e, n in lados.items() if n == 1 for v in e}; kb = KDTree(len(borde)); [kb.insert(me.vertices[v].co, v) for v in borde]; kb.balance(); cn = np.array([c.vector[:] for c in me.corner_normals]); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); vn = np.zeros((len(me.vertices), 3)); np.add.at(vn, li, cn)
    cerca = {v: kb.find(me.vertices[v].co)[2] for v in vr | vp}; le = np.ones(len(me.vertices), np.float32); le[list(cerca)] = np.clip((A(list(cerca.values())) - .004) / .026, 0, 1); me.attributes.new('lejos', 'FLOAT', 'POINT').data.foreach_set('value', le); cerca = {v: d for v, d in cerca.items() if d < ancho * 1.8}; kt = KDTree(len(cerca)); [kt.insert(me.vertices[v].co, v) for v in cerca]; kt.balance(); nue = {}
    for v, d in cerca.items():
        if d > ancho: continue
        r = kt.find_range(me.vertices[v].co, radio * 2); s = sum((vn[j] / max(np.linalg.norm(vn[j]), 1e-9) * np.exp(-(q / radio)**2) for _, j, q in r), np.zeros(3)); nue[v] = (s / max(np.linalg.norm(s), 1e-9), 1 - d / ancho)
    mal = np.zeros(len(li), int); 
    for p in me.polygons: mal[p.loop_start:p.loop_start + p.loop_total] = mi[p.index]
    for i, v in enumerate(li):
        if v in nue and mal[i] in (ro, pi): n, w = nue[v]; q = cn[i] * (1 - w) + n * w; cn[i] = q / np.linalg.norm(q)
    me.normals_split_custom_set(cn.tolist())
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
    solo(o); u = o.data.uv_layers.get('UVMap') or o.data.uv_layers.new(name='UVMap'); o.data.uv_layers.active = u; u.active_render = True; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(66), island_margin=.0, area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    # traje: va casi todo tapado, ocupa la mitad. Las luces no llevan textura
    mi = np.zeros(len(o.data.polygons), int); o.data.polygons.foreach_get('material_index', mi); uv = o.data.uv_layers.active; co = np.zeros(len(o.data.loops) * 2); uv.data.foreach_get('uv', co); co = co.reshape(-1, 2); ini, tot = np.zeros(len(mi), int), np.zeros(len(mi), int); o.data.polygons.foreach_get('loop_start', ini); o.data.polygons.foreach_get('loop_total', tot); de = np.repeat(mi, tot)
    if realce: g = np.zeros(len(mi), int); o.data.attributes['pieza'].data.foreach_get('value', g); co *= np.repeat(A([realce.get(n[:-2] if n.endswith(('_l', '_r')) else n, 1.) for n in grupos])[g], tot)[:, None]
    co[de == TRAJE] *= .5; co[np.isin(de, (NEON, HOJA))] *= .02; uv.data.foreach_set('uv', co.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0009, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
def proyecta(o, cara, ranura=ROSTRO):
    """la cara pintada usa su propia imagen: cada punto toma el color que tiene delante"""
    me = o.data; uv = me.uv_layers.active.data; C = [v.co for v in me.vertices]
    for f in me.polygons:
        if f.material_index == ranura:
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
    color = lineal(a.color); ASPECTO.update(ASPECTOS[a.diseno]); ASPECTO['acero'] = (tuple(.012 + .22 * x for x in color), *ASPECTO['acero'][1:]); nombres = O.cuerpo.nombres; mats, ricos = [], {}; fuerza_luz = 3.2
    if hasattr(O, 'nudo'): Nodos.nudo = O.nudo
    if a.diseno == 'derkinig': Nodos.sombra = (.76, .56, .54)      # la sombra de piel de su lámina, clara
    if a.diseno.startswith('ren_'): Nodos.reflejo = .12; fuerza_luz = 1.6      # las cinco de lámina
    if a.diseno in ('kira', 'ren', 'derkinig'): Nodos.reflejo = .05 if a.diseno == 'derkinig' else .20      # con más, sus negros salen grises
    if a.diseno == 'kira': ASPECTO['acero'] = ((.560, .0130, .0230), .0, .24, (.50, .085, .095), (420, .0), 'charol')      # hoja lacada, sin mellas
    if a.diseno == 'verdugo': Nodos.reflejo = .20; ASPECTO['acero'] = ((.044, .034, .031), .45, .52, (.17, .14, .13), (420, .06), 'acero'); fuerza_luz = 2.6      # la maza es de hierro; el naranja es solo su fuego
    if a.diseno == 'derkinig': ASPECTO['acero'] = ((.0065, .0052, .0085), .0, .50, (.045, .036, .060), (420, .02), 'charol'); fuerza_luz = 1.25      # hoja negra
    if hasattr(O, 'lamina') and hasattr(O, 'tono'): t = tuple(O.tono); ASPECTO['piel'] = (t, 0., .55, t, (300, .01), 'viva')      # cuello y orejas, del mismo tono que la cara calcada
    for n in MAT:
        if n == 'neon': m = material_luz(n, color, fuerza_luz)
        elif n == 'neon_hoja': m = material_luz(n, color, 3.0 if fuerza_luz > 3 else 2.2)
        elif a.sin_hornear and not a.rico: m = material_liso(n)
        else: m, r = material_rico(n); ricos[n] = r
        if n.startswith('neon') and fuerza_luz < 3: next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = 0.      # rojo hondo: con brillo blanco encima sale rosa
        mats.append(m)
    esc = bpy.context.scene; col = bpy.data.collections.new('Armadura'); esc.collection.children.link(col); base = bpy.data.collections.new('Cuerpo_base'); esc.collection.children.link(base)
    for c in list(cuerpo.users_collection): c.objects.unlink(cuerpo)
    base.objects.link(cuerpo); cuerpo.hide_render = True; cuerpo.hide_viewport = True; esc.frame_set(0)
    rig.data.pose_position = 'REST'; o, grupos = malla('todo', O.piezas, mats, nombres, col); alisa(o); k = None
    if hasattr(O, 'rostro') and (hasattr(O, 'lamina') or a.diseno == 'derkinig'): cose_rostro(o)
    if getattr(O, 'lamina', None): pinta_lamina(o, O, ricos)
    capas = pinta_vistas(o, O, ricos) if getattr(O, 'dibujos', None) and ricos else []
    if K: k, _ = malla('katana_neon', K.piezas, mats, nombres, col); k.vertex_groups.clear(); alisa(k); k.location = (0, 5, 0)
    if k and hasattr(K, 'recta'): pinta_arma_px(k, ricos, K.recta) if isinstance(K.recta, dict) else pinta_arma(k, ricos, *K.recta)
    arm, per, armas = (os.path.join(a.salida, x) for x in ('armaduras', 'personajes', 'armas')); [os.makedirs(x, exist_ok=True) for x in (arm, per, armas)]
    if not a.sin_hornear:
        solo(o)
        if k: k.data.attributes.remove(k.data.attributes['pieza'])
        if k and hasattr(K, 'recta'): textura_arma(k, ricos, a, arm, K)
        desdobla(o, mats, grupos, REALCE.get(a.diseno, {})); cara = getattr(O, 'cara', None); cara and proyecta(o, cara); print(f'DESDOBLADO {time.time() - reloj:.0f} s'); im = hornea(o, ricos, a.textura, os.path.join(arm, a.nombre + '_texturas'), a.nombre)
        for m in mats:
            if m.name in ricos: material_final(m, im, getattr(O, 'rostro', None))
            if m.name in ricos and m.name != 'rostro': sin_brillo(m)
        for n in ('lamina', 'lamina2', *capas):
            if n in o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[n])
        for n in ('vale', 'espejo', 'v_brazo', 'clase', 'px', 'seco', *('v_' + x for x in capas)):
            if n in o.data.attributes: o.data.attributes.remove(o.data.attributes[n])
    obs = separa(o, grupos, col)
    for x in obs: x.parent = rig; q = x.modifiers.new('esqueleto', 'ARMATURE'); q.object = rig
    rig.name = a.nombre + '_rig'; rig.data.pose_position = 'POSE'; b = os.path.join(arm, a.nombre)
    if a.sin_hornear:
        if k: k.name = 'arma'; k.location = (0, 0, 0); k.hide_render = True
        cara = getattr(O, 'cara', None); ro = [x for x in obs if any(m and m.name == 'rostro' for m in x.data.materials)]
        if a.rico and cara and getattr(O, 'rostro', None):
            for x in ro:
                j = [m.name for m in x.data.materials].index('rostro'); u = x.data.uv_layers.get('UVMap') or x.data.uv_layers.new(name='UVMap'); x.data.uv_layers.active = u; u.active_render = True; proyecta(x, cara, j)
            material_final(bpy.data.materials['rostro'], {}, O.rostro)
        bpy.ops.wm.save_as_mainfile(filepath=b + '_prueba.blend', compress=True); print(f'ARMADURA de prueba en {b}_prueba.blend, {time.time() - reloj:.0f} s'); return
    termina_archivos(a, b, per, armas, arm, obs, k, im, rig, cuerpo, reloj)
def termina_archivos(a, b, per, armas, arm, obs, k, im, rig, cuerpo, reloj):
    for i in im.values(): i.pack()
    deshaz = luces_de_juego(lineal(a.color)); bk = os.path.join(armas, 'katana_neon' if a.nombre == 'ronin' else a.nombre + '_katana')
    if k: k.location = (0, 0, 0); solo(k); bpy.ops.export_scene.gltf(filepath=bk + '.glb', use_selection=True, export_animations=False, export_image_format='JPEG' if k.get('pintada') else 'NONE'); bpy.ops.export_scene.fbx(filepath=bk + '.fbx', use_selection=True, **(dict(path_mode='COPY', embed_textures=True) if k.get('pintada') else {}), object_types={'MESH'}, mesh_smooth_type='FACE', bake_anim=False, axis_forward='-Z', axis_up='Y')
    hay_katana = bool(k)
    if k: bpy.data.objects.remove(k)
    for o in obs: o.asset_mark(); o.asset_data.description = f'Pieza de la armadura {a.nombre}'
    exporta(b, [rig] + obs, False); bp = os.path.join(per, a.nombre); exporta(bp, [rig] + obs, True)
    deshaz()
    for x in obs: x.select_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=b + '.blend', compress=True)
    tri = {o.name: sum(len(f.vertices) - 2 for f in o.data.polygons) for o in obs}; print(f'ARMADURA {a.nombre}: {len(obs)} piezas, {sum(tri.values())} triángulos, {time.time() - reloj:.0f} s'); print('PIEZAS ' + ', '.join(f'{n} {t}' for n, t in tri.items()))
    for f in [b + '.blend', b + '.glb', b + '.fbx', bp + '.glb', bp + '.fbx', bk + '.glb', bk + '.fbx'][:None if hay_katana else -2]: print(f'  {f}  {os.path.getsize(f) / 1e6:.1f} MB')
