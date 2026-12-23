"""The attendance routes: the sheet, recording, reading."""

from uuid import uuid4

from shotokai_connect.domain.people import PersonRef
from tests.api.conftest import Api


def path(api: Api, session_id: object, tail: str = "") -> str:
    return f"/api/training/sessions/{session_id}/attendance{tail}"


def test_the_sheet_gives_roster_session_and_the_planned_leaders(api: Api) -> None:
    session = api.a_session(leaders=(PersonRef(api.leader.person_id, "Marco Frei"),))

    response = api.client.get(path(api, session.id, "/sheet"), headers=api.as_(api.leader))

    assert response.status_code == 200
    sheet = response.json()
    assert sheet["session"]["id"] == str(session.id)
    assert [(e["displayName"], e["canLead"]) for e in sheet["roster"]] == [
        ("Anna Keller", False),
        ("Eva Steiner", True),
        ("Jonas Meier", False),
        ("Marco Frei", True),
        ("Tim Baumann", True),
    ]
    assert [p["displayName"] for p in sheet["attendance"]["ledBy"]] == ["Marco Frei"]
    assert sheet["attendance"]["recorded"] is False


def test_a_leader_records_members_and_a_guest_and_a_member_reads_the_list(api: Api) -> None:
    session = api.a_session()
    guest = str(uuid4())
    commands = [
        {"kind": "add-leader", "personId": str(api.leader.person_id)},
        {"kind": "add-member", "personId": str(api.member.person_id)},
        {"kind": "add-guest", "entryId": guest, "guestName": "Luca"},
    ]

    recorded = api.client.post(
        path(api, session.id, "/commands"), json={"commands": commands}, headers=api.as_(api.leader)
    )

    assert recorded.status_code == 200
    read = api.client.get(path(api, session.id), headers=api.as_(api.member))
    assert read.json() == recorded.json()
    assert read.json() == {
        "ledBy": [{"id": str(api.leader.person_id), "displayName": "Marco Frei"}],
        "members": [{"id": str(api.member.person_id), "displayName": "Anna Keller"}],
        "guests": [{"id": guest, "name": "Luca"}],
        "recorded": True,
        "recordedBy": {"id": str(api.leader.person_id), "displayName": "Marco Frei"},
        "recordedAt": "2027-01-18T20:45:00Z",
    }
    listed = api.client.get(
        f"/api/training/sessions/{session.id}", headers=api.as_(api.member)
    ).json()
    assert (listed["status"], listed["present"]) == ("held", 2)


def test_a_member_can_neither_record_nor_get_the_roster(api: Api) -> None:
    """Keeping the wrong people out (AC-8): by calling the API directly."""
    session = api.a_session()
    command = {"kind": "add-member", "personId": str(api.member.person_id)}

    recording = api.client.post(
        path(api, session.id, "/commands"),
        json={"commands": [command]},
        headers=api.as_(api.member),
    )
    sheet = api.client.get(path(api, session.id, "/sheet"), headers=api.as_(api.member))

    assert (recording.status_code, sheet.status_code) == (403, 403)
    assert api.training.attendance(session.id).members == ()


def test_the_committee_alone_cannot_record(api: Api) -> None:
    """The permission matrix: the committee edits attendance only if also a leader."""
    session = api.a_session()

    response = api.client.post(
        path(api, session.id, "/commands"),
        json={"commands": []},
        headers=api.as_(api.committee),
    )

    assert response.status_code == 403


def test_recording_a_cancelled_session_is_a_conflict(api: Api) -> None:
    session = api.a_session(cancelled=True)

    response = api.client.post(
        path(api, session.id, "/commands"), json={"commands": []}, headers=api.as_(api.leader)
    )

    assert (response.status_code, response.json()["code"]) == (409, "session-cancelled")


def test_a_command_with_an_unknown_kind_or_field_is_invalid(api: Api) -> None:
    session = api.a_session()

    for command in ({"kind": "erase-everything"}, {"kind": "add-member", "who": "Anna"}):
        response = api.client.post(
            path(api, session.id, "/commands"),
            json={"commands": [command]},
            headers=api.as_(api.leader),
        )
        assert response.status_code == 422


def test_attendance_of_an_unknown_session_is_not_found(api: Api) -> None:
    assert api.client.get(path(api, uuid4()), headers=api.as_(api.member)).status_code == 404
