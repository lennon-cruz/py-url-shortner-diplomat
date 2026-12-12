# tests/integration/test_postgres_link_repository.py
import uuid
from datetime import UTC, datetime

import pytest

from py_url_shortner_diplomat.logic import link as logic_link
from py_url_shortner_diplomat.models.errors import LinkAlreadyExistsError


FIXED_TIME = datetime(2026, 12, 12, 10, 0, tzinfo=UTC)


def test_save_then_find_by_code(repo):
    link_id = uuid.UUID(int=1)
    link = logic_link.create_link(link_id, "https://example.com/a", FIXED_TIME)

    repo.save(link)
    found = repo.find_by_code(link.code)

    assert found is not None
    assert found.link_id == link.link_id
    assert found.code == link.code
    assert str(found.target_url) == str(link.target_url)


def test_find_missing_returns_none(repo):
    assert repo.find_by_code("missing") is None


def test_save_duplicate_code_raises(repo):
    link = logic_link.create_link(uuid.UUID(int=2), "https://example.com/b", FIXED_TIME)
    repo.save(link)

    # same code (same id → same code), different row attempt
    duplicate = logic_link.create_link(uuid.UUID(int=2), "https://other.example/x", FIXED_TIME)

    with pytest.raises(LinkAlreadyExistsError):
        repo.save(duplicate)