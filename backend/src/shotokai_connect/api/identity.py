"""Who can sign in, and who is signed in."""

from typing import Annotated

from fastapi import APIRouter, Depends

from shotokai_connect import wiring
from shotokai_connect.api.auth import current_caller, public
from shotokai_connect.api.errors import PROBLEM_RESPONSES
from shotokai_connect.api.schemas import Me, Persona
from shotokai_connect.domain.errors import NotFound
from shotokai_connect.managers.membership import MembershipManager
from shotokai_connect.settings import Settings
from shotokai_connect.utilities.security import Caller

router = APIRouter(tags=["identity"], responses=PROBLEM_RESPONSES)


@router.get("/personas", dependencies=[Depends(public)])
def list_personas(
    settings: Annotated[Settings, Depends(wiring.settings)],
    membership: Annotated[MembershipManager, Depends(wiring.membership_manager)],
) -> list[Persona]:
    """The people the demo sign-in offers. Exists only while demo sign-in is on."""
    if not settings.demo_sign_in:
        raise NotFound
    return [Persona.of(caller) for caller in membership.personas()]


@router.get("/me")
def get_me(caller: Annotated[Caller, Depends(current_caller)]) -> Me:
    """The signed-in person with their roles and what these allow."""
    return Me.of(caller)
