"""Check the unedited serializer independently of later translation steps."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DUMP = ROOT / "rom/hayate.nds"


@pytest.mark.skipif(not DUMP.is_file(), reason="no dump in rom/")
def test_identity():
    subprocess.run([sys.executable, "-X", "utf8", "tools/ndsrom.py", str(DUMP)],
                   cwd=ROOT, check=True)
