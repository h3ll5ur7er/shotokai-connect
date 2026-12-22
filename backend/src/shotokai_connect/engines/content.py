"""ContentEngine: rules about text.

Pure: text in, values out.
"""

import re

PASSAGE_LENGTH = 240

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_PARAGRAPH_END = re.compile(r"\n\s*\n")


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
