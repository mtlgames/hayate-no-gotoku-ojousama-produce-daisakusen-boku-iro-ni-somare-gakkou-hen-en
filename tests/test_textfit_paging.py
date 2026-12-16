"""textfit pages long dialogue at sentence (else clause) ends, never leaving a stub box."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import textfit  # noqa: E402


def test_pages_at_sentence_end():
    text = "...It seems one of the butlers from Segawa-san's house is sneaking around... If you find him, throw him out."
    pages = textfit.layout(text, "dialogue")
    assert len(pages) == 2
    assert pages[0][-1].endswith("...")
    assert pages[1] == ["If you find him, throw him out."]


def test_clause_end_when_one_sentence_overflows():
    text = ("These days, you can compete against the best singers in the country on the karaoke charts, "
            "right from your own room.")
    pages = textfit.layout(text, "dialogue")
    assert len(pages) == 2 and pages[0][-1].endswith(",")


def test_no_stub_box():
    text = "Oh, maybe I should have played along with the joke and pretended to be surprised by all of it after all."
    pages = textfit.layout(text, "dialogue")
    assert all(len(" ".join(p)) > 15 for p in pages[:-1])


def test_explicit_page_kept():
    pages = textfit.layout("First sentence here.{page}Second one.", "dialogue")
    assert pages == [["First sentence here."], ["Second one."]]
