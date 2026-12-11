"""Deterministic job correlation and quality gate for the Flow Inbox backend."""
import argparse
import hashlib
import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

PREFIX = "PixelBanana-"
SIZES = (16, 32, 64, 128, 256)
IMAGE_TYPES = {"image/png", "image/webp", "image/jpeg"}

def fresh_job(subject, size, before):
    if not subject.strip() or size not in SIZES:
        raise ValueError("Use 16, 32, 64, 128 or 256. Only 32 supports reference reuse.")
    job = "flow_" + secrets.token_hex(8)
    return {"job": job, "title": PREFIX + job.replace("_", "-"),
            "subject": subject, "size": size,
            "created": datetime.now(timezone.utc).isoformat(),
            "before_ids": [f["id"] for f in before["files"]]}

def candidates(job, listing):
    # Require a unique job title, a new file ID, and a complete image.
    title = re.escape(job["title"])
    pattern = re.compile(r"^" + title + r"(?:_[a-zA-Z0-9]+)?(?:-[0-9a-f]{12})?\.(?:png|webp|jpe?g)$", re.I)
    return [f for f in listing["files"]
            if f["id"] not in job["before_ids"] and pattern.fullmatch(f["title"])
            and f.get("mime_type") in IMAGE_TYPES and int(f.get("size") or 0) > 0
            and f.get("can_download") is not False]

def check_raw(job, listing, path):
    from PIL import Image

    matches = candidates(job, listing)
    if len(matches) != 1:
        raise ValueError("Expected exactly one new job result")
    item = matches[0]
    path = Path(path)
    if path.stat().st_size != int(item["size"]):
        raise ValueError("Unexpected download size")
    suffix = re.search(r"-([0-9a-f]{12})\.[^.]+$", item["title"], re.I)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if suffix and not digest.startswith(suffix.group(1).lower()):
        raise ValueError("Bridge collision digest mismatch")
    with Image.open(path) as im:
        if im.size != (2048, 2048) or im.format not in {"PNG", "JPEG", "WEBP"}:
            raise ValueError("Expected a 2048x2048 original image")
        im.load()
    return {"id": item["id"], "sha256": digest}


def verify(job, metadata, image, info=None):
    from PIL import Image
    issues = []
    n = job["size"]
    if info is None:
        sidecar = Path(image).with_name("info.json")
        info = load(sidecar) if sidecar.is_file() else {}
    # Use the pre-crop geometry. A valid 1x PNG alone cannot prove containment.
    frames = info.get("frames") or []
    if len(frames) != 1 or "outside_frames" not in info:
        issues.append("missing single-frame geometry")
    else:
        frame = frames[0]
        bounds = frame.get("content_size") or []
        if len(bounds) != 2 or any(type(v) is not int or v < 1 for v in bounds):
            issues.append("invalid source bounds")
        elif max(bounds) > n or info["outside_frames"] != 0:
            issues.append("art outside target frame")
        if frame.get("size") != metadata.get("content"):
            issues.append("inconsistent frame metadata")
    if metadata.get("size") != [job["size"]]*2: issues.append("metadata size")
    if metadata.get("grid_ok") is not True: issues.append("off grid")
    if metadata.get("clean") is not True: issues.append("unclean read")
    if metadata.get("split") != 1: issues.append("split grid")
    if n == 256 and "even" in metadata:
        even = metadata["even"]
        if len(even) != 2 or not all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in even):
            issues.append("invalid pixel clumping scores")
        elif min(even) > .62:
            issues.append("doubled pixels")
    scores = metadata.get("on_grid", [])
    if len(scores) != 2 or any(not isinstance(x, (int, float)) or not .9 <= x <= 1 for x in scores): issues.append("grid score")
    with Image.open(image) as im:
        if im.size != (job["size"],)*2: issues.append("image size")
        if im.mode != "RGBA": issues.append("not RGBA")
        else:
            alpha = im.getchannel("A")
            box = alpha.getbbox()
            if not box:
                issues.append("empty sprite")
            elif [box[2]-box[0], box[3]-box[1]] != metadata.get("content"):
                issues.append("inconsistent sprite bounds")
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
    raw = subs.add_parser("check-raw")
    raw.add_argument("manifest")
    raw.add_argument("listing")
    raw.add_argument("image")
    gate = subs.add_parser("verify")
    gate.add_argument("manifest"); gate.add_argument("metadata"); gate.add_argument("png")
    a = p.parse_args()
    if a.command == "new":
        result = fresh_job(a.subject, a.size, load(a.baseline))
        with Path(a.manifest).open("x", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
    elif a.command == "check-raw":
        result = check_raw(load(a.manifest), load(a.listing), a.image)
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
