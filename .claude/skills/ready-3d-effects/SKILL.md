---
name: ready-3d-effects
description: Use when a three.js game or page needs finished water, snow, fireworks, smoke, an explosion, shield, sword slash, lightning, portal or target ring, or a hit that looks weak. Not for pixel art (`pixelfx`), shake and freeze (`game-feel`) or writing a shader from nothing (`threejs-shaders`). Arabic - مؤثرات جاهزة 3D، ماي، ثلج، دخان، ألعاب نارية، انفجار، درع، برق.
---

# Ready 3D effects

Running code for three.js r188, taken into a project as it is and then changed. Pictures: `previews/`.

| Folder | What | Weight | Phone |
|---|---|---|---|
| `labs/water` | a pond with waves, splashes, a floating ball, stones; nine looks: Realistic, Cel-shaded, Ukiyo-e, Pixelated, Bioluminescent, Synthwave, Lava, Ice, Swamp | 3.6 MB, of it 3.5 MB photographed stones | heavy: try on the real one |
| `labs/snow` | powder that sparkles, keeps footprints and fills again, spruces, mountains, five lights | 0.3 MB | `?quality=phone` |
| `labs/fireworks` | twelve layers of a night show over water, shells of many kinds, names written in the sky | 0.2 MB | `?quality=phone` |
| `smoke` | soft clouds on five sheets: `fart` (green), `puff` (white), `black`, `explosion`, `flash` | 0.9 MB | yes |
| `hits` | blast, shield, slash, lightning, portal, target ring for a game | 0.08 MB | `phone: true` |

`labs` is [dxu/wobble-fx](https://github.com/dxu/wobble-fx) at e0d4f9c, 2026-12-29, MIT ([labs/LICENSES.txt](labs/LICENSES.txt),
the stones are CC0 by Poly Haven). Changed: three.js comes from jsDelivr instead of a copy. Its fourth lab,
`realistic-water`, stayed there because its photographs weigh 45 MB; its water is the look «Realistic» here. The parts of
`hits` are the `vfx-kit` of [threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills) at def2d5b,
2026-12-10, MIT ([hits/LICENSE.txt](hits/LICENSE.txt)), turned from TypeScript into JavaScript; `hits.js`, which puts them
together, and `demo.html` are ours.

## Look first

`python3 -m http.server 8000 --bind 127.0.0.1` in this folder, then `/labs/water/`, `/labs/snow/`, `/labs/fireworks/`,
`/hits/demo.html`. For the person's phone the maker's own pages:
`https://dxu.github.io/wobble-fx/stylized-water/`, `…/snow/`, `…/fireworks/`.

`node scripts/try.mjs OUT` opens all of them in a browser, saves pictures and names every fault. No way to jsDelivr:
`npm i three@0.188.0` in a scratch folder and `--three THAT/node_modules/three`.

## A hit in the game

```js
import { createHits } from './hits/hits.js';
const hits = createHits({ renderer, scene, camera, phone, calm });   // calm: the person asked for less motion
composer.addPass(new OutputPass());
composer.addPass(hits.pass);              // after OutputPass: the wave and the flash bend the finished picture
hits.blast(position);  hits.slash(position);  hits.lightning(from, to);
hits.shield(position, 3);  hits.portal(position, 4);  hits.target(position, 1.6);
// each frame
hits.update(seconds);  hits.depth();  composer.render();
// after renderer.setSize and composer.setSize
hits.resize();
```

- `hits.update(0)` stands still, half the seconds is slow motion: a hit depends on nothing but its age.
- `depth()` draws the solid scene once more, only while a hit lives, so that smoke and shield end softly at the floor.
  `phone: true` leaves it out.
- Glow: `UnrealBloomPass(size, 0.35, 0.28, 1.05)`. From 1.05 on, only the hot core glows and not the whole scene.
- The full-screen flash comes at most once in 0.4 seconds, because more than three a second can hurt people. Keep that.
- An own hit, its beats and its limits: [hits/DESIGN.md](hits/DESIGN.md). The shake and the freeze: `game-feel`.

## Smoke

`fart`, `explosion` and `flash` hold 3 × 3 clouds, `puff` and `black` 5 × 5. By Kenney, CC0. Each cloud of a puff takes
another cell, grows, rises and fades:

```js
const sheet = new THREE.TextureLoader().load('smoke/fart.webp'), across = 3;
sheet.colorSpace = THREE.SRGBColorSpace;
function cloud(position) {
  const map = sheet.clone(), i = Math.floor(Math.random() * across * across);
  map.repeat.setScalar(1 / across);
  map.offset.set((i % across) / across, Math.floor(i / across) / across);
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false, rotation: Math.random() * 6 }));
  sprite.position.copy(position);
  return sprite;   // per frame: scale up, position.y up, material.opacity down; at the end material.dispose() and map.dispose()
}
```

Eight to twelve clouds make a good puff. More than about 60 at once: one `InstancedMesh` instead of sprites.

## A lab in the game

Each lab is a whole page and `NOTES.md` beside it explains every layer. Take the folder, keep what the scene needs and throw
away the rest: `breakdown.mjs` (the guided tour), the buttons of `index.html`, `style.css`.

- **Water.** A look is only settings: `looks.mjs` holds the nine, `settings.mjs` says what each number does. The water is
  `pond.mjs`, the waves `waves.js` (481 × 481 points; `?solver=cpu` shows it without the graphics card). Own ground instead
  of the stones: `shore.mjs`, and then `assets/` goes too.
- **Snow.** Read `snow/ground.mjs`, then `snow/tracks.mjs`. Lights are entries in `world/lights.mjs`.
- **Fireworks.** Read `fire/flight.mjs`, then `fire/sparks.mjs`. A new kind is an entry in `fire/shells.mjs`. Every spark's
  place comes from a formula and not from steps, so time runs backwards as well.
- Snow and fireworks are drawn by `picture.mjs`, which makes screen colours by itself: in a scene with its own
  `OutputPass` keep one of the two, or everything is converted twice and turns pale.
- Phones: `quality.mjs` holds two sets of numbers, `full` and `phone`. Measure on a real phone before promising it.
