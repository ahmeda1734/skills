# Filming a page as it is, and reading a reel

Both scripts are from [open-3d-skills](https://github.com/Moh4696/open-3d-skills) (abb53d2, 2026-11-30, MIT,
`../LICENSE-OPEN3D.txt`), unchanged, and so is `serve.py`. Open 3d's other pages stayed outside (the log says which).

## A smooth video of a page or a game

`film.cjs` wants a page with `window.seek(t)`. `record.py` takes any page: before the page's own scripts run it
swaps the clock, so that `performance.now`, `requestAnimationFrame`, CSS animation and `<video>` move by exactly
one frame per picture. A heavy scene that stutters on a screen recorder comes out smooth. Needs Playwright for
Python and ffmpeg, both free. No sound.

```bash
python3 .claude/skills/making-motion-graphics/scripts/record.py URL out.mp4 --seconds 12 --fps 8    # timing first
python3 .claude/skills/making-motion-graphics/scripts/record.py URL out.mp4 --seconds 12 --fps 60 \
  --size 360x640 --dpr 3 --ready "window.__ready === true" --scroll "0:0 2:0 9:100%" --pointer drift
```

- `--scroll` is `seconds:position` (pixels, `40%` or `2.5vh`); the same position twice holds still for reading.
- The page has already run a little before the first picture (10 frames with the usual `--settle`). What must
  start at zero starts from `window.__recordFrame(t)`, which the script calls before every picture; the same
  function can steer a camera. No keys or taps are pressed: a game plays itself there or not at all.
- `setTimeout` and `setInterval` keep real time. Anything delayed has to count on the page's clock.
- Black or old frames from WebGL: `preserveDrawingBuffer: true` while `window.__recording`.
- A page with video needs a server that answers Range requests, or every video holds one picture.
  `python3 -m http.server` does not; `scripts/serve.py FOLDER --port 8000` beside the script does.

## Somebody using the page: taps, typing, scrolling

`record.py` presses nothing. A walkthrough or a «how to use it» video is `scripts/walk.py`: a dot glides to each
place, taps, types and scrolls, at 1080×1920 MP4, no sound. The idea and the pauses are from `ui-demo` of
[affaan-m/ECC](https://github.com/affaan-m/ECC) (229a81a, 2027-01-01, MIT, `../LICENSE-ECC.txt`); the script is ours.

```bash
W=.claude/skills/making-motion-graphics/scripts/walk.py
python3 $W URL out.mp4 "tap:#start" "type:علي" "tap:text=إرسال" "scroll:600" --check   # every step finds its place?
python3 $W URL out.mp4 "tap:#start" "type:علي" "tap:text=إرسال" "scroll:600"           # then film
```

- Look at the page first and name what is there. A failed step lists what can be seen.
- One story: where one starts, the one thing done, what came of it. Extra waits with `wait:2`.
- A canvas game has no names to tap: `tap:@180,500`. No dragging.
- Filmed in real time, so a heavy scene stutters here; `record.py` does not.
- Whoever gets the video sees the screen: a test account and made-up names.
- A laptop instead of a phone: `--size 1280x720 --dpr 1.5`.

## Reading a reel whose look the person wants

```bash
python3 .claude/skills/making-motion-graphics/scripts/study_reference.py ref.mp4 study/ --every 2
```

It writes contact sheets of every second frame, a chart of motion, brightness and colour, and each shot's start,
end and pace. Needs ffmpeg, numpy and Pillow.

Look at every sheet: a handful of frames shows the looks, every second one shows how it moves, and that is usually
what was liked. It finds hard cuts only; builds, wipes and dissolves are read off the sheets. Then write one line
per shot (what is seen, what the camera does, how it hands over) and tell the person before building. Often found:
a shot speeds up into its cut, the next one starts mid-move and slows down, the camera rests while the thing
itself changes, and the last picture equals the first.
