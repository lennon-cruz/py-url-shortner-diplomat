from pathlib import Path

import psycopg

MIGRATIONS_DIR = Path(__file__).resolve().parent.parent.parent.parent / "migrations"


def migrate(database_url: str) -> None:
    sql_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    if not sql_files:
        raise SystemExit(f"No .sql files in {MIGRATIONS_DIR}")

    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            for path in sql_files:
                cur.execute(path.read_text())
                print(f"applied {path.name}")
        conn.commit()
