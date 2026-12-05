"""Unicode normalization and Latin alphabet validation."""

import unicodedata

SEPARATORS = frozenset(" -'’")


def is_latin_letter(char: str) -> bool:
    """Return whether a character is a Latin-script letter."""
    return (
        len(char) == 1
        and char.isalpha()
        and unicodedata.name(char, "").startswith("LATIN ")
    )


def normalize_unicode(text: str, language: str | None = None) -> str:
    """Normalize text while preserving native Latin characters."""
    text = unicodedata.normalize("NFC", text)
    if language and language.casefold() in {"turkish", "azerbaijani"}:
        text = text.replace("i", "İ").replace("ı", "I")
    return unicodedata.normalize("NFC", text.upper())


def to_grid_text(text: str, language: str | None = None) -> str:
    """Convert display text into a searchable grid representation."""
    normalized = normalize_unicode(text, language)
    return "".join(char for char in normalized if char not in SEPARATORS)


def is_valid_grid_text(text: str) -> bool:
    """Validate a non-empty sequence of Latin-script letters."""
    return bool(text) and all(is_latin_letter(char) for char in text)
