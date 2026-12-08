import uuid
from datetime import UTC, datetime

import pytest

from py_url_shortner_diplomat.controllers import link as controllers_link
from py_url_shortner_diplomat.logic import link as logic_link
from py_url_shortner_diplomat.models import link as models_link
from py_url_shortner_diplomat.models.errors import (
    InvalidUrlError,
    LinkAlreadyExistsError,
    LinkNotFoundError,
)

FIXED_ID = uuid.UUID(int=2**127)
OTHER_ID = uuid.UUID(int=2**126)
FIXED_TIME = datetime(2026, 12, 6, 10, 0, tzinfo=UTC)


class FakeLinkRepository:
    def __init__(self) -> None:
        self.by_code: dict[str, models_link.Link] = {}

    def save(self, link: models_link.Link) -> None:
        if link.code in self.by_code:
            raise LinkAlreadyExistsError("already exists")
        self.by_code[link.code] = link

    def find_by_code(self, code: str) -> models_link.Link | None:
        return self.by_code.get(code)


class AlwaysCollideRepository:
    def save(self, link: models_link.Link) -> None:
        raise LinkAlreadyExistsError("already exists")

    def find_by_code(self, code: str) -> models_link.Link | None:
        return None


def test_create_short_link_saves_and_returns_link():
    repo = FakeLinkRepository()

    link = controllers_link.create_short_link(
        "https://example.com",
        repo,
        id_factory=lambda: FIXED_ID,
        clock=lambda: FIXED_TIME,
    )

    assert link.link_id == FIXED_ID
    assert link.code == logic_link.generate_code(FIXED_ID)
    assert link.created_at == FIXED_TIME
    assert str(link.target_url) == "https://example.com/"
    assert repo.find_by_code(link.code) == link


def test_create_short_link_rejects_invalid_url_without_saving():
    repo = FakeLinkRepository()

    with pytest.raises(InvalidUrlError):
        controllers_link.create_short_link(
            "ftp://example.com",
            repo,
            id_factory=lambda: FIXED_ID,
            clock=lambda: FIXED_TIME,
        )

    assert repo.by_code == {}


def test_create_short_link_retries_after_one_collision():
    repo = FakeLinkRepository()
    taken_code = logic_link.generate_code(FIXED_ID)
    repo.by_code[taken_code] = models_link.Link(
        link_id=uuid.UUID(int=1),
        code=taken_code,
        target_url="https://already-taken.example/",
        created_at=FIXED_TIME,
    )

    ids = iter([FIXED_ID, OTHER_ID])
    link = controllers_link.create_short_link(
        "https://example.com",
        repo,
        id_factory=lambda: next(ids),
        clock=lambda: FIXED_TIME,
    )

    assert link.link_id == OTHER_ID
    assert link.code == logic_link.generate_code(OTHER_ID)
    assert taken_code in repo.by_code
    assert link.code in repo.by_code


def test_create_short_link_raises_after_too_many_collisions():
    with pytest.raises(RuntimeError, match="unique code"):
        controllers_link.create_short_link(
            "https://example.com",
            AlwaysCollideRepository(),
            id_factory=lambda: FIXED_ID,
            clock=lambda: FIXED_TIME,
            max_attempts=3,
        )


def test_get_short_link_returns_saved_link():
    repo = FakeLinkRepository()
    link = controllers_link.create_short_link(
        "https://example.com",
        repo,
        id_factory=lambda: FIXED_ID,
        clock=lambda: FIXED_TIME,
    )

    assert controllers_link.get_short_link(link.code, repo) == link


def test_get_short_link_raises_when_missing():
    repo = FakeLinkRepository()

    with pytest.raises(LinkNotFoundError):
        controllers_link.get_short_link("missing", repo)
