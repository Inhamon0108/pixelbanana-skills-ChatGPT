"""Deterministic job correlation and quality gate for the Flow Inbox backend."""
import argparse
import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

PREFIX = "PixelBanana-"
IMAGE_TYPES = {"image/png", "image/webp", "image/jpeg"}

def fresh_job(subject, size, before):
    if not subject.strip() or size != 32:
        raise ValueError("Flow's existing reference has been validated for 32x32 only.")
    job = "flow_" + secrets.token_hex(8)
    return {"job": job, "title": PREFIX + job.replace("_", "-"),
            "subject": subject, "size": size,
            "created": datetime.now(timezone.utc).isoformat(),
            "before_ids": [f["id"] for f in before["files"]]}

def candidates(job, listing):
    # Require a unique job title, a new file ID, and a complete image.
    title = re.escape(job["title"])
    pattern = re.compile(r"^" + title + r"(?:_[a-zA-Z0-9]+)?\.(?:png|webp|jpe?g)$", re.I)
    return [f for f in listing["files"]
            if f["id"] not in job["before_ids"] and pattern.fullmatch(f["title"])
            and f.get("mime_type") in IMAGE_TYPES and int(f.get("size") or 0) > 0
            and f.get("can_download") is not False]

def verify(job, metadata, image):
    from PIL import Image
    issues = []
    if metadata.get("size") != [job["size"]]*2: issues.append("metadata size")
    if metadata.get("grid_ok") is not True: issues.append("off grid")
    if metadata.get("clean") is not True: issues.append("unclean read")
    if metadata.get("split") != 1: issues.append("split grid")
    scores = metadata.get("on_grid", [])
    if len(scores) != 2 or any(x < .9 for x in scores): issues.append("grid score")
    with Image.open(image) as im:
        if im.size != (job["size"],)*2: issues.append("image size")
        if im.mode != "RGBA": issues.append("not RGBA")
        else:
            alpha = im.getchannel("A")
            if not alpha.getbbox(): issues.append("empty sprite")
            if alpha.getextrema() != (0,255): issues.append("requires opaque foreground and transparency")
    return {"passed": not issues, "issues": issues, "visual_review_required": True}

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="command", required=True)
    new = subs.add_parser("new")
    new.add_argument("subject"); new.add_argument("size", type=int)
    new.add_argument("baseline"); new.add_argument("manifest")
    match = subs.add_parser("match")
    match.add_argument("manifest"); match.add_argument("listing")
    gate = subs.add_parser("verify")
    gate.add_argument("manifest"); gate.add_argument("metadata"); gate.add_argument("png")
    a = p.parse_args()
    if a.command == "new":
        result = fresh_job(a.subject, a.size, load(a.baseline))
        with Path(a.manifest).open("x", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
    elif a.command == "match":
        found = candidates(load(a.manifest), load(a.listing))
        result = {"status": "matched" if len(found)==1 else "pending" if not found else "ambiguous",
                  "matches": found}
    else:
        result = verify(load(a.manifest), load(a.metadata), a.png)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if a.command == "verify" and not result["passed"]: raise SystemExit(1)

if __name__ == "__main__":
    main()
