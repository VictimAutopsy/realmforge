// Hair whose every strand is a curve of its own (tools/characters/strands.py makes the file). A strand is a ribbon that always turns to the eye. Hair is thinner than a dot of the screen. Leaving out dots at random looks like static (the owner saw it at once), so whole strands go instead: the finer they get, the fewer, each a dot wide and unbroken.
// Light: single strands after Marschner, in Karis's short form. Between the strands: the number of hairs towards the sun is counted through a small volume of how dense the hair is (as Unreal, Frostbite and TressFX do in their ways),
// so shade comes softly with depth, and light that went through other hair takes on its colour (after Zinke's dual scattering, much shortened).
import * as THREE from '../lib/three.module.min.js'; import { Sway } from './sway.js';
const W = 2048, V = `
uniform highp sampler2D uP; uniform sampler2D uS; uniform highp sampler3D uD; uniform vec4 uK; uniform vec3 uLo, uHi, uSun; uniform mat4 uHead; uniform highp sampler2D uG; uniform vec3 uSway, uMid; uniform vec2 uView; uniform float uShare; uniform ivec2 uFace;
varying vec3 vT; varying vec4 vH; varying vec3 vK; varying float vU;
vec4 pt(int s, int k) { int i = s * int(uK.x) + k; return texelFetch(uP, ivec2(i % ${W}, i / ${W}), 0); }
vec3 rot(vec4 q, vec3 v) { return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
/* the tail: g: which guide, s: where along it. A strand goes with the middle one and the one on its side */
vec3 led(int g, float s, vec3 p) { int i = int(s); float f = s - float(i); int y = g * 3; vec3 a = texelFetch(uG, ivec2(i, y), 0).xyz, b = texelFetch(uG, ivec2(i + 1, y), 0).xyz, c = texelFetch(uG, ivec2(i, y + 1), 0).xyz, d = texelFetch(uG, ivec2(i + 1, y + 1), 0).xyz; vec4 q = texelFetch(uG, ivec2(i, y + 2), 0), r = texelFetch(uG, ivec2(i + 1, y + 2), 0); if (dot(q, r) < 0.) r = -r; return mix(c + rot(q, p - a), d + rot(r, p - b), f); }
vec3 bend(vec4 h, float a, float u) { vec3 q = uLo + h.xyz * (uHi - uLo); int k = int(a * 255. + .5); if (k > 130) { k = max(k - 132, 0); float s = floor(h.w) / 1000.; return mix(led(0, s, q), led(1 + k / 30, s, q), float(k % 30) / 29.); }
  vec3 p = (uHead * vec4(q, 1.)).xyz; if (k > 60) { vec3 d = uSway * u * u, n = normalize(p - uMid); p += d - n * min(dot(d, n), 0.); } return p; }
float dn(vec3 p) { return textureLod(uD, p, 0.).r * uK.z; }
`,
  MOVE = `
#ifdef FACE
int hs = uFace.x + gl_InstanceID / uFace.y, hk = gl_InstanceID % uFace.y * 6 + int(position.y);
#else
int hs = gl_InstanceID, hk = int(position.y);
#endif
int hl = int(uK.x) - 1; vec4 ha = texelFetch(uS, ivec2(hs % ${W}, hs / ${W}), 0), h1 = pt(hs, hk); float hu = position.y / float(hl), hw = fract(h1.w); int k0 = 0, k1 = hl;
#ifdef FACE
k0 = hk - int(position.y); k1 = k0 + 5; hu = position.y / 5.;
#endif
vec3 hp = bend(h1, ha.a, hu), hq = bend(pt(hs, max(hk - 1, k0)), ha.a, hu), hr = bend(pt(hs, min(hk + 1, k1)), ha.a, hu), ht = normalize(hr - hq + 1e-7); mat3 vm = mat3(viewMatrix); vec3 hv = (viewMatrix * vec4(hp, 1.)).xyz, tv = vm * ht;
bool ort = projectionMatrix[3][3] == 1.; vec3 side = cross(tv, ort ? vec3(0., 0., 1.) : -normalize(hv)); side = normalize(side + vec3(1e-6)); float dot1 = 2. / (projectionMatrix[1][1] * uView.y) * (ort ? 1. : -hv.z), wd = ha.r * uK.w * uView.x * (hu > .7 ? mix(1., .35, (hu - .7) / .3) : 1.), wr = max(wd, dot1 * uK.y), hk0 = fract(float(hs) * .61803399 + .13), hfin = clamp(wd / dot1, 0., 1.), hcov = clamp(1.5 * pow(wd / wr, ha.a > .235 && ha.a < .511 ? .82 : .68), 0., 1.); 
/* a hair on a face is a fifth of a dot wide. It is drawn a dot wide and as much fainter, and what lies over each other adds up: dark where they stand close, a breath of it where they are few. Drawn solid in a paler colour ten of them were no darker than one, a flat brown patch ("the facial hair system needs work") */
#ifdef FACE
vU = min(wd / wr * uShare, .92);
#else
vU = 1.; wr *= 1. - smoothstep(hcov - .12, hcov + .001, hk0 * .999 * step(hcov, .999));
#endif
`;
const F = `
varying vec3 vT; varying vec4 vH; varying vec3 vK; varying float vU; uniform vec4 uL; uniform vec3 uC, uAf; vec3 hT; vec3 hC; float hI, hO, hN;
float hG(float b, float t) { return exp(-.5 * t * t / (b * b)) / (2.5066 * b); }
float hF(float c) { return .0465 + .9535 * pow(1. - c, 5.); }
vec3 hairBy(vec3 L, vec3 E, vec3 N) {
  float sL = clamp(dot(hT, L), -1., 1.), sV = clamp(dot(hT, E), -1., 1.), cD = max(cos(.5 * abs(asin(sV) - asin(sL))), .05), VoL = dot(E, L); vec3 Lp = L - sL * hT, Vp = E - sV * hT;
  float cP = dot(Lp, Vp) * inversesqrt(dot(Lp, Lp) * dot(Vp, Vp) + 1e-4), cH = sqrt(clamp(.5 + .5 * cP, 0., 1.)), j = (hI - .5) * .10, b0 = uL.x * uL.x * (.8 + .4 * hI), n = hN, open = exp(-n * uL.w), b1 = b0 + .05 * min(n, 6.); vec3 S = vec3(0.), R = vec3(0.);
  float sa = -.0698, sh = 2. * sa * (.9976 * cH * sqrt(max(1. - sV * sV, 0.)) + sa * sV); R += uL.y * hG(b1 * 1.414 * max(cH, .25), sL + sV - sh + j) * .25 * cH * hF(sqrt(clamp(.5 + .5 * VoL, 0., 1.)));
  { float n1 = 1.19 / cD + .36 * cD, a = 1. / n1, h = cH * (1. + a * (.6 - .8 * cP)), f = hF(cD * sqrt(clamp(1. - h * h, 0., 1.))); R += uL.z * hG(b1 * .5 + .04, sL + sV - .035 + j) * exp(-3.65 * cP - 3.98) * (1. - f) * (1. - f) * pow(hC, vec3(.5 * sqrt(max(1. - h * h * a * a, 0.)) / cD)); }
  { float f = hF(cD * .5); R += uL.y * 1.5 * hG(b1 * 2., sL + sV - .14 + j) * exp(17. * cP - 16.78) * (1. - f) * (1. - f) * f * pow(hC, vec3(.8 / cD)); }
  vec3 through = pow(uAf, vec3(n)), K = normalize(mix(normalize(E - hT * sV + 1e-4), N, .4)); float cT = sqrt(max(1. - sL * sL, 0.)), wrap = clamp((dot(K, L) + .6) / 2.56, 0., 1.);
  S = R * open + hC * RECIPROCAL_PI * cT * (.35 + .65 * wrap * 1.6) * through; return max(S, 0.); }
void RE_Direct_Hair(const in IncidentLight d, const in vec3 P, const in vec3 N, const in vec3 E, const in vec3 cc, const in PhysicalMaterial m, inout ReflectedLight o) { o.directDiffuse += d.color * hairBy(d.direction, E, N); }
void RE_IndirectDiffuse_Hair(const in vec3 I, const in vec3 P, const in vec3 N, const in vec3 E, const in vec3 cc, const in PhysicalMaterial m, inout ReflectedLight o) { float s = dot(hT, E); vec3 c = pow(hC, vec3(1. + .35 * (1. - hO))); o.indirectDiffuse += I * (.22 + .78 * hO) * (RECIPROCAL_PI * c * (1.05 + .3 * hI) + .008 * (1. - s * s) * hO); }
void RE_IndirectSpecular_Hair(const in vec3 rad, const in vec3 I, const in vec3 cr, const in vec3 P, const in vec3 N, const in vec3 E, const in vec3 cc, const in PhysicalMaterial m, inout ReflectedLight o) { o.indirectSpecular += rad * .03 * hO * hO; }
#undef RE_Direct
#define RE_Direct RE_Direct_Hair
#undef RE_IndirectDiffuse
#define RE_IndirectDiffuse RE_IndirectDiffuse_Hair
#undef RE_IndirectSpecular
#define RE_IndirectSpecular RE_IndirectSpecular_Hair
`;

/** the hair in a file. sun: the light with the shadow. q: how many of the strands (the fewer, the wider). look: rough, shine, through, how fast shade comes, af: what is left of light after one more hair */
export class Strands {
  constructor(buf, { sun = null, q = 1, rough = .36, shine = 1, through = 1, shade = .55, af = [.92, .895, .87], colour = null } = {}) {
    const d = new DataView(buf); if (d.getUint32(0) !== 0x52464841) throw new Error('not a hair file'); const l = d.getUint32(4, true), h = this.h = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, l))), { n, m } = h, T = n * m, hgt = Math.ceil(T / W); let o = 8 + l;
    const pos = new Uint16Array(buf.slice(o, o += T * 6)), ao = new Uint8Array(buf, o, T); o += T; const at = new Uint8Array(buf.slice(o, o += n * 4)); const [gx, gy, gz] = h.grid, vol = new Uint8Array(buf, o, gx * gy * gz), rear = h.back ? new Uint8Array(buf, o + gx * gy * gz, h.back.grid[0] * h.back.grid[1]) : null, f = new Float32Array(W * hgt * 4);
    for (let i = 0; i < T; i++) { f[i * 4] = pos[i * 3] / 65535; f[i * 4 + 1] = pos[i * 3 + 1] / 65535; f[i * 4 + 2] = pos[i * 3 + 2] / 65535; f[i * 4 + 3] = ao[i] / 256; } this.rear = rear; const guide = this.guides(f, at);
    const P = new THREE.DataTexture(f, W, hgt, THREE.RGBAFormat, THREE.FloatType), sh = Math.ceil(n / W), sd = new Uint8Array(W * sh * 4); sd.set(at); const S = new THREE.DataTexture(sd, W, sh), D = new THREE.Data3DTexture(vol, gx, gy, gz); D.format = THREE.RedFormat; D.minFilter = D.magFilter = THREE.LinearFilter; D.unpackAlignment = 1; P.needsUpdate = S.needsUpdate = D.needsUpdate = true;
    const g = new THREE.InstancedBufferGeometry(), v = [], ix = []; for (let k = 0; k < m; k++) v.push(-1, k, 0, 1, k, 0); this.part = [0, 1, 2, 3].map(e => { const from = ix.length; for (let k = 0; e && k < m - 1; k += e) { const a = k * 2, b = Math.min(m - 1, k + e) * 2; ix.push(a, a + 1, b + 1, a, b + 1, b); } return [from, ix.length - from]; }); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(v.length), 3)); g.setIndex(ix); this.n = n; this.sun = sun;
    const u = this.u = { uP: { value: P }, uS: { value: S }, uD: { value: D }, uK: { value: new THREE.Vector4(m, 1, h.most, h.wide) }, uLo: { value: new THREE.Vector3(...h.lo) }, uHi: { value: new THREE.Vector3(...h.hi) }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uHead: { value: new THREE.Matrix4() }, uG: { value: guide }, uSway: { value: new THREE.Vector3() }, uMid: { value: new THREE.Vector3() }, uView: { value: new THREE.Vector2(1, 800) }, uShare: { value: 1 }, uFace: { value: new THREE.Vector2(n - (h.face || 0), m / 6 | 0) },
      uL: { value: new THREE.Vector4(rough, shine, through, shade) }, uC: { value: new THREE.Color(...(colour || h.colour)) }, uAf: { value: new THREE.Vector3(...af) } };
    const make = face => { const mat = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 1, ...(face ? { transparent: true, depthWrite: false, defines: { STANDARD: '', FACE: '' } } : {}) }); mat.onBeforeCompile = s => { Object.assign(s.uniforms, u);
      s.vertexShader = V + s.vertexShader.replace('#include <beginnormal_vertex>', '\n' + MOVE + `
vec3 g0 = h1.xyz, gs = uHi - uLo, ge = .006 / gs; float d0 = dn(g0); vec3 gr = vec3(dn(g0 + vec3(ge.x, 0., 0.)) - dn(g0 - vec3(ge.x, 0., 0.)), dn(g0 + vec3(0., ge.y, 0.)) - dn(g0 - vec3(0., ge.y, 0.)), dn(g0 + vec3(0., 0., ge.z)) - dn(g0 - vec3(0., 0., ge.z))); vec4 hqt = vec4(0., 0., 0., 1.); bool tl = ha.a > .511; if (tl) hqt = texelFetch(uG, ivec2(int(floor(h1.w) / 1000. + .5), 2), 0); vec3 objectNormal = normalize((tl ? rot(hqt, -gr) : mat3(uHead) * (-gr)) / uK.z * 8. + (hp - cameraPosition) * -.05 + 1e-5);
vec3 sl = (tl ? rot(vec4(-hqt.xyz, hqt.w), uSun) : transpose(mat3(uHead)) * uSun) / gs; float cn = 0., st = .0015; for (int i = 0; i < 9; i++) { float s0 = st; st *= 1.45; cn += dn(g0 + sl * (s0 + st) * .5) * (st - s0); }
vT = tv; vH = vec4(hw, 0., cn, 1.); float hown = mix(.95, 1., smoothstep(.05, .6, hfin)); vK = vec3((ha.g * 2. - 1.) * hown, hu, .5 + (ha.b - .5) * hown); vH.z = mix(.8 + .35 * cn, cn, smoothstep(.05, .6, hfin)); vH.x = mix(.12 + .4 * hw, hw, smoothstep(.05, .6, hfin));`).replace('#include <begin_vertex>', 'vec3 transformed = hp + transpose(vm) * side * position.x * wr * .5;')
        .replace('#include <shadowmap_vertex>', '#if NUM_DIR_LIGHT_SHADOWS > 0\nworldPosition.xyz += uSun * .05;\n#endif\n#include <shadowmap_vertex>');
      s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + F)
        .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
hT = normalize(vT); hI = vK.z; hO = vH.x; hN = vH.z; float tone = vK.x; hC = clamp(uC * exp(tone * 1.1) * mix(vec3(.72), vec3(1.12, 1.07, 1.02), smoothstep(0., .8, vK.y)), 0., 1.); hC = mix(hC, hC * vec3(1.10, 1., .88), clamp(tone * 1.5 + .2, 0., 1.));`)
        .replace('#include <color_fragment>', '#include <color_fragment>\n#ifdef FACE\ndiffuseColor.a *= vU;\n#endif')
        .replace('#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = normalize(vNormal), nonPerturbedNormal = normal;'); }; mat.customProgramCacheKey = () => face ? 'strands face' : 'strands'; return mat; }, mat = make(false);
    const dm = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide, depthPacking: THREE.RGBADepthPacking }); dm.onBeforeCompile = s => { Object.assign(s.uniforms, u, { uView: this.uShadow }); s.vertexShader = V + s.vertexShader.replace('#include <begin_vertex>', MOVE + 'vec3 transformed = hp + transpose(vm) * side * position.x * wr * .5;'); };
    this.uShadow = { value: new THREE.Vector2(1, 2048) }; const o3 = this.mesh = new THREE.Mesh(g, mat); o3.customDepthMaterial = dm; o3.frustumCulled = false; o3.castShadow = o3.receiveShadow = true; o3.matrixAutoUpdate = false; this.head = n - (h.face || 0);
    /* beard and brows (hair.py, short): six points each, many in one strand, at the end of the file */
    this.materials = [mat]; if (h.face) { const b = new THREE.InstancedBufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(v.slice(0, 36), 3)); b.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(36), 3)); b.setIndex(ix.slice(0, 30)); const f3 = this.face = new THREE.Mesh(b, make(true)); f3.frustumCulled = false; f3.receiveShadow = true; f3.matrixAutoUpdate = false; f3.matrixWorldAutoUpdate = false; o3.add(f3); this.materials.push(f3.material); }
    this.many(q);
  }
  /** q: how many of the strands. each: only every second or third point of them, for far off */
  many(q, each = 1) { if (this.face) { const k = [1, .5, .25][each - 1]; this.u.uShare.value = 1 / k; this.face.geometry.instanceCount = Math.round(this.h.face * (this.h.m / 6) * k); } this.mesh.geometry.setDrawRange(...this.part[each]); this.mesh.geometry.instanceCount = Math.max(1, Math.round(this.head * q)); this.u.uView.value.x = this.uShadow.value.x = q ** -.7; }
  /** which guide a strand of the tail goes with, and where along it each of its points lies */
  guides(f, at) {
    const { n, m, lo, hi, line, girth: wide, back } = this.h; if (!line) { const t = new THREE.DataTexture(new Float32Array(4), 1, 1, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; }
    if (back) back.v = this.rear; const N = line.length, s = this.sway = new Sway({ line, wide, body: back || null, heights: back ? back.heights : [], arms: back?.arms || [] }); const p = [0, 0, 0];
    for (let i = 0; i < n; i++) { if (at[i * 4 + 3] < 200) continue; let mx = 0, mz = 0; for (let k = 0; k < m; k++) { const o = (i * m + k) * 4; for (let c = 0; c < 3; c++) p[c] = lo[c] + f[o + c] * (hi[c] - lo[c]); let best = 1e9, at_ = 0; for (let j = 0; j < N - 1; j++) { const a = line[j], b = line[j + 1], dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], q = Math.min(1, Math.max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy + (p[2] - a[2]) * dz) / (dx * dx + dy * dy + dz * dz))), d = (p[0] - a[0] - dx * q) ** 2 + (p[1] - a[1] - dy * q) ** 2 + (p[2] - a[2] - dz * q) ** 2; if (d < best) { best = d; at_ = j + q; if (k > m * .3 && k < m * .8) p[3] = [p[0] - a[0] - dx * q, p[2] - a[2] - dz * q, wide[j]]; } }
        if (k > m * .3 && k < m * .8) { mx += p[3][0] / p[3][2]; mz += p[3][1] / p[3][2]; } f[o + 3] += Math.min(Math.round(at_ * 1000), (N - 1) * 1000 - 1); }
      const c = m * .5, x = mx / c, z = mz / c, g = Math.abs(x) * .7 > Math.abs(z) ? (x > 0 ? 0 : 2) : (z < 0 ? 1 : 3), w = Math.min(1, Math.hypot(x, z * 1.3) * .8); at[i * 4 + 3] = 132 + g * 30 + Math.round(w * 29); }
    this.gd = new Float32Array(N * s.G * 3 * 4); const t = this.gt = new THREE.DataTexture(this.gd, N, s.G * 3, THREE.RGBAFormat, THREE.FloatType); for (let g = 0; g < s.G; g++) for (let i = 0; i < N; i++) for (let c = 0; c < 3; c++) this.gd[(g * 3 * N + i) * 4 + c] = s.rest[(g * N + i) * 3 + c]; t.needsUpdate = true; return t;
  }
  /** binds it to a loaded figure that still stands as it was made */
  wear(root) { root.updateMatrixWorld(true); const h = this.h; this.b = [h.head, h.tail, ...(h.back ? h.back.bones : []), ...(h.back?.arms || []).map(a => a.bone)].map(n => { const b = root.getObjectByName(n) || root.getObjectByName(n.replaceAll('.', '')); return { b, i: b.matrixWorld.clone().invert(), m: new THREE.Matrix4() }; }); this.lag = this.rearBones = this.armBones = null; return this; }
  /** once a picture, after the bones have moved. height: how many dots high the picture is; dt: seconds since the last one (0: it stands still); wind: metres a second */
  before(height, dt = 0, wind = null) {
    const u = this.u, b = this.b; for (const x of b) x.m.multiplyMatrices(x.b.matrixWorld, x.i); const H = b[0].m; u.uHead.value.copy(H); u.uView.value.y = height; const c = u.uMid.value.set(...this.h.centre).applyMatrix4(H);
    if (this.sway) { const s = this.sway, N = s.N, d = this.gd; if (wind) s.wind = wind; s.step(dt, H.elements, b[1].m.elements, this.rearBones ||= b.length > 2 ? b.slice(2, 2 + this.h.back.bones.length).map(x => x.m.elements) : null, this.armBones ||= b.length > 2 ? b.slice(2 + this.h.back.bones.length).map(x => x.m.elements) : null); for (let g = 0; g < s.G; g++) for (let i = 0; i < N; i++) { const k = g * N + i, p = ((g * 3 + 1) * N + i) * 4, q = ((g * 3 + 2) * N + i) * 4; d[p] = s.x[k * 3]; d[p + 1] = s.x[k * 3 + 1]; d[p + 2] = s.x[k * 3 + 2]; for (let j = 0; j < 4; j++) d[q + j] = s.q[k * 4 + j]; } this.gt.needsUpdate = true; }
    /* the locks beside her face hang on a soft spring: they come a little late */
    const L = this.lag ||= { p: c.clone(), v: new THREE.Vector3(), t: new THREE.Vector3() }; if (L.p.distanceTo(c) > 1 || dt > .5) { L.p.copy(c); L.v.set(0, 0, 0); } const n = Math.max(1, Math.ceil(dt * 120)), e = dt / n, was = L.t.copy(L.was ||= c.clone()); for (let i = 1; i <= n && dt > 0; i++) { const f = i / n; for (const a of ['x', 'y', 'z']) { const goal = was[a] + (c[a] - was[a]) * f, sp = (c[a] - was[a]) / dt; L.v[a] += ((goal - L.p[a]) * 170 - (L.v[a] - sp * .93) * 9 + (wind ? wind[a === 'x' ? 0 : a === 'y' ? 1 : 2] * 3 : 0)) * e; L.p[a] += L.v[a] * e; } } L.was.copy(c); u.uSway.value.copy(L.p).sub(c).clampLength(0, .035);
    if (this.sun) { u.uSun.value.setFromMatrixPosition(this.sun.matrixWorld); u.uSun.value.sub(new THREE.Vector3().setFromMatrixPosition(this.sun.target.matrixWorld)).normalize(); this.uShadow.value.y = this.sun.shadow.mapSize.y; } }
}
