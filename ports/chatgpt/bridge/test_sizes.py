"""Offline test of real grid encoding and decoding using synthetic cell data."""
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pixelbanana/scripts/flow"))
from prepare import prepare
from finish import finish
from inbox_job import load


class GridRoundTrip(unittest.TestCase):
    def test_sizes(self):
        for size in (16, 32, 64, 128, 256):
            with self.subTest(size=size), tempfile.TemporaryDirectory() as folder:
                job = prepare("test icon", size, {"files": []}, Path(folder))
                home, name = Path(job["work"]), job["job"]
                spec = load(home / "templates/gemini" / (name + ".json"))
                self.assertEqual(spec["frame"], [size, size])
                self.assertTrue(Path(job["prompt"]).is_file())
                with Image.open(job["canvas"]) as canvas:
                    self.assertEqual(canvas.size, (2048, 2048))
                cells = Image.new("RGB", tuple(spec["cells"]), "#ff00ff")
                x, y, _, _ = spec["frames"][0]
                for i in range(2, size-2):
                    for j in range(2, size-2):
                        cells.putpixel((x+i, y+j), (18, 48 + 80*((i+j)%2), 80))
                if size == 128:
                    # A violet gem directly touching the chroma key.
                    cells.putpixel((2, 64), (171, 62, 216))
                raw = home / "fixture.png"
                cells.resize(tuple(spec["size"]), Image.Resampling.NEAREST).save(raw)
                item = dict(title=job["title"] + "_abc.png", id="new",
                            mime_type="image/png", size=raw.stat().st_size)
                result = finish(home / "manifest.json", {"files": [item]}, raw)
                self.assertTrue(result["passed"], result)
                self.assertTrue(Path(result["preview"]).is_file())
                self.assertEqual(result["receipt"]["id"], "new")
                if size == 128:
                    with Image.open(result["png"]) as sprite:
                        r, g, b, a = sprite.getpixel((2, 64))
                        self.assertEqual(a, 255)
                        self.assertTrue(b > r > g)
