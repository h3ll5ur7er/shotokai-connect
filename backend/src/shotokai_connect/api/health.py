from fastapi import APIRouter, Depends

from shotokai_connect.api.auth import public
from shotokai_connect.api.schemas import Health

router = APIRouter(tags=["system"])


@router.get("/health", dependencies=[Depends(public)])
def health() -> Health:
    """Says that the service runs. Touches nothing else."""
    return Health(status="ok")
