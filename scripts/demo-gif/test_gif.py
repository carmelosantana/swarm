#!/usr/bin/env python3
"""Verification checks for Swarm demo GIFs. Run: python3 scripts/demo-gif/test_gif.py"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
ASSETS = HERE.parents[1] / "assets"
TMP = Path(tempfile.mkdtemp())
PAPER = {(0xEC, 0xE6, 0xD8), (0x1B, 0x1A, 0x17), (0xF4, 0xF0, 0xE5), (0x5A, 0x56, 0x4D)}


def run(*args):
    return subprocess.run(
        [sys.executable, str(HERE / "make_gif.py"), *map(str, args)],
        capture_output=True,
        text=True,
    )


def decode(path):
    im = Image.open(path)
    frames, ms = [], []
    for n in range(im.n_frames):
        im.seek(n)
        ms.append(im.info["duration"])
        frames.append(im.convert("RGB"))
    return im, frames, ms


def changed(a, b):
    """Share of native 400x240 pixels that differ between two frames."""
    x, y = (f.resize((400, 240), Image.Resampling.NEAREST).tobytes() for f in (a, b))
    return sum(x[i:i + 3] != y[i:i + 3] for i in range(0, len(x), 3)) / 96000


class HappyPath(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ASSETS / "swarm-demo-paper.gif"
        cls.im, cls.frames, cls.ms = decode(cls.path)

    def test_size_frames_weight_loop(self):
        kb = self.path.stat().st_size / 1024
        self.assertEqual(self.im.size, (800, 480))
        self.assertTrue(24 <= len(self.frames) <= 60)
        self.assertLessEqual(kb, 400)
        self.assertEqual(self.im.info["loop"], 0)

    def test_every_pixel_is_brand_palette(self):
        seen = {c for f in self.frames for _, c in f.getcolors(maxcolors=1 << 20)}
        self.assertEqual(seen, PAPER)

    def test_pixels_are_sharp_2x_blocks(self):
        for f in self.frames[::7]:
            small = f.resize((400, 240), Image.Resampling.NEAREST)
            self.assertEqual(small.resize(f.size, Image.Resampling.NEAREST).tobytes(), f.tobytes())

    def test_it_really_animates_and_loops_softly(self):
        diffs = [changed(a, b) for a, b in zip(self.frames, self.frames[1:])]
        self.assertGreater(min(diffs), 0)
        self.assertGreater(max(diffs), 0.10)
        self.assertLess(changed(self.frames[-1], self.frames[0]), 0.15)

    def test_decoded_frames_match_the_renderer(self):
        sys.path.insert(0, str(HERE))
        import make_gif

        size, rgb, src = make_gif.build("paper", 60)
        pal = [v for c in rgb for v in c]
        for n, (data, ms) in enumerate(src):
            want = Image.frombytes("P", size, data)
            want.putpalette(pal)
            self.assertEqual(want.convert("RGB").tobytes(), self.frames[n].tobytes(), f"frame {n}")
            self.assertEqual(ms, self.ms[n])


class Boundary(unittest.TestCase):
    def test_two_frame_ink_build(self):
        out = TMP / "ink2.gif"
        r = run("--theme", "ink", "--frames", 2, "--out", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        im, frames, _ = decode(out)
        self.assertEqual((im.size, len(frames)), ((800, 480), 2))
        self.assertGreater(changed(*frames), 0)
        self.assertEqual(frames[0].getpixel((4, 470)), (0x1B, 0x1A, 0x17))

    def test_bad_arguments_exit_2_and_write_nothing(self):
        out = TMP / "never.gif"
        for bad in (("--frames", 1), ("--frames", 61), ("--frames", "x"), ("--theme", "rainbow")):
            self.assertEqual(run(*bad, "--out", out).returncode, 2, bad)
        self.assertFalse(out.exists())

    def test_no_personal_emails_in_generator(self):
        for f in ("make_gif.py", "pixelkit.py", "gifwrite.py"):
            text = (HERE / f).read_text()
            self.assertIsNone(re.search(r"[\w.]+@[\w]+\.\w+", text), f)


if __name__ == "__main__":
    unittest.main(verbosity=2)
