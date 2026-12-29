// The new skin (docs/skin.md): a test beside js/view/skin.js, chosen in the settings. What it does that the old one does not:
// - light goes into skin and comes out again further on, red the furthest. How that looks for every angle and every roundness is worked out once, from measured skin (six bell curves, d'Eon and Luebke 2007), and looked up (Penner 2011; Ghost of Tsushima does it so too);
// - edges of cast shadow are red for the same reason; ears, nostrils and fingers let light through;
// - shine is two shines, a broad dull one and a narrow oily one, and pores swallow it;
// - pores and lines are heights. Each colour sees them as clearly as it is scattered: blue sharp, red hardly;
// - folds are darkened by what they see of the sky, and that dark is warm.
import { THREE } from './kit.js'; const { ShaderChunk: C } = THREE;
const BELLS = [[.0064, .233, .455, .649], [.0484, .100, .336, .344], [.187, .118, .198, 0], [.567, .113, .007, .007], [1.99, .358, .004, 0], [7.41, .078, 0, 0]] /* how far (mm, squared) and how much red, green, blue */, W = 128, H = 48, ROUND = .26 /* 1/mm: what 1 means in the picture of roundness, tools/characters/skins.py */, LOW = -130e-6, HIGH = 50e-6, THICK = 24 /* mm */;
let table = null, net = null;
/** across: the angle to the light (cosine, -1 to 1); up: how round (root of it). Light on a ring of that size, spread along it as skin spreads it */
export function lookup() {
  if (table) return table; const o = new Uint16Array(W * H * 4), f16 = THREE.DataUtils.toHalfFloat, n = 160;
  for (let y = 0; y < H; y++) { const k = Math.max(1e-4, ((y + .5) / H) ** 2 * ROUND), r = 1 / k, reach = Math.min(Math.PI, 9 / r), w = [], t = [0, 0, 0]; for (let i = 0; i <= n; i++) { const a = -reach + 2 * reach * i / n, d = (r * a) ** 2 /* along the skin; a line of light, so each bell keeps its shape */, q = [0, 0, 0]; for (const [v, ...c] of BELLS) { const g = Math.exp(-d / (2 * v)) / Math.sqrt(2 * Math.PI * v); for (let e = 0; e < 3; e++) q[e] += c[e] * g; } w.push([a, q]); for (let e = 0; e < 3; e++) t[e] += q[e]; }
    for (let x = 0; x < W; x++) { const th = Math.acos(Math.max(-1, Math.min(1, (x + .5) / W * 2 - 1))), s = [0, 0, 0]; for (const [a, q] of w) { const l = Math.max(0, Math.cos(th + a)); for (let e = 0; e < 3; e++) s[e] += q[e] * l; } for (let e = 0; e < 3; e++) o[(y * W + x) * 4 + e] = f16(s[e] / t[e]); o[(y * W + x) * 4 + 3] = f16(1); } }
  table = new THREE.DataTexture(o, W, H, THREE.RGBAFormat, THREE.HalfFloatType); table.minFilter = table.magFilter = THREE.LinearFilter; table.needsUpdate = true; return table;
}
/** the finest net of lines, finer than any picture of a whole face can hold: a tile that repeats, eight millimetres wide */
function fine() {
  if (net) return net; const S = 256, G = 20, r = (a => () => (a = (a * 16807) % 2147483647) / 2147483647)(77), p = Array.from({ length: G * G }, (_, i) => [(i % G + r()) / G, (Math.floor(i / G) + r()) / G]), o = new Uint8Array(S * S * 4);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const u = (x + .5) / S, v = (y + .5) / S, gx = Math.floor(u * G), gy = Math.floor(v * G); let a = 9, b = 9; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const q = p[(gy + j + G) % G * G + (gx + i + G) % G], dx = q[0] + Math.floor((gx + i) / G) - u, dy = q[1] + Math.floor((gy + j) / G) - v, d = Math.hypot(dx, dy) * G; if (d < a) { b = a; a = d; } else if (d < b) b = d; } o.fill(Math.round(255 * (1 - Math.exp(-(((b - a) / .22) ** 2)) * .85 - .12 * Math.min(1, a))), (y * S + x) * 4, (y * S + x) * 4 + 4); }
  net = new THREE.DataTexture(o, S, S); net.wrapS = net.wrapT = THREE.RepeatWrapping; net.minFilter = THREE.LinearMipmapLinearFilter; net.magFilter = THREE.LinearFilter; net.generateMipmaps = true; net.anisotropy = 4; net.needsUpdate = true; return net;
}
const HEAD = `
uniform sampler2D skH, skF, skT, skL, skM; uniform vec4 skB; uniform vec2 skD; varying vec2 vSk;
vec3 skN, skNs, skForm, skOpen, skDim; float skThin, skPit, skPush;
vec2 skAt(vec2 p){ return (p - skB.xy) / (skB.zw - skB.xy); }
float skHi(vec2 p){ return texture2D(skH, p).r * ${(HIGH - LOW).toExponential(3)}; }
/* a height in metres, as a turn of the way the skin looks */
vec3 skTurn(vec3 n, vec3 p, vec2 q, vec2 g){ vec3 dx = dFdx(p), dy = dFdy(p); vec2 qx = dFdx(q), qy = dFdy(q); vec3 a = cross(dy, n), b = cross(n, dx); float d = dot(dx, a); return (dot(g, qx) * a + dot(g, qy) * b) / (abs(d) < 1e-14 ? 1e-14 : d); }
`;
const swap = (s, a, b) => { if (!s.includes(a)) throw new Error('three.js lights skin in another way now: look at js/view/skin2.js (' + a.slice(0, 60) + ')'); return s.replace(a, b); };
const pars = swap(swap(swap(C.lights_physical_pars_fragment,
  'reflectedLight.directSpecular += irradiance * BRDF_GGX_Multiscatter( directLight.direction, geometryViewDir, geometryNormal, material );', `PhysicalMaterial wide = material, oil = material; wide.roughness = min(1., material.roughness * 1.22); oil.roughness = max(.22, material.roughness * .66);
	reflectedLight.directSpecular += irradiance * (.80 * BRDF_GGX(directLight.direction, geometryViewDir, geometryNormal, wide) + .20 * BRDF_GGX(directLight.direction, geometryViewDir, geometryNormal, oil)) * skPit;`),
  'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseContribution );', `{ vec3 l_ = directLight.direction; float s_ = dot(skNs, l_); vec3 sm = texture2D(skL, vec2(s_ * .5 + .5, sqrt(skForm.z))).rgb;
	/* what the pores add to it, less and less from blue to red */ float r_ = saturate(dot(normalize(mix(skNs, geometryNormal, .22)), l_)) - saturate(s_), g_ = saturate(dot(normalize(mix(skNs, geometryNormal, .60)), l_)) - saturate(s_), b_ = dotNL - saturate(s_); vec3 lit = max(vec3(0.), sm + vec3(r_, g_, b_)) * directLight.color;
	/* and what comes through from behind, where it is thin */ float t2 = -skThin * skThin; vec3 thru = .100 * exp(t2 / .0484) * vec3(1., 3.36, 3.44) + .118 * exp(t2 / .187) * vec3(1., 1.68, 0.) + vec3(.113, .007, .007) * exp(t2 / .567) + vec3(.358, .004, 0.) * exp(t2 / 1.99) + vec3(.078, 0., 0.) * exp(t2 / 7.41);
	lit += thru * saturate(.3 - s_) * directLight.color; reflectedLight.directDiffuse += lit * BRDF_Lambert(material.diffuseContribution); }`),
  'vec3 diffuse = irradiance * BRDF_Lambert( material.diffuseContribution );', 'vec3 diffuse = irradiance * skOpen * BRDF_Lambert( material.diffuseContribution );');
/* what lets light through (an ear) stands in its own shadow, in dots: for such places turned away from the light it is looked up two centimetres nearer to it */
/* a shadow that ends, ends in blue first and in red last */
const begin = C.lights_fragment_begin.replace(/directLight\.color \*= (\( directLight\.visible && receiveShadow \) \? getShadow\([^;]*\) : 1\.0);/g, (_, g) => ('skPush = 0.; if (skThin < 7.) { vec3 l_ = directLight.direction; skPush = mix(.00009, .00022, smoothstep(.3, -.12, dot(skNs, l_))); } skDim = vec3($1); directLight.color *= pow(skDim, vec3(.55, .92, 1.));').replace('$1', g.replace(/(v(?:Directional|Spot)?ShadowCoord\[ ?i ?\])/, '($1 - vec4(0., 0., skPush, 0.))'))); if (!begin.includes('skPush, 0.')) throw new Error('skin2.js: the shadow of thin places'); if (begin === C.lights_fragment_begin) throw new Error('three.js asks for shadow in another way now: look at js/view/skin2.js');
const normals = `
vec2 skP = skAt(vSk); vec3 skV = -vViewPosition; skN = normal; { ivec2 z_ = textureSize(skH, 0); vec2 e_ = 1. / vec2(z_); vec2 g_ = vec2(skHi(skP + vec2(e_.x, 0.)) - skHi(skP - vec2(e_.x, 0.)), skHi(skP + vec2(0., e_.y)) - skHi(skP - vec2(0., e_.y))) / (2. * e_);
	vec2 mm = skP * skD / .008; /* the tile is eight millimetres wide */ vec2 f_ = vec2(texture2D(skM, mm + vec2(.004, 0.)).r - texture2D(skM, mm - vec2(.004, 0.)).r, texture2D(skM, mm + vec2(0., .004)).r - texture2D(skM, mm - vec2(0., .004)).r) / .008 * skD / .008 * 7e-6;
	float edge = saturate(dot(normal, normalize(vViewPosition))); /* seen from the side a pore hides itself */ normal = normalize(normal - skTurn(normal, skV, skP, (g_ + f_) * smoothstep(.0, .45, edge))); skNs = normalize(mix(skN, normal, .12)); }`;
/** makes a MeshStandardMaterial into skin. p: { c, h, f, t } the four pictures, box: which part of the old picture they are, per: how many metres they are wide and high */
export function skin2(m, p, box, per) {
  m.side = THREE.FrontSide; m.normalMap = m.roughnessMap = m.metalnessMap = null; m.metalness = 0; m.map = p.c; p.c.repeat.set(1 / (box[2] - box[0]), 1 / (box[3] - box[1])); p.c.offset.set(-box[0] * p.c.repeat.x, -box[1] * p.c.repeat.y);
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { skH: { value: p.h }, skF: { value: p.f }, skT: { value: p.t }, skL: { value: lookup() }, skM: { value: fine() }, ...(p.w ? { skW: { value: p.w } } : {}), skB: { value: new THREE.Vector4(...box) }, skD: { value: new THREE.Vector2(...per) } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vSk;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvSk = uv;');
    let f = s.fragmentShader; if (p.w) f = 'uniform sampler2D skW;\n' + f.replace('#include <map_fragment>', '#include <map_fragment>\n{ vec2 o_ = abs(vMapUv - .5) - .5; diffuseColor.rgb = mix(diffuseColor.rgb, diffuse * texture2D(skW, vSk).rgb, smoothstep(-.02, -.004, max(o_.x, o_.y))); }'); f = f.replace('#include <lights_physical_pars_fragment>', HEAD + pars).replace('#include <normal_fragment_maps>', normals)
      .replace('#include <roughnessmap_fragment>', `vec2 skQ = skAt(vSk); skForm = texture2D(skF, skQ).rgb;
#ifdef LIDS
/* a closed lid is no fold any more: it lies in the light, smooth over the ball */ skForm = mix(skForm, vec3(.86, .92, .42), vLi * .9); diffuseColor.rgb = mix(diffuseColor.rgb, pow(diffuseColor.rgb, vec3(1., .86, .84)), vLi);
#endif
 skThin = texture2D(skT, skQ).r * ${THICK.toFixed(1)}; float skh = texture2D(skH, skQ).r - ${(-LOW / (HIGH - LOW)).toFixed(4)}; skPit = saturate(1. + skh * 2.6) * mix(.35, 1., skForm.x); skOpen = pow(vec3(skForm.x), vec3(.78, .95, 1.05));\nfloat roughnessFactor = clamp(roughness * skForm.y - skh * .25, .2, 1.);`)
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.specularColor = vec3(.028); material.specularColorBlended = vec3(.028);').replace('#include <lights_fragment_begin>', begin)
      /* the sky shines on skin too, also in the shade: without it a face under trees is made of clay */.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
#if NUM_HEMI_LIGHTS > 0
{ vec3 rv_ = reflect(-geometryViewDir, geometryNormal), sky_ = vec3(0.); for (int i = 0; i < NUM_HEMI_LIGHTS; i++) { float up_ = dot(rv_, hemisphereLights[i].direction); sky_ += mix(hemisphereLights[i].groundColor, hemisphereLights[i].skyColor, smoothstep(-.35, .75, up_)) * (.35 + 1.1 * smoothstep(.1, .95, up_)); }
	reflectedLight.indirectSpecular += sky_ * RECIPROCAL_PI * EnvironmentBRDF(geometryNormal, geometryViewDir, vec3(.028), 1., material.roughness * .85) * skPit * skForm.x * 3.2 * smoothstep(.02, .15, dot(diffuseColor.rgb, vec3(.33))); }
#endif`);
    s.fragmentShader = f; };
  m.customProgramCacheKey = () => 'skin2' + !!p.w; m.needsUpdate = true; return m;
}
