// Materials and shapes. Paint, not plastic: every material gets broad drifting colour, a darker foot and a soft edge of light.
import * as THREE from '../lib/three.module.min.js';
export { THREE };
export const PAL = { midnight: 0x17212d, gold: 0xc5a36a, moss: 0x4c6245, parch: 0xded1b4, ember: 0xb5533c, violet: 0x7865a8 };
export const U = { t: { value: 0 }, wind: { value: 1 } };
/** Havenreach in the evening. Its hundreds of lanterns are not lights of the renderer, those would be far too many: how bright it is where stands in one small picture of the whole town, seen from above, and every material reads it there.
 *  red: how much light, green and blue: from which side, alpha: how far up it reaches. js/view/city.js makes it. In the forest none of this is in the shaders. */
export const CITY = { on: false, x0: -210, z0: -150, s: 360, n: 512 }; U.lamp = { value: null };
export const LAMP = `uniform sampler2D uLamp;vec3 lampAt(vec3 p,vec3 n){vec4 l=texture2D(uLamp,(p.xz-vec2(${CITY.x0.toFixed(1)},${CITY.z0.toFixed(1)}))/${CITY.s.toFixed(1)});float k=.34+.66*max(0.,dot(n,normalize(vec3(l.g*2.-1.004,.5,l.b*2.-1.004))));return l.r*4.*exp(-max(0.,p.y-3.2)/(1.5+l.a*60.))*k*vec3(1.,.53,.22);}`;
// what walls are made of, by a number at each corner: 1 blocks, 2 tiles, 3 the stones of the square, 4 boards, 5 the great blocks of the castle, 6 straw. Far away it fades into its own middle colour
const TOWN = `float hh(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec3 brick(vec2 u,vec2 s,float g,float amt){vec2 q=u/s;float r=floor(q.y);q.x+=.5*mod(r,2.)+hh(vec2(r,3.))*.3;vec2 f=fract(q),w=fwidth(u)/s;float k=1.-smoothstep(.2,.7,max(w.x,w.y));vec2 e=min(f,1.-f)*s;float m=smoothstep(g*.35,g,min(e.x,e.y));float t=hh(vec2(floor(q.x),r));return vec3(mix(1.,mix(.5,1.,m)*(1.-amt*.5+amt*t)*(.93+.14*f.y),k),t*k,k);}`;
const NOISE = `
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
/** paint a built-in material. world: noise by place in the world (things that never move), else by place on the thing itself */
export function paint(m, { scale = 2.2, amt = .22, world = false, rim = .22, wind = 0, warm = 0x000000, town = false } = {}) {
  const bl = wind && m.side === THREE.DoubleSide;   // blades: lit like the ground they grow from, on both faces, dark at the root
  m.onBeforeCompile = s => { const city = CITY.on;   // asked when it is made ready for the chip: the same material can be used in both places
    s.uniforms.uT = U.t; s.uniforms.uW = U.wind; if (city) { s.uniforms.uLamp = U.lamp; s.uniforms.uTf = U.t; } m.userData.sh = s;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPn;varying float vH;uniform float uT,uW;' + (city ? 'varying vec3 vPw;' : '') + (town ? 'attribute float kd;varying float vK;varying vec3 vNf;' : '')).replace('#include <begin_vertex>', `#include <begin_vertex>
      vH=position.y;vec4 pw_=vec4(transformed,1.);
      #ifdef USE_INSTANCING
      pw_=instanceMatrix*pw_;
      #endif
      pw_=modelMatrix*pw_; ${city ? 'vPw=pw_.xyz;' : ''}${town ? 'vK=kd;vNf=normal;' : ''} vPn=${world ? 'pw_.xyz' : 'position'};
      ${wind ? `float k_=max(0.,transformed.y)*${wind.toFixed(3)};transformed.x+=k_*(sin(uT*1.3+pw_.x*.35+pw_.z*.2)+.4*sin(uT*3.1+pw_.x*1.7))*uW;transformed.z+=k_*.6*cos(uT*1.1+pw_.z*.4)*uW;` : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPn;varying float vH;' + (city ? 'varying vec3 vPw;uniform float uTf;' + LAMP : '') + (town ? 'varying float vK;varying vec3 vNf;' + TOWN : '') + NOISE).replace('#include <color_fragment>', `#include <color_fragment>${town ? `
      {vec3 nf=normalize(vNf);vec2 uw=vec2(dot(vPn.xz,vec2(-nf.z,nf.x))/max(.05,length(nf.xz)),vPn.y/max(.25,length(nf.xz)));if(abs(nf.y)>.9)uw=vPn.xz;vec3 b=vec3(1.);
      if(vK>.5&&vK<1.5)b=brick(uw,vec2(.82,.4),.05,.34);else if(vK>1.5&&vK<2.5)b=brick(uw,vec2(.36,.3),.06,.5);else if(vK>2.5&&vK<3.5){vec2 g=vPn.xz;g.x+=sin(g.y*.8)*.35;b=mix(vec3(1.),brick(g,vec2(.27,.17),.045,.5),.72);}else if(vK>3.5&&vK<4.5)b=brick(uw.yx,vec2(3.1,.21),.03,.3);else if(vK>4.5&&vK<5.5)b=brick(uw,vec2(1.7,.8),.08,.3);else if(vK>5.5)b=brick(uw.yx,vec2(.7,.07),.03,.6);
      diffuseColor.rgb*=b.x;diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.12,.96,.86),b.y*.5);}` : ''}
      float a_=n3(vPn*${scale.toFixed(2)}),b_=n3(vPn*${(scale * 3.7).toFixed(2)}+7.);
      diffuseColor.rgb*=1.+(a_-.5)*${(amt * 2).toFixed(2)}+(b_-.5)*${amt.toFixed(2)};
      diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.09,1.,.88),smoothstep(.45,.8,a_));${bl ? 'diffuseColor.rgb*=mix(.42,1.12,smoothstep(0.,.36,vH));' : ''}`)
      .replace('#include <normal_fragment_begin>', bl ? 'vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;' : '#include <normal_fragment_begin>').replace('#include <opaque_fragment>', `float r_=pow(1.-saturate(dot(normalize(vViewPosition),normal)),3.);outgoingLight+=diffuseColor.rgb*r_*${rim.toFixed(2)}*vec3(1.,.93,.78)*(.4+.6*saturate(normal.y+.5));${city ? `\nvec3 nw_=inverseTransformDirection(normal,viewMatrix);outgoingLight+=diffuseColor.rgb*lampAt(vPw,nw_)*(1.+.05*sin(uTf*9.+vPw.x*.7+vPw.z*.9));${town ? 'outgoingLight+=diffuseColor.rgb*vec3(1.5,.5,.2)*smoothstep(9.,24.,vPw.y)*(.1+pow(max(0.,dot(nw_,normalize(vec3(.92,.2,-.32)))),1.2))*.95;' : ''}` : ''}\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => [scale, amt, world, rim, wind, bl, CITY.on, town].join(); return m;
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
