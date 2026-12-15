"""Exercise the installed Native skill, with an optional trusted local wheel."""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/tools-and-research/second-brain"


class NativeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / "host/skills/second-brain"
        shutil.copytree(SKILL, self.skill)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.vault = self.root / "knowledge"

    def run_skill(self, *args):
        return subprocess.run(
            [sys.executable, "-I", str(self.skill / "scripts/native.py"), *args],
            cwd=self.root, env=dict(os.environ, PATH=str(self.bin)), capture_output=True, timeout=15,
        )

    def test_only_compatible_cli_can_start(self):
        for version, accepted in (
            (None, False),
            (b"\xff", False),
            (b"other 0.1.0", False),
            (b"second-brain 0.0.9", False),
            (b"second-brain 0.2.0", False),
            (b"second-brain 0.1.1rc1", False),
            (b"second-brain 0.1.0", True),
            (b"second-brain 0.1.42", True),
        ):
            with self.subTest(version=version):
                stub = self.bin / "sb"
                stub.unlink(missing_ok=True)
                if version is not None:
                    stub.write_bytes(
                        b'#!/bin/sh\nif [ "$1" = --version ]; then echo probe >> calls; '
                        b'echo "' + version + b'"; exit; fi\necho invoked > "$2"\n'
                    )
                    stub.chmod(0o755)
                result = self.run_skill("--vault", str(self.vault), "init")
                self.assertEqual(self.vault.exists(), accepted, result.stderr)
                self.assertEqual(result.returncode == 0, accepted)
                if not accepted:
                    self.assertIn(b"0.1.0", result.stderr)
                    self.assertIn(b"0.2.0", result.stderr)
                    self.assertIn(b"wheel", result.stderr)
                    self.assertIn(b"git+https://github.com/legout/second-brain", result.stderr)
                    continue
                assert version is not None
                self.vault.unlink()
                calls = self.root / "calls"
                calls.unlink()
                result = self.run_skill("--version")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, version + b"\n")
                self.assertEqual(calls.read_bytes(), b"probe\n")

    def test_installed_wheel(self):
        path = os.environ.get("SB_WHEEL")
        digest = os.environ.get("SB_WHEEL_SHA256")
        if not path and not digest:
            self.skipTest("real CLI integration not checked: supply SB_WHEEL and SB_WHEEL_SHA256")
        if not path or not digest:
            self.fail("set both SB_WHEEL and SB_WHEEL_SHA256")
        wheel = Path(path).resolve(strict=True)
        self.assertEqual(hashlib.sha256(wheel.read_bytes()).hexdigest(), digest)
        env = self.root / "env"
        subprocess.run(["uv", "venv", "--offline", "--python", "3.12", str(env)], check=True)
        self.bin = env / "bin"
        subprocess.run(["uv", "pip", "install", "--offline", "--python", str(self.bin / "python"),
                        "--no-deps", str(wheel)], check=True)
        vault_args = ("--vault", str(self.vault))
        result = self.run_skill(*vault_args, "init")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.vault / "schema.md").is_file())
        self.assertEqual(self.run_skill(*vault_args, "doctor").returncode, 0)

        archive = self.root / "portable.zip"
        subprocess.run([sys.executable, str(ROOT / "scripts/build_second_brain.py"), str(wheel),
                        digest, str(archive)], check=True)
        portable = self.root / "portable"
        with ZipFile(archive) as built:
            built.extractall(portable)
        result = subprocess.run(
            [str(self.bin / "python"), "-IS", str(portable / "scripts/portable.py"),
             *vault_args, "doctor"],
            cwd=self.root, env=dict(os.environ, PATH=""), capture_output=True, timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
