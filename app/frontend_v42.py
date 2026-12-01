"""FastAPI route registration for the approved SoCo V4.2 multi-page frontend."""

from __future__ import annotations

import os
from collections.abc import Callable
from typing import Final

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# All 12 approved V4.2 storyboard screens (from frontend/soco-v4.2/screens.json)
# plus the master design directory, mapped to clean URL paths and .html aliases.
V42_PAGE_ROUTES: Final[tuple[tuple[str, str, str], ...]] = (
    ("/", "/index.html", "index.html"),
    ("/industry-preview", "/industry-preview.html", "industry-preview.html"),
    ("/chat", "/chat.html", "chat.html"),
    ("/strategy-board", "/strategy-board.html", "strategy-board.html"),
    ("/saved-captions", "/saved-captions.html", "saved-captions.html"),
    ("/industry-news", "/industry-news.html", "industry-news.html"),
    ("/month-observances", "/month-observances.html", "month-observances.html"),
    ("/conversation-history", "/conversation-history.html", "conversation-history.html"),
    ("/onboarding", "/onboarding.html", "onboarding.html"),
    ("/settings", "/settings.html", "settings.html"),
    ("/signin", "/signin.html", "signin.html"),
    ("/beta", "/beta.html", "beta.html"),
    ("/design-directory", "/design-directory.html", "design-directory.html"),
)

# Shared V4.2 CSS, JS, graphics, and manifest served at root so relative paths
# inside the untouched approved HTML files resolve cleanly on every route.
V42_ASSET_ROUTES: Final[tuple[tuple[str, str, str], ...]] = (
    ("/styles.css", "styles.css", "text/css; charset=utf-8"),
    ("/workspace.css", "workspace.css", "text/css; charset=utf-8"),
    ("/app.js", "app.js", "application/javascript; charset=utf-8"),
    ("/workspace.js", "workspace.js", "application/javascript; charset=utf-8"),
    ("/hero.png", "hero.png", "image/png"),
    ("/calendar.png", "calendar.png", "image/png"),
    ("/screens.json", "screens.json", "application/json; charset=utf-8"),
)


def _make_file_handler(file_path: str, media_type: str | None = None) -> Callable[[], FileResponse]:
    async def _serve_file() -> FileResponse:
        return FileResponse(file_path, media_type=media_type)

    return _serve_file


def register_v42_frontend_routes(app: FastAPI, frontend_dir: str) -> bool:
    """Register all SoCo V4.2 pages and static assets on the FastAPI app.

    Uses ``frontend/soco-v4.2/`` directly as the approved design source of truth.
    Returns True if the V4.2 directory was found and mounted.
    """
    v42_dir = os.path.join(frontend_dir, "soco-v4.2")
    if not os.path.isdir(v42_dir):
        return False

    app.mount("/soco-v4.2", StaticFiles(directory=v42_dir), name="soco_v42_static")

    for clean_path, html_path, filename in V42_PAGE_ROUTES:
        full_path = os.path.join(v42_dir, filename)
        if not os.path.isfile(full_path):
            continue
        slug = filename.removesuffix(".html").replace("-", "_")
        handler = _make_file_handler(full_path, media_type="text/html; charset=utf-8")
        app.add_api_route(
            clean_path,
            handler,
            methods=["GET"],
            name=f"serve_v42_{slug}",
            include_in_schema=False,
        )
        app.add_api_route(
            html_path,
            handler,
            methods=["GET"],
            name=f"serve_v42_{slug}_html",
            include_in_schema=False,
        )

    for route_path, filename, media_type in V42_ASSET_ROUTES:
        full_path = os.path.join(v42_dir, filename)
        if not os.path.isfile(full_path):
            continue
        asset_name = filename.replace(".", "_")
        app.add_api_route(
            route_path,
            _make_file_handler(full_path, media_type=media_type),
            methods=["GET"],
            name=f"serve_v42_asset_{asset_name}",
            include_in_schema=False,
        )

    return True
