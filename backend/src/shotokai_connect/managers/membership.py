"""MembershipManager: people, their roles, and how they sign in.

For now it only offers the stand-in for signing in: the list of people a client
can choose to act as (demo sign-in, see settings.py).
"""

from shotokai_connect.utilities.security import Caller, Identities


class MembershipManager:
    def __init__(self, identities: Identities) -> None:
        self._identities = identities

    def personas(self) -> list[Caller]:
        """Everyone who can be chosen in the demo sign-in, by name."""
        return self._identities.callers()
