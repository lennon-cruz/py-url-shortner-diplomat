import psycopg
from psycopg.errors import UniqueViolation

from py_url_shortner_diplomat.adapters import link as adapters_link
from py_url_shortner_diplomat.models import link as models_link
from py_url_shortner_diplomat.models.errors import LinkAlreadyExistsError
from py_url_shortner_diplomat.wire.db import link as wire_db_link

INSERT_LINK = """
INSERT INTO links (link_id, code, target_url, created_at)
VALUES (%(link_id)s, %(code)s, %(target_url)s, %(created_at)s)
"""

SELECT_LINK_BY_CODE = """
SELECT link_id, code, target_url, created_at
FROM links
WHERE code = %s
"""


class PostgresLinkRepository:
    def __init__(self, conn: psycopg.Connection) -> None:
        self._conn = conn

    def save(self, link: models_link.Link) -> None:
        row = adapters_link.link_to_link_row(link)
        try:
            with self._conn.cursor() as cur:
                cur.execute(
                    INSERT_LINK,
                    {
                        "link_id": row.link_id,
                        "code": row.code,
                        "target_url": row.target_url,
                        "created_at": row.created_at,
                    },
                )
            self._conn.commit()
        except UniqueViolation as e:
            self._conn.rollback()
            raise LinkAlreadyExistsError("code already exists") from e

    def find_by_code(self, code: str) -> models_link.Link | None:
        with self._conn.cursor() as cur:
            cur.execute(SELECT_LINK_BY_CODE, (code,))
            result = cur.fetchone()
        if result is None:
            return None
        row = wire_db_link.LinkRow(
            link_id=result[0],
            code=result[1],
            target_url=result[2],
            created_at=result[3],
        )
        return adapters_link.link_row_to_link(row)
