"""Tests for multilingual text normalization."""

import pytest

from word_search_generator.normalization import (
    is_valid_grid_text,
    normalize_unicode,
    to_grid_text,
)


@pytest.mark.parametrize(
    ("text", "language", "expected"),
    [
        ("elephant", None, "ELEPHANT"),
        ("miłość", "Polish", "MIŁOŚĆ"),
        ("iyilik", "Turkish", "İYİLİK"),
        ("ışık", "Turkish", "IŞIK"),
        ("tình yêu", "Vietnamese", "TÌNH YÊU"),
        ("cœur", "French", "CŒUR"),
    ],
)
def test_normalize_unicode(text, language, expected):
    assert normalize_unicode(text, language) == expected


def test_nfc_normalization():
    assert normalize_unicode("E\u0301") == "É"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("TÌNH YÊU", "TÌNHYÊU"),
        ("PAG-IBIG", "PAGIBIG"),
        ("AUJOURD’HUI", "AUJOURDHUI"),
        ("AUJOURD'HUI", "AUJOURDHUI"),
        ("MIŁOŚĆ", "MIŁOŚĆ"),
        ("GROẞ", "GROẞ"),
    ],
)
def test_to_grid_text(text, expected):
    assert to_grid_text(text) == expected


@pytest.mark.parametrize("text", ["HELLO", "MIŁOŚĆ", "İYİLİK", "CŒUR", "GROẞ"])
def test_valid_latin_text(text):
    assert is_valid_grid_text(text)


@pytest.mark.parametrize(
    "text", ["", "HELLO123", "HELLO!", "HELLO WORLD", "你好", "Привет"]
)
def test_invalid_latin_text(text):
    assert not is_valid_grid_text(text)
