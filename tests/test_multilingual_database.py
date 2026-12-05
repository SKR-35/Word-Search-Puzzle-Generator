"""Persistence and additive schema migration regression tests."""

import sqlite3

import pytest

from word_search_generator.database import connect, load_puzzle, save_many
from word_search_generator.generator import generate_quality
from word_search_generator.models import WordEntry
from word_search_generator.parser import Topic, parse_input


def test_unicode_roundtrip(tmp_path):
    words = (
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
    entries = (
        WordEntry("É-ABC", words[0], "French"),
        *(WordEntry(w, w) for w in words[1:]),
    )
    topic = Topic("Synthetic", words, entries)
    puzzle, report = generate_quality(
        topic, alphabet="latin-unicode", candidates=2, min_quality=0
    )
    with connect(tmp_path / "test.db") as conn:
        item = (topic, puzzle, report)
        assert save_many(conn, [item], alphabet="latin-unicode", min_quality=0) == [
            (1, True)
        ]
        assert save_many(conn, [item], alphabet="latin-unicode", min_quality=0) == [
            (1, False)
        ]
        assert load_puzzle(conn, 1) == (puzzle, topic, report)
        assert conn.execute("SELECT alphabet FROM puzzles").fetchone() == (
            "latin-unicode",
        )
        assert conn.execute(
            "SELECT original_word FROM words WHERE normalized_word = ?", (words[0],)
        ).fetchone() == ("É-ABC",)
        with pytest.raises(ValueError):
            save_many(conn, [item], min_quality=0)


def test_v1_migration(tmp_path):
    path = tmp_path / "legacy.db"
    topic = parse_input("examples/input.txt")[0]
    puzzle, report = generate_quality(topic, candidates=2, min_quality=0)
    with connect(path) as conn:
        save_many(conn, [(topic, puzzle, report)], min_quality=0)
        conn.execute("ALTER TABLE puzzles DROP COLUMN alphabet")
        conn.execute("ALTER TABLE puzzles DROP COLUMN entries_json")
        conn.execute("PRAGMA user_version = 1")
        conn.commit()
        before = conn.execute("SELECT * FROM puzzles").fetchall()
        words = conn.execute("SELECT * FROM words").fetchall()
    for _ in range(2):
        with connect(path) as conn:
            assert conn.execute("PRAGMA user_version").fetchone() == (2,)
            assert [r[:-2] for r in conn.execute("SELECT * FROM puzzles")] == before
            assert conn.execute("SELECT * FROM words").fetchall() == words
            assert load_puzzle(conn, 1) == (puzzle, topic, report)
            assert save_many(conn, [(topic, puzzle, report)], min_quality=0) == [
                (1, False)
            ]


def test_future_schema_rejected(tmp_path):
    path = tmp_path / "future.db"
    with sqlite3.connect(path) as conn:
        conn.execute("PRAGMA user_version = 99")
    with pytest.raises(RuntimeError, match="Unsupported"), connect(path):
        pass
    with sqlite3.connect(path) as conn:
        assert conn.execute("SELECT name FROM sqlite_master").fetchall() == []
