"""Check the pinned upstream ZIP or build into a new directory. Never update a live installation."""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "patches"))
from windows import overlay

SHA256 = "52ea9565595f3106d5a48dfae332b7048f5afae4a6a54e41620a6eb635165715"
PREFIX = "CVAT-Windows/"


def build(archive, output=None, images=None):
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
            raise ValueError("Expected the unmodified v0.1.0 Windows x64 ZIP")
        stream.seek(0)
        with ZipFile(stream) as z:
            changes = overlay(lambda name: z.read(PREFIX + name))
            if output is None:
                return changes
            dest = output.resolve()
            share = images.resolve(strict=True)
            if (not share.is_dir() or share.parent == share or dest.exists()
                    or any(a == b or a in b.parents for a, b in (
                        (ROOT, dest), (ROOT, share), (share, ROOT), (share, dest)))):
                raise ValueError("Use a new output folder and a separate, existing image directory outside this repository")
            dest.mkdir()
            # The entire archive was authenticated against the pinned digest above.
            for member in z.infolist():
                if member.is_dir():
                    continue
                if not member.filename.startswith(PREFIX):
                    raise ValueError("Unexpected package layout")
                rel = member.filename[len(PREFIX):]
                if rel in changes:
                    continue
                target = (dest / rel).resolve()
                if dest not in target.parents:
                    raise ValueError("Unexpected archive path")
                target.parent.mkdir(parents=True, exist_ok=True)
                with z.open(member) as source, target.open("xb") as out:
                    shutil.copyfileobj(source, out)
            for rel, data in changes.items():
                target = dest / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as out:
                    out.write(data)
            with (dest / "local/share.txt").open("x", encoding="utf-8") as out:
                out.write(str(share))
            for name in ("LICENSE", "THIRD_PARTY_NOTICES.md", "README.md", "CHANGELOG.md",
                         "docs/usage.md", "docs/maintenance.md"):
                target = dest / "local" / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
            return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--images", type=Path)
    args = parser.parse_args()
    if bool(args.output) != bool(args.images):
        parser.error("Specify both --output and --images, or neither for a read-only check")
    items = build(args.archive, args.output, args.images)
    print("Built" if args.output else "Verified", len(items), "component files")
    for name, data in items.items():
        print(hashlib.sha256(data).hexdigest(), name)
