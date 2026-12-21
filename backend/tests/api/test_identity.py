"""Demo sign-in: who can be chosen, and who one is."""

from tests.api.conftest import Api


def test_personas_lists_everyone_by_name_with_roles(api: Api) -> None:
    response = api.client.get("/api/personas")

    assert response.status_code == 200
    assert [(p["displayName"], p["roles"]) for p in response.json()] == [
        ("Anna Keller", ["member"]),
        ("Eva Steiner", ["committee", "member"]),
        ("Marco Frei", ["member", "training-leader"]),
    ]


def test_me_tells_roles_and_what_they_allow(api: Api) -> None:
    response = api.client.get("/api/me", headers=api.as_(api.leader))

    me = response.json()
    assert me["id"] == str(api.leader.person_id)
    assert me["displayName"] == "Marco Frei"
    assert "session.lead" in me["permissions"]
    assert "plan.generate" not in me["permissions"]


def test_health_answers_without_signing_in(api: Api) -> None:
    assert api.client.get("/api/health").json() == {"status": "ok"}
