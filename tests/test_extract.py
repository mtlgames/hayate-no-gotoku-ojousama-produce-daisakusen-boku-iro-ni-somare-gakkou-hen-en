"""Keep the original text round trip in the one-command check."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(not (ROOT / "rom/hayate.nds").is_file(), reason="no dump in rom/")
def test_extract():
    subprocess.run([sys.executable, "-X", "utf8", "tools/extract.py", "--check"],
                   cwd=ROOT, check=True)
