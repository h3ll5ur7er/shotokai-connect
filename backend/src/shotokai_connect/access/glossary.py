"""The glossary of karate terms, and what it means for a search.

An entry pairs a term with other words for it: other spellings and German
descriptions. A search text that names one of them is also searched under the others,
so that "Fusstritt" finds a note that only says "Mae-Geri". The language model does
not know these terms; the glossary does, exactly and predictably.
"""

from collections.abc import Iterable
from uuid import UUID

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from shotokai_connect.access import spelling
from shotokai_connect.domain.search import normalize
from shotokai_connect.domain.wiki import GlossaryDraft, GlossaryEntry
from shotokai_connect.schema import GlossaryEntryRow

# A word such as "Fusstritt" can stand for many terms. Each one is a search of its own.
MAX_OTHER_SEARCHES = 8


def other_words_for(text: str, entries: Iterable[GlossaryEntry]) -> list[str]:
    """What else to search for: the other names of every entry that the text names.

    Names that the text names itself are left out. The search finds them anyway.
    """
    others: dict[str, str] = {}
    for entry in entries:
        named = [_names(text, name) for name in entry.names]
        if any(named):
            for name, is_named in zip(entry.names, named, strict=True):
                if not is_named:
                    others.setdefault(normalize(name), name)
    return list(others.values())[:MAX_OTHER_SEARCHES]


def _names(text: str, name: str) -> bool:
    """The text is the name or a part of it, or the name stands in the text as whole words.

    A part is enough in one direction only: "Tritt" names "Fusstritt", but "Formular"
    does not name "Form".
    """
    if spelling.share_found(text, name) >= spelling.CLOSE_ENOUGH:
        return True
    wanted = normalize(name)
    words = [normalize(word) for word in text.split()]
    return any(
        "".join(words[first:last]) == wanted
        for first in range(len(words))
        for last in range(first + 1, len(words) + 1)
    )


def entries(db: Session) -> list[GlossaryEntry]:
    """All entries, by term. Shared with the search, which reads the glossary too."""
    rows = db.scalars(select(GlossaryEntryRow).order_by(GlossaryEntryRow.term))
    return [GlossaryEntry(row.id, row.term, tuple(row.other_words)) for row in rows]


class SqlGlossaryAccess:
    def __init__(self, db: Session) -> None:
        self._db = db

    def entries(self) -> list[GlossaryEntry]:
        return entries(self._db)

    def entry(self, entry_id: UUID) -> GlossaryEntry | None:
        return next((entry for entry in self.entries() if entry.id == entry_id), None)

    def add(self, draft: GlossaryDraft) -> GlossaryEntry:
        row = GlossaryEntryRow(term=draft.term, other_words=list(draft.other_words))
        self._db.add(row)
        self._db.flush()
        return GlossaryEntry(row.id, row.term, tuple(row.other_words))

    def change(self, entry_id: UUID, draft: GlossaryDraft) -> None:
        self._db.execute(
            update(GlossaryEntryRow)
            .where(GlossaryEntryRow.id == entry_id)
            .values(term=draft.term, other_words=list(draft.other_words))
        )

    def remove(self, entry_id: UUID) -> None:
        self._db.execute(delete(GlossaryEntryRow).where(GlossaryEntryRow.id == entry_id))
