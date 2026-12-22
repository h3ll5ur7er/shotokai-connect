"""The web application: the API under /api."""

from collections.abc import Awaitable, Callable
from importlib.metadata import version

from fastapi import APIRouter, FastAPI, Request, Response
from fastapi.routing import APIRoute

from shotokai_connect.api import attendance, errors, health, identity, training, wiki
from shotokai_connect.settings import Settings, get_settings
from shotokai_connect.utilities.database import Database
from shotokai_connect.wiring import embedder_for


def create_app(settings: Settings | None = None) -> FastAPI:
    """Builds the application. Connects to nothing until a request needs it."""
    settings = settings or get_settings()
    app = FastAPI(
        title="Shotokai Connect",
        summary="Training management and club wiki of Shotokai Karate Schweiz",
        version=version("shotokai-connect"),
        openapi_url="/api/openapi.json",
        docs_url="/api/docs",
        redoc_url=None,
        generate_unique_id_function=_operation_id,
    )
    app.state.settings = settings
    app.state.database = Database(settings.database_url)
    app.state.embedder = embedder_for(settings)
    errors.install(app)
    app.middleware("http")(_never_stored)

    api = APIRouter(prefix="/api")
    for part in (health, identity, training, attendance, wiki):
        api.include_router(part.router)
    app.include_router(api)
    return app


def _operation_id(route: APIRoute) -> str:
    """Operation ids are the function names, so generated clients read naturally."""
    return route.name


async def _never_stored(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Answers hold personal data: no browser and no proxy may keep them (threat TH-50)."""
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response
