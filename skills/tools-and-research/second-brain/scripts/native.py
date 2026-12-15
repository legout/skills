"""Run only the installed Second Brain CLI whose version we checked."""

import os
import re
import shutil
import subprocess
import sys

REQUIRED = "second-brain >=0.1.0,<0.2.0 (stable)"


def compatible(identity: str) -> bool:
    return re.fullmatch(r"second-brain 0\.1\.(0|[1-9][0-9]*)", identity) is not None


def refuse(actual: str) -> None:
    sys.exit(f"Native: {actual}; expected {REQUIRED}. "
             "Owner remedy: uv tool install git+https://github.com/legout/second-brain "
             "(offline: a verified wheel from its GitHub release), then check PATH. No fallback.")


def main() -> None:
    command = shutil.which("sb")
    if not command:
        refuse("sb missing or not executable")
        return
    command = os.path.abspath(command)
    try:
        probe = subprocess.run([command, "--version"], capture_output=True, timeout=10)
        identity = probe.stdout.decode("ascii").rstrip("\r\n")
        if probe.returncode or not compatible(identity):
            refuse(f"{command} reported {identity[:100]!r} (exit {probe.returncode})")
        if sys.argv[1:] == ["--version"]:
            sys.stdout.buffer.write(probe.stdout)
            sys.stderr.buffer.write(probe.stderr)
            return
        os.execv(command, [command, *sys.argv[1:]])
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        refuse(f"cannot run or read {command}")


if __name__ == "__main__":
    main()
