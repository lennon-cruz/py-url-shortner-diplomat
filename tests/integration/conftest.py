import psycopg
import pytest
from dotenv import load_dotenv
from testcontainers.community.postgres import PostgresContainer

from py_url_shortner_diplomat.db.link import PostgresLinkRepository
from py_url_shortner_diplomat.db.migrate import migrate

load_dotenv()


@pytest.fixture(scope="session")
def database_url():
    try:
        with PostgresContainer("postgres:16") as postgres:
            url = postgres.get_connection_url().replace(
                "postgresql+psycopg2://", "postgresql://"
            )
            if url.startswith("postgres://"):
                url = "postgresql://" + url[len("postgres://") :]
            migrate(url)
            yield url
    except (OSError, RuntimeError, ConnectionError) as e:
        pytest.skip(f"Could not start Postgres container: {e}")


@pytest.fixture()
def conn(database_url):
    try:
        _conn = psycopg.connect(database_url)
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
