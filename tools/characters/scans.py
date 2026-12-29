# Faces of real people for our body. GNM Head (Google, Apache licence 2.0: tools/characters/GNM-LICENSE.txt) says in 253 numbers how the heads of some thousands of scanned people differ from their middle one, and in 383 how faces move. Here our own mesh learns once how it lies on that middle head (wrap),
# so any mix of scanned faces can be put on the body, and skin, bones, hair and clothes stay as they are. Nothing can be asked of it that a face cannot be. Here in centimetres, y up, z ahead, her left +x, as MakeHuman's.
# python scans.py wrap        once (setup.sh does it)
import os, sys, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.tools', 'py')); import human as H
from collections import defaultdict
from scipy.sparse import coo_matrix, diags, eye as I_
from scipy.sparse.linalg import splu
B = H.A + 'gnm/'; N = H.N; JO = lambda n, e='head': H.BM['joints'][next(b for b in H.BM['bones'] if b['name'] == n)[e]]
class Scans:
    def __init__(s):
        Z = np.load(B + 'gnm_head.npz'); s.b = Z['template_vertex_positions'].astype(float) * 100; s.I = Z['vertex_identity_basis'].astype(float) * 100; s.G = {n: v > .5 for n, v in zip(Z['vertex_group_names'].tolist(), Z['vertex_groups'])}; Q = Z['quads']; s.Q = Q[s.G['skin_exterior'][Q].all(1)]; s.QQ = Q; s.T = np.r_[s.Q[:, [0, 1, 2]], s.Q[:, [0, 2, 3]]]
        s.J = Z['template_joint_positions'].astype(float) * 100; s.JI = Z['joint_identity_basis'].astype(float) * 100; l = np.array([[float(x) for x in r.split()] for r in open(B + 'head_sparse_68.txt') if r.strip()]); s.li = l[:, ::2].astype(int); s.lw = l[:, 1::2]
    def marks(s, V): return (V[s.li] * s.lw[..., None]).sum(1)
    def head(s, w): return s.b + np.tensordot(w, s.I, 1), s.J + np.tensordot(w, s.JI, 1)
def edge(Q, side):
    """the rings where the faces with all corners in side end"""
    c = defaultdict(int)
    for f in Q[side[Q].all(1)].tolist():
        for i in range(4): a, b = f[i], f[(i + 1) % 4]; c[(min(a, b), max(a, b))] += a != b
    n = defaultdict(list); [(n[a].append(b), n[b].append(a)) for (a, b), k in c.items() if k == 1]; o = []; seen = set()
    for x in n:
        if x in seen: continue
        l = [x]; seen.add(x)
        while True:
            y = [y for y in n[l[-1]] if y not in seen]
            if not y: break
            l.append(y[0]); seen.add(y[0])
        o.append(l)
    return o
def topo(q):
    ef = defaultdict(list); nb = defaultdict(set)
    for i, f in enumerate(q):
        f = [x for x in dict.fromkeys(f) if x >= 0]
        for a in range(len(f)): u, v = f[a], f[(a + 1) % len(f)]; ef[(min(u, v), max(u, v))].append(i); nb[u].add(v); nb[v].add(u)
    return ef, nb
def loop(T, a, b):
    """the row of edges that goes on straight from a over b, round to where it began or to where it stops"""
    ef, nb = T; o = [a, b]
    while len(o) < 400:
        u, v = o[-2:]; fs = set(ef[(min(u, v), max(u, v))]); c = [w for w in nb[v] if w != u and not (set(ef[(min(v, w), max(v, w))]) & fs)]
        if len(nb[v]) != 4 or len(c) != 1 or c[0] == o[0]: break
        o.append(c[0])
    return o
def along(X, idx, t):
    """points at parts t (0 to 1) of the length of a line of points"""
    V = X[idx]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=1))]; return np.stack([np.interp(t * s[-1], s, V[:, k]) for k in range(3)], 1)
def part(X, idx): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[idx], axis=0), axis=1))]; return s / s[-1]
def ring(l, a, b):
    """a closed ring as two ways from a to b"""
    i = l.index(a); l = l[i:] + l[:i]; j = l.index(b); return l[:j + 1], [l[0]] + l[:j - 1 if j else None:-1]
def tris(F): f = F[:, [0, 1, 2]]; g = F[F[:, 3] >= 0][:, [0, 2, 3]]; return np.r_[f, g]
def normals_(X, T): n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); o = np.zeros_like(X); [np.add.at(o, T[:, k], n) for k in range(3)]; return o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-12)
def near(X, V, T):
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(V.tolist(), T.tolist()); o = [t.find_nearest(x) for x in X.tolist()]; f = np.array([q[2] for q in o]); p = np.array([tuple(q[0]) for q in o]); a, b, c = (V[T[f, k]] for k in range(3)); v0, v1, v2 = b - a, c - a, p - a; d = lambda u, w: (u * w).sum(1); D = np.maximum(d(v0, v0) * d(v1, v1) - d(v0, v1) ** 2, 1e-14); u = (d(v1, v1) * d(v2, v0) - d(v0, v1) * d(v2, v1)) / D; w = (d(v0, v0) * d(v2, v1) - d(v0, v1) * d(v2, v0)) / D; return f, np.stack([1 - u - w, u, w], 1), p
def middle():
    """our own middle head, before anything: half man, half woman, in their centimetres and at their place"""
    P = H.P0.copy()
    for s in ('male', 'female'): H._shape(P, f'macrodetails/caucasian-{s}-young', .5); H._shape(P, f'macrodetails/universal-{s}-young-averagemuscle-averageweight', .5)
    return P
def wrap():
    Z = Scans(); b, T = Z.b, Z.T; P = middle(); eL = P[JO('eye.L')].mean(0); c = Z.J[2]
    A = (P - eL * [0, 1, 1]) * 10.3 + c * [0, 1, 1]; lo = b[Z.G['skin_exterior']][:, 1].min(); q = H.F[(H.F < N).all(1)]; hd = np.nonzero((A[:N, 1] > lo + 3) & (np.abs(A[:N, 0]) < 12.5))[0]; at = -np.ones(N, int); at[hd] = range(len(hd)); q = q[(at[q] >= 0).all(1)]; U = topo(q.tolist()); n = len(hd); t = []; mir = lambda l: [int(np.argmin(np.linalg.norm(P[:N] - P[i] * [-1, 1, 1], axis=1))) for i in l]
    R_ = edge(Z.QQ, Z.G['skin_exterior'] & ~Z.G['eye_sockets'] & ~Z.G['mouth_sock']); print('rings of theirs', [(len(l), b[l].mean(0).round(1).tolist(), np.ptp(b[l], 0).round(1).tolist()) for l in R_]); lid = next(l for l in R_ if np.linalg.norm(b[l].mean(0) - Z.J[2]) < 2.5); lips = next(l for l in R_ if abs(b[l].mean(0)[0]) < .3 and np.ptp(b[l][:, 0]) < 8)
    two = lambda V, l: sorted(ring(l, l[int(np.argmin(V[l][:, 0]))], l[int(np.argmax(V[l][:, 0]))]), key=lambda k: -along(V, k, np.array([.5]))[0, 1])     # upper and lower way from the smallest x to the largest
    mine = loop(U, 6831, 6834)
    for l, k in zip(two(A, mine), two(b, lid)):
        Y = along(b, k, part(A, l)); t += [(j, y, 1.) for j, y in zip(l, Y)] + [(j, y * [-1, 1, 1], 1.) for j, y in zip(mir(l), Y)]
    M = loop(U, 474, 7229)
    for l, k in zip(two(A, M), two(b, lips)): t += [(j, y, 1.) for j, y in zip(l, along(b, k, part(A, l)))]
    L68 = Z.marks(b); V = np.r_[b, L68]; o = len(b); red = loop(U, 455, 7214); ends = two(A, red)
    for l, k in zip(ends, ([o + i for i in range(48, 55)], [o + 48] + [o + i for i in range(59, 53, -1)])): t += [(j, y, .5) for j, y in zip(l, along(V, k, part(A, l)))]
    few = [(297, L68[30], .3), (5072, L68[33], .5), (780, L68[8], .2)]; e = np.zeros(N, bool)
    for k in H.shapes('ear-wing-incr'): Q = np.zeros_like(H.P0); H._shape(Q, k, 1.); d = np.linalg.norm(Q[:N], axis=1); e |= d > .30 * d.max()
    ear, th = np.nonzero(e)[0], np.nonzero(Z.G['ears'] & Z.G['skin_exterior'])[0]
    for s in (1, -1):
        m, k = ear[A[ear][:, 0] * s > 0], th[b[th][:, 0] * s > 0]
        for f in (lambda X: X[:, 1], lambda X: -X[:, 1], lambda X: -X[:, 2] + .4 * X[:, 1]): few.append((m[np.argmax(f(A[m]))], b[k[np.argmax(f(b[k]))]], .5))
    t += few; L = np.array([at[j] for j, _, _ in t]); Y = np.array([y for _, y, _ in t]); w = np.array([x for *_, x in t])
    # what lies inside (mouth, eyes) only follows: cut at the lids and where the lips meet, keep the big piece
    stop = set(at[mine]) | set(at[mir(mine)]) | set(at[M]); seen = np.zeros(n, bool); st = [int(at[297])]; seen[st] = True
    nb = {int(at[k]): [int(at[j]) for j in v] for k, v in U[1].items()}
    while st:
        x = st.pop()
        for y in nb.get(x, ()):
            if not seen[y]:
                seen[y] = True
                if y not in stop: st.append(y)
    e = np.array(sorted({(min(a, c), max(a, c)) for a, v in nb.items() for c in v})); W = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); dg = np.maximum(np.asarray(W.sum(1)).ravel(), 1); K = (I_(n) - diags(1 / dg) @ W).tocsr(); K2 = (K.T @ K).tocsc(); K1 = (diags(dg) - W).tocsc()
    X0 = A[hd]; X = X0.copy(); TM = tris(at[q]); rim = np.zeros(n, bool); rim[L[w > .9]] = True; soft = w < .9; nv = normals_(b, T)
    for i, lam in enumerate(np.geomspace(300, .25, 45)):
        nx = normals_(X, TM); f, bc, p = near(X, b, T); nt = (nv[T[f]] * bc[..., None]).sum(1); d = np.linalg.norm(p - X, axis=1); g = seen & ((nx * nt).sum(1) > (.3 if i < 30 else .5)) & (d < np.interp(i, [0, 25, 45], [3., 1.2, .5])) & ~rim; g = g * np.interp(i, [0, 12], [.15, 1.])
        wi = np.where(soft, w * np.interp(i, [0, 22, 36], [1, .6, 0]), w); C = coo_matrix((wi, (L, L)), (n, n)).tocsc(); r = np.zeros((n, 3)); np.add.at(r, L, Y * wi[:, None])     # guides let go at the end, only lids and the line between the lips stay held
        S_ = (diags(g) + 40 * C + lam * K2 + .02 * lam * K1).tocsc(); X = X0 + splu(S_).solve(g[:, None] * (p - X0) + 40 * (r - C @ X0))
    f, bc, p = near(X, b, T); d = np.linalg.norm(p - X, axis=1); print('points', n, 'inside', (~seen).sum(), 'how far from the scan, mm: middling', round(np.median(d[seen]) * 10, 3), '95 of 100', round(np.quantile(d[seen], .95) * 10, 2), 'most', round(d[seen].max() * 10, 1))
    np.savez_compressed(B + 'wrap.npz', hd=hd, tri=T[f].astype('i4'), bc=bc.astype('f4'), off=(X - p).astype('f4'), out=seen, X=X.astype('f4'), rim=np.array(mine)); return X
_z = {}
def scans():
    if not _z: _z['s'] = Scans(); _z['w'] = {k: v for k, v in np.load(B + 'wrap.npz').items()}
    return _z['s'], _z['w']
def who(seed, man=1., mix=(.25, .25, .25, .25), far=1.):
    """the numbers of somebody: man 0 to 1, mix: how much Middle Eastern, Asian, White, Black there is in them. The table comes with the model"""
    D = np.load(B + 'identity_decoder_model.npz'); x = np.r_[np.random.default_rng(seed).normal(size=64) * far, [1 - man, man], mix]
    for i in range(5): x = x @ D[f'kernel_{i}'] + D[f'bias_{i}']; x = np.maximum(x, 0) if i < 4 else x
    return x
SIZES = dict(cheeks=(1, 15), jaw=(4, 12), chin=(6, 10), eyes=(36, 45), between=(39, 42), nose=(31, 35), mouth=(48, 54))      # widths, in millimetres
HIGH = dict(face=(27, 8), nose_long=(27, 33), lip=(33, 51), lips=(51, 57), low=(57, 8), eye_open=(37, 41))
def sizes(w):
    Z, _ = scans(); L = Z.marks(Z.head(w)[0]) * 10; return {**{k: L[b, 0] - L[a, 0] for k, (a, b) in SIZES.items()}, **{k: L[a, 1] - L[b, 1] for k, (a, b) in HIGH.items()}}
def suit(w, **want):
    """the person most like w who has these sizes: no more is changed than has to be, and always along what goes together in real faces"""
    Z, _ = scans(); I = Z.I.reshape(253, -1, 3); M, d = [], []; now = sizes(w)
    for k, v in want.items():
        a, b = (SIZES.get(k) or HIGH[k]); c = 0 if k in SIZES else 1; g = lambda i: (I[:, Z.li[i], c] * Z.lw[i]).sum(1) * 10; M.append((g(b) - g(a)) * (1 if c == 0 else -1)); d.append(v - now[k])
    M = np.array(M); return w + M.T @ np.linalg.solve(M @ M.T + 1e-6 * np.eye(len(M)), np.array(d))
def face(P, w, tall):
    """the head of a body replaced by the scanned one with the numbers w, at its real size on somebody of this height (metres). It changes over to the body's own shape down the neck"""
    Z, W = scans(); V, J = Z.head(np.asarray(w, float)); hd, out = W['hd'], W['out']; k = np.ptp(P[:N, 1]) / (tall * 100); Y = (V[W['tri']] * W['bc'][..., None]).sum(1) + W['off']; P = P.copy(); A = P.copy()
    q = H.F[(H.F < N).all(1)]; at = -np.ones(N, int); at[hd] = range(len(hd)); q = at[q[(at[q] >= 0).all(1)]]; n = len(hd)
    # his lips meet: those of the scans stand open by half a millimetre, and one saw through his whole head. The lower one comes up to the lowest point of the upper one, its middle most, and takes the skin below along
    C = Z.marks(V)[[62, 66]].mean(0); L = min((l for l in edge(q, out) if len(l) > 12), key=lambda l: np.linalg.norm(Y[l].mean(0) - C)); x = Y[L][:, 0]; a, b = L[int(x.argmin())], L[int(x.argmax())]; ways = sorted(ring(list(L), a, b), key=lambda l: -Y[l][:, 1].mean())
    line = lambda x: sum(np.interp(x, Y[l][:, 0], Y[l][:, 1]) for l in ways) / 2; near_ = out & (np.abs(Y - Y[L].mean(0)) < [4, 1.6, 2.5]).all(1); top = near_ & (Y[:, 1] > line(Y[:, 0])); top[ways[0]] = True; low = near_ & ~top; low[ways[1][1:-1]] = True; top[ways[1][1:-1]] = False; xs = np.linspace(Y[a, 0], Y[b, 0], 27)[1:-1]; by = lambda k, x: k & (np.abs(Y[:, 0] - x) < .4)
    gap = np.array([Y[by(top, x), 1].min() - Y[by(low, x), 1].max() for x in xs]); u = np.interp(Y[:, 0], xs, np.maximum(gap + .03, 0) * np.sin(np.pi * np.linspace(0, 1, 27)[1:-1]) ** .3, 0, 0); Y[:, 1] += np.where(out & ~top & (Y[:, 1] > C[1] - 3) & (np.abs(Y[:, 2] - C[2]) < 3), u * np.exp(-np.maximum(line(Y[:, 0]) - Y[:, 1] - .3, 0) ** 2 / .8), 0)
    # insides (mouth, sockets) go along with their edge
    e = np.unique(np.sort(np.r_[q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]], 1), axis=0); e = e[e[:, 0] != e[:, 1]]; M = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); K = (diags(np.asarray(M.sum(1)).ravel()) - M + 1e-6 * I_(n)).tocsr(); i, o = np.nonzero(~out)[0], np.nonzero(out)[0]
    eye0 = P[JO('eye.L')].mean(0) * [0, 1, 1]; mid = (J[2] + J[3]) / 2; T0 = eye0 - mid * k
    # where it sits: the neck of the scan on the neck of the body
    neck = lambda X: (X[:, 1] - mid[1]) + .45 * (X[:, 2] - mid[2] + 6); g0 = lambda X: (lambda t: t * t * (3 - 2 * t))(np.clip((neck(X) + 17.5) / 7.5, 0, 1)); g = g0(Y); band = out & (g > .02) & (g < .98) & (np.abs(Y[:, 0]) < 8); d = (A[hd[band]] - (Y[band] * k + T0)).mean(0) * [0, 1, 1]; T = T0 + d; G = Y * k + T; D = G - A[hd]; D[i] = splu(K[i][:, i].tocsc()).solve(-(K[i][:, o] @ D[o])); P[hd] = A[hd] + D * np.where(out, g, 1.)[:, None]
    _z['marks'] = Z.marks(V) * k + T     # the 68 places everybody knows on a face (jaw 0-16, brows 17-26, nose 27-35, eyes 36-47, lips 48-67), where they are on this body
    # eyeballs, teeth and everything that only marks a place: each with what it belongs to
    from scipy.spatial import cKDTree
    rest = np.setdiff1d(np.nonzero(A[:, 1] > A[hd][:, 1].min())[0], hd); rest = rest[rest >= N]; t = cKDTree(A[hd[o]]); dd, ii = t.query(A[rest], 12); w_ = 1 / (dd + .02) ** 2; w_ /= w_.sum(1, keepdims=True); P[rest] += ((P[hd[o]] - A[hd[o]])[ii] * w_[..., None]).sum(1)
    ball = np.unique(H.proxy('eyes_high-poly', A)[3])
    for s, j in ((1, 2), (-1, 3)):
        b_ = ball[A[ball][:, 0] * s > 0]; c = A[JO('eye.L' if s > 0 else 'eye.R')].mean(0); m = V[Z.G['left_eye' if s > 0 else 'right_eye'] & Z.G['scleras']]; r = np.median(np.linalg.norm(m - J[j], axis=1)) * k; r0 = np.median(np.linalg.norm(H.proxy('eyes_high-poly', A)[0][H.proxy('eyes_high-poly', A)[0][:, 0] * s > 0] - c, axis=1)); ix = np.unique(np.r_[b_, JO('eye.L' if s > 0 else 'eye.R'), JO('eye.L' if s > 0 else 'eye.R', 'tail')]); P[ix] = (A[ix] - c) * r / r0 + J[j] * k + T
    return P
if __name__ == '__main__': wrap()     # also from inside Blender
