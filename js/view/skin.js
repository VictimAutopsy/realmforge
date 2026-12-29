// Skin as light goes through it. Light that falls on skin comes out again a little further on, red the furthest: small pores are filled with light instead of casting hard shade, and where light turns to shadow the edge is soft and warm.
// The cheap way of it (as games did before screen-space blurring, and still do for people further off): each colour reads its own normal, red nearly the smooth one, blue the one with the pores; shine always reads the pores.
import { ShaderChunk, FrontSide } from '../lib/three.module.min.js';
const was = 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseContribution );', pars = ShaderChunk.lights_physical_pars_fragment; if (!pars.includes(was)) throw new Error('three.js lights skin in another way now: look at js/view/skin.js');
const lit = pars.replace(was, `vec3 skD = mix(vec3(dot(skN, directLight.direction)), vec3(dot(geometryNormal, directLight.direction)), vec3(.25, .55, .8)); skD = pow(clamp(skD, 0., 1.), vec3(.74, .93, 1.)); reflectedLight.directDiffuse += skD * directLight.color * BRDF_Lambert( material.diffuseContribution );`);
/** makes a MeshStandardMaterial into skin */
export function skin(m) {
  m.side = FrontSide; /* from both sides, the inside of the nose draws a thin dark line round it */ m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', 'vec3 skN;\n' + lit).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nskN = nonPerturbedNormal;'); }; m.customProgramCacheKey = () => 'skin'; m.needsUpdate = true; return m;
}
