"""Build or check a directly runnable, inspectable Python source ZIP. No Git or network."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "downloads/punctuated.zip"
SUMS = OUT.with_name("SHA256SUMS")
MODULES = ("__init__", "__main__", "cli", "contracts", "demo", "journal", "learning",
           "live", "loop", "mcp", "memory", "notes", "pilot", "verification", "worker")
INPUTS = [
    *(f"punctuated/{name}.py" for name in MODULES),
    "punctuated/samples/antt.json", "punctuated/samples/tree_ring.json",
    "examples/without_git.py", "examples/coding/checks.json", "examples/coding/pilot.json",
    "examples/coding/task.json", "examples/coding/feedback.json", "examples/coding/junit.py",
    "examples/coding/demo.py", "docs/learning-lab.html",
]


def build():
    guide = (ROOT / "docs/portable.md").read_bytes()
    entries = {"__main__.py": b"from punctuated.cli import main\n\nraise SystemExit(main())\n",
               "START_HERE.md": guide.replace(b"](learning-lab.html)", b"](docs/learning-lab.html)")}
    for path in INPUTS + (["LICENSE"] if (ROOT / "LICENSE").is_file() else []):
        origin = ROOT / path
        if not origin.is_file() or origin.is_symlink() or not origin.resolve().is_relative_to(ROOT):
            raise ValueError(f"Unexpected portable input {path}")
        entries[path] = origin.read_bytes()
    data = BytesIO()
    with ZipFile(data, "w", compression=ZIP_STORED) as out:
        for path, raw in sorted(entries.items()):
            info = ZipInfo(path, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            out.writestr(info, raw)
    return data.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the ZIP differs from current sources")
    args = parser.parse_args()
    data = build()
    checksum = f"{sha256(data).hexdigest()}  {OUT.name}\n"
    if args.check:
        if not OUT.is_file() or OUT.read_bytes() != data:
            raise SystemExit("Stale portable ZIP. Run python3 tools/portable.py and check the changes.")
        if not SUMS.is_file() or SUMS.read_text() != checksum:
            raise SystemExit("Stale checksum. Run python3 tools/portable.py and check the changes.")
    else:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_bytes(data)
        SUMS.write_text(checksum)
    print(f"{sha256(data).hexdigest()}  {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
