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

    def test_download_route_and_private_paths(self):
        from configure import diagnose, validate
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            inbox, source = root / "PixelBanana-Flow-Inbox", root / "Downloads"
            inbox.mkdir()
            source.mkdir()
            cfg = dict(downloads=str(source), inbox=str(inbox), canvas_route="download",
                       editor_url="https://flow.google.com/project/demo/edit/demo",
                       inbox_url="https://drive.google.com/drive/folders/inbox",
                       outbox_url="https://drive.google.com/drive/folders/outbox")
            diagnose(cfg)
            self.assertFalse(list(source.iterdir()) + list(inbox.iterdir()))
            self.assertEqual(validate(cfg)[2]["outbox_path"], str(source.resolve()))
            for bad in (dict(canvas_route="sync"), dict(outbox_url=""),
                        dict(canvas_route="unknown"), dict(outbox_url=cfg["inbox_url"]+"/")):
                with self.assertRaises(ValueError):
                    validate(cfg | bad)
            with self.assertRaises(ValueError):
                install(cfg, inbox / "private")

    def test_clean_install_and_bridge(self):
        import subprocess
        import time
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            dest = root / "Private copy"
            inbox, source = root / "PixelBanana-Flow-Inbox", root / "Downloads"
            inbox.mkdir()
            source.mkdir()
            cfg = dict(downloads=str(source), inbox=str(inbox),
                       editor_url="https://flow.google.com/project/demo/edit/demo",
                       inbox_url="https://drive.google.com/drive/folders/inbox")
            config = root / "config.json"
            config.write_text(json.dumps(cfg), encoding="utf-8-sig")
            installer = Path(__file__).resolve().parents[1] / "configure.py"
            subprocess.run([sys.executable, str(installer), str(config), str(dest)],
                           cwd=root, check=True)
            baseline = root / "baseline.json"
            baseline.write_text('{"files":[]}', encoding="utf-8")
            prep = dest / "pixelbanana/scripts/flow/prepare.py"
            job = json.loads(subprocess.check_output(
                [sys.executable, str(prep), "test", "32", str(baseline)], cwd=root))
            png = Path(job["canvas"]).read_bytes()
            name = job["title"] + ".png"
            (source / name).write_bytes(png)
            # Run the installed watcher in a child we can reliably terminate on Windows.
            with subprocess.Popen([sys.executable, str(dest/"bridge.py"), "--source",
                                   str(source), "--inbox", str(inbox), "--prefix",
                                   "PixelBanana-"], cwd=root) as proc:
                try:
                    deadline = time.monotonic() + 15
                    while not (inbox/name).exists() and time.monotonic() < deadline:
                        self.assertIsNone(proc.poll())
                        time.sleep(.2)
                    self.assertEqual((inbox/name).read_bytes(), png)
                finally:
                    proc.terminate()
