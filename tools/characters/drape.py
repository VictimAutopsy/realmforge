# Cloth that hangs by itself: a pattern (how large each piece is when it lies flat) is put on somebody and let go. Blender works out how it falls; what came out is kept in assets_src/work/drape, so nothing is worked out twice
import bpy, os, time, hashlib, numpy as np
from mathutils import Vector
KEEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets_src', 'work', 'drape')
def _mesh(sc, name, V, F): m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(V).tolist(), [], [list(dict.fromkeys(map(int, f))) for f in F]); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
def grid(n, m, closed): I = np.arange(n * m).reshape(n, m); I = np.concatenate([I, I[:, :1]], 1) if closed else I; return np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
def flat(u, v, wide=None):
    """the pattern of a piece that is open: u across, v down (metres), wide(v): how much wider it gets further down"""
    k = np.ones(len(v)) if wide is None else wide(v); return np.stack([u[None] * k[:, None], 0 * u[None] + 0 * v[:, None], np.repeat(-v[:, None], len(u), 1)], -1)
def pipe(C, v, n):
    """the pattern of a piece that goes round: C[row] how far round it is there"""
    a = np.linspace(-np.pi, np.pi, n + 1)[:-1]; R = (np.asarray(C) / 2 / np.pi)[:, None]; return np.stack([np.sin(a)[None] * R, -np.cos(a)[None] * R, np.repeat(-v[:, None], n, 1)], -1)
def drape(G, rest, pin, solids, frames=60, closed=False, bend=.5, stiff=15., mass=.25, thick=.003, rub=8., air=1., self_=True, quality=8, gravity=1., puff=0.):
    """G: where it starts (rows, columns, 3), rest: the same table lying flat, pin: 1 where it is held (rows, columns). solids: [(places, faces)] it lies on. Gives the table as it hangs"""
    G = np.asarray(G, float); n, m = G.shape[:2]; near = []; lo, hi = G.reshape(-1, 3).min(0) - [.06, .06, .30], G.reshape(-1, 3).max(0) + .06
    for V, F in solids:   # only what the cloth can touch: quicker, and a new face does not hang his coat anew
        V = np.asarray(V, float); ok = ((V > lo) & (V < hi)).all(1); F = [list(f) for f in F]; F = [f for f in F if ok[f].any()]
        if F: i, j = np.unique(np.concatenate(F), return_inverse=True); c = np.cumsum([0] + [len(f) for f in F]); near.append((V[i], [j[a:b].tolist() for a, b in zip(c, c[1:])]))
    solids = near; t0 = time.time(); k = hashlib.sha1(b'3' + b''.join(np.round(np.asarray(a, float), 5).tobytes() for a in [G, rest, pin] + [s[0] for s in solids]) + repr((frames, closed, bend, stiff, mass, thick, rub, air, self_, quality, gravity, puff)).encode()).hexdigest()[:20]; f = f'{KEEP}/{k}.npy'
    if os.path.exists(f): return np.load(f)
    os.makedirs(KEEP, exist_ok=True); sc = bpy.data.scenes.new('_drape'); sc.frame_start = 1; sc.frame_end = frames + 1; sc.gravity = (0, 0, -9.81 * gravity); made = []
    try:
        for i, (V, F) in enumerate(solids): o = _mesh(sc, f'_solid{i}', V, F); made.append(o); o.modifiers.new('c', 'COLLISION'); c = o.collision; c.thickness_outer = thick; c.thickness_inner = .02; c.cloth_friction = rub; c.use_culling = False
        o = _mesh(sc, '_cloth', G.reshape(-1, 3), grid(n, m, closed)); made.append(o); o.shape_key_add(name='on'); q = o.shape_key_add(name='flat'); q.data.foreach_set('co', np.asarray(rest, 'f4').ravel()); q.value = 0.; g = o.vertex_groups.new(name='pin'); w = np.asarray(pin, float).ravel()
        for x in np.unique(np.round(w[w > 0], 2)): g.add(np.nonzero(np.abs(w - x) < .0051)[0].tolist(), float(x), 'REPLACE')
        M = o.modifiers.new('cloth', 'CLOTH'); s = M.settings; s.quality = quality; s.mass = mass; s.air_damping = air; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .4; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = 5; s.shear_damping = 5; s.bending_damping = .5; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; s.rest_shape_key = q
        if puff: s.use_pressure = True; s.uniform_pressure_force = puff
        c = M.collision_settings; c.collision_quality = 4 if quality > 6 else 3; c.distance_min = thick; c.use_self_collision = self_; c.self_distance_min = thick; c.self_friction = 5; M.point_cache.frame_start = 1; M.point_cache.frame_end = frames + 1
        vl = sc.view_layers[0]
        for t in range(1, frames + 2): sc.frame_set(t)
        e = o.evaluated_get(vl.depsgraph); a = np.empty(n * m * 3, 'f4'); e.data.vertices.foreach_get('co', a); a = a.reshape(n, m, 3).astype(float)
    finally:
        for o in made: d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
        bpy.data.scenes.remove(sc)
    if not np.isfinite(a).all() or np.abs(a - G).max() > 1.: raise SystemExit('the cloth flew away')
    print(f'cloth {n} x {m}, {frames} frames: {time.time() - t0:.0f} s', flush=True); np.save(f, a); return a
