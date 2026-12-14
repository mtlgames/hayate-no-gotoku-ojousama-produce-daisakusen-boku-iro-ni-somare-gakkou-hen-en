"""The dump is the one in rom.sha1 (skipped on a clone without the dump)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import check_rom  # noqa: E402


@pytest.mark.skipif(not (ROOT / "rom/hayate.nds").is_file(), reason="no dump in rom/")
def test_dump_matches_sha1():
    check_rom.check()
