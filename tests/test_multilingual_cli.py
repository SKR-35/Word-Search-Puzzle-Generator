"""End-to-end CLI compatibility tests using synthetic input."""

import os
import sys

import pytest
from pypdf import PdfReader

from word_search_generator.cli import main
from word_search_generator.database import connect, load_puzzle

WORDS = (
    "ÉABC",
    "ĞDEF",
    "ŁGHI",
    "ŒJKL",
    "ÑMNO",
    "ŞPQR",
    "ÜSTV",
    "ČWXY",
    "ŽZAB",
    "İCDE",
    "ÖFGH",
    "ĄIJK",
    "ĘLMN",
    "ÓPQS",
    "ẞTUV",
)


def run_cli(monkeypatch, tmp_path, *, unicode=False, pdf=False):
    source = tmp_path / "input.txt"
    words = WORDS if unicode else tuple(w[1:] + "X" for w in WORDS)
    lines = list(words)
    if unicode:
        lines[0] = "É-ABC (French)"
    source.write_text("topic: Synthetic\n" + "\n".join(lines), encoding="utf-8")
    db = tmp_path / "puzzles.db"
    args = [
        "word-search",
        str(source),
        "--db",
        str(db),
        "--min-quality",
        "0",
        "--candidates",
        "2",
    ]
    if unicode:
        args += ["--alphabet", "latin-unicode"]
    if pdf:
        args += ["--pdf-dir", str(tmp_path / "pdf")]
        if unicode:
            args += ["--unicode-font", os.environ["WORD_SEARCH_TEST_FONT"]]
    monkeypatch.setattr(sys, "argv", args)
    main()
    with connect(db) as conn:
        puzzle, topic, _ = load_puzzle(conn, 1)
    assert topic.words == words
    assert len(puzzle.placements) == 15
    return topic


def test_legacy_cli(monkeypatch, tmp_path):
    assert not run_cli(monkeypatch, tmp_path, pdf=True).entries
    assert len(list((tmp_path / "pdf").glob("*.pdf"))) == 2


def test_unicode_cli(monkeypatch, tmp_path):
    topic = run_cli(monkeypatch, tmp_path, unicode=True)
    assert topic.entries[0].display_text == "É-ABC"
    assert topic.entries[0].language == "French"


def test_unicode_cli_pdf(monkeypatch, tmp_path):
    if not os.environ.get("WORD_SEARCH_TEST_FONT"):
        pytest.skip("Set WORD_SEARCH_TEST_FONT to a Unicode TrueType font")
    run_cli(monkeypatch, tmp_path, unicode=True, pdf=True)
    texts = [
        page.extract_text()
        for path in (tmp_path / "pdf").glob("*.pdf")
        for page in PdfReader(path).pages
    ]
    assert any("É-ABC (French)" in text for text in texts)


def test_unicode_pdf_requires_font(monkeypatch, tmp_path):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "word-search",
            "unused.txt",
            "--alphabet",
            "latin-unicode",
            "--db",
            str(tmp_path / "db"),
            "--pdf-dir",
            "pdf",
        ],
    )
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert not list(tmp_path.iterdir())
