"""Vocabulary preflight and unchanged quality scoring tests."""

import pytest

from word_search_generator.generator import Puzzle, generate, generate_quality
from word_search_generator.parser import Topic, parse_input
from word_search_generator.quality import evaluate
from word_search_generator.vocabulary import validate_unique_vocabulary


@pytest.mark.parametrize(
    ("words", "message"),
    [
        (["ÉTÉ"], "Palindrome"),
        (["CAFÉ", "CAFÉ"], "Duplicate"),
        (["CAFÉ", "XXCAFÉ"], "substring"),
        (["CAFÉ", "XXÉFAC"], "substring"),
        (["CAFÉ", "ÉFAC"], "substring"),
        (["XXÉFAC", "CAFÉ"], "substring"),
    ],
)
def test_conflicts(words, message):
    with pytest.raises(ValueError, match=message):
        validate_unique_vocabulary(words)


def test_distinct_diacritics():
    validate_unique_vocabulary(["CAFE", "CAFÉ", "CŒUR"])


def test_parser_checks_normalized_words(tmp_path):
    path = tmp_path / "words.txt"
    path.write_text("topic: Sample\nCA-FÉ\nXXÉFAC\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Sample.*substring"):
        parse_input(path, words_per_topic=2, alphabet="latin-unicode")


def test_legacy_parser_unchanged(tmp_path):
    path = tmp_path / "words.txt"
    path.write_text("topic: Sample\nLEVEL\nLEVELS\n", encoding="utf-8")
    assert parse_input(path, words_per_topic=2)[0].words == ("LEVEL", "LEVELS")


@pytest.mark.parametrize("factory", [generate, generate_quality])
def test_direct_generation_rejects_conflict(factory):
    words = ("ÉTÉ", *(f"ABC{chr(65 + i)}Z" for i in range(14)))
    with pytest.raises(ValueError, match="Palindrome"):
        factory(Topic("Sample", words), alphabet="latin-unicode")


def test_quality_invariant_under_unicode_substitution():
    puzzle = generate(parse_input("examples/input.txt")[0], seed=123)
    from dataclasses import replace

    table = str.maketrans("AEIOU", "ĄÉİÖÜ")
    unicode_puzzle = Puzzle(
        puzzle.topic,
        tuple(row.translate(table) for row in puzzle.grid),
        tuple(replace(p, word=p.word.translate(table)) for p in puzzle.placements),
        puzzle.seed,
    )
    assert evaluate(unicode_puzzle) == evaluate(puzzle)
