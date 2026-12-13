#!/usr/bin/env python3
"""Build a NoCloud configuration CD. No OS, keys or passwords on this media."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

SEED = Path(__file__).resolve().parent / "seed"


def file(path, data, mode="0644"):
    return {"path": path, "permissions": mode, "encoding": "b64",
            "content": base64.b64encode(data).decode("ascii")}


def config(package):
    return {
        "hostname": "ltos-lab", "manage_etc_hosts": True, "timezone": "Europe/Vilnius",
        "users": [{"name": "ltos", "gecos": "LTOS", "lock_passwd": True,
                   "shell": "/bin/bash", "groups": ["sudo"]}],
        "disable_root": True, "ssh_pwauth": False, "package_update": False,
        "package_upgrade": False, "ssh_quiet_keygen": True,
        "allow_public_ssh_keys": False,
        "bootcmd": [["systemctl", "mask", "--now", "ssh.service", "ssh.socket"]],
        "write_files": [
            file("/opt/ltos/ltos-lab.deb", package),
            file("/opt/ltos/first-boot.sh", (SEED / "first-boot.sh").read_bytes()),
            file("/opt/ltos/gnome.override", (SEED / "gnome.override").read_bytes()),
            file("/etc/systemd/system/ltos-first-boot.service",
                 (SEED / "ltos-first-boot.service").read_bytes()),
        ],
        "runcmd": [
            ["install", "-d", "-m", "0700", "/var/lib/ltos"],
            ["systemctl", "daemon-reload"],
            ["systemctl", "enable", "ltos-first-boot.service"],
            ["systemctl", "--no-block", "start", "ltos-first-boot.service"],
        ],
    }


def build(deb, out):
    out.mkdir(exist_ok=True, parents=True)
    target = out.resolve() / "ltos-seed.iso"
    if target.exists():
        raise FileExistsError("Use a new output directory")
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp)
        payload = json.dumps(config(deb.read_bytes()), indent=2)
        (source / "user-data").write_text("#cloud-config\n" + payload + "\n", encoding="utf-8")
        (source / "meta-data").write_text("instance-id: ltos-lab3\nlocal-hostname: ltos-lab\n", encoding="utf-8")
        if shutil.which("hdiutil"):
            cmd = ["hdiutil", "makehybrid", "-o", target, "-iso", "-joliet",
                   "-default-volume-name", "cidata", source]
        else:
            cmd = ["xorriso", "-as", "mkisofs", "-V", "cidata", "-J", "-r", "-o", target, source]
        subprocess.run(cmd, check=True)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    (out / "seed.sha256").write_text(f"{digest}  {target.name}\n", encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deb", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.deb, args.out)
