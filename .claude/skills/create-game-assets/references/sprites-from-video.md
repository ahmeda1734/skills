# Character animation frames from an AI video

From [gam-skills](https://github.com/hyhy111/gam-skills) (528ba47, 2026-12-28, MIT, `../LICENSE-GAM.txt`), the
two prompt pages in our words. Its desktop app and the pages for it are not copied.

The way: one picture of the character on a flat background, then one video per action starting from that
picture, then frames taken out of it, background keyed away, all on one anchor. Picture and video models cost
money: say the price first.

## The first picture

- Whole body with both feet; standing naturally unless asked otherwise. Side view for a side game, three-quarter
  view for a top-down one. A heavy weapon rests on the shoulder or in both hands, its end behind the character
  and inside the frame.
- 16:9, the character 60 % of the height with the feet 5 % above the bottom edge, which leaves room for jumps
  and swings. Except for pixel art keep at least 400 px from head to feet after shrinking.
- Background by what will remove it: pure white with a strong matting model (BiRefNet); green `#00FF00` with a
  weaker one or when unsure. A character that has the background's colour family (cream cloak on white, green
  armour on green) keeps its colours and the background turns magenta `#FF00FF`.
- Say in the request that the character, clothes, props, shadows and highlights stay out of that colour family,
  and that nothing glows past the outline.

## Every video request says all of this

1. Keep the first picture's colours part by part (hue, saturation, brightness); light fixed, no regrading.
2. Keep style, line width, proportions, limbs, clothes and grip; one fixed camera, same view, size and foot
   line; body and weapon always inside the frame.
3. Only this character on the same still flat background: no new effects, glow, trails, particles, ground
   shadow, scene or text; no music, only the action's sounds. Effects are made apart
   (`designing-game-effects`).

## By action

One action per clip, 4 seconds unless asked otherwise.

- **Walk, run:** on the spot, feet alternating, body root centred. Seen from the side all motion stays in the
  picture plane, never toward the camera.
- **Strike:** say where the far end of the weapon starts, winds up, travels, stops and returns, on an arc in the
  picture plane; then back to idle.
- **Idle:** one or two pieces of cloth that are visible move slightly; body, breath, face and feet stay still;
  the end matches the start.
- **Jump:** short take-off, long hang (upper body leaning about 25°, arms back, legs slightly bent and apart),
  small soft landing; only the hang loops.
- **Death:** stays down, no loop.
- An end picture, where the model takes one, fixes the last pose.

## Keeping them one character

All actions of one view start from the same picture. Compare hair, skin and equipment colours across clips.
Mirroring moves the weapon to the other hand and flips marks, so make both directions when that matters. A loop
asked for is only a goal: watch the clip. Then the raster checks of the main page.
