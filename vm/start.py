#!/usr/bin/env python3
"""Start a personal LTOS test machine. Host requirements: Python 3.10+ and QEMU."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import string
import subprocess
import sys
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
IMAGE = "ubuntu-26.04-server-cloudimg-amd64.img"
URL = "https://cloud-images.ubuntu.com/releases/26.04/release-20261129/" + IMAGE
SHA256 = "28e6cfe70a195c262710462f8047639f7948b48adcb4a3f1417fe1a53850ab6d"
SIZE = 845607424
SEED = "ltos-seed.iso"
MIB = 1024**2
STEPS = {
    b"START": "1/5 Kuriama paskyra / Preparing your account",
    b"INDEX": "2/5 Gaunami paketų sąrašai / Downloading package indexes",
    b"INSTALL": "3/5 Diegiama GNOME ir LTOS / Installing GNOME and LTOS (10–40+ min)",
    b"PROFILE": "4/5 Rengiamas darbalaukis / Setting up the Lithuanian desktop",
    b"READY": "5/5 Prisijunkite kaip ltos / Select LTOS and sign in",
    b"ERROR": ("Diegimas nutrūko. Patikrinkite internetą, išjunkite VM ir paleiskite ją dar kartą. "
               "/ Setup stopped. Check internet access, shut down the VM and relaunch it."),
}


def data_dir():
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "LTOS" / "0.1-lab"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "LTOS" / "0.1-lab"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "ltos" / "0.1-lab"


def tool(name):
    if os.name == "nt":
        exe = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "qemu" / (name + ".exe")
        if exe.is_file():
            return str(exe)
        # Python 3.10 on Windows searches the current directory before PATH.
        for folder in os.get_exec_path():
            if Path(folder).is_absolute():
                exe = Path(folder) / (name + ".exe")
                if exe.is_file():
                    return str(exe)
    else:
        exe = shutil.which(name, path=os.pathsep.join(
            ["/opt/homebrew/bin", "/usr/local/bin", *os.get_exec_path()]))
        if exe:
            return str(Path(exe).absolute())
    raise ValueError(f"Nerasta / Missing {name}. Įdiekite / Install QEMU (x86_64), https://www.qemu.org/download/")


def digest(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Trūksta failo arba jis nėra įprastas / Expected a regular file: {path}")
    sha = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(4 * MIB), b""):
            sha.update(chunk)
    return sha.hexdigest()


def verify_seed(folder):
    iso = folder / SEED
    words = (folder / "seed.sha256").read_text(encoding="utf-8").split()
    if not words or digest(iso) != words[0].lower():
        raise ValueError("Nesutampa ISO SHA-256. Išskleiskite ZIP iš naujo. / Invalid seed. Extract the ZIP again.")
    return iso


def get_base(root, local, offline):
    target = root / IMAGE
    print("Tikrinama „Ubuntu“ bazė / Checking Ubuntu base (SHA-256)…", flush=True)
    if target.exists() or target.is_symlink():
        if target.is_symlink() or target.stat().st_size != SIZE or digest(target) != SHA256:
            raise ValueError(f"Netinkama bazė / Invalid base: {target}. Use a new --data-dir.")
        return target
    if not local and offline:
        raise ValueError("Trūksta bazės / Missing base. Provide --base or omit --offline.")
    if local and (not local.is_file() or local.stat().st_size != SIZE):
        raise ValueError("Netinkamas --base failas / Incorrect --base file.")
    if not local:
        print(f"Atsisiunčiama / Downloading Ubuntu ({SIZE // MIB} MiB)\n{URL}", flush=True)
    # Never leave a partial image in the cache under the trusted name.
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        part = Path(tmp) / "base.part"
        with (local.open("rb") if local else urllib.request.urlopen(URL, timeout=90)) as src:
            if not local and not src.geturl().startswith("https://"):
                raise ValueError("Reikia HTTPS / HTTPS required.")
            count = 0
            sha = hashlib.sha256()
            with part.open("xb") as f:
                while True:
                    block = src.read(4 * MIB)
                    if not block:
                        break
                    count += len(block)
                    if count > SIZE:
                        raise ValueError("Netinkamas bazės dydis / Unexpected image size.")
                    f.write(block)
                    sha.update(block)
                    if not local:
                        print(f"\r{count * 100 // SIZE:3d}%   {count // MIB} MiB", end="", flush=True)
            if not local:
                print()
        if count != SIZE or sha.hexdigest() != SHA256:
            raise ValueError("Nesutampa „Ubuntu“ SHA-256 / Ubuntu image did not pass verification.")
        if target.exists() or target.is_symlink():
            raise ValueError("Kita kopija jau ruošiama / Another launch is preparing the image.")
        part.rename(target)
    return target


def check_path(path):
    # QEMU interprets commas as option separators.
    if path and any(c in str(path) for c in ",\r\n"):
        raise ValueError("Nenaudokite kablelių failų keliuose / Use paths without commas.")


def create_disk(qimg, base, disk):
    if disk.exists() or disk.is_symlink():
        if disk.is_symlink() or not disk.is_file():
            raise ValueError("Netinkamas kopijos failas / Invalid disk.")
        info = subprocess.run([qimg, "info", "--output=json", "-f", "qcow2", str(disk)],
                              capture_output=True)
        if info.returncode or json.loads(info.stdout).get("backing-filename") != base.name:
            raise ValueError("Kopija jau veikia arba diskas netinka / VM is running or disk is invalid.")
        return False
    # Stage in the same folder so the qcow2 backing path stays relative. Even
    # simultaneous launches cannot truncate an existing VM with this name.
    stage = disk.with_name("new-" + secrets.token_hex(16) + ".qcow2")
    try:
        subprocess.run([qimg, "create", "-q", "-f", "qcow2", "-F", "qcow2", "-b", base.name,
                        stage.name, "40G"], cwd=disk.parent, check=True)
        with stage.open("rb") as src, disk.open("xb") as dest:
            shutil.copyfileobj(src, dest)
    finally:
        stage.unlink(missing_ok=True)
    return True


def command(qemu, disk, iso, password, args):
    # Windows GUI builds can require a real console for the stdio backend.
    serial = "null" if os.name == "nt" else "stdio"
    cmd = [qemu, "-name", "LTOS 0.1-lab", "-machine", "q35", "-accel", "tcg,thread=multi",
           "-cpu", "max", "-smp", "4", "-m", "6144", "-no-user-config", "-vga", "virtio",
           "-drive", f"if=virtio,format=qcow2,file={disk},discard=unmap",
           "-drive", f"media=cdrom,format=raw,readonly=on,file={iso}",
           "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "usb-kbd",
           "-device", "virtio-rng-pci",
           "-nic", "none" if args.offline else "user,model=virtio-net-pci",
           "-monitor", f"unix:{args.monitor},server=on,wait=off" if args.monitor else "none",
           "-serial", f"file:{args.serial}" if args.serial else serial]
    if password is not None:
        cmd.extend(["-fw_cfg", f"name=opt/ltos/password,file={password}"])
    if args.headless:
        cmd.extend(["-display", "none"])
    return cmd


def report_progress(stream):
    # Do not echo arbitrary guest output, escape sequences or personal data.
    shown = set()
    while True:
        line = stream.readline(4096)
        if not line:
            break
        match = re.search(rb"LTOS_(START|INDEX|INSTALL|PROFILE|READY|ERROR)\b", line)
        if match and match[1] not in shown:
            shown.add(match[1])
            print(STEPS[match[1]], flush=True)


def launch(cmd):
    if cmd[cmd.index("-serial") + 1] != "stdio":
        return subprocess.run(cmd).returncode
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        report_progress(proc.stdout)
        return proc.wait()


def arguments(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path, default=data_dir(), help="LTOS data folder")
    p.add_argument("--name", default="LTOS", help="VM name, e.g. LTOS2 for a fresh VM")
    p.add_argument("--base", type=Path, help="Local copy of the verified Ubuntu image")
    p.add_argument("--offline", action="store_true", help="Disable the virtual NIC after installation")
    p.add_argument("--headless", action="store_true", help="QA only, no graphical display")
    p.add_argument("--serial", type=Path, help="QA only, path for a new serial log")
    p.add_argument("--monitor", type=Path, help="QA only, new UNIX monitor socket")
    args = p.parse_args(argv)
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,62}", args.name):
        p.error("--name: A-Z, a-z, 0-9, _ and - only")
    if args.monitor and args.serial and args.monitor.absolute() == args.serial.absolute():
        p.error("Use separate diagnostic paths.")
    for path in (args.data_dir.expanduser().absolute(), HERE, args.monitor, args.serial):
        check_path(path)
    for path in (args.monitor, args.serial):
        if path and (path.exists() or path.is_symlink() or not path.parent.is_dir()):
            p.error(f"Specify a new diagnostic path in an existing folder: {path}")
    return args


def run(args):
    qemu = tool("qemu-system-x86_64")
    qimg = tool("qemu-img")
    root = args.data_dir.expanduser().absolute()
    if root.is_symlink():
        raise ValueError("Choose a local folder, not a symlink.")
    root.mkdir(exist_ok=True, parents=True, mode=0o700)
    disk = root / (args.name + ".qcow2")
    iso = verify_seed(HERE)
    print(f"LTOS 0.1-lab  |  QEMU amd64  |  {disk}", flush=True)
    if args.offline and not disk.exists():
        raise ValueError("Pirmam paleidimui reikia interneto / First boot requires internet.")
    if any(p and p.absolute() in (disk, root / IMAGE) for p in (args.monitor, args.serial)):
        raise ValueError("Use a separate diagnostic path.")
    if not disk.exists() and not args.headless and not sys.stdout.isatty():
        raise ValueError("Paleiskite terminale / Use a terminal to see the initial password.")
    base = get_base(root, args.base, args.offline)
    with tempfile.TemporaryDirectory(prefix="ltos-key-") as tmp:
        password = None
        if not disk.exists():
            password = Path(tmp) / "initial"
            check_path(password)
            secret = "".join(secrets.choice(string.ascii_lowercase) for _ in range(18)).encode("ascii")
            with password.open("xb") as fp:
                fp.write(secret)
            password.chmod(0o600)
        fresh = create_disk(qimg, base, disk)
        if fresh:
            print("\nPaskyra / User: ltos")
            print("LTOS password:", secret.decode("ascii"), flush=True)
            print("Išsisaugokite slaptažodį dabar. Šis slaptažodis rodomas tik vieną kartą.")
            print("Save this password now. It is shown only once.\n", flush=True)
            print("Diegiama VM viduje (10–40 min. ar ilgiau). Palaukite GNOME, neuždarykite terminalo.")
            print("Installing inside the VM (10–40+ min). Keep this window open and wait for GNOME.")
            print("Jei dingo internetas, atkurkite ryšį ir paleiskite tą pačią VM dar kartą.")
            print("If the network fails, reconnect and restart this same VM.", flush=True)
        else:
            print("Paskyra / User: ltos  |  Naudokite išsaugotą slaptažodį / Use your saved password.", flush=True)
        print("Išjunkite per darbalaukio meniu / Shut down through the desktop menu.", flush=True)
        cmd = command(qemu, disk, iso, password if fresh else None, args)
        if launch(cmd):
            raise ValueError("QEMU sustojo. Naujai kopijai naudokite --name LTOS2. "
                             "/ QEMU stopped. For a fresh install use --name LTOS2.")
    return 0


if __name__ == "__main__":
    if sys.version_info < (3, 10):
        sys.exit("Reikia Python 3.10+ / Requires Python 3.10+.")
    os.umask(0o077)
    try:
        sys.exit(run(arguments()))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"LTOS: {error}")
    except KeyboardInterrupt:
        sys.exit(130)
