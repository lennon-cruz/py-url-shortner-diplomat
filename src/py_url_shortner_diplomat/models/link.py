import uuid

from pydantic import AwareDatetime, BaseModel, ConfigDict, HttpUrl


class Link(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    link_id: uuid.UUID
    code: str
    target_url: HttpUrl
    created_at: AwareDatetime
