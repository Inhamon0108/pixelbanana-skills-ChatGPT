"""Build a private, portable skill copy and a foreground Bridge launcher."""
import argparse
import json
from pathlib import Path
import shutil
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent


def check_url(value, host, fragment):
    url = urlparse(value)
    if ("YOUR_" in value or url.scheme != "https" or url.netloc != host or fragment not in url.path
            or not url.path.split(fragment, 1)[1].strip("/") or url.query or url.fragment):
        raise ValueError(f"Use a plain https://{host} URL containing {fragment}, without query or fragment.")
    return value


def install(config, destination):
    inbox = Path(config["inbox"]).expanduser().resolve(strict=True)
    source = Path(config["downloads"]).expanduser().resolve(strict=True)
    dest = destination.expanduser().resolve()
    if ROOT.parents[1] in dest.parents or dest == ROOT.parents[1]:
        raise ValueError("Choose a private destination outside this checkout.")
    if not source.is_dir() or not inbox.is_dir() or inbox.name != "PixelBanana-Flow-Inbox":
        raise ValueError("Check the downloads and PixelBanana-Flow-Inbox directories.")
    if source == inbox or source in inbox.parents or inbox in source.parents:
        raise ValueError("Use separate downloads and inbox folders.")
    settings = dict(inbox_url=check_url(config["inbox_url"], "drive.google.com", "/folders/"),
                    editor_url=check_url(config["editor_url"], "flow.google.com", "/project/"))
    if config.get("outbox_url"):
        outbox = inbox / "Outbox"
        if not outbox.is_dir() or outbox.is_symlink() or outbox.resolve().parent != inbox:
            raise ValueError("Sync the Outbox subfolder before running setup.")
        settings.update(outbox_url=check_url(config["outbox_url"], "drive.google.com", "/folders/"),
                        outbox_path=str(outbox))
        if settings["outbox_url"] == settings["inbox_url"]:
            raise ValueError("Choose a distinct Outbox folder.")
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    skill = dest / "pixelbanana"
    shutil.copytree(ROOT / "pixelbanana", skill, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "Test"))
    (skill / "references/flow.local.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
    shutil.copyfile(ROOT / "bridge/bridge.py", dest / "bridge.py")
    (dest / "start.py").write_text(
        'from pathlib import Path\nimport subprocess, sys\n'
        'subprocess.run([sys.executable, str(Path(__file__).with_name("bridge.py")), '
        f'"--source", {str(source)!r}, "--inbox", {str(inbox)!r}, "--prefix", "PixelBanana-"], check=True)\n',
        encoding="utf-8")
    print(f"Private skill: {skill}\nRun Bridge: python \"{dest / 'start.py'}\"")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    install(json.loads(args.config.read_text(encoding="utf-8-sig")), args.destination)
