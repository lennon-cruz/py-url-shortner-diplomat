import httpx
import pytest
from httpx import ASGITransport

from py_url_shortner_diplomat.components import FakeLinkRepository
from py_url_shortner_diplomat.diplomat.http_server import app, get_repo


@pytest.fixture
async def client():
    repo = FakeLinkRepository()
    app.dependency_overrides[get_repo] = lambda: repo
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://test"
    ) as http_client:
        yield http_client
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_create_link_returns_201(client):
    response = await client.post("/links", json={"url": "https://example.com"})

    assert response.status_code == 201
    body = response.json()
    assert body["code"]
    assert body["target_url"] == "https://example.com/"
    assert body["short_url"].endswith(f"/{body['code']}")


@pytest.mark.anyio
async def test_redirect_returns_302(client):
    created = (await client.post("/links", json={"url": "https://example.com"})).json()

    response = await client.get(f"/{created['code']}", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["location"] == "https://example.com/"


@pytest.mark.anyio
async def test_redirect_missing_code_returns_404(client):
    response = await client.get("/missing", follow_redirects=False)

    assert response.status_code == 404


@pytest.mark.anyio
async def test_create_invalid_url_returns_422(client):
    response = await client.post("/links", json={"url": "ftp://example.com"})

    assert response.status_code == 422
