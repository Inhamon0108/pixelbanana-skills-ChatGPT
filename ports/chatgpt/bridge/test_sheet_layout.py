"""Offline checks for the animation source canvas and frame extraction."""
import sys
import unittest
from itertools import combinations
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[1] / "pixelbanana/scripts/pixelbanana-anim/lab/tools"
sys.path.insert(0, str(TOOLS))
import anim  # noqa: E402


class SheetLayoutTests(unittest.TestCase):
    def test_source_rectangles_leave_the_corner_clear(self):
        for slots in range(2, 10):
            for percent in (0, 10, 20, 35, 50):
                with self.subTest(slots=slots, percent=percent):
                    cells, px, rects = anim.layout(slots, 30, 28, percent)
                    self.assertEqual(cells * px, 2048)
                    self.assertEqual(len(rects), slots)
                    self.assertEqual(rects, sorted(rects, key=lambda r: (r[1], r[0])))
                    limit = cells * (100 - percent) // 100
                    for x, y, w, h in rects:
                        self.assertEqual((w, h), (30, 28))
                        self.assertTrue(0 < x < x + w < cells and 0 < y < y + h < cells)
                        self.assertTrue(x + w <= limit or y + h <= limit)
                    for (x, y, w, h), (u, v, _, _) in combinations(rects, 2):
                        self.assertTrue(abs(x - u) >= w + anim.GAP or abs(y - v) >= h + anim.GAP)

    def test_shift_only_when_needed(self):
        self.assertEqual(anim.layout(5, 18, 24), anim.layout(5, 18, 24, 0))
        cells, _, rects = anim.layout(6, 18, 24)
        self.assertEqual(cells, 64)
        self.assertEqual(rects[-1][1] + 24, 51)

    def test_crowded_grid_preserves_every_slot(self):
        self.assertEqual(anim.layout(4, 29, 29, 0)[0], 64)
        cells, _, rects = anim.layout(4, 29, 29)
        self.assertEqual((cells, len(rects)), (128, 4))
        self.assertIsNone(anim.layout(2, 255, 255))

    def test_six_poses_without_reference_or_corner_mark(self):
        cells, _, guides = anim.layout(7, 30, 28)
        sheet = np.zeros((cells, cells, 4), dtype=np.uint8)
        rects = []
        for i, (x, y, w, h) in enumerate(guides):
            rects.append((x, y, x + w, y + h))
            sheet[y + 8:y + 16, x + 8:x + 16] = (i, 0, 0, 255)
        # Place the mark inside the last padded extraction window but outside its guide.
        corner = cells - anim.corner_cells(cells, 20)
        sheet[corner:corner + 4, corner:corner + 4] = (255, 255, 255, 255)
        frames, notes = anim.split_frames(sheet, rects, [])
        self.assertEqual(notes, [])
        self.assertEqual(len(frames), 6)
        for i, frame in enumerate(frames, 1):
            pixels = frame[frame[..., 3] > 0]
            self.assertEqual(len(pixels), 64)
            self.assertTrue(np.all(pixels[:, 0] == i))
