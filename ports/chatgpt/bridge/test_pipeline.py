"""Regression tests for Drive naming and uncropped frame verification."""
import hashlib
import sys
from PIL import Image
import tempfile
import unittest
from pathlib import Path

from bridge import scan

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pixelbanana/scripts/flow"))
import inbox_job as flow


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.job = flow.fresh_job("potion", 32, {"files": [{"id": "old"}]})
        self.name = self.job["title"] + "_abcd1234.png"
        self.png = ROOT / "examples/magic_potion_32x32.png"
        self.meta = dict(size=[32, 32], grid_ok=True, clean=True, split=1,
                         content=[24, 29], on_grid=[1., 1.])
        self.info = dict(outside_frames=0, frames=[dict(size=[24, 29], content_size=[24, 29])])

    def item(self, name, key="new"):
        return dict(id=key, title=name, mime_type="image/png", size="123")

    def test_collision_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/"src", Path(d)/"dst"
            src.mkdir()
            dst.mkdir()
            (src/self.name).write_bytes(self.png.read_bytes())
            chest = (ROOT / "examples/e2e_emerald_32x32.png").read_bytes()
            (dst/self.name).write_bytes(chest)
            state = {}
            for _ in range(3):
                state = scan(src, dst, ["PixelBanana-"], state)
            files = [self.item(p.name, "old" if p.name == self.name else "new")
                     for p in dst.iterdir()]
            self.assertEqual(len(files), 2)
            found = flow.candidates(self.job, dict(files=files))
            self.assertEqual(len(found), 1)
            self.assertEqual((dst/found[0]["title"]).read_bytes(), self.png.read_bytes())
            self.assertEqual((dst/self.name).read_bytes(), chest)

    def test_reject_wrong_results(self):
        files = [self.item(self.name, "old"), self.item(self.name + ".partial"),
                 self.item(self.name.replace(".png", "-abc.png")),
                 dict(self.item(self.name), size="0"), dict(self.item(self.name), can_download=False),
                 self.item("other.png")]
        self.assertFalse(flow.candidates(self.job, dict(files=files)))
        files.extend([self.item(self.name), self.item(self.name, "second")])
        self.assertEqual(len(flow.candidates(self.job, dict(files=files))), 2)

    def test_raw_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "raw.png"
            Image.new("RGB", (2048, 2048), "purple").save(path)
            suffix = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
            item = self.item(self.name.replace(".png", "-" + suffix + ".png"))
            item["size"] = path.stat().st_size
            listing = dict(files=[item])
            self.assertEqual(flow.check_raw(self.job, listing, path)["id"], "new")
            item["title"] = item["title"].replace(suffix, "000000000000")
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                flow.check_raw(self.job, listing, path)

    def test_real_sprite(self):
        self.assertTrue(flow.verify(self.job, self.meta, self.png, self.info)["passed"])

    def test_missing_and_overflow(self):
        for info in [{}, dict(self.info, outside_frames=14),
                     dict(self.info, frames=[dict(size=[24, 29], content_size=[24, 34])])]:
            self.assertFalse(flow.verify(self.job, self.meta, self.png, info)["passed"])

    def test_quality(self):
        for change in [dict(on_grid=[.89, 1]), dict(on_grid=[float("nan"), 1]),
                       dict(split=2), dict(clean=False), dict(size=[64, 64])]:
            self.assertFalse(flow.verify(self.job, self.meta | change, self.png, self.info)["passed"])

    def test_doubled_pixels_at_256(self):
        png = ROOT / "examples/magic_potion_256x256.png"
        frame = dict(size=[128, 186], content_size=[128, 186])
        info = dict(outside_frames=0, frames=[frame])
        meta = self.meta | dict(size=[256, 256], content=frame["size"], even=[.48, .48])
        job = dict(size=256)
        self.assertTrue(flow.verify(job, meta, png, info)["passed"])
        meta["even"] = [.94, .98]
        self.assertIn("doubled pixels", flow.verify(job, meta, png, info)["issues"])
