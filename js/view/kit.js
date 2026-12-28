// Materials and shapes. Paint, not plastic: every material gets broad drifting colour, a darker foot and a soft edge of light.
import * as THREE from '../lib/three.module.min.js'; import { SURF, SURF_V, SURF_F, SURF_C, SURF_N } from './surf.js';
export { THREE };
export const PAL = { midnight: 0x17212d, gold: 0xc5a36a, moss: 0x4c6245, parch: 0xded1b4, ember: 0xb5533c, violet: 0x7865a8 };
export const U = { t: { value: 0 }, wind: { value: 1 } };
/** Havenreach in the evening. Its hundreds of lanterns are not lights of the renderer, those would be far too many: how bright it is where stands in one small picture of the whole town, seen from above, and every material reads it there.
 *  red: how much light, green and blue: from which side, alpha: how far up it reaches. js/view/city.js makes it. In the forest none of this is in the shaders. */
export const CITY = { on: false, x0: -210, z0: -150, s: 360, n: 512 }; U.lamp = { value: null }; U.open = { value: null };
/** open: how much sky one sees from there, by how high the town stands round about. haze: smoke and dust that hang over a feast, lit from below where the lanterns are */
export const LAMP = `uniform sampler2D uLamp,uOpen;float openAt(vec3 p){vec2 h=texture2D(uOpen,(p.xz-vec2(${CITY.x0.toFixed(1)},${CITY.z0.toFixed(1)}))/${CITY.s.toFixed(1)}).rg*64.;return 1./(1.+max(0.,h.r-p.y)*.05+max(0.,h.g-p.y)*.11);}
vec3 haze(vec3 c,vec3 p,vec3 e){vec3 d=p-e;float l=length(d),y=max(0.,(p.y+e.y)*.5),k=(1.-exp(-l*.004*exp(-y*.035)))*(1.-smoothstep(260.,520.,l));vec3 m=e+d*.62;vec4 q=texture2D(uLamp,(m.xz-vec2(${CITY.x0.toFixed(1)},${CITY.z0.toFixed(1)}))/${CITY.s.toFixed(1)});return mix(c,vec3(.19,.135,.25)+vec3(.62,.27,.10)*min(1.2,q.r*2.6)*exp(-y*.05),k);}
vec3 lampAt(vec3 p,vec3 n){vec4 l=texture2D(uLamp,(p.xz-vec2(${CITY.x0.toFixed(1)},${CITY.z0.toFixed(1)}))/${CITY.s.toFixed(1)});float k=.34+.66*max(0.,dot(n,normalize(vec3(l.g*2.-1.004,.5,l.b*2.-1.004))));return l.r*4.*exp(-max(0.,p.y-3.2)/(1.5+l.a*60.))*k*vec3(1.,.53,.22);}`;
const NOISE = `
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
/** paint a built-in material. world: noise by place in the world (things that never move), else by place on the thing itself */
export function paint(m, { scale = 2.2, amt = .22, world = false, rim = .22, wind = 0, warm = 0x000000, town = false, kit = false } = {}) {
  const bl = wind && m.side === THREE.DoubleSide;   // blades: lit like the ground they grow from, on both faces, dark at the root
  m.onBeforeCompile = s => { const city = CITY.on;   // asked when it is made ready for the chip: the same material can be used in both places
    s.uniforms.uT = U.t; s.uniforms.uW = U.wind; if (town) { s.uniforms.sC = { value: SURF.col }; s.uniforms.sN = { value: SURF.nor }; s.uniforms.uRel = SURF.relief; s.uniforms.uDeep = { value: SURF.deep.subarray(0, 18) }; } if (city) { s.uniforms.uLamp = U.lamp; s.uniforms.uOpen = U.open; s.uniforms.uTf = U.t; } m.userData.sh = s;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPn;varying float vH;uniform float uT,uW;' + (city ? 'varying vec3 vPw;' : '') + (town ? SURF_V + 'varying vec3 vNf;' + (kit ? 'attribute vec3 ia,ib,iu;' : '') : '')).replace('#include <begin_vertex>', `#include <begin_vertex>
      vH=position.y;vec4 pw_=vec4(transformed,1.);
      #ifdef USE_INSTANCING
      pw_=instanceMatrix*pw_;
      #endif
      pw_=modelMatrix*pw_; ${city ? 'vPw=pw_.xyz;' : ''}${town ? 'vK=int(tc.w+.5);vEd=ed;' + (kit ? 'vTc=tc.rgb*(tu.z<-1.5?ib:tu.z<-.5?ia:vec3(1.));vTu=vec3(tu.xy*iu.xy+iu.z,0.);{mat3 im_=mat3(instanceMatrix);vNf=normalize(im_*(normal/vec3(dot(im_[0],im_[0]),dot(im_[1],im_[1]),dot(im_[2],im_[2]))));}' : 'vTc=tc.rgb;vTu=tu;vNf=normal;') : ''} vPn=${world ? 'pw_.xyz' : 'position'};
      ${wind ? `float k_=max(0.,transformed.y)*${wind.toFixed(3)};transformed.x+=k_*(sin(uT*1.3+pw_.x*.35+pw_.z*.2)+.4*sin(uT*3.1+pw_.x*1.7))*uW;transformed.z+=k_*.6*cos(uT*1.1+pw_.z*.4)*uW;` : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPn;varying float vH;' + (city ? 'varying vec3 vPw;uniform float uTf;' + LAMP : '') + (town ? SURF_F + 'varying vec3 vNf;' : '') + NOISE).replace('#include <color_fragment>', `#include <color_fragment>${town ? SURF_C.replace('CX_', CITY.x0.toFixed(1)).replace('CZ_', CITY.z0.toFixed(1)).replace('CS_', CITY.s.toFixed(1)) : ''}
      float a_=n3(vPn*${scale.toFixed(2)}),b_=n3(vPn*${(scale * 3.7).toFixed(2)}+7.);
      diffuseColor.rgb*=1.+(a_-.5)*${(amt * 2).toFixed(2)}+(b_-.5)*${amt.toFixed(2)};
      diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.09,1.,.88),smoothstep(.45,.8,a_));${bl ? 'diffuseColor.rgb*=mix(.42,1.12,smoothstep(0.,.36,vH));' : ''}`)
      .replace('#include <normal_fragment_begin>', bl ? 'vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;' : '#include <normal_fragment_begin>\n' + (town ? SURF_N : '')).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + (town ? 'roughnessFactor=clamp(1.-sGl*(.35+.65*sAo),.3,1.);' : '')).replace('#include <aomap_fragment>', '#include <aomap_fragment>\n' + (city ? 'float op_=openAt(vPw);reflectedLight.indirectDiffuse*=op_;reflectedLight.directDiffuse*=.35+.65*op_;' : '') + (town ? 'reflectedLight.indirectDiffuse*=.4+.6*sAo;reflectedLight.directDiffuse*=.6+.4*sAo;' : '')).replace('#include <opaque_fragment>', `float r_=pow(1.-saturate(dot(normalize(vViewPosition),normal)),3.);outgoingLight+=diffuseColor.rgb*r_*${rim.toFixed(2)}*vec3(1.,.93,.78)*(.4+.6*saturate(normal.y+.5));${city ? `\nvec3 nw_=inverseTransformDirection(normal,viewMatrix);outgoingLight+=diffuseColor.rgb*${town ? '(.5+.5*sAo)*sSh*' : ''}lampAt(vPw,nw_)*(1.+.05*sin(uTf*9.+vPw.x*.7+vPw.z*.9));${town ? '{vec3 V_=normalize(cameraPosition-vPw);vec4 l_=texture2D(uLamp,(vPw.xz-vec2('+CITY.x0.toFixed(1)+','+CITY.z0.toFixed(1)+'))/'+CITY.s.toFixed(1)+');vec3 h_=normalize(V_+normalize(vec3(l_.g*2.-1.004,.42,l_.b*2.-1.004)));float q_=max(0.,dot(nw_,h_));outgoingLight+=sGl*sAo*sSh*l_.r*4.*exp(-max(0.,vPw.y-3.2)/(1.5+l_.a*60.))*(pow(q_,28.)*.55+pow(q_,6.)*.06)*vec3(1.,.55,.25);}outgoingLight+=diffuseColor.rgb*vec3(1.5,.5,.2)*smoothstep(9.,24.,vPw.y)*(.1+pow(max(0.,dot(nw_,normalize(vec3(.92,.2,-.32)))),1.2))*.95;' : ''}` : ''}\n#include <opaque_fragment>`).replace('#include <fog_fragment>', (city ? 'gl_FragColor.rgb=haze(gl_FragColor.rgb,vPw,cameraPosition);\n' : '') + '#include <fog_fragment>');
  };
  m.customProgramCacheKey = () => [scale, amt, world, rim, wind, bl, CITY.on, town, kit].join(); return m;
}
const cache = new Map();
export function mat(color, o = {}) {
  const k = color + JSON.stringify(o); if (!o.own && cache.has(k)) return cache.get(k);
  const m = paint(new THREE.MeshStandardMaterial({ color, roughness: o.rough ?? .82, metalness: o.metal ?? 0, emissive: o.glow ?? 0, emissiveIntensity: o.glowI ?? 1, side: o.side ?? THREE.FrontSide, flatShading: !!o.flat, vertexColors: !!o.vc }), o); if (o.own) m.userData.own = true; else cache.set(k, m); return m;
}
export function rbox(w, h, d, r = .04, n = 3) {
  const g = new THREE.BoxGeometry(w, h, d, n, n, n), p = g.attributes.position, q = g.attributes.normal, v = new THREE.Vector3(), c = new THREE.Vector3(), H = [w / 2, h / 2, d / 2]; r = Math.min(r, H[0], H[1], H[2]);
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); c.set(THREE.MathUtils.clamp(v.x, -H[0] + r, H[0] - r), THREE.MathUtils.clamp(v.y, -H[1] + r, H[1] - r), THREE.MathUtils.clamp(v.z, -H[2] + r, H[2] - r)); v.sub(c); if (v.lengthSq() < 1e-9) continue; v.normalize(); q.setXYZ(i, v.x, v.y, v.z); p.setXYZ(i, c.x + v.x * r, c.y + v.y * r, c.z + v.z * r); }
  return g;
}
let seed = 7; export const rr = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; }; export const reseed = s => { seed = s; };
/** a lump: a ball pushed about, for stones and leaves. soft keeps the light rounded, as in a painting. */
export function lump(r, det, amt, sy = 1, soft = false) {
  const g = new THREE.IcosahedronGeometry(r, det), p = g.attributes.position, a = rr(0, 90), v = new THREE.Vector3(), n = g.attributes.normal;
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).divideScalar(r); const k = 1 + amt * (Math.sin(v.x * 3.1 + a) * Math.cos(v.y * 2.7 + a * 2) + .6 * Math.sin(v.z * 5.3 + v.x * 4 + a * 3)); if (soft) n.setXYZ(i, v.x, v.y, v.z); p.setXYZ(i, v.x * r * k, v.y * r * k * sy, v.z * r * k); }
  if (!soft) g.computeVertexNormals(); return g;
}
export function mesh(g, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = true; o.receiveShadow = true; return o; }
export const group = (...c) => { const g = new THREE.Group(); g.add(...c); return g; };
/** join many small pieces of one material into one: fewer things to draw */
export function merge(list) {
  const P = [], N = [], I = [], C = []; let o = 0, col = false; const v = new THREE.Vector3(), nm = new THREE.Matrix3();
  for (const [g, m, c] of list) { const p = g.attributes.position, n = g.attributes.normal; nm.getNormalMatrix(m); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m); P.push(v.x, v.y, v.z); v.fromBufferAttribute(n, i).applyMatrix3(nm).normalize(); N.push(v.x, v.y, v.z); if (c) { col = true; C.push(c.r, c.g, c.b); } } if (g.index) for (const i of g.index.array) I.push(i + o); else for (let i = 0; i < p.count; i++) I.push(i + o); o += p.count; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); if (col) g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g;
}
export const M4 = (x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));
