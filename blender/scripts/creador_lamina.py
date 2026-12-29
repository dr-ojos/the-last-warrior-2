"""Lámina de revisión de un personaje: cuatro vistas, rostro y tres posturas de combate, y al lado la lámina del usuario si se da.
La llama creador.py. Sirve para compararlo con lo pedido sin abrir el navegador."""
import math, os, tempfile
import bpy, numpy as np
from mathutils import Quaternion, Vector
ANCHO, ALTO = 480, 720
# título, animación, segundo, giro de la cámara, encuadre
VISTAS = [('Frente', 'Idle_Loop', .3, 0, 'cuerpo'), ('Tres cuartos', 'Idle_Loop', .3, 35, 'cuerpo'), ('Perfil', 'Idle_Loop', .3, 90, 'cuerpo'), ('Espalda', 'Idle_Loop', .3, 180, 'cuerpo'),
          ('Rostro', 'Idle_Loop', .3, 20, 'rostro'), ('En guardia', 'Sword_Idle', .2, 30, 'cuerpo'), ('Tajo', 'Sword_Regular_Combo', .42, 30, 'accion'), ('Carrera', 'Sprint_Loop', .2, 60, 'accion')]

def pixeles(ruta):
    i = bpy.data.images.load(ruta); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); bpy.data.images.remove(i); return p.reshape(h, w, 4)
def a_alto(p, alto):
    """cambia de tamaño sin librerías: vecino más próximo sobre una media previa"""
    h, w = p.shape[:2]; k = max(1, h // alto); p = p[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, 4).mean((1, 3)); h, w = p.shape[:2]; ancho = max(1, round(w * alto / h)); return p[(np.arange(alto) * h // alto)[:, None], (np.arange(ancho) * w // ancho)[None]]

def lamina(rig, alto, salida, referencia=None, cuales=None, poses=None):
    """`poses`: (posturas del estilo por título, escala de la cadera, cuánto se aleja la cámara). Con ellas, las cuatro vistas y el rostro van sin arma: en reposo la cogería como una katana"""
    e = bpy.context.scene; e.render.engine = 'BLENDER_EEVEE'; e.render.resolution_x, e.render.resolution_y, e.render.resolution_percentage = ANCHO, ALTO, 100; e.render.image_settings.file_format = 'PNG'; e.render.film_transparent = False; e.eevee.taa_render_samples = 24
    for v in ('Khronos PBR Neutral', 'Standard'):
        try: e.view_settings.view_transform = v; break
        except TypeError: pass
    mundo = bpy.data.worlds.new('lamina'); mundo.use_nodes = True; fondo = next(n for n in mundo.node_tree.nodes if n.type == 'BACKGROUND'); fondo.inputs[0].default_value = (.21, .22, .26, 1); fondo.inputs[1].default_value = 1.3; e.world = mundo; pon = []
    for (x, y, z), fuerza, lado, color in (((-2.6, -3.4, 3.6), 260, 1.6, (1, .95, .88)), ((3.2, -2.2, 2.2), 110, 2.2, (.80, .88, 1)), ((.6, 3.4, 3.2), 230, 1.4, (1, .97, .92))):
        l = bpy.data.lights.new('lamina', 'AREA'); l.energy, l.size, l.color = fuerza, lado, color; o = bpy.data.objects.new('lamina', l); o.location = (x, y, z); o.rotation_euler = (Vector((0, 0, 1)) - o.location).to_track_quat('-Z', 'Y').to_euler(); pon.append(o)
    suelo = bpy.data.meshes.new('lamina'); suelo.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('lamina'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.17, .175, .20, 1); suelo.materials.append(m); pon.append(bpy.data.objects.new('lamina', suelo))
    camara = bpy.data.objects.new('lamina', bpy.data.cameras.new('lamina')); camara.data.lens_unit = 'FOV'; camara.data.sensor_fit = 'VERTICAL'; camara.data.angle_y = math.radians(24); pon.append(camara); [e.collection.objects.link(o) for o in pon]; e.camera = camara
    ad = rig.animation_data; mudas = [(p, p.mute) for p in ad.nla_tracks]; [setattr(p, 'mute', True) for p, _ in mudas]; fps = e.render.fps / e.render.fps_base; celdas = []; armas = [o for o in rig.children if o.name in ('arma', 'arma_izquierda')]
    with tempfile.TemporaryDirectory() as d:
        for n, (titulo, clip, t, giro, marco) in enumerate(VISTAS):
            if cuales and titulo not in cuales: continue
            ac = bpy.data.actions[clip]; ad.action = ac; ad.action_slot = ac.slots[0]; f = t * fps; e.frame_set(int(f), subframe=f % 1); g = math.radians(giro); alto_ = alto * 1.13
            suya = poses and poses[0].get('Golpe' if titulo == 'Tajo' else titulo)
            for o in armas: o.hide_render = bool(poses) and not suya
            if suya:
                ad.action = None; marco = 'accion'; alto_ *= poses[2]
                for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'; b.matrix_basis.identity(); q = suya['huesos'].get(b.name); b.rotation_quaternion = Quaternion(q) if q else Quaternion()
                rig.pose.bones['pelvis'].location = Vector(suya['cadera']) * poses[1]; bpy.context.view_layer.update()
            if marco == 'rostro': c = rig.matrix_world @ rig.pose.bones['head'].matrix.translation; mira, dist = Vector((c.x, c.y, c.z + .07 * alto / 1.83)), 1.35 * alto / 1.83
            elif marco == 'accion': c = rig.matrix_world @ rig.pose.bones['pelvis'].matrix.translation; mira, dist = Vector((c.x, c.y, max(.55, c.z))), alto_ * 1.25 / (2 * math.tan(math.radians(12)))
            else: mira, dist = Vector((0, 0, alto_ * .48)), alto_ * 1.08 / (2 * math.tan(math.radians(12)))
            camara.location = mira + Vector((math.sin(g) * dist, -math.cos(g) * dist, dist * .04)); camara.rotation_euler = (mira - camara.location).to_track_quat('-Z', 'Y').to_euler(); e.render.filepath = os.path.join(d, f'{n}.png'); bpy.ops.render.render(write_still=True); celdas.append(pixeles(e.render.filepath))
    ad.action = None; [setattr(p, 'mute', v) for p, v in mudas]
    for o in armas: o.hide_render = False
    for b in rig.pose.bones: b.matrix_basis.identity()
    e.frame_set(0); [bpy.data.objects.remove(o) for o in pon]
    col = min(4, len(celdas)); filas = [np.concatenate(celdas[i:i + col] + [np.full((ALTO, ANCHO, 4), .1, np.float32)] * (col - len(celdas[i:i + col])), 1) for i in range(0, len(celdas), col)]; hoja = np.concatenate(filas[::-1], 0)      # las filas de Blender empiezan por abajo
    if referencia: r = a_alto(pixeles(referencia), hoja.shape[0]); hoja = np.concatenate([r, hoja], 1)
    hoja[..., 3] = 1; h, w = hoja.shape[:2]; i = bpy.data.images.new('lamina', w, h, alpha=False); i.pixels.foreach_set(hoja.astype(np.float32).ravel()); os.makedirs(os.path.dirname(salida), exist_ok=True); i.filepath_raw = salida; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)
