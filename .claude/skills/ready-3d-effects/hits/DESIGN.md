# A hit of one's own

Out of the three pages of `threejs-aaa-vfx-builder` (threejs-game-skills, def2d5b, MIT), shortened, with what our tests showed.

## Five beats

A hit that has the same strength from beginning to end looks weak, whatever the shader. Shares of the whole time:

| Beat | Share | What happens |
|---|---|---|
| Gathering | 15–25 % | light and sparks run into the hand or the muzzle |
| Warning | 10–20 % | the shape on the floor says where it will land, so that people can run |
| Silence, then the blow | 5–12 % | 50 to 110 ms of almost nothing, then 1 to 3 pictures at two to three times the strength |
| Work | 30–45 % | the shape everybody recognizes the hit by |
| Cooling | 15–25 % | smoke, embers, a burnt mark, light sinking to 0. Nothing disappears at once |

A quick blow such as `slash` keeps only silence, blow and cooling. A hit that others must dodge needs the warning: put
`target()` before it.

## Shape

- Each hit gets its own outline: rail, cone, cage, chain, wave, swarm, pillar, crack in the floor. The same glowing ring in six
  colours is one hit, not six.
- Three values: dark edge, middle, hot core. Switch the glow off: is it still clear what it is? Then it is good.
- Three to five layers: dark backing, main shape, pieces, light on the floor, wave over the picture.

## The parts

| File | Holds |
|---|---|
| `VfxTimeline.js` | curves (`easeOutExpo`, `pulseEnvelope`, `smoothstep`), `createSeededRng`: chance that repeats |
| `ProceduralVfxTextures.js` | `createVfxTextureAtlas`: noise, flow, smoke, star, painted once at the start |
| `VfxGeometry.js` | ring, arc, dome, beam, shard, stone, lightning strip that is changed and never built anew |
| `VfxShaders.js` | swirl on the floor, ribbon, dome, soft smoke, six signs (`style` 0 to 5) |
| `ImpactPostPass.js` | over the whole picture: wave, colour fringes, heat, lens, five kinds of flash |

A new hit is one more entry in `hits.js`: `play(position, seconds, meshes, t => { … })`. Everything is a function of `t`, nothing
is added up from picture to picture, no `Math.random()`. `play` frees geometry and materials at the end.

## Limits while everybody fights

| | PC | Phone |
|---|---|---|
| draw calls for hits | 45 | 20 |
| moving point lights | 3, waiting at strength 0 | 0 or 1 |
| see-through layers over the whole screen | 3 | 1 or 2 |

A blast here is 12 draw calls. Compile before the first one: play each hit once behind the loading screen, or the first
explosion stops the picture.

## Traps

- **The whole picture goes black for a moment** → one bad number (NaN) in a shader, spread by the glow:
  `threejs-postprocessing`, «Common Mistakes».
- **`Feedback loop` in the console, black smoke** → something that reads the distances was drawn into them. `depth()` hides
  the group `hits` for that; own meshes that read `depthShared` belong into that group.
- **The hit hides what matters** → it may never cover the player, the enemy's warning or the way out.
- The source says that `new EffectComposer(renderer)` cuts bright colours off. Not in r188: its buffers are half floats.
