---
name: designing-game-effects
description: Use when a hit, spell, explosion or other game effect must be designed, or looks like a flat sticker or a white blob - timing, layers, shape change, judging it from frames. Not for shake and hit-stop (`game-feel`) or finished effects (`ready-3d-effects`, `pixelfx`). Arabic - تصميم مؤثر، ضربة، انفجار، سحر.
---

# Designing a game effect

From [effekseer-vfx-skill](https://github.com/kanaworksai-hue/effekseer-vfx-skill) (ffed40b, 2026-12-28, MIT,
`LICENSE` beside this page): its craft pages and review rubric, in our words and for any engine, 2D or 3D. Its
program is not copied.

A picture that only changes colour, grows and fades reads as a sticker. An effect has a time order, light and
dark layers, a shape that changes, uneven speed and an answer from the screen.

## First, in a few lines

Write what it is for, what the eye reads first, its size beside a character, the moment of contact and what is
left at the end. Then three key pictures: the first that can be recognised, the body taking over from the flash,
the last remains. «A tilted arc across the chest, fire peeling off its lower edge and rising, ending in embers»
guides code; «cool fire slash» does not.

| Purpose | Read first | Size and what stays clear |
|---|---|---|
| frequent hit | small burst, short lines in the hit's direction | on the hit point, never over the whole body |
| slash | tilted arc with a hot edge | passes through the target, empty space inside the arc |
| explosion | a volume bursting from the point | grows, lifts, leaves remains |
| lasting (shield, aura) | steady outline round the owner | not the brightest thing, the owner seen inside |

## Time, in frames at 60 a second

| Phase | Frames | What happens |
|---|---|---|
| warning | 2–14 | a small glow shrinking, a ring on the ground; heavier hits warn longer |
| contact | 2–5 | a white star 1.5–2 times the body, gone at once |
| body | 8–20 | the shape pops in, then eats itself away; a ring spreads |
| secondary | 10–40 | sparks, debris, tongues, with gravity, rise or swirl |
| going | 20–60 | smoke and embers cooling; most of the whole |

Heals and shields have no contact: a slow fade in, a small overshoot. A charge is the reverse: a long drawing
in, one flash at release. A thrown thing has a head that follows it and a trail that stays where it was born;
its impact is a second effect.

## Layers, shape, movement

- **Core** small, hottest, short. **Body** saturated, names the element, still there after the flash. **Dark**
  sets the body off, drawn with normal blending (adding black adds nothing). **Matter**, smoke and shards, gives
  weight. A second hue needs a job.
- Judge the layers in grey. If core, body and background are all near white, more orange particles will not
  bring the shape back. On a bright background added light washes to white: give the body a solid blend and
  keep adding light for the core.
- Change the shape itself (eaten from its thinnest parts, swept, twisted, flowing), not only size and opacity.
  Particles burst fast, then hang.
- Two elements differ in at least three of shape, motion, rhythm, material and secondary, never by colour alone:

| | shape | motion | secondary |
|---|---|---|---|
| physical | jagged burst, speed lines | out, then droop; shortest, 0.3–0.65 s | sparks, dust |
| fire | billows, tongues | rises | embers, dark smoke |
| ice | prisms, shards | overshoots, holds, shatters | falling shards, low cold mist |
| lightning | jagged line | does not travel; strikes again, mirrored | ground cracks, crawling arcs |
| dark | vortex, black core | draws inward, one release | motes pulled in |
| holy | seal, pillar | straight up or down | rings, twinkles |
| poison | cloud, bubbles | slow drift, sinks; slowest, about 2 s | bubbles, spores |

First particle budget: hit 60, thrown 100, element skill 150, boss 250; at most three screen-sized adding layers
at once.

## When it looks wrong

| Seen | Change |
|---|---|
| a white blob hides everything | switch off glow, contact and doubled adding layers one at a time to find it; shorten the contact; cool the body to orange sooner |
| only small dots after the flash | one full layer that lives long enough to carry the middle |
| a trail like a plastic tube | uneven lengths, widths and gaps; a short hot tail and a long soft one |
| an empty end | smoke played out early or too close to the background; a longer duration alone adds emptiness |
| the dark layer reads as a hole or smear | match its angle and timing to the body before lowering its opacity |
| a slash like a sticker | a real tilted plane, a sweep, particles thrown along it |

## Judge it from pictures

A still cannot show rhythm. Step the effect frame by frame, capture from first light to past the end, lay the
frames in one strip and look. Score 0–3: readable at once; contact brightest and 2–5 frames; layers at the
strongest frame; the shape changes; motion fits the element; sits on the target; the end still moves;
recognisable in grey; all layers one style. For any score under 2 change one thing, the worst, and look again.
Also wrong: near white for more than 12 frames, nothing left to see in the last third. The maker judges badly:
the person, or a helper they asked for, gets the pictures only.

Shake and hit-stop are in `game-feel`. Photographic fire, hard-edged cartoon, giants, painted textures and
combos: [looks](references/looks.md). For a Godot 4 project the program behind the source above builds
Effekseer effects and films them, and makes video flipbooks for Unity too (needs an Apple-chip Mac or
Windows): read all of it before it runs.
