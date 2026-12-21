"""Turns failures into one error format: RFC 9457 problem details with a stable code."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from shotokai_connect.api.schemas import Problem
from shotokai_connect.domain.errors import (
    Conflict,
    DomainError,
    Forbidden,
    Invalid,
    NotFound,
    Unauthenticated,
)

_STATUS: dict[type[DomainError], tuple[int, str]] = {
    Unauthenticated: (401, "Not signed in"),
    Forbidden: (403, "Not allowed"),
    NotFound: (404, "Not found"),
    Conflict: (409, "Conflict"),
    Invalid: (422, "Invalid request"),
}

PROBLEM_RESPONSES: dict[int | str, dict[str, object]] = {
    status: {"model": Problem, "description": title} for status, title in _STATUS.values()
}


def _problem(status: int, title: str, code: str, detail: str = "") -> JSONResponse:
    body = Problem(title=title, status=status, code=code, detail=detail)
    return JSONResponse(body.model_dump(), status, media_type="application/problem+json")


def install(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    def domain_error(_: Request, error: DomainError) -> JSONResponse:
        status, title = _STATUS.get(type(error), (500, "Error"))
        return _problem(status, title, error.code, error.detail)

    @app.exception_handler(RequestValidationError)
    def validation_error(_: Request, error: RequestValidationError) -> JSONResponse:
        fields = ", ".join(".".join(str(part) for part in e["loc"][1:]) for e in error.errors())
        return _problem(422, "Invalid request", Invalid.code, f"Check: {fields}")
