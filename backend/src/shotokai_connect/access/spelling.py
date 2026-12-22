"""Comparing texts by their spelling. Pure functions, used by the search index.

A text is described by its letter triples. That makes "Mae-Geri", "Mae Geri" and
"maegeri" the same, wherever the term stands in a passage, and it finds a word inside
a longer one. It knows nothing about meaning: that is the other half of the search
(see search.py).
"""

import re
import unicodedata
import zlib

DIMENSIONS = 1024
# A passage that contains at least this share of the search text counts as a find.
CLOSE_ENOUGH = 0.85

_NOT_A_LETTER_OR_DIGIT = re.compile(r"[^a-z0-9]+")


def normalize(text: str) -> str:
    """Lower case, without accents, and without anything that is not a letter or digit."""
    plain = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(c for c in plain if not unicodedata.combining(c))
    return _NOT_A_LETTER_OR_DIGIT.sub("", without_accents)


def passage_vector(text: str) -> list[float]:
    """A passage as a vector: 1 where one of its letter triples lands, 0 elsewhere.

    The triples run across word ends, which is what makes "Mae Geri" hold "maegeri".
    """
    vector = [0.0] * DIMENSIONS
    for triple in _triples(text):
        vector[_place(triple)] = 1.0
    return vector


def query_vector(text: str) -> list[float]:
    """A search text as a vector whose entries add up to 1 (all 0 if it is too short).

    Its inner product with a passage vector is the share of the search text that
    the passage contains, between 0 and 1. Each word is looked for on its own, so
    the words may stand anywhere in the passage.
    """
    places = {_place(triple) for word in text.split() for triple in _triples(word)}
    vector = [0.0] * DIMENSIONS
    for place in places:
        vector[place] = 1.0 / len(places)
    return vector


def share_found(query: str, passage: str) -> float:
    """The share of the search text that the passage contains, between 0 and 1."""
    pairs = zip(query_vector(query), passage_vector(passage), strict=True)
    return sum(q * p for q, p in pairs)


def _triples(text: str) -> set[str]:
    letters = normalize(text)
    return {letters[i : i + 3] for i in range(len(letters) - 2)}


def _place(triple: str) -> int:
    return zlib.crc32(triple.encode()) % DIMENSIONS
