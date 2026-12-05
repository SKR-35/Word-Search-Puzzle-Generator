"""Parse topic blocks and validate puzzle vocabulary."""

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .models import WordEntry
from .normalization import SEPARATORS, is_latin_letter, to_grid_text
from .vocabulary import validate_unique_vocabulary


@dataclass(frozen=True)
class Topic:
    name: str
    words: tuple[str, ...]
    entries: tuple[WordEntry, ...] = ()


def normalize(word: str) -> str:
    return re.sub(r"[ -]", "", word.upper())


def _parse_entry(line: str, line_no: int, grid_size: int) -> WordEntry:
    match = re.fullmatch(r"([^()]+?)(?:\s+\(([^()]+)\))?", line)
    if match is None:
        raise ValueError(f"Invalid word/phrase on line {line_no}: {line!r}")
    display = unicodedata.normalize("NFC", match[1].strip())
    language = match[2].strip() if match[2] is not None else None
    if language is not None and not language:
        raise ValueError(f"Empty language on line {line_no}")
    if not display or any(
        not is_latin_letter(char)
        and not (
            char in SEPARATORS
            and 0 < index < len(display) - 1
            and is_latin_letter(display[index - 1])
            and is_latin_letter(display[index + 1])
        )
        for index, char in enumerate(display)
    ):
        raise ValueError(f"Invalid word/phrase on line {line_no}: {line!r}")
    grid = to_grid_text(display, language)
    if not all(is_latin_letter(char) for char in grid):
        raise ValueError(f"Invalid normalized word on line {line_no}: {line!r}")
    if len(grid) > grid_size:
        raise ValueError(f"Word {line!r} exceeds grid size {grid_size}")
    if len(grid) < 3:
        raise ValueError(f"Word {line!r} is too short")
    return WordEntry(display, grid, language)


def parse_input(
    path: str | Path,
    *,
    grid_size: int = 20,
    words_per_topic: int = 15,
    alphabet: str = "ascii",
) -> list[Topic]:
    if alphabet not in {"ascii", "latin-unicode"}:
        raise ValueError(f"Unsupported alphabet: {alphabet!r}")
    if words_per_topic < 1:
        raise ValueError("Words per topic must be at least 1")
    if grid_size < 5:
        raise ValueError("Grid size must be at least 5")
    lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
    topics: list[Topic] = []
    current_name: str | None = None
    current_words: list[str] = []
    current_entries: list[WordEntry] = []

    def finish() -> None:
        if current_name is None:
            return
        if len(current_words) != words_per_topic:
            raise ValueError(
                f"Topic '{current_name}' requires exactly {words_per_topic} words; "
                f"got {len(current_words)}"
            )
        normalized = (
            [entry.grid_text for entry in current_entries]
            if alphabet == "latin-unicode"
            else [normalize(w) for w in current_words]
        )
        if len(set(normalized)) != len(normalized):
            raise ValueError(f"Duplicate words in topic '{current_name}'")
        if alphabet == "latin-unicode":
            try:
                validate_unique_vocabulary(normalized)
            except ValueError as exc:
                raise ValueError(f"Topic '{current_name}': {exc}") from exc
        topics.append(Topic(current_name, tuple(current_words), tuple(current_entries)))

    for line_no, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().startswith("topic:"):
            finish()
            current_name = line.split(":", 1)[1].strip()
            if not current_name:
                raise ValueError(f"Empty topic on line {line_no}")
            current_words = []
            current_entries = []
            continue
        if current_name is None:
            raise ValueError(f"Word before topic declaration on line {line_no}")
        if alphabet == "latin-unicode":
            entry = _parse_entry(line, line_no, grid_size)
            current_entries.append(entry)
            current_words.append(entry.grid_text)
            continue
        if not re.fullmatch(r"[A-Za-z]+(?:[ -][A-Za-z]+)*", line):
            raise ValueError(f"Invalid word/phrase on line {line_no}: {line!r}")
        word = normalize(line)
        if len(word) > grid_size:
            raise ValueError(f"Word {line!r} exceeds grid size {grid_size}")
        if len(word) < 2:
            raise ValueError(f"Word {line!r} is too short")
        current_words.append(line.upper())
    finish()
    if not topics:
        raise ValueError("No topics found")
    return topics
