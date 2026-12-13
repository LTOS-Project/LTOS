#!/usr/bin/env python3
"""Public desktop package checks. Does not install a DEB or modify GNOME."""
import hashlib
import io
import os
from pathlib import Path
import runpy
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import build


def read_deb(data):
    stream = io.BytesIO(data)
    if stream.read(8) != b"!<arch>\n":
        raise ValueError("ar signature")
    parts = {}
    while header := stream.read(60):
        name = header[:16].decode().strip()
        length = int(header[48:58])
        parts[name] = stream.read(length)
        if length % 2:
            stream.read(1)
    return parts


def read_tar(data):
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
        files = {}
        for info in archive:
            if info.uid or info.gid or info.mtime != build.EPOCH:
                raise ValueError(info.name)
            if info.isdir():
                if info.mode != 0o755:
                    raise ValueError(info.name)
                continue
            if not info.isfile() or not info.name.startswith("./"):
                raise ValueError(info.name)
            name = info.name[2:]
            if name in files or ".." in Path(name).parts:
                raise ValueError(name)
            mode = 0o755 if name in ("usr/bin/ltos", "usr/bin/ltos-info") else 0o644
            if info.mode != mode:
                raise ValueError(f"{name} mode {info.mode:o}")
            files[name] = archive.extractfile(info).read()
    return files


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.filename, self.deb = build.build()
        self.parts = read_deb(self.deb)
        self.control = read_tar(self.parts["control.tar.gz"])
        self.files = read_tar(self.parts["data.tar.gz"])

    def test_control_files_modes_and_hashes(self):
        self.assertEqual(self.filename, "ltos-lab_0.1~lab3_all.deb")
        self.assertEqual(list(self.parts), ["debian-binary", "control.tar.gz", "data.tar.gz"])
        self.assertEqual(self.parts["debian-binary"], b"2.0\n")
        self.assertEqual(set(self.control), {"control", "md5sums"})
        for line in (b"Package: ltos-lab", b"Version: 0.1~lab3", b"Architecture: all"):
            self.assertIn(line, self.control["control"].splitlines())
        self.assertEqual(len(self.files), 8)
        self.assertEqual(set(self.files), set(build.FILES))
        for name, blob in self.files.items():
            self.assertTrue(name.startswith(("usr/share/", "usr/bin/", "usr/lib/ltos/")))
            self.assertNotIn(b"@VERSION@", blob)
            self.assertNotIn(b"PRIVATE KEY", blob)
            self.assertNotIn(str(build.HERE).encode(), blob)
            if name.endswith(".svg"):
                ET.fromstring(blob)
                self.assertNotIn(b"<script", blob)
            digest = hashlib.md5(blob, usedforsecurity=False).hexdigest()
            self.assertIn(f"{digest}  {name}".encode(), self.control["md5sums"].splitlines())
        self.assertIn(b"Exec=ltos-info", self.files["usr/share/applications/lt.ltos.Info.desktop"])
        self.assertIn(b"BUILD_ID=0.1~lab3", self.files["usr/lib/ltos/release"])

    def test_private_artifacts_excluded_and_symlinks_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp).resolve()
            shutil.copyfile(build.HERE / "control", src / "control")
            shutil.copytree(build.HERE / "root", src / "root", ignore=shutil.ignore_patterns("._*"))
            (src / "root/usr/bin/unused").write_bytes(b"not packaged")
            (src / "root/usr/bin/._ltos").write_bytes(b"resource fork")
            cli = src / "root/usr/bin/ltos"
            cli.chmod(0o600)
            os.utime(cli, (100000, 100000))
            self.assertEqual(build.build(src), (self.filename, self.deb))
            cli.unlink()
            cli.symlink_to("unused")
            with self.assertRaises(ValueError):
                build.build(src)

    def test_bilingual_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            release = Path(tmp) / "release"
            release.write_bytes(self.files["usr/lib/ltos/release"])
            command = self.files["usr/bin/ltos"].decode().replace("/usr/lib/ltos/release", '"$TEST_RELEASE"')
            for arg, code, word in (("apie", 0, "Laidos ID"), ("about", 0, "Build ID"), ("other", 2, "")):
                result = subprocess.run(["sh", "-c", command, "ltos", arg], text=True, capture_output=True,
                                        env={**os.environ, "XDG_CURRENT_DESKTOP": "GNOME", "TEST_RELEASE": str(release)})
                self.assertEqual(result.returncode, code)
                if code == 0:
                    for part in (word, "GNOME", "0.1~lab3", "Ubuntu 26.04"):
                        self.assertIn(part, result.stdout)


# Small in-memory implementation. No calls to the tester's session bus.
class Variant:
    def __init__(self, kind, value):
        self.value = value

    def unpack(self):
        return self.value


class Settings:
    def __init__(self):
        self.values = {"picture-uri": "file:///test.svg", "sources": [("xkb", "de"), ("xkb", "us")]}
        self.locked = False

    def is_writable(self, key):
        return not self.locked

    def get_user_value(self, key):
        return Variant("", self.values[key]) if key in self.values else None

    def get_value(self, key):
        return self.get_user_value(key) or Variant("s", "file:///default.svg")

    def set_value(self, key, value):
        self.values[key] = value.unpack()
        return True

    def reset(self, key):
        self.values.pop(key, None)


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.app = runpy.run_path(str(build.HERE / "root/usr/bin/ltos-info"))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name) / "ltos-lab/gnome.json"
        self.settings = Settings()
        gio = SimpleNamespace(Settings=SimpleNamespace(new=lambda schema: self.settings, sync=lambda: None))
        glib = SimpleNamespace(Variant=Variant, Error=RuntimeError, get_user_state_dir=lambda: tmp.name)
        patches = (
            patch.dict(sys.modules, {"gi.repository": SimpleNamespace(Gio=gio, GLib=glib)}),
            patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": "ubuntu:GNOME"}),
            patch("os.getuid", return_value=1000),
        )
        for context in patches:
            context.start()
            self.addCleanup(context.stop)

    def test_apply_twice_and_restore(self):
        change = self.app["change_profile"]
        original = self.settings.values.copy()
        self.assertEqual(change(False)[1], 0)
        if sys.platform == "linux":
            self.assertEqual(stat.S_IMODE(self.state.stat().st_mode), 0o600)
        self.assertEqual(change(False)[1], 0)
        self.assertEqual(self.settings.values["sources"], original["sources"] + [("xkb", "lt")])
        self.assertEqual(change(True)[1], 0)
        self.assertEqual(self.settings.values, original)
        self.assertFalse(self.state.exists())
        self.assertEqual(change(True)[1], 0)

    def test_restore_keeps_subsequent_edits(self):
        change = self.app["change_profile"]
        self.assertEqual(change(False)[1], 0)
        self.settings.values["picture-uri"] = "file:///new.svg"
        self.assertEqual(change(True)[1], 0)
        self.assertEqual(self.settings.values["picture-uri"], "file:///new.svg")

    def test_locked_or_privileged_session_does_not_change(self):
        change = self.app["change_profile"]
        original = self.settings.values.copy()
        with patch("os.getuid", return_value=0):
            self.assertEqual(change(False)[1], 1)
        with patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": "other"}):
            self.assertEqual(change(False)[1], 1)
        self.settings.locked = True
        self.assertEqual(change(False)[1], 1)
        self.assertEqual(self.settings.values, original)
        self.assertFalse(self.state.exists())


class GnomeTests(unittest.TestCase):
    def test_native_gsettings_when_available(self):
        # A separate process ensures the desktop backend is never initialized.
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, XDG_STATE_HOME=tmp, HOME=tmp,
                       GSETTINGS_BACKEND="memory", XDG_CURRENT_DESKTOP="GNOME")
            code = """
import runpy, sys
from unittest.mock import patch
try:
    from gi.repository import Gio, GLib
except ImportError:
    sys.exit(77)
src = Gio.SettingsSchemaSource.get_default()
if not src or any(not src.lookup("org.gnome.desktop." + key, True)
                  for key in ("background", "input-sources")):
    sys.exit(77)
client = runpy.run_path(sys.argv[1])
settings = Gio.Settings.new("org.gnome.desktop.input-sources")
original = [("xkb", "de"), ("xkb", "us")]
assert settings.set_value("sources", GLib.Variant("a(ss)", original))
with patch("os.getuid", return_value=1000):
    assert client["change_profile"](False)[1] == 0
    assert settings.get_value("sources").unpack() == original + [("xkb", "lt")]
    assert client["change_profile"](True)[1] == 0
    assert settings.get_value("sources").unpack() == original
"""
            result = subprocess.run([sys.executable, "-I", "-B", "-c", code,
                                     build.HERE / "root/usr/bin/ltos-info"], env=env)
            if result.returncode == 77:
                self.skipTest("Requires PyGObject and GNOME schemas")
            self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
