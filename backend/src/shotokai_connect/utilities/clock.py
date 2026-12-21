"""What time it is. Managers take these as parameters, so that tests can set the day."""

from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

CLUB_TIME_ZONE = ZoneInfo("Europe/Zurich")


def today() -> date:
    """The calendar day where the club trains."""
    return datetime.now(CLUB_TIME_ZONE).date()


def now() -> datetime:
    return datetime.now(UTC)
