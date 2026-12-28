// What things are made of: painted surfaces, each seamless, each with its colour and with how it lies (tools/art makes them). All of them sit in two large pictures with a leaf for each,
// so that everything that stands in the town is still one material and is drawn in a few pieces.
import { THREE } from './kit.js';
/** the number a surface goes by, wherever a shape is made. 0: smooth, only paint */
export const K = { ashlar: 1, roof: 2, cobble: 3, boards: 4, castle: 5, straw: 6, rubble: 7, flags: 8, plaster: 9, beam: 10, painted: 11, slate: 12, earth: 13, turf: 14, cloth: 15, iron: 16, block: 17 };
export const SURF = { col: null, nor: null, size: new Float32Array(32).fill(1), mean: Array.from({ length: 32 }, () => [1, 1, 1]), n: 0, deep: new Float32Array(32), relief: { value: 1 } };
/** size and middle colour of each: needed when shapes are made, so before the pictures are */
let list = null, was = null, wait = null;
const tex = (d, n, l, srgb, an) => { const t = new THREE.DataArrayTexture(d, n, n, l); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = an; t.needsUpdate = true; return t; };
/** n: how many dots wide each is kept, half of them on a weak computer */
export function surfaces(n = 1024) {
  if (globalThis.RFSMALL) n = globalThis.RFSMALL; if (wait && was === n) return wait; was = n; return wait = (async () => {
    list ||= await (await fetch('art/surf/index.json')).json(); const l = list.length, C = new Uint8Array(n * n * 4 * l), N = new Uint8Array(n * n * 4 * l), c = new OffscreenCanvas(n, n), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high';
    const got = await Promise.all(list.flatMap(([k]) => ['c', 'n', 'h'].map(async q => createImageBitmap(await (await fetch(`art/surf/${k}.${q}.webp`)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }))));
    got.forEach((b, i) => { x.drawImage(b, 0, 0, n, n); const o = Math.floor(i / 3) * n * n * 4, d = x.getImageData(0, 0, n, n).data; if (i % 3 < 2) (i % 3 ? N : C).set(d, o); else for (let j = 0; j < d.length; j += 4) N[o + j + 3] = d[j]; b.close(); }); SURF.col?.dispose(); SURF.nor?.dispose();
    list.forEach(([, s, m, h], i) => { SURF.size[i + 1] = s; SURF.deep[i + 1] = h * (DEEP[i + 1] || 1); const g = (m[0] + m[1] + m[2]) / 3; SURF.mean[i + 1] = m.map(v => v ** .7 * g ** .3); }); SURF.n = n; SURF.col = tex(C, n, l, true, 8); SURF.nor = tex(N, n, l, false, 4);
  })().catch(e => { wait = null; throw e; });
}
// how much each of them shines: the feet of many people have polished the stones, water stands between them; iron, slate and glazed tiles; cloth not at all
const GLOSS = [.12, .1, .3, .62, .2, .08, 0, .12, .45, .04, .12, .3, .5, .06, 0, 0, .7, .16];
// how much deeper than it was made each of them is shown
const DEEP = { 1: 1.1, 2: 1.35, 3: 1.05, 5: 1.1, 7: 1.15, 8: 1.1, 9: .5, 12: 1.4, 13: .7, 14: .9, 15: .5 };
/** in the vertex shader: tc colour and number, tu where on the surface and how much of a second one, ed how far each side of the shape is */
export const SURF_V = `attribute vec4 tc,ed;attribute vec3 tu;varying vec4 vEd;varying vec3 vTu,vTc;flat varying int vK;`;
export const SURF_F = `varying vec4 vEd;varying vec3 vTu,vTc;flat varying int vK;uniform mediump sampler2DArray sC,sN;uniform float uRel,uDeep[18];float sSh=1.;const float GL_[18]=float[18](${GLOSS.map(g => g.toFixed(2)).join()});vec3 sT_,sB_;float sAo,sGl;`;
/** colour. n3 is the noise of kit.js. A second surface comes through where it lies higher: grass between the stones, earth between the grass */
export const SURF_C = `
  int k1=vK&31,k2=vK>>5;vec3 tn=vec3(.5,.5,1.);sGl=GL_[k1];diffuseColor.rgb*=vTc;
  vec2 st=vec2(vTu.x,-vTu.y),gx_=dFdx(st),gy_=dFdy(st);
  {vec3 dp=dFdx(vPw),dq=dFdy(vPw);vec2 da=dFdx(vTu.xy),db=dFdy(vTu.xy);vec3 gn=normalize(vNf);vec3 a_=cross(dq,gn),b_=cross(gn,dp);float det_=dot(dp,a_);sT_=a_*da.x+b_*db.x;sB_=a_*da.y+b_*db.y;
  // real depth: one looks along the stone until one meets it, so that what stands out hides what lies behind it, and throws a shadow away from the lanterns
  vec3 E_=cameraPosition-vPw;float far_=length(E_),near_=(1.-smoothstep(11.,17.,far_))*uRel,dp_=uDeep[k1]*near_;
  if(dp_>.001&&abs(det_)>1e-12){vec3 gu=sT_/det_,gv=-sB_/det_;E_/=far_;float c_=max(dot(E_,gn),.16),n_=ceil(mix(16.,7.,c_));vec2 dt=-vec2(dot(gu,E_),dot(gv,E_))/c_*dp_/n_;float y_=1.,s_=1./n_,was=1.,h_=textureGrad(sN,vec3(st,float(k1-1)),gx_,gy_).a;float hw=h_;
    for(int i=0;i<16;i++){if(h_>=y_)break;hw=h_;was=y_;y_-=s_;st+=dt;h_=textureGrad(sN,vec3(st,float(k1-1)),gx_,gy_).a;}
    float o_=h_-y_,u_=was-hw,f_=was>y_?o_/max(1e-4,o_+u_):0.;st-=dt*f_;y_+=s_*f_*step(y_,was-1e-5);
    vec4 l_=texture2D(uLamp,(vPw.xz-vec2(CX_,CZ_))/CS_);vec3 L_=normalize(vec3(l_.g*2.-1.004,.75,l_.b*2.-1.004));float q_=dot(L_,gn);if(q_>.05){vec2 dl=vec2(dot(gu,L_),dot(gv,L_))/max(q_,.22)*dp_*.2;float k_=0.;for(int i=1;i<5;i++){float t_=float(i);k_=max(k_,(textureGrad(sN,vec3(st+dl*t_,float(k1-1)),gx_,gy_).a-y_-t_*.2)*(1.-t_*.15));}sSh=1.-min(.8,k_*3.2)*near_;}}
  float m_=max(dot(sT_,sT_),dot(sB_,sB_));m_=m_>0.?inversesqrt(m_):0.;sT_*=m_;sB_*=m_;}
  if(k1>0){vec3 tx=textureGrad(sC,vec3(st,float(k1-1)),gx_,gy_).rgb;tn=textureGrad(sN,vec3(st,float(k1-1)),gx_,gy_).rgb;if(k2>0){vec2 s2=st*.83+.37;vec3 t2=textureGrad(sC,vec3(s2,float(k2-1)),gx_*.83,gy_*.83).rgb,n2=textureGrad(sN,vec3(s2,float(k2-1)),gx_*.83,gy_*.83).rgb;float w_=smoothstep(.32,.68,vTu.z+(n2.b-tn.b)*.55+(n3(vPw*1.7)-.5)*.5);tx=mix(tx,t2,w_);tn=mix(tn,n2,w_);sGl=mix(sGl,GL_[k2],w_);}diffuseColor.rgb*=tx*mix(1.45,1.,smoothstep(.2,.8,tn.b));}
  sAo=tn.b;`;
/** the normal, in the world. The sides of a shape are worn round: there the light catches */
export const SURF_N = `
  {vec2 l_=(tn.rg*2.-1.)*vec2(1.,-1.);vec3 w_=normalize(vNf);w_=normalize(w_+sT_*l_.x+sB_*l_.y);vec4 e_=1.-smoothstep(0.,1.,vEd/(.018+.03*n3(vPw*6.)));w_=normalize(w_+.75*(sT_*(e_.y-e_.x)+sB_*(e_.w-e_.z)));float ew_=max(max(e_.x,e_.y),max(e_.z,e_.w));diffuseColor.rgb*=1.+ew_*.38*step(.5,float(k1));normal=normalize(mat3(viewMatrix)*w_);}`;
