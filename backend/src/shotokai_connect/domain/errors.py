"""Errors a use case can end with. The API layer turns them into problem details."""


class DomainError(Exception):
    """Base of all expected failures. `code` is stable and is what clients react to."""

    code = "error"

    def __init__(self, detail: str = "") -> None:
        super().__init__(detail or self.code)
        self.detail = detail


class Unauthenticated(DomainError):
    code = "unauthenticated"


class Forbidden(DomainError):
    code = "forbidden"


class NotFound(DomainError):
    code = "not-found"


class Invalid(DomainError):
    code = "invalid"


class Conflict(DomainError):
    """The request is valid, but the state of the object does not allow it."""

    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(detail)
        self.code = code
