# The room every character is looked at in, always the same, so that two pictures can be compared; and the way out into the game
import bpy, json, math, os, numpy as np
from mathutils import Vector
def bodies(): return [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.name.startswith('_')]
def bounds():
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in bodies(): e = o.evaluated_get(dg); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', a); M = np.array(o.matrix_world); P.append(a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
    P = np.concatenate(P); a, b = P.min(0), P.max(0); h = bpy.context.scene.get('tall')   # a character that is not finished yet still stands where it will
    return (np.array([a[0], a[1], 0]), np.array([b[0], b[1], h])) if h else (a, b)
def count():
    dg = bpy.context.evaluated_depsgraph_get(); t = 0
    for o in bodies(): e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); t += len(m.loop_triangles); e.to_mesh_clear()
    a, b = bounds(); return dict(triangles=t, bones=sum(len(o.data.bones) for o in bpy.context.scene.objects if o.type == 'ARMATURE'), height=float(b[2] - a[2]))
def solid():
    """what is see-through only where there is nothing (cloth, hair) is cut out, and what has no holes is solid: a browser draws really see-through things in the wrong order. Only eyes, brows and lashes may be see-through"""
    for o in bodies():
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            t = m.node_tree; b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None); l = b and next(iter(b.inputs['Alpha'].links), None)
            if not l or any(k in o.name.lower() for k in ('eye', 'brow', 'lash')): continue
            i = l.from_node.image if l.from_node.type == 'TEX_IMAGE' else None; full = False
            if i: a = np.empty(len(i.pixels), 'f4'); i.pixels.foreach_get(a); full = a[3::4].min() > .5
            s = l.from_socket; t.links.remove(l)
            if full: b.inputs['Alpha'].default_value = 1.; continue
            c = t.nodes.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; c.inputs[1].default_value = .5; t.links.new(s, c.inputs[0]); t.links.new(c.outputs[0], b.inputs['Alpha'])
def lamp(name, at, to, size, power, col, parent):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.parent = parent
def engine(s):
    if os.environ.get('ENGINE', 'cycles').lower() == 'eevee':
        for x in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):   # it has had both names
            try: s.render.engine = x; s.eevee.taa_render_samples = int(os.environ.get('SAMPLES', 16)); return
            except TypeError: pass
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = int(os.environ.get('SAMPLES', 16)); c.use_adaptive_sampling = True
    try: c.denoiser = 'OPENIMAGEDENOISE'; c.use_denoising = True
    except TypeError: c.use_denoising = False
def draw(out):
    """front, three-quarter, side and the face. A character looks along -Y and stands on z = 0"""
    s = bpy.context.scene; r = s.render; col = s.collection.objects; os.makedirs(out, exist_ok=True); a, b = bounds(); h = b[2] - a[2]; k = h / 1.75; mid = Vector([(x + y) / 2 for x, y in zip(a, b)])
    m = bpy.data.materials.new('_floor'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.20, .20, .21, 1); q.inputs['Roughness'].default_value = .9; prof = [(-6., 0.), (3., 0.)] + [(3 + 1.5 * math.sin(t), 1.5 - 1.5 * math.cos(t)) for t in np.linspace(.1, math.pi / 2, 20)] + [(4.5, 7.)]
    me = bpy.data.meshes.new('_floor'); me.from_pydata([(x, y, z) for y, z in prof for x in (-6, 6)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); fl = bpy.data.objects.new('_floor', me); col.link(fl)
    w = bpy.data.worlds.new('_w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.42, .47, .58, 1); bg.inputs[1].default_value = .35; piv = bpy.data.objects.new('_turn', None); col.link(piv)
    lamp('_key', (-1.9 * k, -2.6 * k, 2.6 * k), (0, 0, 1.2 * k), 1.1 * k, 170 * k * k, (1, .93, .84), piv); lamp('_fill', (2.6 * k, -2. * k, 1.5 * k), (0, 0, k), 2.2 * k, 45 * k * k, (.80, .88, 1), piv); lamp('_rim', (1.7 * k, 2.3 * k, 2.4 * k), (0, 0, 1.3 * k), .8 * k, 150 * k * k, (1, .96, .90), piv)
    engine(s); r.image_settings.file_format = 'PNG'; r.resolution_percentage = 100; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; c = bpy.data.cameras.new('_cam'); cam = bpy.data.objects.new('_cam', c); col.link(cam); s.camera = cam; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24
    few = s.cycles.samples if r.engine == 'CYCLES' else 0
    def shot(name, yaw, at, dist, high, lens, size, more=1.):
        if r.engine == 'CYCLES': s.cycles.samples = int(few * more)
        c.lens = lens; piv.rotation_euler = (0, 0, yaw * .55); fl.rotation_euler = (0, 0, yaw); cam.location = at + Vector((math.sin(yaw), -math.cos(yaw), 0)) * dist + Vector((0, 0, high)); cam.rotation_euler = (at - cam.location).to_track_quat('-Z', 'Y').to_euler(); r.resolution_x, r.resolution_y = size; r.filepath = f'{out}/{name}.png'; bpy.ops.render.render(write_still=True)
    only = os.environ.get('SHOTS', '').split(); allshot = shot   # SHOTS='face' draws only that one, for trying things out: then there is no sheet
    def shot(n, *q): return allshot(n, *q) if not only or n in only else None
    for n, y in (('front', 0), ('three_quarter', 40), ('side', 90), ('back', 180)): shot(n, math.radians(y), mid, h * 1.14 * 70 / 24, .10 * k, 70, (920, 1200))
    shot('face', math.radians(24), face(a, b), .40 * k * 85 / 24, .02 * k, 85, (1200, 1200), 1.5); shot('face_front', 0., face(a, b), .36 * k * 85 / 24, 0., 85, (1200, 1200)) if only else None; shot('face_side', math.radians(90), face(a, b), .40 * k * 85 / 24, 0., 85, (1200, 1200)) if only else None; shot('chest', math.radians(-15), Vector((0, 0, h * .72)), .62 * k * 85 / 24, .05 * k, 85, (1200, 1200)) if only else None
    if s.get('pose') and (not only or 'pose' in only or 'pose_back' in only): rest = stand(json.loads(s['pose'])); shot('pose', math.radians(-14), mid, h * 1.10 * 70 / 24, .06 * k, 70, (920, 1200), 1.5); shot('pose_back', math.radians(150), mid, h * 1.10 * 70 / 24, .06 * k, 70, (920, 1200)) if 'pose_back' in only else None; rest()
    if not only: sheet(out)
def stand(P):
    """puts the bones as said: (name, axis of the world or 'curl', degrees), parents first. Gives back how to undo it. It also shows whether the weights are right"""
    from mathutils import Matrix
    r = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
    for n, ax, a in P:
        b = r.pose.bones.get(n)
        if not b: continue
        if ax == 'curl': d = (b.tail - b.head).normalized(); pn = b.parent; k = r.pose.bones.get('finger2-1.' + n[-1]); l = r.pose.bones.get('finger5-1.' + n[-1]); v = (l.head - k.head).normalized(); v = v if n[-1] == 'L' else -v
        else: v = Vector({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax])
        h = Matrix.Translation(b.head); b.matrix = h @ Matrix.Rotation(math.radians(a), 4, v) @ h.inverted() @ b.matrix; bpy.context.view_layer.update()
    def rest():
        for b in r.pose.bones: b.matrix_basis = Matrix()
        bpy.context.view_layer.update()
    return rest
def face(a, b):
    for o in bpy.context.scene.objects:
        if o.type == 'ARMATURE':
            for n in ('head', 'Head', 'spine05'):
                if n in o.data.bones: q = o.matrix_world @ o.data.bones[n].head_local; return Vector((q.x, q.y - .03, (q.z + b[2]) / 2 - .01))
    return Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[2] - .07 * (b[2] - a[2])))
def sheet(out):
    """all of them side by side, for one look"""
    def px(n): i = bpy.data.images.load(f'{out}/{n}.png', check_existing=False); w, h = i.size; a = np.empty(w * h * 4, 'f4'); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)
    A = np.concatenate([px(n) for n in ('front', 'three_quarter', 'side', 'back', 'face')], 1); i = bpy.data.images.new('_sheet', A.shape[1], A.shape[0], alpha=False); i.pixels.foreach_set(A.ravel()); i.filepath_raw = f'{out}/sheet.png'; i.file_format = 'PNG'; i.save()
def export(path, root):
    for o in bpy.context.scene.objects: o.select_set(not o.name.startswith('_') and o.type in ('MESH', 'ARMATURE', 'EMPTY'))
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=False, export_yup=True, export_image_format='WEBP', export_image_quality=88, export_skins=True, export_attributes=True, export_morph=True, export_animations=True, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12, export_draco_generic_quantization=12)
    print(f'{os.path.relpath(path, root)}: {os.path.getsize(path) / 1e6:.2f} MB')
