import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Protocol

from py_url_shortner_diplomat.logic import link as logic_link
from py_url_shortner_diplomat.models import link as models_link
from py_url_shortner_diplomat.models.errors import (
    LinkAlreadyExistsError,
    LinkNotFoundError,
)


class LinkRepository(Protocol):
    def save(self, link: models_link.Link) -> None:
        """Store a new link"""

    def find_by_code(self, code: str) -> models_link.Link | None:
        """Get a link by its code"""


def _utc_now() -> datetime:
    return datetime.now(UTC)


def create_short_link(
    url: str,
    repo: LinkRepository,
    id_factory: Callable[[], uuid.UUID] = uuid.uuid4,
    clock: Callable[[], datetime] = _utc_now,
    max_attempts: int = 3,
) -> models_link.Link:
    """Create a new short link"""
    for _ in range(max_attempts):
        link_id = id_factory()
        now = clock()
        link = logic_link.create_link(link_id, url, now)
        try:
            repo.save(link)
            return link
        except LinkAlreadyExistsError:
            continue

    raise RuntimeError("Failed to create link - could not allocate a unique code")


def get_short_link(code: str, repo: LinkRepository) -> models_link.Link:
    """Get a short link by its code"""
    link = repo.find_by_code(code)
    if link is None:
        raise LinkNotFoundError("Link not found")
    return link
