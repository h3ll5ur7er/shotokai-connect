"""The club wiki: finding and reading articles, and the glossary of karate terms."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from shotokai_connect import wiring
from shotokai_connect.api.auth import require
from shotokai_connect.api.errors import PROBLEM_RESPONSES
from shotokai_connect.api.schemas import Article, ArticleFinding, GlossaryEntry, GlossaryEntryIn
from shotokai_connect.managers.knowledge import MAX_SEARCH_TEXT, KnowledgeManager
from shotokai_connect.utilities.security import Caller, Permission

router = APIRouter(prefix="/wiki", tags=["wiki"], responses=PROBLEM_RESPONSES)

Knowledge = Annotated[KnowledgeManager, Depends(wiring.knowledge_manager)]
Reader = Annotated[Caller, Depends(require(Permission.WIKI_READ))]
GlossaryKeeper = Annotated[Caller, Depends(require(Permission.GLOSSARY_WRITE))]


@router.get("/articles")
def find_articles(
    knowledge: Knowledge,
    _: Reader,
    search: Annotated[str, Query(alias="q", max_length=MAX_SEARCH_TEXT)] = "",
) -> list[ArticleFinding]:
    """Articles whose title, tags or text hold the search text, best first.

    Spelling variants such as "Mae-Geri", "Mae Geri" and "maegeri" find the same,
    and a word from the glossary also finds what is written under its other words.
    Without a search text: all articles by title.
    """
    return [ArticleFinding.of(finding) for finding in knowledge.search(search)]


@router.get("/articles/{article_id}")
def get_article(knowledge: Knowledge, _: Reader, article_id: UUID) -> Article:
    return Article.of(knowledge.article(article_id))


@router.get("/glossary")
def list_glossary(knowledge: Knowledge, _: Reader) -> list[GlossaryEntry]:
    """Karate terms with other words for them, by term."""
    return [GlossaryEntry.model_validate(entry) for entry in knowledge.glossary()]


@router.post("/glossary", status_code=201)
def add_glossary_entry(
    knowledge: Knowledge, caller: GlossaryKeeper, entry: GlossaryEntryIn
) -> GlossaryEntry:
    """Adds a term. From then on a search for one of its words also finds the others."""
    return GlossaryEntry.model_validate(knowledge.add_term(caller, entry.draft()))


@router.put("/glossary/{entry_id}")
def change_glossary_entry(
    knowledge: Knowledge, caller: GlossaryKeeper, entry_id: UUID, entry: GlossaryEntryIn
) -> GlossaryEntry:
    return GlossaryEntry.model_validate(knowledge.change_term(caller, entry_id, entry.draft()))


@router.delete("/glossary/{entry_id}", status_code=204)
def remove_glossary_entry(knowledge: Knowledge, caller: GlossaryKeeper, entry_id: UUID) -> None:
    knowledge.remove_term(caller, entry_id)
