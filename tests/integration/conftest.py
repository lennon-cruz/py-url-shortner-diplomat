import pytest
import psycopg

from py_url_shortner_diplomat import config
from py_url_shortner_diplomat.db.link import PostgresLinkRepository

@pytest.fixture()
def conn():
    try:
        _conn = psycopg.connect(config.get_postgres_url())
    except psycopg.OperationalError as e:
        pytest.skip(f"Could not connect to database: {e}")

    with _conn.cursor() as cur:
        cur.execute("TRUNCATE links")
    _conn.commit()

    yield _conn

    _conn.close()

@pytest.fixture
def repo(conn):
    return PostgresLinkRepository(conn)