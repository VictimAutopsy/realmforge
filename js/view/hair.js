// How light runs along hair. A strand is a thin glass thread with colour in it: light glances off its outside (white, a little towards the root), goes in, is thrown back from the far side
// (coloured, a little towards the tip), and shines through when the sun is behind. After Marschner's measurements, in the short form Brian Karis published for games in 2016.
// The picture comes from tools/characters/hair.py: green says which hair it is, blue which way it runs; `_hair` at every point is the way of the strip, as long as the place is open to the sky (0 to 1)
import * as THREE from 'three';
const V = `attribute vec3 _hair; varying vec3 vHairT; varying float vHairO;\n`, F = `
varying vec3 vHairT; varying float vHairO; uniform vec4 uHair; vec3 hT; vec3 hC; float hI; float hO;
float hG(float b, float t) { return exp(-.5 * t * t / (b * b)) / (2.5066 * b); }
float hF(float c) { return .0465 + .9535 * pow(1. - c, 5.); }
vec3 hairBy(vec3 L, vec3 W, vec3 N, float open) {
  float sL = clamp(dot(hT, L), -1., 1.), sV = clamp(dot(hT, W), -1., 1.), cD = max(cos(.5 * abs(asin(sV) - asin(sL))), .05), VoL = dot(W, L); vec3 Lp = L - sL * hT, Vp = W - sV * hT;
  float cP = dot(Lp, Vp) * inversesqrt(dot(Lp, Lp) * dot(Vp, Vp) + 1e-4), cH = sqrt(clamp(.5 + .5 * cP, 0., 1.)), r = uHair.x * (.75 + .5 * hI), j = (hI - .5) * .09, b0 = r * r, nl = dot(N, L), lit = smoothstep(-.25, .35, nl); vec3 S = vec3(0.);
  { float sa = sin(-.07), ca = cos(-.07), sh = 2. * sa * (ca * cH * sqrt(max(1. - sV * sV, 0.)) + sa * sV); S += uHair.y * hG(b0 * 1.414 * max(cH, .2), sL + sV - sh + j) * .25 * cH * hF(sqrt(clamp(.5 + .5 * VoL, 0., 1.))) * lit; }
  { float n1 = 1.19 / cD + .36 * cD, a = 1. / n1, h = cH * (1. + a * (.6 - .8 * cP)), f = hF(cD * sqrt(clamp(1. - h * h, 0., 1.))); S += uHair.z * hG(b0 * .5, sL + sV - .035 + j) * exp(-3.65 * cP - 3.98) * (1. - f) * (1. - f) * pow(hC, vec3(.5 * sqrt(max(1. - h * h * a * a, 0.)) / cD)) * open; }
  { float f = hF(cD * .5); S += uHair.y * hG(b0 * 2., sL + sV - .14 + j) * exp(17. * cP - 16.78) * (1. - f) * (1. - f) * f * pow(hC, vec3(.8 / cD)) * lit; }
  vec3 K = normalize(mix(normalize(W - hT * sV + 1e-4), N, .65)); float wrap = clamp((dot(K, L) + .45) / 2.1025, 0., 1.); S += hC * wrap * RECIPROCAL_PI * uHair.w; return max(S, 0.); }
void RE_Direct_Hair(const in IncidentLight d, const in vec3 P, const in vec3 N, const in vec3 W, const in vec3 cc, const in PhysicalMaterial m, inout ReflectedLight o) { o.directDiffuse += d.color * hairBy(d.direction, W, N, hO) * mix(.35, 1., hO); }
void RE_IndirectDiffuse_Hair(const in vec3 E, const in vec3 P, const in vec3 N, const in vec3 W, const in vec3 cc, const in PhysicalMaterial m, inout ReflectedLight o) { float s = dot(hT, W); o.indirectDiffuse += E * RECIPROCAL_PI * hC * hO * (1. + .55 * sqrt(max(1. - s * s, 0.)) * (hI - .3)) + E * .0045 * hO * hO; }
void RE_IndirectSpecular_Hair(const in vec3 rad, const in vec3 E, const in vec3 cr, const in vec3 P, const in vec3 N, const in vec3 W, const in vec3 cc, const in PhysicalMaterial m, inout ReflectedLight o) { o.indirectDiffuse += E * RECIPROCAL_PI * hC * hO; o.indirectSpecular += rad * .03 * hO * hO; }
#undef RE_Direct
#define RE_Direct RE_Direct_Hair
#undef RE_IndirectDiffuse
#define RE_IndirectDiffuse RE_IndirectDiffuse_Hair
#undef RE_IndirectSpecular
#define RE_IndirectSpecular RE_IndirectSpecular_Hair
`;
/** makes a loaded material into hair. smooth: the picture is drawn with several samples a dot, so the edge of a strand can be soft. rough, shine, through, soft: for trying things out */
export function hair(m, { smooth = true, rough = .38, shine = .42, through = 1.2, soft = 1 } = {}) {
  m.transparent = false; m.depthWrite = true; m.alphaTest = .42; m.alphaToCoverage = smooth; m.side = THREE.DoubleSide; m.shadowSide = THREE.DoubleSide; if (m.map) m.map.anisotropy = 8; const u = m.userData.hair = { value: new THREE.Vector4(rough, shine, through, soft) };
  m.onBeforeCompile = s => {
    s.uniforms.uHair = u; s.vertexShader = V + s.vertexShader.replace('#include <skinnormal_vertex>', `#include <skinnormal_vertex>\nvec3 hw = _hair; vHairO = length(_hair);\n#ifdef USE_SKINNING\nhw = (skinMatrix * vec4(hw, 0.)).xyz;\n#endif\nvHairT = normalMatrix * hw;`);
    s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + F)
      // further off the picture is smaller and thin hair would be gone: what is there counts for more there
      .replace('#include <alphatest_fragment>', `{ vec2 q = vMapUv * vec2(textureSize(map, 0)), a = dFdx(q), b = dFdy(q); float lod = max(0., .5 * log2(max(dot(a, a), dot(b, b)))); diffuseColor.a *= 1. + .32 * lod; }
#ifdef ALPHA_TO_COVERAGE
diffuseColor.a = clamp((diffuseColor.a - alphaTest) / max(fwidth(diffuseColor.a), 1e-3) + .5, 0., 1.); if (diffuseColor.a <= .01) discard;
#else
if (diffuseColor.a < alphaTest) discard;
#endif`)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
{ vec4 q = texture2D(roughnessMap, vRoughnessMapUv); vec3 t = normalize(vHairT); hI = clamp((q.g - .36) / .36, 0., 1.); hT = normalize(t + normalize(cross(t, vNormal) + 1e-5) * (q.b - .5) * 1.2); hC = diffuseColor.rgb; hO = clamp(vHairO, 0., 1.); }`);
  }; m.customProgramCacheKey = () => 'hair'; m.needsUpdate = true; return m;
}
