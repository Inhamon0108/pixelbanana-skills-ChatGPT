"""Validate a single Drive result, reconstruct the sprite and check its geometry."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from inbox_job import SIZES, check_raw, load, verify
from prepare import LAB


def finish(manifest, listing, image):
    job = load(manifest)
    name, size = job["job"], job["size"]
    home = manifest.resolve().parent
    if (not re.fullmatch(r"flow_[0-9a-f]{16}", name) or size not in SIZES
            or home.name != name or home != Path(job["work"]).resolve()):
        raise ValueError("Use the original prepared job directory")
    receipt = check_raw(job, listing, image)
    out = home / "out/gemini/pixel" / name
    if out.exists():
        raise FileExistsError("Output exists. Prepare a fresh job for a retry.")
    env = dict(os.environ, PIXELBANANA_LAB=str(LAB), PIXELBANANA_WORK=str(home),
               PIXELBANANA_FLOW_KEY="1" if size == 128 else "0", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([sys.executable, str(LAB / "tools/gemini_pixel.py"), "read",
                    name, "--image", str(image.resolve())], check=True, env=env,
                   stdout=sys.stderr)
    png = out / f"{name}_{size}x{size}.png"
    metadata = load(out / "result.json")
    result = verify(job, metadata, png)
    report = dict(result, receipt=receipt, metadata=metadata)
    if result["passed"]:
        report.update(png=str(png), preview=str(next(out.glob(name + "_x*.png"))))
    elif "art outside target frame" in result["issues"]:
        report["retry"] = f"Center the complete outline within {size * 4 // 5} cells."
    else:
        report["retry"] = f"Use single {job['cell_px']} px grid cells and no smoothing."
    (home / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("manifest", "listing", "image"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    report = finish(args.manifest, load(args.listing), args.image)
    print(json.dumps(report, indent=2))
    if not report["passed"]:
        raise SystemExit(1)
