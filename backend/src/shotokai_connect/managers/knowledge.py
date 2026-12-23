"""KnowledgeManager: writing articles and finding them again, and the glossary of terms.

Each public method is one use case and one unit of work. Review, versions and
media follow with the wiki tasks (SKS-28 to SKS-33).
"""

from uuid import UUID

from shotokai_connect.access.ports import ArticleAccess, GlossaryAccess, SearchAccess
from shotokai_connect.domain.errors import Conflict, Invalid, NotFound
from shotokai_connect.domain.search import Indexed, Passage, normalize
from shotokai_connect.domain.wiki import Article, Draft, Finding, GlossaryDraft, GlossaryEntry
from shotokai_connect.engines import content
from shotokai_connect.utilities.audit import AuditLog
from shotokai_connect.utilities.security import Caller

MAX_TITLE = 200
MAX_SEARCH_TEXT = 100
MAX_FINDINGS = 20
MAX_TERM = 80
MAX_OTHER_WORDS = 12


class KnowledgeManager:
    def __init__(
        self,
        articles: ArticleAccess,
        glossary: GlossaryAccess,
        search: SearchAccess,
        audit: AuditLog,
    ) -> None:
        self._articles = articles
        self._glossary = glossary
        self._search = search
        self._audit = audit

    def write(self, caller: Caller, draft: Draft) -> Article:
        """Stores a new article by the caller and makes it findable."""
        draft = Draft(
            title=draft.title.strip(),
            body=draft.body.strip(),
            tags=tuple(tag.strip() for tag in draft.tags if tag.strip()),
        )
        if not draft.title or len(draft.title) > MAX_TITLE:
            raise Invalid(f"An article needs a title of at most {MAX_TITLE} characters")
        if not draft.body:
            raise Invalid("An article needs a text")

        article = self._articles.add(draft, caller.person_id)
        self._search.index(Indexed.ARTICLE, article.id, _passages_of(article))
        self._audit.record(caller.person_id, "article.written", article.id, {"title": draft.title})
        return article

    def article(self, article_id: UUID) -> Article:
        article = self._articles.article(article_id)
        if article is None:
            raise NotFound("No such article")
        return article

    def search(self, text: str) -> list[Finding]:
        """Articles whose title, tags or text hold the search text, best first.

        Without a search text: all articles by title, each with its beginning.
        """
        text = text.strip()
        if len(text) > MAX_SEARCH_TEXT:
            raise Invalid(f"A search text has at most {MAX_SEARCH_TEXT} characters")
        if not text:
            return [Finding(article, _beginning(article)) for article in self._articles.articles()]

        hits = self._search.find(Indexed.ARTICLE, text, MAX_FINDINGS)
        articles = {a.id: a for a in self._articles.articles({hit.subject_id for hit in hits})}
        return [
            Finding(articles[hit.subject_id], hit.text)
            for hit in hits
            if hit.subject_id in articles
        ]

    # --- the glossary

    def glossary(self) -> list[GlossaryEntry]:
        """Karate terms with other words for them, by term. The search uses them."""
        return self._glossary.entries()

    def add_term(self, caller: Caller, draft: GlossaryDraft) -> GlossaryEntry:
        entry = self._glossary.add(self._checked(draft, apart_from=None))
        self._audit.record(caller.person_id, "glossary.added", entry.id, {"term": entry.term})
        return entry

    def change_term(self, caller: Caller, entry_id: UUID, draft: GlossaryDraft) -> GlossaryEntry:
        self._known(entry_id)
        self._glossary.change(entry_id, self._checked(draft, apart_from=entry_id))
        entry = self._known(entry_id)
        self._audit.record(caller.person_id, "glossary.changed", entry.id, {"term": entry.term})
        return entry

    def remove_term(self, caller: Caller, entry_id: UUID) -> None:
        entry = self._known(entry_id)
        self._glossary.remove(entry_id)
        self._audit.record(caller.person_id, "glossary.removed", entry.id, {"term": entry.term})

    def _known(self, entry_id: UUID) -> GlossaryEntry:
        entry = self._glossary.entry(entry_id)
        if entry is None:
            raise NotFound("No such glossary entry")
        return entry

    def _checked(self, draft: GlossaryDraft, apart_from: UUID | None) -> GlossaryDraft:
        """The draft, tidied. A term stands in the glossary once, whatever the spelling."""
        term = draft.term.strip()
        if not normalize(term) or len(term) > MAX_TERM:
            raise Invalid(f"An entry needs a term of at most {MAX_TERM} characters")

        other_words: list[str] = []
        for word in (word.strip() for word in draft.other_words):
            if word and not any(_same_word(word, kept) for kept in (term, *other_words)):
                other_words.append(word)
        if not other_words or len(other_words) > MAX_OTHER_WORDS:
            raise Invalid(f"An entry needs one to {MAX_OTHER_WORDS} other words for its term")
        if any(len(word) > MAX_TERM for word in other_words):
            raise Invalid(f"Another word has at most {MAX_TERM} characters")

        if any(
            entry.id != apart_from and _same_word(entry.term, term)
            for entry in self._glossary.entries()
        ):
            raise Conflict("term-exists", f"{term} is in the glossary already")
        return GlossaryDraft(term, tuple(other_words))


def _same_word(one: str, other: str) -> bool:
    return normalize(one) == normalize(other)


def _beginning(article: Article) -> str:
    return next(iter(content.passages(article.body)), "")


def _passages_of(article: Article) -> list[Passage]:
    """What the index keeps of an article.

    Title and tags come first, as a passage that shows the beginning of the text
    when it is the one that matches.
    """
    heading = f"{article.title}. {', '.join(article.tags)}"
    return [
        Passage(_beginning(article), compared_as=heading),
        *(Passage(text) for text in content.passages(article.body)),
    ]
