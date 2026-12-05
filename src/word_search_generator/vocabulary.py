"""Preflight checks for unique eight-direction word placement."""

from collections.abc import Sequence
from itertools import combinations


def validate_unique_vocabulary(words: Sequence[str]) -> None:
    """Reject conflicts in already normalized grid words."""
    if len(set(words)) != len(words):
        raise ValueError("Duplicate normalized words")
    for word in words:
        if word == word[::-1]:
            raise ValueError(f"Palindrome cannot occur uniquely: {word!r}")
    for first, second in combinations(words, 2):
        short, long = sorted((first, second), key=len)
        if short in long or short[::-1] in long:
            raise ValueError(
                f"Forward/reverse substring conflict: {first!r}, {second!r}"
            )
