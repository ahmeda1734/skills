# One craft for several players, the server, ropes and cloth

Checked against Rapier 0.21.0 (Node 22, 4 cores, 2026-12-30); the numbers are measured, a phone is several times slower.
Rapier is free (Apache 2.0). Its home is [dimforge/rapier](https://github.com/dimforge/rapier), folder
`bindings/typescript`. The old `dimforge/rapier.js` stands still at 0.19.3: do not read examples or changes there.

## A craft that everybody pushes

Raft, sledge, sofa, balloon basket: one dynamic body, and each player is a push at a point of it. The push at a seat both
drives and turns, so steering comes out of who pushes, without any steering code. The players are drawn on it and have no
body of their own until they fall off.

```js
import RAPIER from '@dimforge/rapier3d-compat';
await RAPIER.init();

const STEP = 1 / 60, HALF = { x: 1.5, y: 0.15, z: 2 }, WATER = 1000, DRAG = 250;
const VOLUME = 8 * HALF.x * HALF.y * HALF.z;
const CORNERS = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, z]) => ({ x: x * HALF.x * 0.9, y: 0, z: z * HALF.z * 0.9 }));

function turn(q, v) { // a vector of the craft in the world
  const tx = 2 * (q.y * v.z - q.z * v.y), ty = 2 * (q.z * v.x - q.x * v.z), tz = 2 * (q.x * v.y - q.y * v.x);
  return {
    x: v.x + q.w * tx + q.y * tz - q.z * ty,
    y: v.y + q.w * ty + q.z * tx - q.x * tz,
    z: v.z + q.w * tz + q.x * ty - q.y * tx,
  };
}
const pointOf = (body, v) => {
  const p = body.translation(), r = turn(body.rotation(), v);
  return { x: p.x + r.x, y: p.y + r.y, z: p.z + r.z };
};

export function makeCraft(world) {
  const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, 0.2, 0)
    .setAngularDamping(0.5).setCanSleep(false)); // asleep it would not feel the water
  world.createCollider(RAPIER.ColliderDesc.cuboid(HALF.x, HALF.y, HALF.z).setMass(400).setFriction(0.3), body);
  return body;
}

// Water: each corner is lifted by how deep it is, and braked. waterAt(x, z) gives the height, so waves need nothing more
export function float(body, waterAt) {
  for (const corner of CORNERS) {
    const at = pointOf(body, corner);
    const under = Math.min(1, Math.max(0, (waterAt(at.x, at.z) - (at.y - HALF.y)) / (2 * HALF.y)));
    if (!under) continue;
    const v = body.velocityAtPoint(at);
    body.applyImpulseAtPoint({
      x: -v.x * DRAG * 0.3 * under * STEP,
      y: (under * VOLUME / 4 * WATER * 9.81 - v.y * DRAG * 4 * under) * STEP,
      z: -v.z * DRAG * 0.3 * under * STEP,
    }, at, true);
  }
}

// seats: { x, z } on the craft, yaw where the player faces (0 = ahead, -z), power 0 to 1
export function push(body, seats, newton = 250) {
  for (const seat of seats) {
    if (!seat.power) continue;
    const dir = turn(body.rotation(), { x: -Math.sin(seat.yaw), y: 0, z: -Math.cos(seat.yaw) });
    const force = newton * seat.power * STEP;
    body.applyImpulseAtPoint({ x: dir.x * force, y: 0, z: dir.z * force }, pointOf(body, { x: seat.x, y: HALF.y, z: seat.z }), true);
  }
}
```

Before each `world.step()`: `float(craft, waterAt)`, then `push(craft, seats)`. Impulses with `* STEP` are used on purpose:
`addForce` stays on the body until `resetForces`, and a forgotten one keeps pushing.

| Pushing for 3 s, 400 kg, 250 N each | Speed | Turned |
|---|---|---|
| one, front left | 1.6 m/s | 43° |
| two, left and right | 3.3 m/s | 0° |
| all four | 6.7 m/s | 0° |

So one alone gets nowhere straight and together it flies: that is the joke of such a game. `newton`, `DRAG` and the angular
damping are the three knobs. For fewer players raise `newton`, or two of them crawl where four race.

## On the server

- The same package runs in Node without changes. A course of 300 fixed blocks, 60 loose balls and one craft costs
  0.13 ms a step (99 of 100 under 0.4 ms), with five crafts 0.14 ms: at 60 steps a second about 1 % of one core a room.
- Loading is 70 ms, once per process. In the browser the package is 1.7 MB packed (4.3 MB unpacked). If only the server
  simulates, the page need not load it: send place, rotation and velocity of the craft, and draw between the last two.
- `world.takeSnapshot()` of that course is 161 KB, 3 ms to take and 8 ms to restore: for a checkpoint or a restart of the
  server, not for sending each tick. The restored world ran on without any difference for 5 s; the handles stay valid.
  A snapshot belongs to its version: none from before 0.21 can be read.
- `-simd-compat` ended 3 m away from the plain package after 25 s with the same input. If two machines must reach the same
  result, all of them use `@dimforge/rapier3d-deterministic-compat` in one version; it was as fast.

## Ropes, cloth, balloons

| Wanted | Use | Measured |
|---|---|---|
| a rope that never gets longer: tied players, an anchor | `world.createImpulseJoint(RAPIER.JointData.rope(4, a, b), bodyA, bodyB, true)`, the picture drawn as a curve | 0.01 ms, 4.00 m under 80 kg |
| a rope that lies over edges | `SoftBodyDesc.rope(start, end, n)`, last point tied with `soft.attachParticle(n - 1, body)` | it stretches: 4.4 m with 10 points, 7.3 m with 40. Few points for heavy loads, and a rope joint beside it as the limit |
| cloth that catches things: sail, trampoline, net | `SoftBodyDesc.cloth(origin, du, dv, nu, nv)` with `setPinnedParticles([...])` | 12x12 0.5 ms, 24x24 1.7 ms, 40x40 5 ms |
| balloon, jelly | `SoftBodyDesc.sphere(center, r, 2).setVolumeFactor(1.2)` | four of them 2 ms, at times 4 to 7 |

`const soft = world.createSoftBody(desc)`; `soft.particlePositions()` is one flat array of all points for the picture. Soft
bodies are new in 0.21 (24 September 2026). On phones keep them to one or two small ones, and when only the look
counts, move the points in a shader instead.

## Coming from an older version

- 0.20: the files of the `-compat` packages moved to `dist/`; links to a file on a CDN need `/dist/`.
- 0.20: against fixed colliders fast bodies are stopped without `setCcdEnabled` (80 m/s against a wall of 0.1 m held).
  Between two moving bodies it is still asked for.
- 0.20: the motors of a ball joint work (`configureMotorPosition(axis, …)`): dolls that hold themselves up.
- 0.21: `RigidBodySet.remove`, `ColliderSet.remove` and `PhysicsPipeline.step` take the soft bodies too. Whoever goes
  through `world` notices nothing.
