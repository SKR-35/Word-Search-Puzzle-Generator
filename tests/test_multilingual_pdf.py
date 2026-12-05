import os
from pathlib import Path

import pytest
from pypdf import PdfReader

from word_search_generator.generator import Puzzle
from word_search_generator.models import WordEntry
from word_search_generator.parser import Topic
from word_search_generator.pdf_export import export_pdfs


def sample():
    topic = Topic("Example", ("ÉABC",), (WordEntry("É-ABC", "ÉABC", "French"),))
    return [(1, Puzzle("Example", ("ÉABC", "ABCD", "BCDE", "CDEF"), (), 1), topic)]


def test_missing_unicode_font(tmp_path):
    with pytest.raises(ValueError, match="requires unicode_font_path"):
        export_pdfs(sample(), tmp_path)
    assert not list(tmp_path.iterdir())


def test_unicode_pdf(tmp_path):
    font = os.environ.get("WORD_SEARCH_TEST_FONT")
    if not font:
        pytest.skip("Set WORD_SEARCH_TEST_FONT to a Unicode TrueType font")
    paths = export_pdfs(sample(), tmp_path, unicode_font_path=Path(font))
    assert "É-ABC (French)" in PdfReader(paths[0]).pages[0].extract_text()
    assert "É" in PdfReader(paths[1]).pages[0].extract_text()
