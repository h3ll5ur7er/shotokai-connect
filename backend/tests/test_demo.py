"""The demo data file and the seed."""

from datetime import date
from pathlib import Path

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from shotokai_connect import demo
from shotokai_connect.access.articles import SqlArticleAccess
from shotokai_connect.access.embedding import NoEmbedder
from shotokai_connect.access.glossary import SqlGlossaryAccess
from shotokai_connect.access.search import SqlSearchAccess
from shotokai_connect.access.training import SqlTrainingAccess
from shotokai_connect.domain.training import HalfYear, SessionStatus
from shotokai_connect.managers.knowledge import KnowledgeManager
from shotokai_connect.managers.training import TrainingManager
from shotokai_connect.schema import PersonRow
from shotokai_connect.utilities.security import permissions_of
from shotokai_connect.utilities.sql import SqlAuditLog

DATA = demo.DemoData.load(Path(__file__).resolve().parents[2] / "demo" / "demo-data.json")
TODAY = date(2027, 1, 14)


def test_the_file_is_valid_and_its_names_resolve() -> None:
    names = {person.name for person in DATA.people}
    used = {
        name
        for group in (*DATA.sessions.past_leaders, *DATA.sessions.upcoming_leaders)
        for name in group
    }

    assert used <= names
    assert len({person.id for person in DATA.people}) == len(DATA.people)


def test_the_listed_permissions_are_what_the_policy_grants_the_roles() -> None:
    """The frontend demo has no backend to ask, so the file repeats the policy."""
    for person in DATA.people:
        assert set(person.permissions) == permissions_of(person.roles), person.name


def test_month_day_entries_are_set_in_each_year() -> None:
    rules = DATA.rules_for([2026, 2027])

    assert {h.day for h in rules.holidays} >= {date(2026, 8, 1), date(2027, 8, 1)}
    assert len(rules.breaks) == 2 * len(DATA.planning_rules["breaks"])


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        (date(2027, 1, 14), [HalfYear(2027, 1), HalfYear(2027, 2)]),
        (date(2026, 12, 21), [HalfYear(2026, 2), HalfYear(2027, 1)]),
    ],
)
def test_the_seed_covers_this_half_year_and_the_next(today: date, expected: list[HalfYear]) -> None:
    assert demo.periods_around(today) == expected


@pytest.mark.integration
def test_seeding_gives_people_and_a_calendar_in_every_state(db: Session) -> None:
    assert demo.seed(db, DATA, TODAY, NoEmbedder()) is True

    assert db.scalar(select(func.count()).select_from(PersonRow)) == len(DATA.people)
    sessions = SqlTrainingAccess(db).sessions_between(date(2027, 1, 1), date(2027, 12, 31))
    past = [s for s in sessions if s.day < TODAY]
    upcoming = [s for s in sessions if s.day >= TODAY]
    assert past
    assert {s.status for s in past} == {SessionStatus.HELD}
    assert {s.status for s in upcoming} == {
        SessionStatus.OPEN,
        SessionStatus.STAFFED,
        SessionStatus.CANCELLED,
    }
    assert upcoming[0].day == TODAY
    assert [leader.display_name for leader in upcoming[0].leaders] == ["Marco Frei"]
    assert upcoming[0].note.startswith("Schwerpunkt: Mae-Geri")
    assert upcoming[5].cancellation_reason == "Halle gesperrt"


@pytest.mark.integration
def test_seeded_past_sessions_have_attendance_and_notes(db: Session) -> None:
    demo.seed(db, DATA, TODAY, NoEmbedder())
    access = SqlTrainingAccess(db)
    first, second = access.sessions_between(date(2027, 1, 1), date(2027, 1, 5))

    attendance = access.attendance(first.id)
    assert [p.display_name for p in attendance.led_by] == ["Eva Steiner"]
    assert [p.display_name for p in attendance.members] == DATA.sessions.past_attendance[0]
    assert attendance.recorded_by is not None
    assert first.present == 6
    assert first.note.startswith("Kihon: Mae-Geri")
    assert [g.name for g in access.attendance(second.id).guests] == ["Noah (Schnuppern)"]


@pytest.mark.integration
def test_seeded_notes_answer_when_something_was_last_done(db: Session) -> None:
    demo.seed(db, DATA, date(2027, 2, 1), NoEmbedder())
    training = TrainingManager(
        SqlTrainingAccess(db), SqlSearchAccess(db, NoEmbedder()), SqlAuditLog(db)
    )

    found = training.find_notes("heian shodan")

    assert len(found) >= 2
    assert [f.session.day for f in found] == sorted((f.session.day for f in found), reverse=True)
    assert all("Heian Shodan" in f.passage for f in found)


@pytest.mark.integration
def test_seeded_articles_are_found_in_every_spelling_and_carry_their_status(db: Session) -> None:
    """Acceptance scenario AC-5, on PostgreSQL with pgvector."""
    demo.seed(db, DATA, TODAY, NoEmbedder())
    knowledge = KnowledgeManager(
        SqlArticleAccess(db),
        SqlGlossaryAccess(db),
        SqlSearchAccess(db, NoEmbedder()),
        SqlAuditLog(db),
    )

    found = {
        spelling: knowledge.search(spelling) for spelling in ("Mae-Geri", "mae geri", "MAEGERI")
    }

    titles = [sorted(f.article.title for f in findings) for findings in found.values()]
    assert titles[0] == titles[1] == titles[2]
    assert titles[0] == [
        "Kihon für Erwachsene",
        "Kumite: Distanz finden",
        "Mae-Geri: Hüfte und Standbein",
    ]
    passages = {f.article.title: f.passage for f in found["Mae-Geri"]}
    assert "Mae Geri pro Seite" in passages["Kihon für Erwachsene"]
    statuses = {f.article.title: f.article.status for f in knowledge.search("")}
    assert statuses["Mae-Geri: Hüfte und Standbein"] == "published"
    assert statuses["Kumite: Distanz finden"] == "new"


@pytest.mark.integration
def test_seeding_twice_changes_nothing(db: Session) -> None:
    demo.seed(db, DATA, TODAY, NoEmbedder())

    assert demo.seed(db, DATA, TODAY, NoEmbedder()) is False


@pytest.mark.integration
def test_with_the_seeded_glossary_a_german_word_finds_notes_that_use_the_term(db: Session) -> None:
    """No note says "Fusstritt"; the glossary knows it as Mae-Geri and Yoko-Geri."""
    demo.seed(db, DATA, date(2027, 2, 1), NoEmbedder())
    training = TrainingManager(
        SqlTrainingAccess(db), SqlSearchAccess(db, NoEmbedder()), SqlAuditLog(db)
    )

    found = training.find_notes("Fusstritt")

    assert {"Mae-Geri", "Yoko-Geri"} <= {
        term for f in found for term in ("Mae-Geri", "Yoko-Geri") if term in f.passage
    }
    assert all("Geri" in f.passage for f in found)
