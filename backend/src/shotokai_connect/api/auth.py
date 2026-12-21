"""Who is calling, and may they start this use case.

Every route declares `require(<permission>)`, `current_caller` (any signed-in person)
or `public`; a test walks all routes and fails for one that declares none (AC-8).
"""

from collections.abc import Callable
from typing import Annotated, Protocol
from uuid import UUID

from fastapi import Depends
from fastapi.security import APIKeyHeader

from shotokai_connect import wiring
from shotokai_connect.domain.errors import Unauthenticated
from shotokai_connect.settings import Settings
from shotokai_connect.utilities.security import Caller, Identities, Permission, authorize

PERSONA_HEADER = "X-SKS-Persona"

_persona = APIKeyHeader(
    name=PERSONA_HEADER,
    scheme_name="demoPersona",
    description="Demo sign-in: the id of the person to act as. Stand-in until SKS-16.",
    auto_error=False,
)


def current_caller(
    settings: Annotated[Settings, Depends(wiring.settings)],
    identities: Annotated[Identities, Depends(wiring.identities)],
    persona: Annotated[str | None, Depends(_persona)],
) -> Caller:
    if not settings.demo_sign_in or persona is None:
        raise Unauthenticated
    try:
        caller = identities.caller(UUID(persona))
    except ValueError:
        caller = None
    if caller is None:
        raise Unauthenticated
    return caller


class PermissionCheck(Protocol):
    permission: Permission

    def __call__(self, caller: Caller) -> Caller: ...


def require(permission: Permission) -> PermissionCheck:
    """Dependency: the caller, provided they hold the permission."""

    def check(caller: Annotated[Caller, Depends(current_caller)]) -> Caller:
        authorize(caller, permission)
        return caller

    check.permission = permission  # type: ignore[attr-defined]
    return check  # type: ignore[return-value]


def public() -> None:
    """Dependency: marks a route as reachable without signing in."""


def declared_access(dependency: Callable[..., object]) -> Permission | str | None:
    """What a dependency says about access.

    A permission, "signed-in" for routes open to everyone who is signed in,
    "public", or nothing if the dependency is not about access.
    """
    if dependency is public:
        return "public"
    if dependency is current_caller:
        return "signed-in"
    return getattr(dependency, "permission", None)
