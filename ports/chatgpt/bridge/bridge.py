"""Copy completed, explicitly named Flow downloads to a chosen Drive folder."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import time
import uuid

EXTENSIONS = {".png", ".webp", ".jpg", ".jpeg"}
SIGNATURES = (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")
def valid_image(p):
    with p.open("rb") as f:
        h = f.read(12)
    return h.startswith(SIGNATURES) or (h[:4] == b"RIFF" and h[8:12] == b"WEBP")

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def scan(source, inbox, prefixes, previous):
    current = {}
    for p in source.iterdir():
        try:
            if p.is_symlink() or not p.is_file() or p.suffix.lower() not in EXTENSIONS:
                continue
            if not any(p.name.casefold().startswith(a.casefold()) for a in prefixes):
                continue
            st = p.stat()
            key = (st.st_size, st.st_mtime_ns)
            current[p.name] = key
            if not st.st_size or previous.get(p.name) != key or not valid_image(p):
                continue
            dest = inbox / p.name
            if dest.exists():
                if digest(p) == digest(dest): continue
                dest = inbox / (p.stem + "-" + digest(p)[:12] + p.suffix)
                if dest.exists(): continue
            tmp = inbox / (".pixelbanana-" + uuid.uuid4().hex + ".partial")
            try:
                shutil.copyfile(p,tmp)
                after = p.stat()
                if (after.st_size, after.st_mtime_ns) != key or digest(p) != digest(tmp):
                    continue
                # No overwrite: unique name if another process creates destination.
                if dest.exists():
                    continue
                os.rename(tmp,dest) if os.name == "nt" else os.link(tmp,dest)
                print(f"Copied: {p.name} -> {dest.name}",flush=True)
            finally:
                tmp.unlink(missing_ok=True)
        except (OSError, ValueError) as e:
            print(f"Skipped {p.name}: {e}",flush=True)
    return current

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source",type=Path,default=Path.home()/"Downloads")
    ap.add_argument("--inbox",type=Path,required=True)
    ap.add_argument("--prefix",action="append",required=True)
    args=ap.parse_args()
    src=args.source.expanduser().resolve(); dst=args.inbox.expanduser().resolve()
    if not src.is_dir() or not dst.is_dir() or src==dst or not all(x.strip() for x in args.prefix):
        ap.error("Use distinct existing directories and nonempty explicit prefixes.")
    if dst.name != "PixelBanana-Flow-Inbox":
        ap.error("Choose the existing PixelBanana-Flow-Inbox folder.")
    print(f"Watching: {src}\nCopying only {args.prefix} to {dst}",flush=True)
    previous={}
    try:
        while True:
            previous=scan(src,dst,args.prefix,previous)
            time.sleep(2)
    except KeyboardInterrupt:
        print("Stopped.")
if __name__=="__main__": main()
