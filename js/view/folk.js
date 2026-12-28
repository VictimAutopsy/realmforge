// The bodies of everybody in the town who has no part in the story: a dozen and more figures, each in four finenesses, drawn many times over. tools/art/people makes them (art/people), js/view/moves.js moves them.
// One person is twelve numbers. Which figure in which fineness, and whether they are in the picture at all, is asked anew for each picture; where their bones are, the graphics chip looks up in a table.
import { THREE, U, LAMP, CITY } from './kit.js'; import { build, table, bake, NB, FPS } from './moves.js';
export const OPT = { hatA: 1, hatB: 2, hood: 3, beard: 4, apron: 5, cape: 6, bag: 7, cup: 8, basket: 9, tool: 10, drum: 11, collar: 12 };
export const PALETTE = [];   // js/view/crowd.js fills it
let got = null; const S = { figs: null, bones: null, skin: null, weave: null, rows: null };
/** fetched once, before the town is made */
export function folk(small) {
  return got ||= (async () => {
    const [b, sk, we] = await Promise.all([fetch('art/people/people.bin').then(r => r.arrayBuffer()), pic('art/people/skin.webp'), pic('art/people/weave.webp')]); const hl = new Uint32Array(b, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, hl))), o = 4 + hl, io = o + H.nv * 24;
    S.figs = H.figs.map(f => ({ ...f, lod: f.lod.map(([v0, nv, i0, ni]) => ({ v: b.slice(o + v0 * 24, o + (v0 + nv) * 24), i: new Uint16Array(b.slice(io + i0 * 2, io + (i0 + ni) * 2)) })) }));
    // a picture whose clear parts matter goes through a canvas badly: colour and clearness are read apart
    S.skin = cut2(sk, small ? 256 : 512, small ? 512 : 1024, 6, 3); S.weave = cut2(we, 256, 256, 7, 1, true);
    const tb = S.rows = table(), nf = S.figs.length, F = new Uint16Array(NB * 3 * tb.n * nf * 4), one = new Float32Array(tb.n * NB * 12), half = THREE.DataUtils.toHalfFloat; S.figs.forEach((f, i) => { f.b = build(f.j); bake(f.b, tb, one); const o = i * one.length; for (let q = 0; q < one.length; q++) F[o + q] = half(one[q]); }); const t = new THREE.DataArrayTexture(F, NB * 3, tb.n, nf); t.format = THREE.RGBAFormat; t.type = THREE.HalfFloatType; t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; S.bones = t; return S;
  })().catch(e => { got = null; throw e; });
}
const pic = async u => createImageBitmap(await (await fetch(u)).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
/** the picture is put on the chip as it is and read back from there: a canvas would lose the colour of what is clear */
function cut2(im, w, h, n, k, rep) {
  const c = new OffscreenCanvas(im.width, im.height), g = c.getContext('webgl2', { premultipliedAlpha: false }), t = g.createTexture(), f = g.createFramebuffer(), W = im.width / k, H = im.height / Math.ceil(n / k); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL, g.NONE); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA8, g.RGBA, g.UNSIGNED_BYTE, im); g.bindFramebuffer(g.FRAMEBUFFER, f); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); const a = new Uint8Array(W * H * 4), out = new Uint8Array(w * h * 4 * n), s = W / w;
  for (let i = 0; i < n; i++) { g.readPixels((i % k) * W, Math.floor(i / k) * H, W, H, g.RGBA, g.UNSIGNED_BYTE, a); const o = w * h * 4 * i; if (s === 1) out.set(a, o); else for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let q = 0; q < 4; q++) { let v = 0; for (let j = 0; j < s; j++) for (let l = 0; l < s; l++) v += a[((y * s + j) * W + x * s + l) * 4 + q]; out[o + (y * w + x) * 4 + q] = v / (s * s); } }
  g.getExtension('WEBGL_lose_context')?.loseContext(); im.close(); const r = new THREE.DataArrayTexture(out, w, h, n); r.format = THREE.RGBAFormat; r.minFilter = THREE.LinearMipmapLinearFilter; r.magFilter = THREE.LinearFilter; r.generateMipmaps = true; r.anisotropy = 4; if (rep) r.wrapS = r.wrapT = THREE.RepeatWrapping; r.needsUpdate = true; return r;
}
// ---- what the graphics chip does for each corner
const VERT = NP => `
attribute vec4 pk;attribute vec4 nr;attribute vec2 st;attribute vec4 bi,bw;attribute vec4 iA,iB,iC;
uniform highp sampler2DArray uBone;uniform vec4 uFace[FIGS];uniform vec3 uPal[${NP}],uP[4];uniform float uOne;
varying vec2 vSt;varying vec3 vCol,vWp,vNw;varying float vAo,vTr;flat varying vec3 vColT;flat varying ivec2 vKi;
void bone_(int b,int y,int l,float w,inout vec4 a,inout vec4 c,inout vec4 d){a+=w*texelFetch(uBone,ivec3(b*3,y,l),0);c+=w*texelFetch(uBone,ivec3(b*3+1,y,l),0);d+=w*texelFetch(uBone,ivec3(b*3+2,y,l),0);}
// no two have quite the same face: how long and wide the head is, the jaw, the nose. f: how high the tip of the nose is and how far out, the mouth, the neck
vec3 face_(vec3 p,vec4 f,float s){
  float h=smoothstep(f.w+.05,f.w+.12,p.y);if(h<=0.||p.y>f.x+.5||abs(p.x)>.4)return p;vec4 r=fract(s*vec4(1.,7.13,23.7,61.3))*2.-1.;float cy=f.x+.03,z0=f.y-.11;
  float jaw=smoothstep(f.x,f.z-.04,p.y)*step(z0,p.z);p.x*=1.+h*(.035*r.x+.055*r.y*jaw);p.y=mix(p.y,cy+(p.y-cy)*(1.+.05*r.z-.04*r.x),h);vec3 q=(p-vec3(0.,f.x+.008,f.y-.012))/vec3(.022,.030,.026);float n=exp(-dot(q,q));p.z+=n*.0075*r.w;p.x*=1.+n*.22*r.z;p.y+=n*.004*r.y;p.z+=.003*r.y*smoothstep(f.z-.01,f.z-.045,p.y)*smoothstep(z0+.03,f.y,p.z)*h;return p;
}
float bias_=0.;   // what lies over something is taken to be a little nearer, so that nothing underneath ever shows through
vec3 folk(out vec3 n_){
  int k=int(pk.w+.5),r=k&15,o=k>>4;int opt=int(iC.z+.5);vec3 p=pk.xyz/12000.;n_=nr.xyz;
  if(o>0&&(opt>>o&1)==0){n_=vec3(0.,1.,0.);return vec3(iA.x,-50.,iA.z);}
  bias_=o==5?.035:o==6||o==3?.022:o==0&&(r==2||r==9)?-.007:0.;
  int y=int(iB.z),l=int(iC.w);if(uOne<.5)p=face_(p,uFace[l],fract(iC.w));float f=fract(iB.z);vec4 a=vec4(0.),c=a,d=a;
  if(uOne>.5){bone_(int(bi.x),y,l,1.,a,c,d);}
  else{for(int q=0;q<3;q++){float w=bw[q]/255.;if(w<.01)continue;bone_(int(bi[q]),y,l,w*(1.-f),a,c,d);bone_(int(bi[q]),y+1,l,w*f,a,c,d);}}
  vec4 P=vec4(p,1.);p=vec3(dot(a,P),dot(c,P),dot(d,P));n_=normalize(vec3(dot(a.xyz,n_),dot(c.xyz,n_),dot(d.xyz,n_)));
  p*=vec3(iB.x*iB.y,iB.x,iB.x*iB.y);float s=sin(iA.w),e=cos(iA.w);mat2 R=mat2(e,-s,s,e);p.xz=R*p.xz;n_.xz=R*n_.xz;p+=iA.xyz;
  // stepping aside for whoever is played
  if(iB.w>.5)for(int i=0;i<4;i++){vec2 b=iA.xz-uP[i].xy;float m=length(b);if(m<.8&&uP[i].z>.5)p.xz+=b/max(m,.05)*(.8-m);}
  int A=int(iC.x+.5),B=int(iC.y+.5);int h=r==0?A&63:r==1?A>>6&63:r==5?A>>12&63:r==2?B&63:r==3?B>>6&63:r==14?B>>12&63:-1;
  vKi=ivec2(r,A>>18);vSt=st/8192.;vAo=nr.w;vTr=bw.w<.5?-1.:bw.w-128.;vColT=uPal[A>>12&63];
  vCol=h>=0?uPal[h]:r==4?vec3(.062,.036,.022)*(.7+.9*fract(iB.z*0.+iC.x*.013)):r==6?vec3(.30,.31,.34):r==7?vec3(.17,.085,.035):r==8?mix(vec3(.62,.55,.42),vec3(.50,.42,.30),fract(iC.y*.071)):r==10?vec3(.105,.052,.026):r==11?vec3(.165,.215,.275):r==12?vec3(.55,.34,.11):r==13?vec3(.46,.33,.13):uPal[(B>>6&63)];
  return p;
}`;
const FRAG = `uniform mediump sampler2DArray uSkin,uWeave;uniform float uNear;varying vec2 vSt;varying vec3 vCol,vWp,vNw;varying float vAo,vTr;flat varying vec3 vColT;flat varying ivec2 vKi;float glo_=0.,met_=0.,ao_=1.,sk_=0.;vec3 bn_;${LAMP}uniform float uTf;`;
//           top low skin hair boot trim iron wood white eye belt mail brass straw hat lash
const LAYER = [0, 0, -1, 4, 2, 0, 5, 6, 1, -1, 2, 3, 5, 6, 0, 4], TILE = [9, 9, 1, 7, 5, 9, 5, 5, 11, 1, 5, 3.2, 5, 6, 9, 5], SHINE = [.04, .04, .22, .24, .22, .12, .75, .2, .03, .9, .36, .62, .85, .16, .06, .2];
export class Folk {
  /** list: people {x, y, z, yaw, s, fig, hue...}; cap: how many of one figure can be in a picture */
  constructor(sc, q, P) {
    this.sc = sc; this.q = q; this.P = P; this.l = []; this.sets = []; const pal = PALETTE.map(c => new THREE.Color(c)); this.un = { uBone: { value: S.bones }, uSkin: { value: S.skin }, uWeave: { value: S.weave }, uPal: { value: pal }, uFace: { value: S.figs.map(f => new THREE.Vector4(...(f.j.face || [1.6, .12, 1.57, 1.5]))) }, uP: P, uLamp: U.lamp, uOpen: U.open, uTf: U.t }; this.R = q.low ? [3.4, 9, 20, 40] : q.shadow > 2048 ? [7, 17, 40, 80] : [5, 12.5, 27, 52]; this.rows = {}; for (const r of S.rows.rows) (this.rows[r.k] ||= []).push(r);
  }
  mat(one) {
    const m = new THREE.MeshStandardMaterial({ roughness: .9, side: THREE.DoubleSide }), un = this.un, np = PALETTE.length; m.onBeforeCompile = s => {
      Object.assign(s.uniforms, un, { uOne: { value: one }, uNear: { value: one ? 0 : 1 } }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT(np).replace('FIGS', S.figs.length)).replace('#include <beginnormal_vertex>', 'vec3 objectNormal;vec3 tp_=folk(objectNormal);').replace('#include <begin_vertex>', 'vec3 transformed=tp_;vWp=tp_;vNw=objectNormal;').replace('#include <project_vertex>', '#include <project_vertex>\nif(bias_!=0.){vec4 z_=projectionMatrix*vec4(mvPosition.xy,mvPosition.z+bias_,1.);gl_Position.z=z_.z*gl_Position.w/z_.w;}');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FRAG).replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
if(vViewPosition.z<1.3&&fract(sin(dot(floor(gl_FragCoord.xy),vec2(12.9898,78.233)))*43758.5)>(vViewPosition.z-.4)*1.2)discard;`).replace('#include <color_fragment>', `
int r_=vKi.x;ao_=mix(.30,1.,vAo);bn_=normalize(vNw)*(gl_FrontFacing?1.:-1.);const int LA[16]=int[16](${LAYER.join()});const float TI[16]=float[16](${TILE.map(t => t.toFixed(1)).join()}),SH[16]=float[16](${SHINE.map(t => t.toFixed(2)).join()});glo_=SH[r_];float tw_=max(fwidth(vTr),.001);vec3 col_=mix(vCol,vColT,smoothstep(-.5,.5,vTr/tw_))*(1.-.35*(1.-smoothstep(.6,2.2,abs(vTr)))*uNear);
vec3 dp_=dFdx(vWp),dq_=dFdy(vWp);vec2 du_=dFdx(vSt),dv_=dFdy(vSt);
if(r_==2){vec4 t_=textureGrad(uSkin,vec3(vSt,float(vKi.y)),du_,dv_);vec3 e_=t_.rgb*t_.rgb*2.;vec3 hc_=vColH;col_=mix(vCol*e_,hc_*.55,t_.a);sk_=1.-t_.a;{float in_=smoothstep(.03,.20,vAo)*smoothstep(-.35,-.15,dot(normalize(vNw),normalize(cameraPosition-vWp)));col_=mix(vec3(.035,.008,.008),col_,in_);sk_*=in_;glo_*=in_;}glo_*=.6+.5*e_.g*.8;}
else if(r_==9){float d_=length(vSt);col_=vec3(.62,.58,.54)*(1.-.45*smoothstep(.55,1.,d_));vec3 ir_=mix(vec3(.05,.022,.008),vColH*1.6+.02,.35);ir_=vKi.y%2==0?vec3(.085,.045,.018):vec3(.05,.085,.11);float a_=atan(vSt.y,vSt.x);float z_=.5+.5*sin(a_*17.+sin(a_*5.)*2.);col_=mix(ir_*(.8+1.3*smoothstep(.15,.42,d_)*(.6+.5*z_)),col_,smoothstep(.44,.50,d_));col_*=1.-.75*smoothstep(.36,.45,d_)*(1.-smoothstep(.46,.53,d_));col_=mix(vec3(.006),col_,smoothstep(.17,.215,d_));col_*=1.-.5*smoothstep(.1,.75,vSt.y);ao_=1.;}
else if(LA[r_]>=0){float f_=uNear*(1.-smoothstep(9.,15.,vViewPosition.z));vec3 q_=vec3(vSt*TI[r_],float(LA[r_]));vec4 t_=textureGrad(uWeave,q_,du_*TI[r_],dv_*TI[r_]);col_*=mix(1.,.42+1.16*t_.a,max(f_,.35));ao_*=mix(1.,.80+.20*t_.b,f_);if(f_>.01){vec3 a_=cross(dq_,bn_),b_=cross(bn_,dp_);vec3 T_=a_*du_.x+b_*dv_.x,B_=a_*du_.y+b_*dv_.y;float m_=max(dot(T_,T_),dot(B_,B_));m_=m_>0.?inversesqrt(m_):0.;vec2 l_=(t_.rg*2.-1.)*f_*(r_==3?.9:r_==8?.42:.75);bn_=normalize(bn_+T_*m_*l_.x+B_*m_*l_.y);}if(r_==6||r_==12)met_=.75;
  // worn paint: broad patches a little lighter and warmer, a dark foot, light on what stands out
  float n_=fract(sin(dot(floor(vWp.xz*0.),vec2(1.)))*1.);col_*=mix(.80,1.10,vAo);}
if(vWp.y-vFt<.5&&r_!=2)col_=mix(col_*vec3(.62,.55,.47),col_,smoothstep(-.02,.42,vWp.y-vFt));
diffuseColor.rgb=col_;`).replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(mat3(viewMatrix)*bn_);vec3 nonPerturbedNormal=normal;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(1.-glo_*.8,.16,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=0.;')
        .replace('#include <aomap_fragment>', `float op_=openAt(vWp);reflectedLight.indirectDiffuse*=op_*ao_;reflectedLight.directDiffuse*=(.35+.65*op_)*(.55+.45*ao_);`).replace('#include <opaque_fragment>', `
{vec3 nw_=bn_,V_=normalize(cameraPosition-vWp);vec4 l_=texture2D(uLamp,(vWp.xz-vec2(${CITY.x0.toFixed(1)},${CITY.z0.toFixed(1)}))/${CITY.s.toFixed(1)});vec3 L_=normalize(vec3(l_.g*2.-1.004,.42,l_.b*2.-1.004));float w_=dot(nw_,L_);vec3 la_=lampAt(vWp,nw_)*(1.+.05*sin(uTf*9.+vWp.x*.7+vWp.z*.9));outgoingLight+=diffuseColor.rgb*la_*(.45+.55*ao_)*1.25;float pw_=l_.r*4.*exp(-max(0.,vWp.y-3.2)/(1.5+l_.a*60.));
// light goes a little way into skin and comes out red
if(sk_>0.){outgoingLight+=diffuseColor.rgb*vec3(.9,.22,.10)*sk_*pw_*max(0.,.42-abs(w_-.02))*.55*ao_;}
vec3 h_=normalize(V_+L_);float q_=max(0.,dot(nw_,h_));vec3 sp_=met_>0.?vCol*2.6:vec3(1.);outgoingLight+=sp_*glo_*ao_*pw_*(pow(q_,mix(14.,90.,glo_))*(.25+glo_)+pow(q_,5.)*.05)*vec3(1.,.60,.30);if(r_==9)outgoingLight+=vec3(1.,.8,.55)*pow(max(0.,dot(nw_,normalize(V_+normalize(vec3(.25,.75,.3))))),220.)*.9;
float f_=pow(1.-saturate(dot(V_,nw_)),3.);outgoingLight+=diffuseColor.rgb*f_*(.30+.5*pw_)*vec3(1.,.86,.72)*ao_;if(met_>0.)outgoingLight+=vCol*mix(vec3(.16,.13,.22),vec3(.55,.42,.42),smoothstep(-.2,.9,reflect(-V_,nw_).y))*.55*ao_;}
#include <opaque_fragment>`).replace('#include <fog_fragment>', 'gl_FragColor.rgb=haze(gl_FragColor.rgb,vWp,cameraPosition);\n#include <fog_fragment>');
      // the colour of the hair for brows and shaven heads, and how high the ground is under somebody
      s.vertexShader = s.vertexShader.replace('varying vec2 vSt;', 'flat varying vec3 vColH;flat varying float vFt;varying vec2 vSt;').replace('vKi=ivec2', 'vColH=uPal[B>>6&63];vFt=iA.y;vKi=ivec2'); s.fragmentShader = s.fragmentShader.replace('varying vec2 vSt;', 'flat varying vec3 vColH;flat varying float vFt;varying vec2 vSt;');
    }; m.customProgramCacheKey = () => 'folk' + CITY.on + one; return m;
  }
  /** everybody who can ever be there. figs: how many of each figure at most */
  make(list) {
    this.l = list; const n = S.figs.map((_, i) => list.filter(p => p.fig === i).length); this.near = this.mat(0); this.far = this.mat(1); const dm = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }), un = this.un, np = PALETTE.length; dm.onBeforeCompile = s => { Object.assign(s.uniforms, un, { uOne: { value: 1 } }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT(np).replace('FIGS', S.figs.length)).replace('#include <begin_vertex>', 'vec3 n_;vec3 transformed=folk(n_);'); }; dm.customProgramCacheKey = () => 'folkd';
    S.figs.forEach((f, i) => { if (!n[i]) return; const set = { i, lod: [], n: n[i] }; f.lod.forEach((L, q) => { const ib = new THREE.InterleavedBuffer(new Int16Array(L.v), 12), u8 = new THREE.InterleavedBuffer(new Uint8Array(L.v), 24), i8 = new THREE.InterleavedBuffer(new Int8Array(L.v), 24), cap = Math.min(n[i], [24, 70, 200, 400, 999][q]), mk = c => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.InterleavedBufferAttribute(ib, 3, 0)); g.setAttribute('pk', new THREE.InterleavedBufferAttribute(ib, 4, 0)); g.setAttribute('nr', new THREE.InterleavedBufferAttribute(i8, 4, 8, true)); g.setAttribute('st', new THREE.InterleavedBufferAttribute(ib, 2, 6)); g.setAttribute('bi', new THREE.InterleavedBufferAttribute(u8, 4, 16)); g.setAttribute('bw', new THREE.InterleavedBufferAttribute(u8, 4, 20)); g.setIndex(new THREE.BufferAttribute(L.i, 1)); const a = new THREE.InstancedInterleavedBuffer(new Float32Array(c * 12), 12); a.setUsage(THREE.DynamicDrawUsage); ['iA', 'iB', 'iC'].forEach((k, j) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(a, 4, j * 4))); g.instanceCount = 0; return [g, a]; };
        const [g, a] = mk(cap), m = new THREE.Mesh(g, q < 2 ? this.near : this.far); m.frustumCulled = false; m.receiveShadow = true; m.matrixAutoUpdate = false; this.sc.add(m); set.lod.push({ m, g, a, cap, c: 0 });
        if (q === 2) { const [sg, sa] = mk(Math.min(n[i], 60)), h = new THREE.Mesh(sg, this.shm ||= new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); h.customDepthMaterial = dm; h.castShadow = true; h.frustumCulled = false; h.matrixAutoUpdate = false; h.userData.n = 0; h.onBeforeShadow = () => { sg.instanceCount = h.userData.n; }; h.onAfterShadow = () => { sg.instanceCount = 0; }; this.sc.add(h); set.sh = { m: h, a: sa, cap: Math.min(n[i], 60), c: 0 }; } }); this.sets[i] = set; });
  }
  /** the way somebody does what they do: a row of the table to begin with, how long, how fast */
  way(p, k, i) { const l = this.rows[k] || this.rows.stand; const r = l[i % l.length]; p.way = r; p.k = k; return r; }
  /** cam: from where; dir: which way, or none; all: also those who are out of the picture (while the game loads) */
  frame(t, cam, dir, all, off) {
    const [r0, r1, r2, r3] = this.R, a2 = r0 * r0, b2 = r1 * r1, c2 = r2 * r2, e2 = r3 * r3, sh2 = 21 * 21; for (const s of this.sets) if (s) { for (const q of s.lod) q.c = 0; s.sh.c = 0; }
    for (const p of this.l) {
      if (p.off || off?.[p.area]) continue; const dx = p.x - cam.x, dz = p.z - cam.z, dy = p.y + 1 - cam.y, d2 = dx * dx + dz * dz + dy * dy, s = this.sets[p.fig]; const seen = !dir || d2 < 9 || dx * dir.x + dz * dir.z > Math.sqrt(dx * dx + dz * dz) * .45 - 1.2; if (!seen && d2 > sh2 && !all) continue;
      const w = p.way, f = w.walk ? ((p.g % 1) + 1) % 1 : ((t * p.pace / w.T + p.ph) % 1), row = w.at + f * w.n; const put = q => { if (q.c >= q.cap) return false; const o = q.c++ * 12, a = q.a.array; a[o] = p.x; a[o + 1] = p.y; a[o + 2] = p.z; a[o + 3] = p.yaw; a[o + 4] = p.s; a[o + 5] = p.w; a[o + 6] = row; a[o + 7] = p.aside; a[o + 8] = p.cA; a[o + 9] = p.cB; a[o + 10] = p.opt; a[o + 11] = p.fig + .02 + .94 * p.look; return true; };
      if (seen || all) { let q = d2 < a2 ? 0 : d2 < b2 ? 1 : d2 < c2 ? 2 : d2 < e2 ? 3 : 4; while (!put(s.lod[q]) && q < 4) q++; } if (d2 < sh2) put(s.sh);
    }
    const up = (a, n) => { a.clearUpdateRanges(); if (n) { a.addUpdateRange(0, n * 12); a.needsUpdate = true; } }; let tri = 0; for (const s of this.sets) if (s) { for (const q of s.lod) { q.g.instanceCount = q.c; q.m.visible = q.c > 0; up(q.a, q.c); tri += q.c * q.g.index.count / 3; } s.sh.m.userData.n = s.sh.c; s.sh.m.visible = s.sh.c > 0; up(s.sh.a, s.sh.c); } this.tri = tri;
  }
}
export { S as FOLK, FPS };
