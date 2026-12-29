# Is that the head of a human being? Draws heads bare and in clay, one row each, and holds their measures against those of real young men and women (Farkas, Anthropometry of the Head and Face, 1994: middle and one deviation).
# python skull.py <out.png> <name.face.json or base> …     Hair and paint hide a wrong shape: look here first, always from the side as well
import sys, os, json, math, bpy, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import human as H
N = H.N; EYE = H.BM['joints'][[b for b in H.BM['bones'] if b['name'] == 'eye.L'][0]['head']]; MID = np.array([i for i in range(N) if abs(H.P0[i, 0]) < 1e-4])
REAL = dict(top_to_chin=(230, 8), top_to_eyes=(118, 6), head_length=(197, 7), head_width=(151, 6), cheek_width=(139, 5), jaw_width=(105, 7), eyes_outer=(91, 3.5), eyes_inner=(33.3, 2.7), eye_long=(31.3, 1.2), eye_open=(10.8, 1.2), nose_long=(54.8, 3.3), nose_wide=(34.9, 2.1), nose_out=(19.5, 1.9), upper_lip=(22.3, 2.1), lower_face=(72.6, 4.5), mouth=(54.5, 3))
def measure(P, tall):
    k = tall * 1000 / (P[:N, 1].max() - P[:N, 1].min()); e = P[EYE].mean(0) * [0, 1, 1]; X = (P[:N] - e) * k; m = X[MID]; head = X[X[:, 1] > -45]; f = m[m[:, 2] > 0]; at = lambda i: X[i]
    root = m[(m[:, 1] > -8) & (m[:, 1] < 22) & (m[:, 2] > 5)]; root = root[np.argmin(root[:, 2])]; chin = X[780]; low = m[(m[:, 1] < -90) & (m[:, 2] > -5)]; top = X[:, 1].max(); sub = at(5072); lip = at(474); w = lambda a, b, q=X: np.abs(q[(q[:, 1] > a) & (q[:, 1] < b)][:, 0]).max() * 2; ch = chin[1]
    face = X[(X[:, 2] > -55)]
    return dict(top_to_chin=top - ch, top_to_eyes=top, head_length=m[(m[:, 1] > 8) & (m[:, 1] < 45)][:, 2].max() - m[m[:, 1] > -30][:, 2].min(), head_width=w(20, 80), cheek_width=w(-30, -8, face), jaw_width=w(-85, -70, X[X[:, 2] > -75]), eyes_outer=at(11472)[0] * 2, eyes_inner=at(6854)[0] * 2, eye_long=np.linalg.norm(at(11472) - at(6854)), eye_open=at(11465)[1] - at(6831)[1], nose_long=root[1] - sub[1], nose_wide=at(7056)[0] * 2, nose_out=np.linalg.norm(at(297) - sub), upper_lip=sub[1] - lip[1], lower_face=sub[1] - ch, mouth=at(11941)[0] * 2), X
def clay(rows, out, px=430):
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects)]; sc.render.engine = 'CYCLES'; sc.cycles.samples = 14; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 2; sc.render.resolution_x = px * 4; sc.render.resolution_y = int(px * 1.4 * len(rows)); sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .32, .35, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    def mat(n, c, r): m = bpy.data.materials.new(n); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
    skin, eye, iris = mat('s', (.56, .40, .31), .6), mat('e', (.8, .78, .74), .25), mat('i', (.08, .06, .03), .3); Q = H.F[(H.F < N).all(1)]
    for r, X in enumerate(rows):
        P, X = X; P = P; vis = X[:, 1] > -190; q = Q[vis[Q].all(1)]; bv, bf = H.proxy('eyes_high-poly', P)[:2]; k = np.ptp(X[:, 1]) / np.ptp(P[:N, 1]); e = P[EYE].mean(0) * [0, 1, 1]; B = (bv - e) * k
        for c, a in enumerate((0, 35, 90, 180)):
            A = math.radians(a); R_ = np.array([[math.cos(A), 0, -math.sin(A)], [0, 1, 0], [math.sin(A), 0, math.cos(A)]]); off = np.array([(c - 1.5) * 300, (len(rows) / 2 - .5 - r) * 420, 0])
            for V, F_, ms in ((X, q, [skin]), (B, bf, [eye, iris])):
                Z = (V - [0, 0, -70]) @ R_.T + off; m = bpy.data.meshes.new('h'); m.from_pydata(np.stack([Z[:, 0], -Z[:, 2], Z[:, 1]], 1).tolist(), [], [list(dict.fromkeys(f)) for f in F_.tolist()]); [m.materials.append(x) for x in ms]; m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
                if len(ms) > 1:
                    cen = np.array([V[f].mean(0) for f in F_]); pc = (P[EYE].mean(0) - e) * k; m.polygons.foreach_set('material_index', ((np.hypot(np.abs(cen[:, 0]) - pc[0], cen[:, 1]) < 5.8) & (cen[:, 2] > 0)).astype(int).tolist())
                o = bpy.data.objects.new('h', m); sc.collection.objects.link(o)
                if len(ms) == 1: s = o.modifiers.new('s', 'SUBSURF'); s.render_levels = 1
    for n, d, en in (('k', (-.55, .55, -.62), 2.6), ('f', (.7, .7, -.1), .5)):
        l = bpy.data.lights.new(n, 'SUN'); l.energy = en; l.angle = .15; o = bpy.data.objects.new(n, l); o.rotation_euler = __import__('mathutils').Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(1200, 420 * len(rows)); c.clip_end = 9000; o = bpy.data.objects.new('c', c); o.location = (0, -2000, -15); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o; sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    rows, T = [], []
    for n in sys.argv[2:]:
        W = {} if n == 'base' else json.load(open(n)); P = H.shape('male', 'young', 'caucasian', 'averagemuscle', 'averageweight', W); m, X = measure(P, 1.80); rows.append((P, X)); T.append(m)
    print(f'{"":13s}{"real":>12s}' + ''.join(f'{os.path.basename(n)[:14]:>16s}' for n in sys.argv[2:]))
    for k, (a, d) in REAL.items(): print(f'{k:13s}{a:7.1f}±{d:4.1f}' + ''.join(f'{t[k]:10.1f} {"!" * min(int(abs(t[k] - a) / d), 5):5s}' for t in T))
    clay(rows, sys.argv[1])
