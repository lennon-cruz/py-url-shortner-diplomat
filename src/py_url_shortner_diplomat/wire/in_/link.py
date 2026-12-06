from pydantic import BaseModel, ConfigDict


class CreateLinkRequest(BaseModel):
    """Request body to create a link"""

    model_config = ConfigDict(extra="ignore")
    url: str
