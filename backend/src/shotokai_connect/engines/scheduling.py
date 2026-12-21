"""SchedulingEngine: derives the training sessions of a period from the planning rules.

Pure: it gets everything it needs, returns a plan, reads nothing and stores nothing.
"""

from collections.abc import Iterator, Set
from datetime import date, timedelta

from shotokai_connect.domain.training import (
    HalfYear,
    Plan,
    PlannedSession,
    PlanningRules,
    SkippedDate,
)


def plan(period: HalfYear, rules: PlanningRules, existing_origins: Set[str]) -> Plan:
    """What has to be created so that the period is fully planned.

    Public holidays get no session. Dates in a training break are optional:
    nothing is created for them. Slot occurrences that already have a session,
    recognised by their origin, are left alone.
    """
    holiday_names = {h.day: h.name for h in rules.holidays}
    to_create: list[PlannedSession] = []
    holidays: dict[date, str] = {}
    optional: list[SkippedDate] = []
    already_planned = 0

    for candidate in _occurrences(period, rules):
        if candidate.day in holiday_names:
            holidays[candidate.day] = holiday_names[candidate.day]
        elif candidate.origin in existing_origins:
            already_planned += 1
        elif (training_break := _break_covering(candidate.day, rules)) is not None:
            optional.append(SkippedDate(candidate.day, training_break))
        else:
            to_create.append(candidate)

    return Plan(
        period=period,
        to_create=tuple(to_create),
        already_planned=already_planned,
        holidays=tuple(SkippedDate(day, name) for day, name in holidays.items()),
        optional=tuple(optional),
    )


def _occurrences(period: HalfYear, rules: PlanningRules) -> Iterator[PlannedSession]:
    """Every slot on every matching day of the period, by day, then by time."""
    slots = sorted(rules.slots, key=lambda slot: slot.start_time)
    day = period.first_day
    while day <= period.last_day:
        for slot in slots:
            if slot.weekday == day.weekday():
                yield PlannedSession(day, slot.start_time, slot.end_time, slot.location)
        day += timedelta(days=1)


def _break_covering(day: date, rules: PlanningRules) -> str | None:
    return next((b.name for b in rules.breaks if b.covers(day)), None)
