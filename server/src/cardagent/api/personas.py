"""Public list of the test callers for the call page picker."""

from __future__ import annotations

from typing import Any

import structlog
from fastapi import APIRouter

from cardagent.api.analytics import FactoryGetter
from cardagent.memory.personas import list_personas, public_view

logger = structlog.get_logger(__name__)


def build_personas_router(factory_getter: FactoryGetter) -> APIRouter:
    """``GET /api/personas``. A missing database returns an empty list."""
    router = APIRouter()

    @router.get("/api/personas")
    async def personas() -> dict[str, Any]:
        try:
            factory = await factory_getter()
            if factory is None:
                return {"available": False, "personas": []}
            async with factory() as session:
                rows = await list_personas(session)
        except Exception:
            logger.warning("personas could not be read")
            return {"available": False, "personas": []}
        return {"available": True, "personas": [public_view(row) for row in rows]}

    return router
