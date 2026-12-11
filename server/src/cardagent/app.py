"""FastAPI application factory."""

from importlib.metadata import version

from fastapi import FastAPI


def create_app() -> FastAPI:
    """Create the API application.

    Later components mount their routers on this app. The skeleton only exposes
    the health check.
    """
    app = FastAPI(title="Dhwani", version=version("cardagent"))

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok", "version": app.version}

    return app


app = create_app()
