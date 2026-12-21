"""KnowledgeManager: writing articles and finding them again.

Each public method is one use case and one unit of work. Review, versions and
media follow with the wiki tasks (SKS-28 to SKS-33).
"""

from uuid import UUID

from shotokai_connect.access.ports import ArticleAccess, SearchAccess
from shotokai_connect.domain.errors import Invalid, NotFound
from shotokai_connect.domain.search import Indexed, Passage
from shotokai_connect.domain.wiki import Article, Draft, Finding
from shotokai_connect.engines import content
from shotokai_connect.utilities.audit import AuditLog
from shotokai_connect.utilities.security import Caller

MAX_TITLE = 200
MAX_SEARCH_TEXT = 100
MAX_FINDINGS = 20


class KnowledgeManager:
    def __init__(self, articles: ArticleAccess, search: SearchAccess, audit: AuditLog) -> None:
        self._articles = articles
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

        query = content.embed_query(text)
        if not any(query):
            return []
        hits = self._search.find(Indexed.ARTICLE, query, content.CLOSE_ENOUGH, MAX_FINDINGS)
        articles = {a.id: a for a in self._articles.articles({hit.subject_id for hit in hits})}
        return [
            Finding(articles[hit.subject_id], hit.text)
            for hit in hits
            if hit.subject_id in articles
        ]


def _beginning(article: Article) -> str:
    return next(iter(content.passages(article.body)), "")


def _passages_of(article: Article) -> list[Passage]:
    """What the index keeps of an article.

    Title and tags come first, as a passage that shows the beginning of the text
    when it is the one that matches.
    """
    heading = f"{article.title}. {', '.join(article.tags)}"
    return [
        Passage(_beginning(article), content.embed_passage(heading)),
        *(Passage(text, content.embed_passage(text)) for text in content.passages(article.body)),
    ]
