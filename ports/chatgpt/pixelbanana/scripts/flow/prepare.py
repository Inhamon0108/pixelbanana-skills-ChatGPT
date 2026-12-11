"""Prepare one private Flow job and its Drive Outbox attachment."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from inbox_job import SIZES, fresh_job, load

LAB = Path(__file__).resolve().parents[1] / "pixelbanana/lab"


def prepare(subject, size, baseline, work):
    job = fresh_job(subject, size, baseline)
    name = job["job"]
    home = work.resolve() / name
    home.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, PIXELBANANA_WORK=str(home), PIXELBANANA_LAB=str(LAB),
               PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([sys.executable, str(LAB / "tools/gemini_pixel.py"), "prep",
                    name, str(size), subject, "--kind", "object"],
                   env=env, check=True, stdout=subprocess.DEVNULL)
    templates = home / "templates/gemini"
    spec = load(templates / (name + ".json"))
    canvas = home / ("Canvas-" + name + ".png")
    shutil.copyfile(templates / (name + ".png"), canvas)
    prompt = home / "prompts/canvas" / ("_" + name + ".txt")
    job.update(work=str(home), canvas=str(canvas), prompt=str(prompt),
               canvas_size=spec["size"], cell_px=spec["px"],
               canvas_sha256=hashlib.sha256(canvas.read_bytes()).hexdigest())
    (home / "manifest.json").write_text(json.dumps(job, indent=2), encoding="utf-8")
    return job


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subject")
    parser.add_argument("size", type=int, choices=SIZES)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("--work", type=Path, default=Path("pixelbanana-work"))
    args = parser.parse_args()
    print(json.dumps(prepare(args.subject, args.size, load(args.baseline), args.work), indent=2))
