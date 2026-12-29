# The bones of very different people, for tests/motion.mjs: does one motion really fit everybody? No skin, no clothes: only where each bone lies.
#   $(tools/characters/char where) -b --factory-startup --python-exit-code 9 --python tools/characters/bodies.py      (a few seconds) writes art/motion/bodies.json
import sys, os, json
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, os.path.join(R, 'tools', 'characters')); sys.path.append(os.path.join(R, '.tools', 'py'))
import bpy, human as H
from figure import Figure
BIG = {'armslegs/l-hand-scale-incr': .6, 'torso/torso-vshape-incr': .6}
WHO = {   # sex, age, race, muscle, weight, more, height
    'man': ('male', 'young', 'african', 'averagemuscle', 'averageweight', {}, 1.78), 'giant': ('male', 'young', 'caucasian', 'maxmuscle', 'maxweight', BIG, 2.05),
    'thin man': ('male', ('young', 'old', .3), 'asian', 'minmuscle', 'minweight', {}, 1.86), 'old man': ('male', 'old', 'caucasian', 'minmuscle', 'averageweight', {}, 1.66),
    'woman': ('female', 'young', 'asian', 'averagemuscle', 'averageweight', {}, 1.62), 'stout woman': ('female', ('young', 'old', .5), 'caucasian', 'averagemuscle', 'maxweight', {}, 1.60),
    'old woman': ('female', 'old', 'african', 'minmuscle', 'minweight', {}, 1.50), 'child': ('female', 'child', 'caucasian', 'averagemuscle', 'averageweight', {}, 1.22) }
out = {}
for n, a in WHO.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = Figure(n, *a); names = [b['name'] for b in H.BM['bones']]; up = {b['name']: b['parent'] for b in H.BM['bones']}; deep = lambda b: 1 + deep(up[b]) if up[b] else 0; names.sort(key=deep)   # parents first
    out[n] = [[b, names.index(up[b]) if up[b] else -1, *(round(float(x), 5) for x in (s.J[b][0][0], s.J[b][0][2], -s.J[b][0][1]))] for b in names]; print('bodies:', n, len(out[n]), 'bones')
json.dump(out, open(f'{R}/art/motion/bodies.json', 'w'), separators=(',', ':'))
