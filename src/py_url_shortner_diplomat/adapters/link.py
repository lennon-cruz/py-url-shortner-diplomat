from py_url_shortner_diplomat.models import link as models_link
from py_url_shortner_diplomat.wire.db import link as wire_db_link
from py_url_shortner_diplomat.wire.in_ import link as wire_in_link
from py_url_shortner_diplomat.wire.out import link as wire_out_link


def create_request_to_url(wire: wire_in_link.CreateLinkRequest) -> str:
    return wire.url


def link_to_link_response(
    link: models_link.Link, base_url: str
) -> wire_out_link.LinkResponse:
    return wire_out_link.LinkResponse(
        code=link.code,
        short_url=f"{base_url.rstrip('/')}/{link.code}",
        target_url=str(link.target_url),
        created_at=link.created_at,
    )


def link_to_link_row(link: models_link.Link) -> wire_db_link.LinkRow:
    return wire_db_link.LinkRow(
        link_id=link.link_id,
        code=link.code,
        target_url=str(link.target_url),
        created_at=link.created_at,
    )


def link_row_to_link(row: wire_db_link.LinkRow) -> models_link.Link:
    return models_link.Link(
        link_id=row.link_id,
        code=row.code,
        target_url=str(row.target_url),
        created_at=row.created_at,
    )
