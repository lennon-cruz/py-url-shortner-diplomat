from pathlib import Path

import psycopg

from py_url_shortner_diplomat.config import get_postgres_url

MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"


def main() -> None:
    sql_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    if not sql_files:
        raise SystemExit(f"No .sql files in {MIGRATIONS_DIR}")

    with psycopg.connect(get_postgres_url()) as conn:
        with conn.cursor() as cur:
            for path in sql_files:
                cur.execute(path.read_text())
                print(f"applied {path.name}")
        conn.commit()


if __name__ == "__main__":
    main()
