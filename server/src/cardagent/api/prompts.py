"""Read and edit the prompts. Anyone who can reach the page may save."""

from __future__ import annotations

from typing import Any

import structlog
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from cardagent.api.analytics import FactoryGetter
from cardagent.knowledge.catalog import load_catalog
from cardagent.memory.prompts import (
    SPECS,
    PromptError,
    default_text,
    history,
    load_prompts,
    prompt_text,
    prompt_version,
    save_prompt,
)
from cardagent.pipeline.builder import system_prompt

logger = structlog.get_logger(__name__)


class SaveBody(BaseModel):
    body: str
    note: str = ""
    author: str = ""


def build_prompts_router(factory_getter: FactoryGetter) -> APIRouter:
    router = APIRouter()

    @router.get("/api/prompts")
    async def read_prompts() -> dict[str, Any]:
        entries: list[dict[str, Any]] = []
        log: list[dict[str, Any]] = []
        available = False
        try:
            factory = await factory_getter()
            if factory is not None:
                async with factory() as session:
                    await load_prompts(session)
                    log = await history(session)
                available = True
        except Exception:
            logger.warning("prompts could not be read")
        for spec in SPECS.values():
            entries.append(
                {
                    "key": spec.key,
                    "label": spec.label,
                    "help": spec.help,
                    "body": prompt_text(spec.key),
                    "default": default_text(spec.key).strip(),
                    "version": prompt_version(spec.key),
                }
            )
        return {
            "available": available,
            "editable": available,
            "prompts": entries,
            "history": log,
            "preview": system_prompt(load_catalog()),
        }

    @router.put("/api/prompts/{key}")
    async def save(key: str, payload: SaveBody) -> dict[str, Any]:
        factory = await factory_getter()
        if factory is None:
            raise HTTPException(status_code=503, detail="The database is not available.")
        try:
            async with factory() as session:
                saved = await save_prompt(
                    session, key, payload.body, note=payload.note, author=payload.author
                )
        except PromptError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        logger.info("prompt.saved", key=key, version=prompt_version(key), changed=saved is not None)
        return {"saved": saved is not None, "entry": saved}

    return router
