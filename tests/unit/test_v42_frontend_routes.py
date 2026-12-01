"""Tests for SoCo V4.2 multi-page frontend route integration on FastAPI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.fast_api_app import app
from app.frontend_v42 import V42_ASSET_ROUTES, V42_PAGE_ROUTES

V42_DIR = Path("frontend/soco-v4.2")


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_v42_screens_manifest_matches_routes(client: TestClient) -> None:
    """Verify screens.json is served and every approved screen has accessible routes."""
    resp = client.get("/screens.json")
    assert resp.status_code == 200
    assert "application/json" in resp.headers["content-type"]

    screens = resp.json()
    assert len(screens) == 12

    registered_files = {filename for _, _, filename in V42_PAGE_ROUTES}
    for entry in screens:
        assert entry["approval"] == "approved by user"
        filename = entry["file"]
        assert filename in registered_files
        assert (V42_DIR / filename).is_file()


@pytest.mark.parametrize("clean_path,html_path,filename", V42_PAGE_ROUTES)
def test_v42_html_pages_accessible_on_clean_and_html_routes(
    client: TestClient,
    clean_path: str,
    html_path: str,
    filename: str,
) -> None:
    """Every V4.2 HTML page must be served verbatim on both its clean and .html routes."""
    expected_html = (V42_DIR / filename).read_text(encoding="utf-8")

    for path in (clean_path, html_path):
        resp = client.get(path)
        assert resp.status_code == 200, f"Expected 200 for {path}"
        assert "text/html" in resp.headers["content-type"]
        assert resp.text == expected_html


@pytest.mark.parametrize("route_path,filename,expected_media_prefix", [
    ("/styles.css", "styles.css", "text/css"),
    ("/workspace.css", "workspace.css", "text/css"),
    ("/app.js", "app.js", "javascript"),
    ("/workspace.js", "workspace.js", "javascript"),
    ("/hero.png", "hero.png", "image/png"),
    ("/calendar.png", "calendar.png", "image/png"),
    ("/screens.json", "screens.json", "application/json"),
])
def test_v42_shared_assets_served_at_root_and_mount(
    client: TestClient,
    route_path: str,
    filename: str,
    expected_media_prefix: str,
) -> None:
    """Shared CSS, JS, graphics, and manifest must be served at root and /soco-v4.2/."""
    expected_bytes = (V42_DIR / filename).read_bytes()

    for path in (route_path, f"/soco-v4.2/{filename}"):
        resp = client.get(path)
        assert resp.status_code == 200, f"Expected 200 for {path}"
        assert expected_media_prefix in resp.headers["content-type"]
        assert resp.content == expected_bytes


def test_v42_png_assets_are_valid_pngs(client: TestClient) -> None:
    """Verify hero.png and calendar.png serve valid PNG payloads."""
    png_magic = b"\x89PNG\r\n\x1a\n"
    for asset in ("/hero.png", "/calendar.png"):
        resp = client.get(asset)
        assert resp.status_code == 200
        assert resp.content.startswith(png_magic)


def test_v42_landing_page_root_preserves_approved_elements(client: TestClient) -> None:
    """Root / serves the approved V4.2 Landing Page with expected copy and asset links."""
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.text
    assert "MEET YOUR AI SOCIAL STRATEGIST" in body
    assert "Your entire month of social content <em>starts with one conversation.</em>" in body
    assert 'href="styles.css"' in body
    assert 'src="app.js"' in body
    assert 'src="hero.png"' in body
    assert 'src="calendar.png"' in body
    assert 'href="chat.html"' in body
    assert 'href="signin.html"' in body


def test_v42_workspace_pages_preserve_data_view_attributes(client: TestClient) -> None:
    """Each workspace/auth HTML page preserves its approved data-view and scoped CSS/JS."""
    expected_views = {
        "/chat": "chat",
        "/strategy-board": "board",
        "/saved-captions": "saved",
        "/industry-news": "news",
        "/month-observances": "holidays",
        "/conversation-history": "new",
        "/onboarding": "onboarding",
        "/settings": "settings",
        "/signin": "signin",
        "/beta": "beta",
    }
    for path, view in expected_views.items():
        resp = client.get(path)
        assert resp.status_code == 200
        assert f'data-view="{view}"' in resp.text
        assert 'href="workspace.css"' in resp.text
        assert 'src="workspace.js"' in resp.text


def test_v42_integration_preserves_existing_backend_health_and_api_routes(client: TestClient) -> None:
    """Verify backend health and API routes remain intact alongside V4.2 routes."""
    assert len(V42_ASSET_ROUTES) == 7
    health = client.get("/health")
    assert health.status_code == 200

    # Protected API endpoint still enforces auth rather than being shadowed by frontend routes
    profile = client.get("/api/business/profile")
    assert profile.status_code == 401

    # screens.json on disk stays valid JSON
    raw_screens = json.loads((V42_DIR / "screens.json").read_text(encoding="utf-8"))
    assert len(raw_screens) == 12
