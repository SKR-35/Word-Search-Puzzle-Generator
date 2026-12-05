"""Unicode generation and exact legacy seed regression tests."""

import hashlib
import string

import pytest

from word_search_generator.generator import generate, generate_quality, occurrences
from word_search_generator.parser import Topic, parse_input


@pytest.fixture
def unicode_topic():
    return Topic(
        "Synthetic",
        (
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
        ),
    )


def test_unicode_generation(unicode_topic):
    puzzle = generate(unicode_topic, seed=123, alphabet="latin-unicode")
    assert puzzle == generate(unicode_topic, seed=123, alphabet="latin-unicode")
    assert all(len(row) == 20 for row in puzzle.grid)
    assert {p.word for p in puzzle.placements} == set(unicode_topic.words)
    assert all(len(occurrences(puzzle.grid, w)) == 1 for w in unicode_topic.words)
    allowed = set(string.ascii_uppercase).union(*unicode_topic.words)
    assert set("".join(puzzle.grid)) <= allowed
    occupied = {
        (p.row + k * p.dr, p.col + k * p.dc)
        for p in puzzle.placements
        for k in range(len(p.word))
    }
    assert any(
        ch not in string.ascii_uppercase
        for r, row in enumerate(puzzle.grid)
        for c, ch in enumerate(row)
        if (r, c) not in occupied
    )


def test_unicode_requires_opt_in(unicode_topic):
    with pytest.raises(ValueError, match="A-Z"):
        generate(unicode_topic)


def test_unicode_quality(unicode_topic):
    puzzle, report = generate_quality(
        unicode_topic, alphabet="latin-unicode", candidates=2, min_quality=0
    )
    assert 0 <= report.score <= 100
    assert all(len(occurrences(puzzle.grid, w)) == 1 for w in unicode_topic.words)


@pytest.mark.parametrize("word", ["ΑBCD", "AB", "A B", "abc", "A123"])
def test_invalid_unicode_word(unicode_topic, word):
    topic = Topic("Invalid", (word, *unicode_topic.words[1:]))
    with pytest.raises(ValueError, match="Latin Unicode"):
        generate(topic, alphabet="latin-unicode")


def test_unknown_alphabet(unicode_topic):
    with pytest.raises(ValueError, match="Unsupported alphabet"):
        generate(unicode_topic, alphabet="unknown")


def test_legacy_seed_regression():
    expected = (
        "ec2dd6f2a4898d1c69087cc7c843b77af6422bfd425318345f2fcb603d24e07b",
        "e31f73d9876177e510dcf2073175dce6c18048fb63df977d8684d660fa14b2ed",
    )
    for topic, digest in zip(parse_input("examples/input.txt"), expected, strict=True):
        puzzle = generate(topic, seed=123)
        assert hashlib.sha256(repr(puzzle).encode()).hexdigest() == digest
        assert puzzle == generate(topic, seed=123, alphabet="ascii")
