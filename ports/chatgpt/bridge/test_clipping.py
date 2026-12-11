"""Regression fixture from the first 34-cell potion on a 32-cell frame."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pixelbanana/scripts/flow"))
from inbox_job import verify


class FrameTests(unittest.TestCase):
    def test_full_width_chest_and_overflow(self):
        image = ROOT / "examples/e2e_emerald_32x32.png"
        meta = dict(size=[32, 32], grid_ok=True, clean=True, split=1,
                    content=[32, 26], on_grid=[.986, 1.])
        frame = dict(size=[32, 26], content_size=[32, 26])
        info = dict(outside_frames=0, frames=[frame])
        self.assertTrue(verify({"size": 32}, meta, image, info)["passed"])
        info.update(outside_frames=14, frames=[dict(size=[24, 32], content_size=[24, 34])])
        result = verify({"size": 32}, meta, image, info)
        self.assertIn("art outside target frame", result["issues"])
