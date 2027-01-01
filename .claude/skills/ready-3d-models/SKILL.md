---
name: ready-3d-models
description: Use when a game or page needs 3D things without modelling them - animals that walk and run, trees, vegetables, flowers, rocks, cliffs, ground, rivers, bridges, tents, boats - or when new model packs come in. Not for loading and shrinking (`threejs-gltf-loading`) or own art (`create-game-assets`). Arabic - تصاميم جاهزة 3D، حيوانات، خضار، أشجار، قوارب.
---

# Ready 3D models

387 GLB files, 8 MB in all, low-poly, each whole in one file. All are CC0: free to use, sell and change, without naming
anybody ([where each came from](LICENSES.txt)). What each looks like: `previews/<section>.jpg`.

| Section | Files | In it |
|---|---|---|
| `animals` | 12 | cat, cow, dog, eagle, horse, llama, pig, piranha, pug, sheep, wolf, zebra, all with movements |
| `vegetables` | 27 | carrot, melon, pumpkin, turnip, corn growing in stages A to D, wheat, bamboo and leaf crops in A and B, field rows, mushrooms |
| `trees` | 72 | oak, pine, palm and others, stumps, logs; `_dark` and `_fall` are colours |
| `flowers-grass` | 26 | flowers in three colours, grass, bushes, cactus, water lilies |
| `rocks`, `cliffs` | 60, 56 | `rock_` is brown, `stone_` grey; cliff blocks that join, with caves, steps, waterfall |
| `ground` | 39 | tiles of grass, path and river that join, stepping stones, platforms |
| `bridges-fences` | 37 | bridges, fences, gate, sign, pots, statues |
| `camp` | 12 | tents, campfires, beds, canoe |
| `boats`, `harbour` | 33, 13 | rowing, sail, speed, fishing, tug and house boats, liner, cargo and ghost ship; buoys, containers, ramps, gates |

No people among them. For a person-like figure that moves, three.js carries `RobotExpressive.glb` (CC0, by Tomás Laulhé,
changed by Don McCurdy, 0.5 MB, 14 clips such as idle, walking, running, jump, wave, dance, death): copy it from
`https://raw.githubusercontent.com/mrdoob/three.js/r188/examples/models/gltf/RobotExpressive/RobotExpressive.glb`.
`Soldier.glb` and `Xbot.glb` from the same place come from Mixamo and are not CC0.

## Take one

```bash
python3 .claude/skills/ready-3d-models/scripts/models.py find oak cow      # size, triangles, clips
cp .claude/skills/ready-3d-models/models/animals/cow.glb PROJECT/assets/   # only what the scene uses
```

From another repository: `https://raw.githubusercontent.com/ahmeda1734/skills/main/.claude/skills/ready-3d-models/models/animals/cow.glb`.
Copy the file into the project; a game must not load it from there.

## Sizes and directions

- Feet at height 0, nose and bow towards +Z: `object.lookAt(target)` turns them the right way.
- Animals are in real metres (cow 1.5 high, cat 0.3). The Kenney things are toys on tiles of 1 × 1: `tree_oak` is 1.2
  high. In one scene, scale trees, rocks and fences by 3 to 4 and keep ground tiles on a grid of the same step.
- Two makers, one look: flat faces, plain colours. Kenney's green is turquoise. For other colours change
  `material.color`; the materials have names such as `grass`, `leafsGreen`, `woodBark`. The boats and `harbour` share one small
  picture instead.

## Movements

The clips stay on the spot; the code moves the animal. At these speeds, in metres a second, the feet do not slide:

| | Walk | WalkSlow | Run |
|---|---|---|---|
| cow | 0.8 | 0.7 | 2.7 |
| horse | 0.9 | 0.7 | 4.4 |
| llama | 1.1 | 0.65 | 4.2 |
| sheep | 0.85 | 0.55 | 3.7 |
| zebra | 0.8 | 0.55 | 3.7 |
| pig | 0.6 | 0.4 | 2.6 |
| pug | 0.17 | 0.11 | 0.7 |

Faster: `action.timeScale = speed / tableSpeed`. These seven also have `Idle`, `Jump`, `Death` (play it once with
`LoopOnce` and `clampWhenFinished`). Cat 0.12, dog 0.27 and wolf 0.38 have `Walking` and `Idle`, no run; twice as fast still
looks right. Eagle: `Flying`, and `Idle` sitting, where it hangs 0.65 m below its own zero, so lift it by that. Piranha:
`Swimming`, `Bite`.

## Many of one

A herd: `SkeletonUtils.clone` and one mixer each, up to about 30 on a phone. A forest: one draw call for each material,
whatever the number of trees:

```js
function scatter(gltf, places) {            // places: Matrix4 of every copy
  const all = new THREE.Group(), m = new THREE.Matrix4();
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse((o) => {
    if (!o.isMesh) return;
    const copies = new THREE.InstancedMesh(o.geometry, o.material, places.length);
    places.forEach((p, i) => copies.setMatrixAt(i, m.multiplyMatrices(p, o.matrixWorld)));
    copies.computeBoundingSphere();
    all.add(copies);
  });
  return all;
}
```

300 oaks and 5 cows walking: 18 draw calls, 63 000 triangles.

## A new pack comes in

1. Its licence first. CC0 and CC BY may stay (CC BY: the name into `LICENSES.txt` and into the game); «personal use only» or
   none stays outside.
2. More than 100 MB does not go into the repository: name its size and leave it out. Of a smaller one take the GLB, not FBX, OBJ
   and Blender copies. Every session clones the library, so shrink what is above 1 MB (`threejs-gltf-loading`).
3. `models.py fix SRC DEST` packs loose pictures in and switches metal off. Compare the colours with the maker's own picture:
   washed out means they were written as screen colours, then `--srgb`. Only Blender files: `scripts/blend_to_glb.py`
   (`pip install bpy`), then measure at which speed the feet do not slide.
4. Into the section whose word the person would say, or a new one. `models.py check` stays silent, a picture of the section
   into `previews/`, a line here, in [README.md](README.md) and in `LICENSES.txt`.
