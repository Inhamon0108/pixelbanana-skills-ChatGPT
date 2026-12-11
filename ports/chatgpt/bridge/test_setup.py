import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from configure import install


class Setup(unittest.TestCase):
    def test_private_install(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            inbox = root / "PixelBanana-Flow-Inbox"
            (inbox / "Outbox").mkdir(parents=True)
            (root / "Downloads").mkdir()
            cfg = dict(inbox=str(inbox), downloads=str(root/"Downloads"),
                       editor_url="https://flow.google.com/project/demo/edit/demo",
                       inbox_url="https://drive.google.com/drive/folders/demo",
                       outbox_url="https://drive.google.com/drive/folders/different")
            dest = root / "private"
            with self.assertRaises(ValueError):
                install(cfg | dict(outbox_url=cfg["inbox_url"]), dest)
            install(cfg, dest)
            with self.assertRaises(FileExistsError):
                install(cfg, dest)
            settings = json.loads((dest/"pixelbanana/references/flow.local.json").read_text())
            self.assertEqual(settings["outbox_path"], str(inbox/"Outbox"))
            self.assertNotIn("downloads", settings)
            compile((dest/"start.py").read_text(), "start.py", "exec")
