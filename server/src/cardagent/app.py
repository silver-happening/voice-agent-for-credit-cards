"""FastAPI application factory."""

from importlib.metadata import version

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from cardagent.api.analytics import FactoryGetter, build_analytics_router
from cardagent.transport.ice import parse_cors_origins
from cardagent.transport.signalling import SessionService, build_router


def create_app(
    session: SessionService | None = None,
    analytics_factory: FactoryGetter | None = None,
) -> FastAPI:
    """Create the API application.

    The session router serves ICE, the WebRTC offer, and trickle ICE.
    Finished-call scores are public at ``/api/analytics``.
    ``GET /healthz`` stays available without provider keys.
    """
    service = session or SessionService()
    app = FastAPI(title="Dhwani", version=version("cardagent"))
    app.add_middleware(
        CORSMiddleware,
        allow_origins=parse_cors_origins(service.call_settings.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(build_router(service))
    if analytics_factory is None:
        from cardagent.pipeline.live import notes_factory

        analytics_factory = notes_factory
    app.include_router(build_analytics_router(analytics_factory))

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok", "version": app.version}

    return app


app = create_app()
