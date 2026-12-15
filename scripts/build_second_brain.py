"""Build the offline Portable skill from a reviewed wheel and the Native instructions."""

import argparse
import hashlib
import re
from email.parser import BytesHeaderParser
from pathlib import Path
from runpy import run_path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SKILL = Path(__file__).resolve().parents[1] / "skills/tools-and-research/second-brain"
COMMAND = 'python3 -IS "<skill-dir>/scripts/portable.py"'
INTRO = """## Portable

Before bundle access run `{command} --version`. Expect `second-brain {version}`.
If the entry is missing, damaged or mismatched, stop and ask the owner to
unpack the verified ZIP again. Never switch tools, download or install anything.
Use Python 3.12+ with SQLite FTS5 (trigrams optional), and Git for sharing checks.
Keep the bundle outside the skill. Writes need a writable filesystem with locks,
hard links and atomic rename. Confirm persistence separately on each host.

"""


def build(wheel: Path, sha256: str, output: Path) -> None:
    with wheel.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != sha256:
            raise SystemExit("Wheel SHA-256 mismatch")
        with ZipFile(stream) as source:
            metadata, = [name for name in source.namelist() if name.endswith(".dist-info/METADATA")]
            headers = BytesHeaderParser().parsebytes(source.read(metadata))
            version = headers.get("Version", "")
            native = run_path(str(SKILL / "scripts/native.py"))
            if not native["compatible"](f"{headers.get('Name')} {version}"):
                raise SystemExit(f"Expected {native['REQUIRED']}")
            info = f"second_brain-{version}.dist-info"
            files = {f"scripts/{name}": source.read(name) for name in source.namelist()
                     if re.fullmatch(r"second_brain/[a-z_]+\.py", name)}
            if not {"scripts/second_brain/__init__.py", "scripts/second_brain/cli.py"} <= files.keys():
                raise SystemExit("Missing CLI in wheel")
            files[f"scripts/{info}/METADATA"] = source.read(f"{info}/METADATA")
            files["LICENSE"] = source.read(f"{info}/licenses/LICENSE")
    entry = Path(__file__).with_name("second_brain_portable.py").read_text(encoding="utf-8")
    files["scripts/portable.py"] = entry.replace("{version}", version).encode()
    for path in [SKILL / "SKILL.md", *sorted((SKILL / "references").glob("*.md"))]:
        text = path.read_text(encoding="utf-8")
        if path.name == "SKILL.md":
            start = text.index("## Native\n")
            end = text.index("## Scope first\n", start)
            text = text[:start] + INTRO.format(command=COMMAND, version=version) + text[end:]
        text = text.replace('python3 -I "<skill-dir>/scripts/native.py"', COMMAND)
        if "native.py" in text or "sb.py" in text:
            raise SystemExit(f"Unconverted command in {path.name}")
        files[path.relative_to(SKILL).as_posix()] = text.encode()
    with ZipFile(output, "x") as archive:
        for name, data in sorted(files.items()):
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    print(hashlib.sha256(output.read_bytes()).hexdigest(), output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("sha256")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.wheel, args.sha256, args.output)
