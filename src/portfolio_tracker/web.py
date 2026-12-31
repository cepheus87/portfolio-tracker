"""Web pages of the application."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.trustedhost import TrustedHostMiddleware

from portfolio_tracker.settings import Settings

ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


def create_app(settings: Settings) -> FastAPI:
    # Without the schema FastAPI also drops /docs and /redoc, which would load
    # their assets from an external server.
    # Telemetry export is off on purpose: the application runs only locally and must
    # not send anything out, even if FASTAPI_OTEL_AUTO_CONFIGURE is set. If it is ever
    # developed into a server, turn telemetry on and configure it.
    app = FastAPI(
        title="Portfolio Tracker",
        openapi_url=None,
        docs_url=None,
        redoc_url=None,
        telemetry={"auto_configure": False},
    )
    # A foreign page can point its own domain at 127.0.0.1 (DNS rebinding) and read
    # the responses, so only requests addressed to this machine are served.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request, "index.html", {"data_dir": settings.data_dir}
        )

    return app
