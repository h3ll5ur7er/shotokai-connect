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


# --- the glossary

MAE_GERI = {"term": "Mae-Geri", "otherWords": ["Fusstritt nach vorne"]}


def test_the_technical_commission_adds_an_entry_and_everyone_reads_it(wiki: Api) -> None:
    added = wiki.client.post("/api/wiki/glossary", json=MAE_GERI, headers=wiki.as_(wiki.commission))

    assert added.status_code == 201
    assert added.json() == {"id": added.json()["id"], **MAE_GERI}
    listed = wiki.client.get("/api/wiki/glossary", headers=wiki.as_(wiki.member))
    assert listed.json() == [added.json()]


def test_with_an_entry_the_search_finds_the_term_by_its_german_word(wiki: Api) -> None:
    wiki.knowledge.write(wiki.member, Draft("Kihon", "Zehnmal Mae Geri pro Seite.", ()))
    before = wiki.client.get("/api/wiki/articles?q=Fusstritt", headers=wiki.as_(wiki.member))
    wiki.client.post("/api/wiki/glossary", json=MAE_GERI, headers=wiki.as_(wiki.commission))

    after = wiki.client.get("/api/wiki/articles?q=Fusstritt", headers=wiki.as_(wiki.member))

    assert [f["title"] for f in before.json()] == ["Mae-Geri: Hüfte und Standbein"]
    assert [f["title"] for f in after.json()] == ["Mae-Geri: Hüfte und Standbein", "Kihon"]


def test_an_entry_is_changed_and_removed(wiki: Api) -> None:
    by = wiki.as_(wiki.commission)
    entry_id = wiki.client.post("/api/wiki/glossary", json=MAE_GERI, headers=by).json()["id"]
    wider = {"term": "Mae-Geri", "otherWords": ["Fusstritt nach vorne", "Tritt"]}

    changed = wiki.client.put(f"/api/wiki/glossary/{entry_id}", json=wider, headers=by)
    removed = wiki.client.delete(f"/api/wiki/glossary/{entry_id}", headers=by)

    assert (changed.status_code, changed.json()) == (200, {"id": entry_id, **wider})
    assert (removed.status_code, removed.content) == (204, b"")
    assert wiki.client.get("/api/wiki/glossary", headers=by).json() == []


def test_a_member_reads_the_glossary_but_does_not_change_it(wiki: Api) -> None:
    by = wiki.as_(wiki.member)

    assert wiki.client.get("/api/wiki/glossary", headers=by).status_code == 200
    assert wiki.client.post("/api/wiki/glossary", json=MAE_GERI, headers=by).status_code == 403
    assert (
        wiki.client.put(f"/api/wiki/glossary/{uuid4()}", json=MAE_GERI, headers=by).status_code
        == 403
    )
    assert wiki.client.delete(f"/api/wiki/glossary/{uuid4()}", headers=by).status_code == 403


def test_glossary_problems_have_their_codes(wiki: Api) -> None:
    by = wiki.as_(wiki.commission)
    wiki.client.post("/api/wiki/glossary", json=MAE_GERI, headers=by)

    no_words = wiki.client.post(
        "/api/wiki/glossary", json={"term": "Kata", "otherWords": []}, headers=by
    )
    twice = wiki.client.post(
        "/api/wiki/glossary", json={"term": "mae geri", "otherWords": ["Tritt"]}, headers=by
    )
    unknown = wiki.client.put(f"/api/wiki/glossary/{uuid4()}", json=MAE_GERI, headers=by)

    assert (no_words.status_code, no_words.json()["code"]) == (422, "invalid")
    assert (twice.status_code, twice.json()["code"]) == (409, "term-exists")
    assert (unknown.status_code, unknown.json()["code"]) == (404, "not-found")
