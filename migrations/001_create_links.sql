CREATE TABLE IF NOT EXISTS links (
    link_id     UUID PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    target_url  TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL
);
CREATE INDEX IF NOT EXISTS links_code_idx ON links (code);