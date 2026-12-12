import pytest
from fastapi.testclient import TestClient

from py_url_shortner_diplomat.db.link import PostgresLinkRepository
from py_url_shortner_diplomat.diplomat.http_server import create_app


@pytest.fixture
def client(conn):
    repo = PostgresLinkRepository(conn)
    app = create_app(repo)
    with TestClient(app) as test_client:
        yield test_client


def test_create_then_redirect(client):
    created = client.post("/links", json={"url": "https://example.com/a"})
    assert created.status_code == 201
    code = created.json()["code"]

    fetched = client.get(f"/{code}", follow_redirects=False)
    assert fetched.status_code == 302
    assert fetched.headers["location"] == "https://example.com/a"
