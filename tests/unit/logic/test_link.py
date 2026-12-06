import uuid
from datetime import datetime, timezone

import pytest

from py_url_shortner_diplomat.logic.link import (
    CODE_LENGTH,
    create_link,
    generate_code,
    normalize_url,
)
from py_url_shortner_diplomat.models import errors as models_errors


# --- normalize_url ---


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("Example.COM/a", "https://example.com/a"),
        ("http://Example.COM/a", "http://example.com/a"),
        ("https://example.com/AbC", "https://example.com/AbC"),
        ("localhost:8000", "https://localhost:8000"),
        (
            "example.com/go?u=http://other.com",
            "https://example.com/go?u=http://other.com",
        ),
    ],
)
def test_normalize_url_accepts(url, expected):
    assert normalize_url(url) == expected


@pytest.mark.parametrize(
    ("url", "match"),
    [
        ("   ", "empty"),
        ("ftp://example.com/a", "scheme"),
        ("javascript:alert(1)", None),
        ("mailto:bob@example.com", None),
        ("https://user:pass@example.com/a", "Credentials"),
        ("https://example.com:99999/a", "cannot be parsed"),
        ("https://", "hostname"),
    ],
)
def test_normalize_url_rejects(url, match):
    with pytest.raises(models_errors.InvalidUrlError, match=match):
        normalize_url(url)


# --- generate_code ---


def test_generate_code_is_deterministic():
    link_id = uuid.UUID("12345678-1234-5678-1234-567812345678")
    assert generate_code(link_id) == generate_code(link_id) == "2kgnVWG"


@pytest.mark.parametrize(
    ("link_id", "expected_code"),
    [
        (uuid.UUID(int=0), "0"),
        (uuid.UUID(int=2**128 - 1), "ciKbTd1"),
    ],
)
def test_generate_code_extremes(link_id, expected_code):
    code = generate_code(link_id)
    assert code == expected_code
    assert len(code) <= CODE_LENGTH


def test_generate_code_differs_for_different_ids():
    # Must differ in the high bits kept after the >> (UUID_BITS - CODE_BITS) shift
    a = uuid.UUID("12345678-1234-5678-1234-567812345678")
    b = uuid.UUID("87654321-4321-8765-4321-876543218765")
    assert generate_code(a) != generate_code(b)


# --- create_link ---


def test_create_link_builds_an_exact_link():
    link_id = uuid.UUID("12345678-1234-5678-1234-567812345678")
    created_at = datetime(2024, 1, 15, 12, 0, tzinfo=timezone.utc)

    link = create_link(link_id, "Example.COM/a", created_at)

    assert link.link_id == link_id
    assert link.code == "2kgnVWG"
    assert str(link.target_url) == "https://example.com/a"
    assert link.created_at == created_at


def test_create_link_rejects_an_invalid_url():
    link_id = uuid.uuid4()
    created_at = datetime(2024, 1, 15, 12, 0, tzinfo=timezone.utc)

    with pytest.raises(models_errors.InvalidUrlError):
        create_link(link_id, "ftp://example.com/a", created_at)


def test_create_link_rejects_a_naive_datetime():
    link_id = uuid.uuid4()
    created_at = datetime(2024, 1, 15, 12, 0)  # no tzinfo

    with pytest.raises(ValueError):
        create_link(link_id, "https://example.com/a", created_at)
