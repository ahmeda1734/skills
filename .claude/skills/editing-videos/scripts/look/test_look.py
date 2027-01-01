"""Ours: a measured look must move another clip's black and white towards the reference, both ways.

    python3 test_look.py      (needs ffmpeg, numpy, opencv-python-headless, scenedetect)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from taste import frames, grade  # noqa: E402


def clip(path, source, filters):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", source, "-t", "1.5",
                    "-vf", filters + ",format=yuv420p", str(path)], check=True)


def measure(path):
    return grade.analyze(frames.sample_frames(path, n=12))


with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    clip(d / "ref.mp4", "testsrc2=s=320x568:r=24", "eq=contrast=1.3")
    clip(d / "mine.mp4", "testsrc=s=320x568:r=24", "eq=contrast=0.4:brightness=0.05")
    target, before = measure(d / "ref.mp4"), measure(d / "mine.mp4")
    assert before.black_point - target.black_point > 15, (before.black_point, target.black_point)
    grade.grade_clip_direct(d / "mine.mp4", d / "direct.mp4", target)
    grade.grade_clip_adaptive(d / "mine.mp4", d / "lut.mp4", target)
    # The direct way clips colours that do not fit, which holds its white back a little: closer is enough there.
    for name, point, share in (("lut.mp4", "black_point", 3), ("lut.mp4", "white_point", 3),
                               ("direct.mp4", "black_point", 3), ("direct.mp4", "white_point", 1)):
        after = measure(d / name)
        was = abs(getattr(before, point) - getattr(target, point))
        now = abs(getattr(after, point) - getattr(target, point))
        assert now < was / share, f"{name}: {point} stayed {now:.1f} away (was {was:.1f})"
print("ok")
