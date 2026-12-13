"""Offline launcher checks. No VM is started and no download is made."""
import contextlib
import hashlib
import importlib.util
import io
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("ltos_vm", Path(__file__).with_name("start.py"))
start = importlib.util.module_from_spec(spec)
spec.loader.exec_module(start)


class LauncherTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.local = self.root / "source.img"
        self.local.write_bytes(b"tiny test image")
        self.base = self.root / start.IMAGE
        self.disk = self.root / "LTOS.qcow2"
        self.seed = self.root / start.SEED
        self.seed.write_bytes(b"test seed")
        (self.root / "seed.sha256").write_text(start.digest(self.seed) + "  " + start.SEED)
        self.args = start.arguments(["--data-dir", str(self.root), "--base", str(self.local), "--headless"])
        stubs = patch.multiple(start, HERE=self.root, SIZE=self.local.stat().st_size,
                               SHA256=hashlib.sha256(self.local.read_bytes()).hexdigest())
        stubs.start()
        self.addCleanup(stubs.stop)

    def test_seed_digest(self):
        self.assertEqual(start.verify_seed(self.root), self.seed)
        self.seed.write_bytes(b"modified")
        with self.assertRaises(ValueError):
            start.verify_seed(self.root)

    def test_cache_integrity(self):
        with patch.object(start.urllib.request, "urlopen", side_effect=AssertionError):
            start.get_base(self.root, self.local, False)
            self.local.unlink()
            self.assertEqual(start.get_base(self.root, None, True), self.base)
            changed = b"X" * start.SIZE
            self.base.write_bytes(changed)
            with self.assertRaises(ValueError):
                start.get_base(self.root, None, False)
            self.assertEqual(self.base.read_bytes(), changed)

    def test_download(self):
        for url, body in (("http://insecure.example/", self.local.read_bytes()),
                          ("https://mirror.example/", b"?"),
                          ("https://mirror.example/", b"X" * start.SIZE),
                          ("https://mirror.example/", b"X" * (start.SIZE + 1))):
            response = io.BytesIO(body)
            response.geturl = lambda: url
            with patch.object(start.urllib.request, "urlopen", return_value=response):
                with self.assertRaises(ValueError):
                    start.get_base(self.root, None, False)
            self.assertFalse(self.base.exists())
        response = io.BytesIO(self.local.read_bytes())
        response.geturl = lambda: "https://mirror.example/"
        with patch.object(start.urllib.request, "urlopen", return_value=response):
            start.get_base(self.root, None, False)
        self.assertEqual(self.base.read_bytes(), self.local.read_bytes())

    def test_first_boot_requires_network(self):
        self.args.offline = True
        with patch.object(start, "tool", return_value="qemu"), self.assertRaises(ValueError):
            start.run(self.args)
        self.assertFalse(self.disk.exists())

    def test_paths(self):
        for args in (["--name", "../other"], ["--serial", str(self.local)],
                     ["--monitor", "a", "--serial", "a"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                start.arguments(args)
        with self.assertRaises(ValueError):
            start.check_path(Path("/tmp/abc,readonly=off"))

    def test_isolation(self):
        args = self.args
        cmd = start.command("qemu", self.disk, self.seed, None, args)
        self.assertEqual(cmd[cmd.index("-nic") + 1], "user,model=virtio-net-pci")
        self.assertEqual(cmd[cmd.index("-monitor") + 1], "none")
        self.assertNotIn("-fw_cfg", cmd)
        self.assertFalse(any("hostfwd" in item or "virtfs" in item for item in cmd))
        args.offline = True
        cmd = start.command("qemu", self.disk, self.seed, None, args)
        self.assertEqual(cmd[cmd.index("-nic") + 1], "none")

    def test_progress_filter(self):
        serial = io.BytesIO(b"private\nLTOS_INSTALL secret\nLTOS_START !!\nLTOS_START duplicate\n"
                            b"LTOS_UNKNOWN raw\nLTOS_READY\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            start.report_progress(serial)
        self.assertEqual(out.getvalue().splitlines(), [start.STEPS[i] for i in
                                                      (b"INSTALL", b"START", b"READY")])

    @unittest.skipUnless(shutil.which("qemu-img"), "qemu-img not installed")
    def test_disk_and_transient_password(self):
        qimg = shutil.which("qemu-img")
        subprocess.run([qimg, "create", "-q", "-f", "qcow2", str(self.local), "4M"], check=True)
        seen = []

        def inspect(cmd):
            if "-fw_cfg" in cmd:
                path = Path(cmd[cmd.index("-fw_cfg") + 1].split("file=", 1)[1])
                secret = path.read_bytes()
                self.assertRegex(secret, rb"^[a-z]{18}\Z")
                if start.os.name != "nt":
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
                self.assertNotIn(secret.decode("ascii"), " ".join(cmd))
                seen.append(path)
            return 0

        with patch.multiple(start, tool=lambda name: qimg, launch=inspect,
                            SHA256=start.digest(self.local), SIZE=self.local.stat().st_size):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(start.run(self.args), 0)
                first = start.digest(self.disk)
                self.args.offline = True
                self.assertEqual(start.run(self.args), 0)
                self.assertEqual(start.digest(self.disk), first)
            self.assertEqual(len(re.findall("LTOS password: [a-z]{18}", out.getvalue())), 1)
            self.assertEqual(len(seen), 1)
            self.assertFalse(seen[0].exists())
            with self.assertRaises(ValueError):
                start.create_disk(qimg, self.base, self.local)


if __name__ == "__main__":
    unittest.main()
