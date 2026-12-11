import tempfile, unittest
from pathlib import Path
from bridge import scan
class TestBridge(unittest.TestCase):
    def test_scope_and_dedupe(self):
        with tempfile.TemporaryDirectory() as t:
            src=Path(t)/"src";dst=Path(t)/"PixelBanana-Flow-Inbox";src.mkdir();dst.mkdir()
            raw=b"\x89PNG\r\n\x1a\n"+"test".encode()
            for n in ["PixelBanana-chest.png","private.png","PixelBanana-chest.png.crdownload"]:
                (src/n).write_bytes(raw)
            (src/"PixelBanana-pretend.png").write_bytes(b"bad")
            p=scan(src,dst,["PixelBanana-"],{})
            self.assertEqual(list(dst.iterdir()),[])
            p=scan(src,dst,["PixelBanana-"],p)
            self.assertEqual([x.name for x in dst.iterdir()],["PixelBanana-chest.png"])
            scan(src,dst,["PixelBanana-"],p)
            self.assertEqual(len(list(dst.iterdir())),1)
            self.assertTrue((src/"PixelBanana-chest.png").exists())
if __name__=="__main__": unittest.main()
