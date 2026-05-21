from fastapi import APIRouter
from sqlalchemy import text

from app.api.deps import SessionDep

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@router.get("/ready")
def ready(session: SessionDep) -> dict[str, str]:
    session.exec(text("select 1"))
    return {"status": "ready"}
