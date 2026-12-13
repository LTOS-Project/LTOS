"""Bundle the launcher and the checked NoCloud seed. Never package VM state."""
import argparse
import hashlib
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
SCRIPTS = ("Paleisti.command", "paleisti.sh")
FILES = (*SCRIPTS, "Paleisti.cmd", "start.py", "README.md")


def pack(seed, output):
    iso = (seed / "ltos-seed.iso").read_bytes()
    checksums = (seed / "seed.sha256").read_bytes()
    if checksums.split() != [hashlib.sha256(iso).hexdigest().encode(), b"ltos-seed.iso"]:
        raise ValueError("Check seed.sha256 and ltos-seed.iso")
    data = {name: (HERE / name).read_bytes() for name in FILES}
    data.update({"ltos-seed.iso": iso, "seed.sha256": checksums})
    with zipfile.ZipFile(output, "x") as archive:
        for name, content in sorted(data.items()):
            item = zipfile.ZipInfo("LTOS-0.1-lab/" + name, (2026, 12, 13, 0, 0, 0))
            item.create_system = 3
            item.external_attr = (0o100755 if name in SCRIPTS else 0o100644) << 16
            archive.writestr(item, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    pack(args.seed, args.output)
