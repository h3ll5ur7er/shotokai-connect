"""ContentEngine: what the wiki search needs to know about text.

Pure: text in, values out.

The two `embed_` functions are where the meaning of "similar" lives. Today they
compare spelling: a text is described by its letter triples, so "Mae-Geri", "Mae Geri"
and "maegeri" are the same, wherever the term stands in a passage. They know nothing
about meaning, and little about typing errors. Replacing them with a language model
(so that "Fusstritt" finds "Mae-Geri") changes these two functions, DIMENSIONS and
CLOSE_ENOUGH, and nothing else (task SKS-57).
"""

import re
import unicodedata
import zlib

DIMENSIONS = 1024
PASSAGE_LENGTH = 240
# A passage that contains at least this share of the search text counts as a find.
CLOSE_ENOUGH = 0.85

_NOT_A_LETTER_OR_DIGIT = re.compile(r"[^a-z0-9]+")
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_PARAGRAPH_END = re.compile(r"\n\s*\n")


def normalize(text: str) -> str:
    """Lower case, without accents, and without anything that is not a letter or digit."""
    plain = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(c for c in plain if not unicodedata.combining(c))
    return _NOT_A_LETTER_OR_DIGIT.sub("", without_accents)


def passages(text: str) -> list[str]:
    """Cuts a text into passages of at most PASSAGE_LENGTH characters.

    Sentences stay whole where they fit, and paragraphs are never joined.
    """
    found: list[str] = []
    for paragraph in _PARAGRAPH_END.split(text):
        current = ""
        for piece in _pieces(paragraph):
            if current and len(current) + 1 + len(piece) > PASSAGE_LENGTH:
                found.append(current)
                current = piece
            else:
                current = f"{current} {piece}".strip()
        if current:
            found.append(current)
    return found


def _pieces(paragraph: str) -> list[str]:
    """Sentences, with those longer than a passage cut at a word."""
    pieces: list[str] = []
    for sentence in _SENTENCE_END.split(paragraph.strip()):
        current = ""
        for word in sentence.split():
            if current and len(current) + 1 + len(word) > PASSAGE_LENGTH:
                pieces.append(current)
                current = word
            else:
                current = f"{current} {word}".strip()
        if current:
            pieces.append(current)
    return pieces


def embed_passage(text: str) -> list[float]:
    """A passage as a vector: 1 where one of its letter triples lands, 0 elsewhere.

    The triples run across word ends, which is what makes "Mae Geri" hold "maegeri".
    """
    vector = [0.0] * DIMENSIONS
    for triple in _triples(text):
        vector[_place(triple)] = 1.0
    return vector


def embed_query(text: str) -> list[float]:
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


def _triples(text: str) -> set[str]:
    letters = normalize(text)
    return {letters[i : i + 3] for i in range(len(letters) - 2)}


def _place(triple: str) -> int:
    return zlib.crc32(triple.encode()) % DIMENSIONS
