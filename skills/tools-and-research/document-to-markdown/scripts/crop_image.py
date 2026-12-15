# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "pillow>=12.3.0",
# ]
# ///


"""Save a lossless PNG crop; coordinates are left/top/right/bottom source pixels."""

import argparse
import json
import time
from importlib.metadata import version
from pathlib import Path

from artifact_utils import source_hash


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--box",
        nargs=4,
        type=int,
        required=True,
        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
    )
    parser.add_argument("--record", action="store_true", help="Write OUTPUT.png.json for a local handoff")
    args = parser.parse_args()
    record = args.output.with_suffix(".png.json")
    if args.record and (record.exists() or record.is_symlink()):
        parser.error("crop record already exists; choose a fresh output")
    if not args.image.is_file():
        parser.error("image must be an existing local file")
    if args.output.suffix.lower() != ".png":
        parser.error("output must be a .png file")
    if args.output.exists():
        parser.error("output already exists; choose a new path")

    from PIL import Image

    start = time.perf_counter()
    parent_hash = source_hash(args.image) if args.record else None
    with Image.open(args.image) as image:
        left, top, right, bottom = args.box
        if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
            parser.error(
                f"box must be inside the {image.width} x {image.height} source"
            )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with image.crop((left, top, right, bottom)) as crop, args.output.open("xb") as stream:
            crop.save(stream, format="PNG")
    if args.record:
        metadata = {
            "status": "candidate",
            "engine": "pillow",
            "versions": {"pillow": version("pillow")},
            "elapsed_seconds": round(time.perf_counter() - start, 3),
            "source_sha256": parent_hash,
            "files": {args.output.name: source_hash(args.output)},
            "box": args.box,
            "units": "px-top-left",
        }
        with record.open("x", encoding="utf-8") as stream:
            json.dump(metadata, stream, indent=2)
    print(f"Saved source crop {args.box} -> {args.output}")


if __name__ == "__main__":
    main()
