#!/usr/bin/env python3
"""Ours: put a measured look (a pack from mint.py) on a clip, and say how close it came.

    python3 apply_look.py stylepacks/NAME clip.mp4 out.mp4 [--strength 0.8] [--lut]

Default: every pixel of every frame is moved (most exact, a few seconds of work for each second of video).
--lut: measure the clip, bake a 3D LUT for it and let ffmpeg apply it (much faster).
"""
import argparse
import sys
from pathlib import Path

from taste import frames, grade


def show(name, s):
    zones = " ".join(f"({z[0]:+.0f},{z[2]:+.0f})" for z in s.zones)
    print(f"{name:7} contrast {s.contrast:5.1f}  black {s.black_point:5.1f}  white {s.white_point:5.1f}  "
          f"saturation {s.saturation:5.1f}  zones (a,b) {zones}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pack", help="folder made by mint.py, holding grade.json")
    ap.add_argument("clip")
    ap.add_argument("out")
    ap.add_argument("--strength", type=float, default=1.0, help="0-1, how far towards the look")
    ap.add_argument("--lut", action="store_true", help="bake a LUT for this clip instead of moving every pixel")
    a = ap.parse_args()
    target = grade.load_stats(Path(a.pack) / "grade.json")
    if Path(a.out).resolve() == Path(a.clip).resolve():
        sys.exit("out must not be the clip itself")
    if a.lut:
        grade.grade_clip_adaptive(a.clip, a.out, target, strength=a.strength,
                                  keep_lut=Path(a.out).with_suffix(".cube"))
    else:
        grade.grade_clip_direct(a.clip, a.out, target, strength=a.strength)
    show("look", target)
    show("before", grade.analyze(frames.sample_frames(a.clip, n=24)))
    show("after", grade.analyze(frames.sample_frames(a.out, n=24)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
