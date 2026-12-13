#!/usr/bin/env python3
"""Build a standalone public desktop preview with a fixed set of files."""
import argparse
import gzip
import hashlib
import io
import os
import re
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPOCH = 1797120000
FILES = (
    "usr/bin/ltos",
    "usr/bin/ltos-info",
    "usr/lib/ltos/release",
    "usr/share/applications/lt.ltos.Info.desktop",
    "usr/share/backgrounds/ltos/marios.svg",
    "usr/share/backgrounds/ltos/marios-naktis.svg",
    "usr/share/doc/ltos-lab/pradzia.txt",
    "usr/share/icons/hicolor/scalable/apps/ltos-info.svg",
)


def compressed_tar(files):
    stream = io.BytesIO()
    # Do not copy the host's UID, file permissions, mtimes or extended attributes.
    with gzip.GzipFile(filename="", mode="wb", fileobj=stream, compresslevel=6, mtime=0) as zipped:
        with tarfile.open(fileobj=zipped, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            parents = {p.as_posix() for f in files for p in Path(f).parents}
            for name in sorted(parents | files.keys()):
                info = tarfile.TarInfo("." if name == "." else "./" + name)
                info.uid = info.gid = 0
                info.uname = info.gname = "root"
                info.mtime = EPOCH
                if name in parents:
                    info.type = tarfile.DIRTYPE
                    info.mode = 0o755
                    tar.addfile(info)
                else:
                    content = files[name]
                    executable = name.startswith("usr/bin/") or content.startswith(b"#!")
                    info.mode = 0o755 if executable else 0o644
                    info.size = len(content)
                    tar.addfile(info, io.BytesIO(content))
    return stream.getvalue()


def deb(control, files):
    metadata = {"control": control}
    # dpkg -V uses this file.
    metadata["md5sums"] = "".join(
        f"{hashlib.md5(content, usedforsecurity=False).hexdigest()}  {name}\n"
        for name, content in sorted(files.items()) if not name.startswith("etc/")
    ).encode()
    result = bytearray(b"!<arch>\n")
    for name, data in (("debian-binary", b"2.0\n"),
                       ("control.tar.gz", compressed_tar(metadata)),
                       ("data.tar.gz", compressed_tar(files))):
        header = f"{name:<16}{EPOCH:<12}{0:<6}{0:<6}{'100644':<8}{len(data):<10}`\n"
        if len(header) != 60:
            raise ValueError("ar field overflow")
        result.extend(header.encode() + data + (b"\n" if len(data) % 2 else b""))
    return bytes(result)


def build(root=HERE):
    data = root / "root"
    files = {}
    for name in FILES:
        path = data / name
        if path.resolve() != path.absolute() or not path.is_file():
            raise ValueError(f"Missing file or symlink: {path}")
        files[name] = path.read_bytes()
    control = (root / "control").read_text(encoding="utf-8").strip()
    version, = re.findall(r"^Version: (0\.1~lab[0-9]+)$", control, re.M)
    release = "usr/lib/ltos/release"
    files[release] = files[release].replace(b"@VERSION@", version.encode())
    size = sum((len(content) + 1023) // 1024 for content in files.values())
    control = f"{control}\nInstalled-Size: {size}\n"
    return f"ltos-lab_{version}_all.deb", deb(control.encode(), files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="output directory")
    args = parser.parse_args()
    name, data = build()
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=args.out, delete=False) as tmp:
        tmp.write(data)
    os.chmod(tmp.name, 0o644)
    os.replace(tmp.name, args.out / name)
    print(f"{hashlib.sha256(data).hexdigest()}  {name}")


if __name__ == "__main__":
    main()
