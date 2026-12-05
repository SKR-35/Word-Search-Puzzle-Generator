"""Opt-in multilingual parsing and legacy compatibility tests."""

import pytest

from word_search_generator.models import WordEntry
from word_search_generator.parser import Topic, parse_input


def parse_words(tmp_path, words, **kwargs):
    path = tmp_path / "words.txt"
    path.write_text("topic: Sample\n" + "\n".join(words), encoding="utf-8-sig")
    return parse_input(path, words_per_topic=len(words), **kwargs)[0]


def test_legacy_default(tmp_path):
    words = ["ab", "ice cream", "well-made"]
    expected = Topic("Sample", ("AB", "ICE CREAM", "WELL-MADE"))
    assert parse_words(tmp_path, words) == expected
    assert parse_words(tmp_path, words, alphabet="ascii") == expected


def test_unicode_entries(tmp_path):
    topic = parse_words(
        tmp_path,
        ["cafe\u0301 (French)", "çiçek (Turkish)", "blue sky"],
        alphabet="latin-unicode",
    )
    assert topic.entries == (
        WordEntry("café", "CAFÉ", "French"),
        WordEntry("çiçek", "ÇİÇEK", "Turkish"),
        WordEntry("blue sky", "BLUESKY"),
    )
    assert topic.words == ("CAFÉ", "ÇİÇEK", "BLUESKY")


@pytest.mark.parametrize("word", ["CAFÉ", "APPLE (English)", "DON’T"])
def test_ascii_rejects_new_format(tmp_path, word):
    with pytest.raises(ValueError, match="Invalid word"):
        parse_words(tmp_path, [word])


@pytest.mark.parametrize(
    "word", ["ab", "A--BC", "-ABC", "ABC!", "ABC ( )", "ABC (X) (Y)", "АBC", "ABC2"]
)
def test_invalid_unicode(tmp_path, word):
    with pytest.raises(ValueError):
        parse_words(tmp_path, [word], alphabet="latin-unicode")


def test_duplicate_normalized(tmp_path):
    with pytest.raises(ValueError, match="Duplicate"):
        parse_words(
            tmp_path,
            ["CAFÉ (French)", "CAFE\u0301 (Spanish)"],
            alphabet="latin-unicode",
        )


def test_grid_length(tmp_path):
    with pytest.raises(ValueError, match="exceeds grid size"):
        parse_words(tmp_path, ["ABC-DEF"], alphabet="latin-unicode", grid_size=5)


def test_unknown_alphabet(tmp_path):
    with pytest.raises(ValueError, match="Unsupported alphabet"):
        parse_words(tmp_path, ["APPLE"], alphabet="unknown")


def test_multiple_topics(tmp_path):
    path = tmp_path / "topics.txt"
    path.write_text("topic: A\nCAFÉ\ntopic: B\nAPPLE\n", encoding="utf-8")
    topics = parse_input(path, words_per_topic=1, alphabet="latin-unicode")
    assert [t.words for t in topics] == [("CAFÉ",), ("APPLE",)]
    assert [len(t.entries) for t in topics] == [1, 1]
