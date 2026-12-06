from pydantic import AwareDatetime, BaseModel, ConfigDict


class LinkResponse(BaseModel):
    """Response body for a link"""

    model_config = ConfigDict(extra="forbid", frozen=True)
    code: str
    short_url: str
    target_url: str
    created_at: AwareDatetime
