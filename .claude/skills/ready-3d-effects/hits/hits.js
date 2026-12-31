// Six finished hits, put together from the parts in this folder. Own work of this library, MIT like the parts.
// Every hit is a pure function of its age: the same seed gives the same picture, and pause or slow motion just works.
//
//   const hits = createHits({ renderer, scene, camera });     composer.addPass(hits.pass) after OutputPass
//   hits.blast(position)   hits.shield(position, seconds)   hits.slash(position)
//   hits.lightning(from, to)   hits.portal(position, seconds)   hits.target(position, seconds)
//   each frame: hits.update(seconds); hits.depth(); composer.render();      on resize: hits.resize()
import * as THREE from 'three';
import { createVfxTextureAtlas } from './ProceduralVfxTextures.js';
import { createPolarRingGeometry, createArcRibbonGeometry, createEnergyDomeGeometry, createShardGeometry, createLightningStrip } from './VfxGeometry.js';
import { createGroundVortexMaterial, createEnergyRibbonMaterial, createEnergyDomeMaterial, createSoftSmokeMaterial, createSdfSigilMaterial } from './VfxShaders.js';
import { createImpactPostPass, setImpactTargetWorldPos } from './ImpactPostPass.js';
import { createSeededRng, pulseEnvelope, easeOutExpo, easeOutCubic, smoothstep, clamp01 } from './VfxTimeline.js';

export function createHits({ renderer, scene, camera, calm = false, phone = false, seed = 7 }) {
  const atlas = createVfxTextureAtlas(phone), pass = createImpactPostPass(), root = new THREE.Group(), live = new Set();
  root.name = 'hits';
  scene.add(root);
  const size = new THREE.Vector2(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3();

  // The solid part of the scene, drawn once more for its distances only: smoke and shields then end softly at the floor.
  const target = new THREE.WebGLRenderTarget(1, 1, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthTexture: new THREE.DepthTexture(1, 1, THREE.UnsignedIntType) });
  const depthShared = { tDepth: { value: target.depthTexture }, uResolution: { value: new THREE.Vector2(1, 1) }, uCameraNear: { value: camera.near }, uCameraFar: { value: camera.far }, uHasDepth: { value: phone ? 0 : 1 } };

  // One hit: its meshes, how long it lives, and what it looks like at an age. When it is over, all of it is freed.
  function play(position, seconds, meshes, look) {
    const group = new THREE.Group();
    group.position.copy(position);
    group.add(...meshes);
    root.add(group);
    const hit = { group, age: 0, seconds, look, stop() { live.delete(hit); root.remove(group); group.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); if (o.isInstancedMesh) o.dispose(); }); } };
    live.add(hit);
    look(0);
    return hit;
  }
  // Flat see-through things need no second round for their back: half the draw calls.
  const mesh = (geometry, material, order = 0) => { material.forceSinglePass = true; return Object.assign(new THREE.Mesh(geometry, material), { renderOrder: order }); };
  const wave = { from: new THREE.Vector3(), power: 0, progress: 0, frame: 0, mode: 0 };
  let clock = 0, flashed = -1, flashing = false;   // when the last full-screen flash began
  const strike = (at, power, progress, frame = 0, mode = 0) => { if (power * (1 - progress) >= wave.power * (1 - wave.progress)) Object.assign(wave, { power, progress, frame, mode }), wave.from.copy(at); };

  // Pieces that fly out, fall, bounce once and shrink away.
  function pieces(count, material, rng, { speed = 7, up = 6, scale = 0.35 } = {}) {
    const all = new THREE.InstancedMesh(createShardGeometry(), material, count);
    all.frustumCulled = false;
    const born = Array.from({ length: count }, () => { const a = rng() * Math.PI * 2, v = 0.35 + rng() * 0.65; return { x: Math.cos(a) * v * speed, z: Math.sin(a) * v * speed, y: (0.4 + rng() * 0.6) * up, spin: (rng() - 0.5) * 18, k: scale * (0.5 + rng()) }; });
    all.at = (t, life) => {
      born.forEach((b, i) => {
        let y = 0.6 + b.y * t - 8 * t * t;
        if (y < 0.08) y = 0.08;
        p.set(b.x * easeOutCubic(t / life) * life * 0.6, y, b.z * easeOutCubic(t / life) * life * 0.6);
        q.setFromEuler(e.set(b.spin * t, b.spin * 0.7 * t, 0));
        all.setMatrixAt(i, m.compose(p, q, s.setScalar(b.k * (1 - smoothstep(life * 0.55, life, t)))));
      });
      all.instanceMatrix.needsUpdate = true;
    };
    return all;
  }

  const api = {
    pass, root,
    blast(position, { colors = ['#7a1f08', '#ff7a1a', '#ffd45e', '#fff6dc'] } = {}) {
      const rng = createSeededRng(seed + live.size * 13), at = position.clone(), [outer, mid, inner, hot] = colors;
      const ring = mesh(createPolarRingGeometry(0.2, 3.6, 96, 10, 0.12), createGroundVortexMaterial(atlas.noise, { flowTex: atlas.flowmap, colorOuter: outer, colorMid: mid, colorInner: inner, colorHot: hot, hdrBoost: 1.8 }), 1);
      ring.position.y = 0.05;
      const core = mesh(new THREE.IcosahedronGeometry(1, 3), new THREE.MeshBasicMaterial({ color: new THREE.Color(hot).multiplyScalar(2.4), transparent: true }), 3);
      core.position.y = 0.9;
      const smoke = Array.from({ length: 9 }, () => {
        const puff = mesh(new THREE.PlaneGeometry(2.6, 2.6), createSoftSmokeMaterial(atlas.smokePuff, { depthShared, colorShadow: '#2b2f3a', colorLit: '#b9a894' }), 2);
        const a = rng() * Math.PI * 2;
        puff.userData = { x: Math.cos(a) * (0.6 + rng()), z: Math.sin(a) * (0.6 + rng()), up: 0.7 + rng() * 1.5, turn: rng() * 6 };
        return puff;
      });
      const bits = pieces(phone ? 18 : 36, new THREE.MeshStandardMaterial({ color: '#5a4a42', emissive: mid, emissiveIntensity: 1.6, roughness: 0.8 }), rng);
      return play(position, 1.9, [ring, core, bits, ...smoke], t => {
        const open = easeOutExpo(t / 0.5);
        ring.scale.setScalar(0.15 + 0.85 * open);
        Object.assign(ring.material.uniforms.uTime, { value: t });
        ring.material.uniforms.uDissolve.value = smoothstep(0.25, 1.5, t) * 0.9;
        core.scale.setScalar(0.3 + 1.3 * easeOutExpo(t / 0.12));
        core.material.opacity = 1 - smoothstep(0.05, 0.26, t);
        core.visible = t < 0.26;
        for (const puff of smoke) {
          const { x, z, up, turn } = puff.userData, k = easeOutCubic(t / 1.6);
          puff.position.set(x * (0.4 + 1.7 * k), 0.5 + up * k * 1.6, z * (0.4 + 1.7 * k));
          puff.quaternion.copy(camera.quaternion);
          puff.rotateZ(turn + t * 0.4);
          puff.scale.setScalar(0.4 + 0.9 * k);
          puff.material.uniforms.uOpacity.value = smoothstep(0.03, 0.16, t) * 0.92;
          puff.material.uniforms.uDissolve.value = smoothstep(0.5, 1.85, t);
        }
        bits.at(t, 1.6);
        strike(at, 1, clamp01(t / 0.6), t < 0.05 ? 1 : 0, 3);
      });
    },
    shield(position, seconds = 3, { radius = 1.9 } = {}) {
      const dome = mesh(createEnergyDomeGeometry(radius), createEnergyDomeMaterial(atlas.noise, { depthShared }), 2);
      dome.material.forceSinglePass = false;   // round: back first, then front
      return play(position, seconds, [dome], t => {
        dome.scale.setScalar(0.2 + 0.8 * easeOutExpo(t / 0.35));
        dome.material.uniforms.uTime.value = t;
        dome.material.uniforms.uOpacity.value = pulseEnvelope(t, -0.01, 0.12, seconds - 0.45, seconds) * 0.8;
      });
    },
    slash(position, { turn = -0.5, colors = ['#0a5e78', '#22e4c8', '#f4ffea'] } = {}) {
      const at = position.clone(), [colorOuter, colorMid, colorHot] = colors;
      const blade = mesh(createArcRibbonGeometry({ radiusStart: 1.9, radiusEnd: 2.2, width: 0.9, arcAngle: Math.PI * 1.15, bankAngle: 0.2 }), createEnergyRibbonMaterial(atlas.noise, { colorOuter, colorMid, colorHot, hdrBoost: 2 }), 3);
      const tilt = new THREE.Group();
      tilt.add(blade);
      tilt.rotation.set(0.35, 0, turn);
      return play(position, 0.55, [tilt], t => {
        blade.rotation.y = 2.4 - 3.4 * easeOutExpo(t / 0.4);
        blade.material.uniforms.uTime.value = t;
        blade.material.uniforms.uOpacity.value = pulseEnvelope(t, -0.01, 0.03, 0.2, 0.55);
        blade.material.uniforms.uDissolve.value = smoothstep(0.15, 0.55, t) * 0.8;
        if (t > 0.08) strike(at, 0.35, clamp01((t - 0.08) / 0.35), t < 0.12 ? 0.8 : 0, 1);
      });
    },
    lightning(from, to) {
      const material = () => new THREE.MeshBasicMaterial({ color: new THREE.Color('#bfe9ff').multiplyScalar(2.6), transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending });
      const bolts = [0, 1, 2].map(() => createLightningStrip(phone ? 14 : 22, material())), end = to.clone(), start = from.clone();
      return play(new THREE.Vector3(), 0.7, bolts.map(b => b.mesh), t => {
        const beat = Math.floor(t * 24);   // jumps 24 times a second, like a drawn film
        bolts.forEach((b, i) => {
          b.update(start, end, { cameraPos: camera.position, seed: seed + beat * 31 + i * 977, jitter: i ? 0.5 : 0.28, widthStart: i ? 0.06 : 0.17, widthEnd: i ? 0.02 : 0.08 });
          b.mesh.material.opacity = (i ? 0.6 : 1) * pulseEnvelope(t, -0.01, 0.01, 0.42, 0.7);
        });
        strike(end, 0.5, clamp01(t / 0.4), t < 0.05 ? 0.9 : 0, 4);
      });
    },
    portal(position, seconds = 4) {
      const pool = mesh(createPolarRingGeometry(0.05, 2.3, 96, 14, 0.25), createGroundVortexMaterial(atlas.noise, { flowTex: atlas.flowmap, hdrBoost: 1.7 }), 1);
      pool.position.y = 0.06;
      return play(position, seconds, [pool], t => {
        const u = pool.material.uniforms;
        pool.scale.setScalar(easeOutExpo(t / 0.6) * (1 - 0.6 * smoothstep(seconds - 0.4, seconds, t)) + 0.001);
        u.uTime.value = t;
        u.uOpacity.value = 1 - smoothstep(seconds - 0.4, seconds, t);
      });
    },
    target(position, seconds = 1.6, { radius = 1.8, style = 1 } = {}) {
      const sign = mesh(new THREE.PlaneGeometry(radius * 2, radius * 2).rotateX(-Math.PI / 2), createSdfSigilMaterial({ style }), 1);
      sign.position.y = 0.07;
      return play(position, seconds, [sign], t => {
        sign.scale.setScalar(1.5 - 0.5 * easeOutCubic(t / 0.5));
        sign.material.uniforms.uTime.value = t * 0.6;
        sign.material.uniforms.uIntensity.value = pulseEnvelope(t, -0.01, 0.2, seconds - 0.25, seconds) * 1.5;
      });
    },
    update(seconds) {
      clock += seconds;
      wave.power = wave.progress = wave.frame = 0;
      for (const hit of [...live]) {
        hit.age += seconds;
        if (hit.age >= hit.seconds) hit.stop();
        else hit.look(hit.age);
      }
      const u = pass.uniforms, seen = wave.power > 0 && setImpactTargetWorldPos(pass, wave.from, camera);
      u.uShockwaveProgress.value = wave.progress;
      u.uShockwaveStrength.value = seen ? wave.power * (calm ? 0.3 : 1) : 0;
      u.uImpactMode.value = wave.mode;
      // More than three flashes a second can hurt people. None at all for who asked for less motion.
      const wanted = seen && !calm && wave.frame > 0;
      if (!wanted || clock - flashed > 0.09) flashing = false;
      if (wanted && clock - flashed > 0.4) { flashing = true; flashed = clock; }
      u.uImpactFrame.value = flashing ? wave.frame : 0;
    },
    depth() {
      if (!depthShared.uHasDepth.value || !live.size) return;
      const before = renderer.getRenderTarget();
      root.visible = false;   // what reads the distances must not be drawn into them
      renderer.setRenderTarget(target);
      renderer.clear();
      renderer.render(scene, camera);
      renderer.setRenderTarget(before);
      root.visible = true;
    },
    resize() {
      renderer.getDrawingBufferSize(size);
      target.setSize(size.x, size.y);
      depthShared.uResolution.value.copy(size);
      depthShared.uCameraNear.value = camera.near;
      depthShared.uCameraFar.value = camera.far;
      pass.uniforms.uAspect.value = size.x / Math.max(1, size.y);
    },
    dispose() { for (const hit of [...live]) hit.stop(); scene.remove(root); atlas.dispose(); target.depthTexture.dispose(); target.dispose(); pass.dispose(); },
  };
  api.resize();
  return api;
}
