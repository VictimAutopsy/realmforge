# Real cloth: a garment is laid round the body a little too large and falls until it lies as cloth does. Blender's cloth, headless.
import bpy, numpy as np, time
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(name, V, Q):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V], [], [tuple(dict.fromkeys(int(i) for i in q)) for q in Q]); m.update(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
def up(V): return np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)      # ours: y up, z forwards. Blender: z up
def back(V): return np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
def sim(V, Q, pin, colliders, grow=.08, frames=45, mass=.3, bend=.5, stiff=15, sub=1, gravity=1., air=1., selfc=False, dist=.004, quality=7, sew=None, thick=.003, pull=0., tight=None):
    """V, Q the garment, pin 0..1 how fast each corner is held, colliders list of (V, Q). Gives the draped corners and faces (finer by sub)"""
    clear(); sc = bpy.context.scene; sc.gravity = (0, 0, -9.81 * gravity)
    for i, (cv, cq) in enumerate(colliders):
        c = obj(f'col{i}', up(cv), cq); bpy.context.view_layer.objects.active = c; md = c.modifiers.new('Collision', 'COLLISION'); c.collision.thickness_outer = thick; c.collision.thickness_inner = .02; c.collision.cloth_friction = 12
    o = obj('cloth', up(V), Q); bpy.context.view_layer.objects.active = o; o.select_set(True)
    g = o.vertex_groups.new(name='pin'); [g.add([int(i)], float(w), 'REPLACE') for i, w in enumerate(pin) if w > 0]
    if tight is not None: g = o.vertex_groups.new(name='tight'); [g.add([int(i)], float(w), 'REPLACE') for i, w in enumerate(tight) if w > 0]
    if sub: s = o.modifiers.new('S', 'SUBSURF'); s.levels = sub; s.render_levels = sub; s.subdivision_type = 'CATMULL_CLARK'; s.boundary_smooth = 'PRESERVE_CORNERS'; bpy.ops.object.modifier_apply(modifier='S')
    m = o.modifiers.new('C', 'CLOTH'); c = m.settings; c.quality = quality; c.mass = mass; c.tension_stiffness = c.compression_stiffness = stiff; c.shear_stiffness = 5; c.bending_stiffness = bend; c.air_damping = air; c.vertex_group_mass = 'pin'; c.pin_stiffness = 5; c.shrink_min = -grow; c.shrink_max = -min(grow, .02); c.tension_damping = c.compression_damping = 8; c.shear_damping = 5
    if tight is not None: c.vertex_group_shrink = 'tight'
    m.collision_settings.use_collision = True; m.collision_settings.collision_quality = 3; m.collision_settings.distance_min = dist; m.collision_settings.use_self_collision = selfc; m.collision_settings.self_distance_min = .004; m.point_cache.frame_end = frames + 2
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(e.vertices); X = np.zeros(n * 3); e.vertices.foreach_get('co', X); Qo = np.array([(list(p.vertices) + [p.vertices[-1]])[:4] for p in e.polygons]); return back(X.reshape(-1, 3)), Qo
