import uuid
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from py_url_shortner_diplomat.models.link import Link as ModelsLink


def _valid_kwargs(**overrides):
    base = {
        "link_id": uuid.uuid4(),
        "code": "abc1234",
        "target_url": "https://example.com/a",
        "created_at": datetime(2024, 1, 15, 12, 0, tzinfo=timezone.utc),
    }
    base.update(overrides)
    return base


def test_link_rejects_a_naive_datetime():
    with pytest.raises(ValidationError):
        ModelsLink(**_valid_kwargs(created_at=datetime(2024, 1, 15, 12, 0)))


def test_link_is_immutable():
    link = ModelsLink(**_valid_kwargs())
    with pytest.raises(ValidationError):
        link.code = "changed"


def test_link_rejects_extra_fields():
    with pytest.raises(ValidationError):
        ModelsLink(**_valid_kwargs(unexpected="nope"))
