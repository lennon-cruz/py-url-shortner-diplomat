import psycopg

from py_url_shortner_diplomat import config
from py_url_shortner_diplomat.db.link import PostgresLinkRepository
from py_url_shortner_diplomat.models import link as models_link
from py_url_shortner_diplomat.models.errors import LinkAlreadyExistsError


class FakeLinkRepository:
    def __init__(self) -> None:
        self.by_code: dict[str, models_link.Link] = {}

    def save(self, link: models_link.Link) -> None:
        if link.code in self.by_code:
            raise LinkAlreadyExistsError("already exists")
        self.by_code[link.code] = link

    def find_by_code(self, code: str) -> models_link.Link | None:
        return self.by_code.get(code)


_conn = psycopg.connect(config.get_postgres_url())


def build_repo(env: str):
    if env == "prod":
        return PostgresLinkRepository(_conn)
    return FakeLinkRepository()
