"""Data models for multilingual word search entries."""

from dataclasses import dataclass


@dataclass(frozen=True)
class WordEntry:
    """A word or phrase with separate display and grid representations."""

    display_text: str
    grid_text: str
    language: str | None = None
