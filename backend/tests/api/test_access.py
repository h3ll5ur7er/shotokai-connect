"""Keeping the wrong people out (US-50, AC-8)."""

from collections.abc import Iterator
from uuid import uuid4

import pytest
from fastapi.dependencies.models import Dependant
from fastapi.routing import RouteContext, iter_route_contexts

from shotokai_connect.api.auth import PERSONA_HEADER, declared_access
from shotokai_connect.app import create_app
from shotokai_connect.settings import Settings
from shotokai_connect.utilities.security import Permission
from tests.api.conftest import Api, ApiFactory

OPEN_TO = {"/api/health": "public", "/api/personas": "public", "/api/me": "signed-in"}
APP = create_app(Settings())


def api_routes() -> list[RouteContext]:
    """Every route that runs our code, however deeply its router is nested."""
    return [
        route
        for route in iter_route_contexts(APP.routes)
        if getattr(route, "dependant", None) is not None
    ]


def declarations(dependant: Dependant) -> Iterator[object]:
    """What the dependencies of a route say about access, outermost first."""
    for dependency in dependant.dependencies:
        if dependency.call is not None and (declared := declared_access(dependency.call)):
            yield declared
        else:
            yield from declarations(dependency)


def test_the_walk_sees_every_operation_of_the_api() -> None:
    operations = sum(len(methods) for methods in APP.openapi()["paths"].values())

    assert len(api_routes()) == operations > 0


@pytest.mark.parametrize("route", api_routes(), ids=lambda r: f"{sorted(r.methods)[0]} {r.path}")
def test_every_route_declares_who_may_call_it(route: RouteContext) -> None:
    declared = set(declarations(route.dependant))

    assert len(declared) == 1, "declare exactly one: require(...), current_caller or public"
    if route.path in OPEN_TO:
        assert declared == {OPEN_TO[route.path]}
    else:
        assert isinstance(declared.pop(), Permission)


def test_without_signing_in_nothing_but_the_public_routes_answers(api: Api) -> None:
    session = api.a_session()

    for method, path in [
        ("GET", "/api/training/sessions?from=2027-01-01&to=2027-01-31"),
        ("GET", f"/api/training/sessions/{session.id}"),
        ("PUT", f"/api/training/sessions/{session.id}/leaders/me"),
        ("GET", "/api/me"),
    ]:
        response = api.client.request(method, path)
        assert response.status_code == 401, path
        assert response.json()["code"] == "unauthenticated"
    assert api.training.session(session.id) == session


@pytest.mark.parametrize("persona", ["not-a-uuid", str(uuid4())])
def test_an_unknown_persona_is_not_signed_in(api: Api, persona: str) -> None:
    response = api.client.get("/api/me", headers={PERSONA_HEADER: persona})

    assert response.status_code == 401


def test_with_demo_sign_in_off_nobody_gets_in_and_no_names_are_listed(
    make_api: ApiFactory,
) -> None:
    api = make_api(demo_sign_in=False)

    assert api.client.get("/api/me", headers=api.as_(api.leader)).status_code == 401
    assert api.client.get("/api/personas").status_code == 404
    assert api.client.get("/api/health").status_code == 200


def test_a_member_cannot_staff_a_session_by_calling_the_api_directly(api: Api) -> None:
    session = api.a_session()

    response = api.client.put(
        f"/api/training/sessions/{session.id}/leaders/me", headers=api.as_(api.member)
    )

    assert response.status_code == 403
    assert response.json()["code"] == "forbidden"
    assert response.headers["content-type"] == "application/problem+json"
    assert api.training.session(session.id) == session


def test_a_leader_cannot_generate_a_plan(api: Api) -> None:
    response = api.client.post(
        "/api/training/plans", json={"year": 2027, "half": 1}, headers=api.as_(api.leader)
    )

    assert response.status_code == 403
    assert api.training.sessions == {}
