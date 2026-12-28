# People for the town, made from the MakeHuman base body (CC0) and clothes that are grown on it. Everything in metres, +z is forwards, +x is their left.
from mh import *
from scipy.spatial import cKDTree
import scipy.sparse as sp
BN = [b['name'] for b in BM['bones']]; PAR = {b['name']: b['parent'] for b in BM['bones']}
W = np.zeros((19158, len(BN)))
for i in range(19158): W[i, BA['wBone'][BA['wOff'][i]:BA['wOff'][i + 1]]] = BA['wVal'][BA['wOff'][i]:BA['wOff'][i + 1]]
W /= W.sum(1, keepdims=True) + 1e-9
BONES = ['pelvis','spine','chest','neck','head','clavL','uaL','faL','hdL','clavR','uaR','faR','hdR','thL','shL','ftL','thR','shR','ftR','skF','skF2','skB','skB2','jaw','lids','prop','fgL','fgR']; BI = {n: i for i, n in enumerate(BONES)}
def part(n):
    """which of the 23 bones of js/view/moves.js a bone of the base belongs to"""
    s = 'L' if n.endswith('.L') else 'R'; b = n.split('.')[0]
    if b in ('upperarm01', 'upperarm02'): return BI['ua' + s]
    if b in ('shoulder01', 'clavicle'): return BI['clav' + s]
    if b.startswith('lowerarm'): return BI['fa' + s]
    if b.startswith('finger') and b[6] != '1': return BI['fg' + s]
    if b.startswith(('wrist', 'finger', 'metacarpal')): return BI['hd' + s]
    if b.startswith('upperleg'): return BI['th' + s]
    if b.startswith('lowerleg'): return BI['sh' + s]
    if b.startswith(('foot', 'toe')): return BI['ft' + s]
    if b in ('root', 'pelvis', 'spine05'): return 0
    if b in ('spine04', 'spine03'): return 1
    if b in ('spine02', 'spine01', 'breast'): return 2
    if b in ('neck01', 'neck02'): return 3
    if b == 'jaw' or b.startswith(('tongue', 'oris01', 'oris02', 'oris06', 'oris07')) and b != 'oris05': return BI['jaw']
    return 4
NB = len(BONES); PW = np.zeros((19158, NB))
for i, n in enumerate(BN): PW[:, part(n)] += W[:, i]
PWA = PW; PW = PWA[:13380]
ARM = lambda w: w[:, 6:9].sum(1) + w[:, 10:13].sum(1) + w[:, 26:28].sum(1)
LEG = lambda w: w[:, 13:19].sum(1)
def rot(ax, a): ax = np.asarray(ax, float) / np.linalg.norm(ax); c, s = np.cos(a), np.sin(a); x, y, z = ax; return np.array([[c + x*x*(1-c), x*y*(1-c) - z*s, x*z*(1-c) + y*s], [y*x*(1-c) + z*s, c + y*y*(1-c), y*z*(1-c) - x*s], [z*x*(1-c) - y*s, z*y*(1-c) + x*s, c + z*z*(1-c)]])
def between(a, b): a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); n = np.linalg.norm(v); return np.eye(3) if n < 1e-9 else rot(v, np.arctan2(n, a @ b))
def rest(P, arm=.16):
    """stood up straight: arms hanging, a little away from the body, hands half closed. Gives the body and its joints"""
    J = lambda n, e='head': P[BM['joints'][f'{n}____{e}']].mean(0); H = {n: J(n) for n in BN}; T = {n: J(n, 'tail') for n in BN}; R = {}; O = {}
    order = []; 
    def add(n):
        if n in order: return
        if PAR[n]: add(PAR[n])
        order.append(n)
    for n in BN: add(n)
    for n in order:
        p = PAR[n]; Rp = R[p] if p else np.eye(3); O[n] = O[p] + Rp @ (H[n] - H[p]) if p else H[n]; r = Rp; s = 1 if n.endswith('.L') else -1; b = n.split('.')[0]
        aim = lambda tail, d: between(Rp @ (tail - H[n]), np.array(d, float)) @ Rp
        if b == 'upperarm01': r = aim(H['lowerarm01' + n[-2:]], (s * np.sin(arm), -np.cos(arm), -.03))
        elif b == 'lowerarm01': r = aim(H['wrist' + n[-2:]], (s * .05, -1, .16)); d = r @ (H['finger5-1' + n[-2:]] - H['finger2-1' + n[-2:]]); r = rot([0, -1, .1], 0) @ r
        elif b == 'wrist': r = aim(H['finger3-1' + n[-2:]], (s * .02, -1, .12))
        elif b.startswith('finger') and b[6] != '1' and b.endswith('1'):
            c = r @ (H['finger5-1' + n[-2:]] - H['finger2-1' + n[-2:]]); u_ = lambda k: (lambda v: v / np.linalg.norm(v))(Rp @ (H[f'finger{k}-2' + n[-2:]] - H[f'finger{k}-1' + n[-2:]])); r = rot(c, s * {'2': .16, '3': .24, '4': .32, '5': .40}[b[6]]) @ between(u_(b[6]), .3 * u_(b[6]) + .7 * u_('3')) @ r
        elif b.startswith('finger') and b[6] != '1': c = r @ (H['finger5-1' + n[-2:]] - H['finger2-1' + n[-2:]]); r = rot(c, s * {'2': .34, '3': .42, '4': .48, '5': .52}[b[6]]) @ r
        elif b == 'upperleg01': r = aim(H['lowerleg01' + n[-2:]], (s * .03, -1, -.005))
        elif b == 'lowerleg01': r = aim(H['foot' + n[-2:]], (s * .0, -1, -.02))
        elif b == 'foot': r = rot([0, 1, 0], s * .05) @ np.eye(3)
        R[n] = r
    X = np.zeros((19158, 3)); B = P
    for i, n in enumerate(BN): w = W[:, i]; m = w > 0; X[m] += w[m, None] * ((B[m] - H[n]) @ R[n].T + O[n])
    y0 = X[:13380, 1].min(); X[:, 1] -= y0; js = {k: (O[n] - [0, y0, 0]) / 10 for k, n in dict(root='root', spine='spine04', chest='spine02', neck='neck01', head='head', C='clavicle.L', S='upperarm01.L', E='lowerarm01.L', wr='wrist.L', H='upperleg01.L', K='lowerleg01.L', A='foot.L', jaw='jaw').items()}
    q = [O[f'finger{i}-1.L'] - [0, y0, 0] for i in (2, 3, 4, 5)]; js['fg'] = np.mean(q, 0) / 10; js['fx'] = (q[3] - q[0]) / np.linalg.norm(q[3] - q[0]); return X / 10, js
QF = F[(F < 13380).all(1)]; QU = FU[(F < 13380).all(1)]
# eyes, teeth and tongue of the base are pieces of their own: which vertices hang together
_g = sp.coo_matrix((np.ones(len(QF) * 4), (QF.ravel(), QF[:, [1, 2, 3, 0]].ravel())), (13380, 13380)); from scipy.sparse.csgraph import connected_components; COMP = connected_components(_g, False)[1]
def lap(n, Fq):
    a = np.concatenate([Fq[:, [0, 1]], Fq[:, [1, 2]], Fq[:, [2, 3]], Fq[:, [3, 0]]]); a = a[a[:, 0] != a[:, 1]]; A = sp.coo_matrix((np.ones(len(a) * 2), (np.r_[a[:, 0], a[:, 1]], np.r_[a[:, 1], a[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel(); return sp.diags(1 / np.maximum(d, 1)) @ A, d
def normals(V, Fq): n = np.cross(V[Fq[:, 2]] - V[Fq[:, 0]], V[Fq[:, 3]] - V[Fq[:, 1]]); N = np.zeros_like(V); [np.add.at(N, Fq[:, k], n) for k in range(4)]; return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
