# The look of a video the person likes

From ECC `taste-distillation` ([affaan-m/ECC](https://github.com/affaan-m/ECC), 229a81a, MIT, `../LICENSE-ECC.txt`): its
free, local half. One fix of ours: the LUT it baked never moved black and white (`scripts/look/test_look.py`).

Words do not carry colours; numbers do. In their trials three paid generations, each asked for the colour more strongly,
never reached it, and one measured pass over the same footage did.

    python3 .claude/skills/editing-videos/scripts/look/mint.py --genre NAME --refs like1.mp4 like2.mp4
    python3 .claude/skills/editing-videos/scripts/look/apply_look.py stylepacks/NAME mine.mp4 graded.mp4 --strength 0.8

Needs `pip install numpy opencv-python-headless scenedetect` and ffmpeg, all free. Tried 2027-01-01 with OpenCV 5.1 and
scenedetect 0.7.4. Run both inside the project's folder: `stylepacks/` is written there.

- **References:** one to three videos of one look, not a mix. A screen recording does: what never moves (bars, app
  buttons' frame) is left out of the measuring.
- **What comes out:** `grade.json`, the colours in five zones of brightness (medians, so one loud frame does not set the
  target); `cadence.json`, how long the shots run and how much that varies; `look.cube`, a first node for DaVinci
  Resolve and not the result; `stills/`.
- **Order:** grade the filmed files first and let the edit file name the graded copies, so captions and cards keep
  their own colours. The sound comes along unchanged.
- **Speed:** the default moves every pixel; `--lut` is much faster and changes colour and black and white the same way.
- **Pace:** give the edit the spread in `cadence.json`, not only its mean. Even shots at the right average read as
  another film.
- **Look at stills of both.** The printed numbers can be right on a broken picture. When skin or a product changes
  colour, lower `--strength`: what is for sale keeps its true colour.

Their other half, new shots in the look from paid video models, was not brought.
