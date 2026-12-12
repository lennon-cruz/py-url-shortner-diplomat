from py_url_shortner_diplomat.config import get_postgres_url
from py_url_shortner_diplomat.db.migrate import migrate

database_url = get_postgres_url()


def main() -> None:
    migrate(database_url)


if __name__ == "__main__":
    main()
