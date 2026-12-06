import uuid
from datetime import UTC, datetime

from py_url_shortner_diplomat.adapters.link import (
    create_request_to_url,
    link_row_to_link,
    link_to_link_response,
    link_to_link_row,
)
from py_url_shortner_diplomat.models import link as models_link
from py_url_shortner_diplomat.wire.db import link as wire_db_link
from py_url_shortner_diplomat.wire.in_ import link as wire_in_link
from py_url_shortner_diplomat.wire.out import link as wire_out_link


def test_create_request_to_url():
    wire = wire_in_link.CreateLinkRequest(url="https://example.com")
    assert create_request_to_url(wire) == "https://example.com"


def test_link_to_link_response():
    created_at = datetime(2026, 12, 6, 10, 0, tzinfo=UTC)
    link = models_link.Link(
        link_id=uuid.UUID(int=1),
        code="1234567890",
        target_url="https://example.com",
        created_at=created_at,
    )
    assert link_to_link_response(
        link, "https://example.com/"
    ) == wire_out_link.LinkResponse(
        code="1234567890",
        short_url="https://example.com/1234567890",
        target_url="https://example.com/",
        created_at=created_at,
    )


def test_link_to_link_row():
    created_at = datetime(2026, 12, 6, 10, 0, tzinfo=UTC)
    link_id = uuid.UUID(int=1)
    code = "1234567890"
    target_url = "https://example.com/"
    link = models_link.Link(
        link_id=link_id,
        code=code,
        target_url=target_url,
        created_at=created_at,
    )
    assert link_to_link_row(link) == wire_db_link.LinkRow(
        link_id=link_id,
        code=code,
        target_url=target_url,
        created_at=created_at,
    )


def test_link_row_to_link():
    created_at = datetime(2026, 12, 6, 10, 0, tzinfo=UTC)
    link_id = uuid.UUID(int=1)
    code = "1234567890"
    target_url = "https://example.com/"
    row = wire_db_link.LinkRow(
        link_id=link_id,
        code=code,
        target_url=target_url,
        created_at=created_at,
    )
    assert link_row_to_link(row) == models_link.Link(
        link_id=link_id,
        code=code,
        target_url=target_url,
        created_at=created_at,
    )
