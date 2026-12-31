---
name: ready-sounds
description: Use when a game or video needs recorded sounds that can be taken at once - farts, water splash, bubbles, rain, slime, hits, breaking glass and wood, bang, cannon, fireworks, gun shot. Not for sounds made in code (`making-funny-sounds-in-code`) or balancing them (`audio-design`). Arabic - أصوات جاهزة، فارت، طشّة ماي، ضربة، تكسير، فقاعات، مطر، سلايم، انفجار، مدفع، إطلاقة.
---

# Ready sounds

153 recorded sounds, 1.7 MB in all, MP3 so that every phone plays them. All CC0: free, also to sell, without naming anybody
([LICENSES.txt](LICENSES.txt)).

| Folder in `sounds/` | Files | Length |
|---|---|---|
| `fart` | `fart1` to `13`; 4 and 8 are the long ones | 0.3 to 3.8 s |
| `splash` | `splash1` to `15` | 0.2 to 1.1 s |
| `slime` | `slime1` to `16`, wet and sticky, part of them real slime | 0.2 to 0.6 s |
| `bubble` | `bubble1` to `3` | 0.3 to 0.55 s |
| `bang`, `cannon`, `shot` | 10, 5, 3 | 0.5 to 0.9, 0.6 to 1.05, 0.25 to 0.35 s |
| `firework` | `firework1` to `6` | 0.7 to 2.1 s |
| `hit` | `hit1` to `13` | 0.1 to 0.5 s |
| `glass`, `wood`, `rock`, `metal` | `glass-breaking1` to `6`, `-falling1` to `4`, `-hit1` to `2`, the others the same way (metal only falling and hit) | 0.1 to 0.8 s |
| `breaking`, `falling`, `misc` | 3, 7, 7 of mixed things | 0.1 to 1.2 s |
| `loops` | `water1` to `3`, `bubbles1`, `bubbles2`, `rain`, `fireworks` | 3.4 to 14.9 s, without a seam |

Copy only what the game uses. The silence at the start is cut off, so a sound comes with the hit; short ones are brought to
the same loudness, loops lie 13 dB lower as background; one channel, so that a place in the world can be given to them.

## Play

```js
const ctx = new AudioContext(), sounds = {};
addEventListener('pointerup', () => ctx.resume());           // a phone is silent until the first touch
const load = async (name, url) => { sounds[name] = await ctx.decodeAudioData(await (await fetch(url)).arrayBuffer()); };

function play(name, { volume = 1, loop = false } = {}) {
  const source = ctx.createBufferSource(), gain = ctx.createGain();
  source.buffer = sounds[name];
  gain.gain.value = volume;
  source.connect(gain).connect(ctx.destination);
  if (loop) { source.loop = true; source.loopStart = 0.12; source.loopEnd = 0.12 + LOOP[name]; }
  else source.playbackRate.value = 0.92 + Math.random() * 0.16;   // the same splash never twice
  source.start(0, loop ? 0.12 : 0);
  return source;                                             // .stop() ends a loop
}
const LOOP = { water1: 3.380499, water2: 7.014127, water3: 3.541111, bubbles1: 4.407007, bubbles2: 7.333537, rain: 6.826553, fireworks: 14.893175 };
```

MP3 puts a little silence around every file, and a loop from end to start would click. So each loop holds a tenth of a second
more on both sides, and `LOOP` is the true length of one round.

Repeated sounds: choose one of several at random and never the last one again. How loud each may be, and what steps back when
something important sounds: `audio-design`.

## More of them

Licence first: CC0 may come in here. Sounds that may be used in a game but not passed on as files go into the game
itself, not into this library and not into a public repository. Such a place is
[Mixkit](https://mixkit.co/free-sound-effects/fart/): 12 more farts, free, for the person to pick from.
