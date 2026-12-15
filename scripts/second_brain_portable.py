"""Run the bundled distribution only, with Python's site and environment disabled."""

import sys
from importlib.metadata import distribution
from pathlib import Path

expected = "second-brain {version}"
remedy = f"Expected {expected}. Use Python 3.12+ with -IS and unpack the verified ZIP again."
if sys.version_info < (3, 12) or not (sys.flags.isolated and sys.flags.no_site):
    sys.exit(remedy)
entry = Path(__file__).resolve()
sys.path.insert(0, str(entry.parent))
try:
    package = distribution("second-brain")
    actual = f"{package.name} {package.version}"
    if actual != expected:
        sys.exit(f"Found {actual}. {remedy}")
    from second_brain.cli import main
    if "selftest" in sys.argv[1:]:
        from second_brain import selftest
        selftest.CLI = (sys.executable, "-IS", str(entry))
except (ImportError, OSError, ValueError):
    sys.exit(remedy)
sys.exit(main())
