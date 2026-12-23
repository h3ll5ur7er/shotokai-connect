"""The API with in-memory storage behind the managers: fast, and no database needed."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from shotokai_connect import wiring
from shotokai_connect.api.auth import PERSONA_HEADER
from shotokai_connect.app import create_app
from shotokai_connect.domain.training import PlanningRules, Slot, TrainingSession
from shotokai_connect.managers.attendance import AttendanceManager
from shotokai_connect.managers.knowledge import KnowledgeManager
from shotokai_connect.managers.membership import MembershipManager
from shotokai_connect.managers.training import TrainingManager
from shotokai_connect.settings import Settings
from shotokai_connect.utilities.security import Caller, Role
from tests.fakes.stores import (
    InMemoryArticleAccess,
    InMemoryGlossaryAccess,
    InMemoryPeople,
    InMemorySearchAccess,
    InMemoryTrainingAccess,
    RecordingAuditLog,
)

# The API tests run on this day; the default session is on it.
TODAY = date(2027, 1, 18)
NOW = datetime(2027, 1, 18, 20, 45, tzinfo=UTC)

RULES = PlanningRules(
    slots=tuple(Slot(day, time(19, 0), time(20, 30), "Turnhalle A") for day in (0, 1, 3))
)


@dataclass
class Api:
    """A running API, its storage, and people to call it as."""

    client: TestClient
    training: InMemoryTrainingAccess
    knowledge: KnowledgeManager
    audit: RecordingAuditLog
    member: Caller
    leader: Caller
    committee: Caller
    assistant: Caller
    commission: Caller

    def as_(self, caller: Caller) -> dict[str, str]:
        return {PERSONA_HEADER: str(caller.person_id)}

    def a_session(self, **changes: object) -> TrainingSession:
        base: dict[str, object] = {
            "id": uuid4(),
            "day": date(2027, 1, 18),
            "start_time": time(19, 0),
            "end_time": time(20, 30),
            "location": "Turnhalle A",
        }
        return self.training.put(TrainingSession(**{**base, **changes}))  # type: ignore[arg-type]


ApiFactory = Callable[..., Api]


@pytest.fixture
def make_api() -> ApiFactory:
    def make(*, demo_sign_in: bool = True) -> Api:
        people = InMemoryPeople()
        training = InMemoryTrainingAccess(people, RULES)
        audit = RecordingAuditLog()
        glossary = InMemoryGlossaryAccess()
        search = InMemorySearchAccess(glossary)
        knowledge = KnowledgeManager(InMemoryArticleAccess(people), glossary, search, audit)
        attendance = AttendanceManager(training, people, audit, lambda: TODAY, lambda: NOW)
        app = create_app(Settings(demo_sign_in=demo_sign_in))
        app.dependency_overrides[wiring.identities] = lambda: people
        app.dependency_overrides[wiring.membership_manager] = lambda: MembershipManager(people)
        app.dependency_overrides[wiring.training_manager] = lambda: TrainingManager(
            training, search, audit
        )
        app.dependency_overrides[wiring.attendance_manager] = lambda: attendance
        app.dependency_overrides[wiring.knowledge_manager] = lambda: knowledge
        return Api(
            client=TestClient(app),
            training=training,
            knowledge=knowledge,
            audit=audit,
            member=people.add("Anna Keller", Role.MEMBER),
            leader=people.add("Marco Frei", Role.MEMBER, Role.TRAINING_LEADER),
            committee=people.add("Eva Steiner", Role.MEMBER, Role.COMMITTEE),
            assistant=people.add("Tim Baumann", Role.MEMBER, Role.ASSISTANT_LEADER),
            commission=people.add("Jonas Meier", Role.MEMBER, Role.TECHNICAL_COMMISSION),
        )

    return make


@pytest.fixture
def api(make_api: ApiFactory) -> Api:
    return make_api()
