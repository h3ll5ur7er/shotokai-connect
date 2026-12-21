"""The wiki routes: finding and reading articles."""

from uuid import uuid4

import pytest

from shotokai_connect.domain.wiki import Draft
from tests.api.conftest import Api


@pytest.fixture
def wiki(api: Api) -> Api:
    api.knowledge.write(
        api.member,
        Draft("Mae-Geri: Hüfte und Standbein", "Der Mae-Geri ist ein Fusstritt.", ("Kihon",)),
    )
    api.knowledge.write(api.leader, Draft("Aufwärmen", "Wir kreisen die Schultern.", ()))
    return api


def test_a_search_finds_articles_with_the_passage_in_camel_case(wiki: Api) -> None:
    response = wiki.client.get("/api/wiki/articles?q=mae geri", headers=wiki.as_(wiki.member))

    assert response.status_code == 200
    (finding,) = response.json()
    assert finding == {
        "id": finding["id"],
        "title": "Mae-Geri: Hüfte und Standbein",
        "tags": ["Kihon"],
        "status": "new",
        "author": {"id": str(wiki.member.person_id), "displayName": "Anna Keller"},
        "passage": "Der Mae-Geri ist ein Fusstritt.",
    }


def test_without_a_search_text_all_articles_are_listed(wiki: Api) -> None:
    response = wiki.client.get("/api/wiki/articles", headers=wiki.as_(wiki.member))

    assert [f["title"] for f in response.json()] == ["Aufwärmen", "Mae-Geri: Hüfte und Standbein"]


def test_an_overlong_search_text_is_invalid(wiki: Api) -> None:
    response = wiki.client.get(f"/api/wiki/articles?q={'x' * 101}", headers=wiki.as_(wiki.member))

    assert response.status_code == 422
    assert response.json()["code"] == "invalid"


def test_an_article_is_read_whole(wiki: Api) -> None:
    listed = wiki.client.get("/api/wiki/articles?q=Schultern", headers=wiki.as_(wiki.member))
    article_id = listed.json()[0]["id"]

    article = wiki.client.get(f"/api/wiki/articles/{article_id}", headers=wiki.as_(wiki.member))

    assert article.status_code == 200
    body = article.json()
    assert (body["title"], body["body"]) == ("Aufwärmen", "Wir kreisen die Schultern.")
    assert body["author"]["displayName"] == "Marco Frei"
    assert body["updatedAt"]


def test_an_unknown_article_is_not_found(wiki: Api) -> None:
    response = wiki.client.get(f"/api/wiki/articles/{uuid4()}", headers=wiki.as_(wiki.member))

    assert response.status_code == 404


def test_the_wiki_is_closed_to_those_who_are_not_signed_in(wiki: Api) -> None:
    assert wiki.client.get("/api/wiki/articles").status_code == 401
