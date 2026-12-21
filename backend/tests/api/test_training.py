"""The training routes: calendar, staffing, planning."""

from datetime import date
from uuid import uuid4

from shotokai_connect.domain.people import PersonRef
from tests.api.conftest import Api


def test_the_calendar_lists_the_sessions_of_the_period_in_camel_case(api: Api) -> None:
    api.a_session(day=date(2027, 2, 1))
    session = api.a_session(
        day=date(2027, 1, 18), leaders=(PersonRef(api.leader.person_id, "Marco Frei"),)
    )

    response = api.client.get(
        "/api/training/sessions?from=2027-01-01&to=2027-01-31", headers=api.as_(api.member)
    )

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": str(session.id),
            "day": "2027-01-18",
            "startTime": "19:00:00",
            "endTime": "20:30:00",
            "location": "Turnhalle A",
            "status": "staffed",
            "leaders": [{"id": str(api.leader.person_id), "displayName": "Marco Frei"}],
            "cancellationReason": None,
            "note": "",
            "present": None,
        }
    ]


def test_a_cancelled_session_tells_why(api: Api) -> None:
    session = api.a_session(cancelled=True, cancellation_reason="Halle gesperrt")

    body = api.client.get(
        f"/api/training/sessions/{session.id}", headers=api.as_(api.member)
    ).json()

    assert (body["status"], body["cancellationReason"]) == ("cancelled", "Halle gesperrt")


def test_a_period_without_dates_is_an_invalid_request(api: Api) -> None:
    response = api.client.get("/api/training/sessions", headers=api.as_(api.member))

    assert response.status_code == 422
    assert response.json()["code"] == "invalid"
    assert "from" in response.json()["detail"]


def test_an_unknown_session_is_not_found(api: Api) -> None:
    response = api.client.get(f"/api/training/sessions/{uuid4()}", headers=api.as_(api.member))

    assert response.status_code == 404
    assert response.json()["code"] == "not-found"


def test_a_leader_takes_over_and_withdraws(api: Api) -> None:
    session = api.a_session()
    path = f"/api/training/sessions/{session.id}/leaders/me"

    taken = api.client.put(path, headers=api.as_(api.leader))
    assert taken.status_code == 200
    assert taken.json()["status"] == "staffed"
    assert [leader["displayName"] for leader in taken.json()["leaders"]] == ["Marco Frei"]

    withdrawn = api.client.delete(path, headers=api.as_(api.leader))
    assert withdrawn.json()["status"] == "open"
    assert api.audit.actions == ["session.leader-added", "session.leader-removed"]


def test_taking_over_a_cancelled_session_is_a_conflict_with_its_own_code(api: Api) -> None:
    session = api.a_session(cancelled=True)

    response = api.client.put(
        f"/api/training/sessions/{session.id}/leaders/me", headers=api.as_(api.leader)
    )

    assert response.status_code == 409
    assert response.json()["code"] == "session-cancelled"


def test_the_committee_previews_then_generates_a_half_year(api: Api) -> None:
    period = {"year": 2027, "half": 1}

    preview = api.client.post(
        "/api/training/plans/preview", json=period, headers=api.as_(api.committee)
    )
    assert preview.status_code == 200
    assert preview.json()["sessionCount"] == 77
    assert api.training.sessions == {}

    generated = api.client.post("/api/training/plans", json=period, headers=api.as_(api.committee))
    assert generated.status_code == 201
    assert len(api.training.sessions) == 77

    again = api.client.post("/api/training/plans", json=period, headers=api.as_(api.committee))
    assert (again.json()["sessionCount"], again.json()["alreadyPlanned"]) == (0, 77)


def test_a_half_year_other_than_one_or_two_is_invalid(api: Api) -> None:
    response = api.client.post(
        "/api/training/plans/preview",
        json={"year": 2027, "half": 3},
        headers=api.as_(api.committee),
    )

    assert response.status_code == 422


def test_a_leader_writes_what_a_session_is_about_and_a_member_reads_it(api: Api) -> None:
    session = api.a_session()
    path = f"/api/training/sessions/{session.id}"

    written = api.client.put(
        f"{path}/note", json={"text": "Schwerpunkt: Mae-Geri"}, headers=api.as_(api.leader)
    )

    assert written.status_code == 200
    assert written.json()["note"] == "Schwerpunkt: Mae-Geri"
    assert (
        api.client.get(path, headers=api.as_(api.member)).json()["note"] == "Schwerpunkt: Mae-Geri"
    )


def test_a_member_cannot_write_a_note(api: Api) -> None:
    session = api.a_session()

    response = api.client.put(
        f"/api/training/sessions/{session.id}/note",
        json={"text": "Schwerpunkt: Mae-Geri"},
        headers=api.as_(api.member),
    )

    assert response.status_code == 403
    assert api.training.sessions[session.id].note == ""


def test_notes_answer_when_something_was_last_done(api: Api) -> None:
    older = api.a_session(day=date(2027, 1, 5))
    newer = api.a_session(day=date(2027, 1, 12))
    for session, text in (
        (older, "Kihon: Mae Geri."),
        (newer, "Kata. Danach Mae-Geri am Partner."),
    ):
        api.client.put(
            f"/api/training/sessions/{session.id}/note",
            json={"text": text},
            headers=api.as_(api.leader),
        )

    found = api.client.get("/api/training/notes?q=maegeri", headers=api.as_(api.member)).json()

    assert [(f["session"]["day"], f["passage"]) for f in found] == [
        ("2027-01-12", "Kata. Danach Mae-Geri am Partner."),
        ("2027-01-05", "Kihon: Mae Geri."),
    ]


def test_an_overlong_note_is_invalid(api: Api) -> None:
    response = api.client.put(
        f"/api/training/sessions/{api.a_session().id}/note",
        json={"text": "x" * 2001},
        headers=api.as_(api.leader),
    )

    assert response.status_code == 422
