"""SchedulingEngine: from slots, holidays and breaks to the sessions of a half-year (AC-1)."""

from datetime import date, time

import pytest

from shotokai_connect.domain.training import (
    HalfYear,
    Holiday,
    PlanningRules,
    Slot,
    TrainingBreak,
)
from shotokai_connect.engines import scheduling

MONDAY, TUESDAY, THURSDAY = 0, 1, 3
EVENING = (time(19, 0), time(20, 30))


def rules(**overrides: object) -> PlanningRules:
    slots = tuple(Slot(day, *EVENING, "Turnhalle A") for day in (MONDAY, TUESDAY, THURSDAY))
    return PlanningRules(**{"slots": slots, **overrides})  # type: ignore[arg-type]


def test_every_monday_tuesday_and_thursday_of_the_half_year_gets_a_session() -> None:
    plan = scheduling.plan(HalfYear(2027, 1), rules(), existing_origins=frozenset())

    assert len(plan.to_create) == 77
    assert {s.day.weekday() for s in plan.to_create} == {MONDAY, TUESDAY, THURSDAY}
    assert plan.to_create[0].day == date(2027, 1, 4)
    assert plan.to_create[-1].day == date(2027, 6, 29)


def test_sessions_carry_time_and_location_of_their_slot() -> None:
    slot = Slot(THURSDAY, time(18, 30), time(20, 0), "Turnhalle B")

    plan = scheduling.plan(HalfYear(2027, 1), PlanningRules(slots=(slot,)), frozenset())

    first = plan.to_create[0]
    assert (first.day, first.start_time, first.end_time, first.location) == (
        date(2027, 1, 7),
        time(18, 30),
        time(20, 0),
        "Turnhalle B",
    )


def test_sessions_are_ordered_by_day_then_time() -> None:
    late = Slot(MONDAY, time(20, 30), time(22, 0), "Turnhalle A")
    early = Slot(MONDAY, time(18, 0), time(19, 30), "Turnhalle A")

    plan = scheduling.plan(HalfYear(2027, 1), PlanningRules(slots=(late, early)), frozenset())

    assert [s.start_time for s in plan.to_create[:2]] == [time(18, 0), time(20, 30)]


def test_public_holidays_get_no_session_and_are_reported_with_their_name() -> None:
    easter_monday = Holiday(date(2027, 3, 29), "Ostermontag")

    plan = scheduling.plan(HalfYear(2027, 1), rules(holidays=(easter_monday,)), frozenset())

    assert date(2027, 3, 29) not in {s.day for s in plan.to_create}
    assert [(h.day, h.reason) for h in plan.holidays] == [(date(2027, 3, 29), "Ostermontag")]


def test_a_holiday_on_a_day_without_training_is_not_reported() -> None:
    wednesday = Holiday(date(2027, 1, 6), "Dreikönigstag")

    plan = scheduling.plan(HalfYear(2027, 1), rules(holidays=(wednesday,)), frozenset())

    assert plan.holidays == ()


def test_dates_in_a_training_break_are_optional_not_created() -> None:
    sports_break = TrainingBreak(date(2027, 2, 8), date(2027, 2, 19), "Sportferien")

    plan = scheduling.plan(HalfYear(2027, 1), rules(breaks=(sports_break,)), frozenset())

    assert not any(sports_break.covers(s.day) for s in plan.to_create)
    assert len(plan.optional) == 6
    assert {o.reason for o in plan.optional} == {"Sportferien"}
    assert len(plan.to_create) == 77 - 6


def test_planning_again_creates_nothing_twice() -> None:
    first = scheduling.plan(HalfYear(2027, 1), rules(), frozenset())
    origins = frozenset(s.origin for s in first.to_create)

    again = scheduling.plan(HalfYear(2027, 1), rules(), origins)

    assert again.to_create == ()
    assert again.already_planned == 77


def test_a_moved_session_is_still_recognised_by_its_origin() -> None:
    """The session of 4 January was moved to the 5th; its origin still says the 4th."""
    plan = scheduling.plan(
        HalfYear(2027, 1), rules(), existing_origins=frozenset({"2027-01-04T19:00"})
    )

    assert date(2027, 1, 4) not in {s.day for s in plan.to_create}
    assert plan.already_planned == 1


def test_second_half_year_runs_from_july_to_december() -> None:
    plan = scheduling.plan(HalfYear(2027, 2), rules(), frozenset())

    assert plan.to_create[0].day == date(2027, 7, 1)
    assert plan.to_create[-1].day == date(2027, 12, 30)


def test_leap_day_is_planned_when_it_falls_on_a_training_day() -> None:
    plan = scheduling.plan(HalfYear(2028, 1), rules(), frozenset())

    assert date(2028, 2, 29) in {s.day for s in plan.to_create}


def test_half_year_rejects_anything_but_one_or_two() -> None:
    with pytest.raises(ValueError, match="half"):
        HalfYear(2027, 3)
