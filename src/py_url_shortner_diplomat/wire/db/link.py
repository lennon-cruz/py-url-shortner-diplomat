import uuid

from pydantic import AwareDatetime, BaseModel, ConfigDict


class LinkRow(BaseModel):
    """Database row for a link"""

    model_config = ConfigDict(extra="forbid", frozen=True)
    link_id: uuid.UUID
    code: str
    target_url: str
    created_at: AwareDatetime
