# py-url-shortner-diplomat

![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=flat-square) ![License](https://img.shields.io/badge/License-MIT-blueviolet?style=flat-square) ![Tests](https://img.shields.io/github/actions/workflow/status/lennon-cruz/py-url-shortner-diplomat/ci.yml?branch=main&style=flat-square&label=Tests) ![Python](https://img.shields.io/badge/Python-3.12+-blue?style=flat-square&logo=python&logoColor=white)

A URL shortener in Python, built with the **Diplomat architecture**.

It uses FastAPI for the HTTP API and Postgres for storage, and is managed with `uv`. 

This project is also a learning exercise: the goal is to apply the architecture in a small, real service.

inspired in: [https://github.com/Ryanditko/clj-url-shortener](https://github.com/Ryanditko/clj-url-shortener)

---

## Stack

| Concern | Technology |
| --- | --- |
| Language | Python 3.12+ |
| HTTP API | FastAPI + Uvicorn |
| Validation | Pydantic |
| Database | PostgreSQL 16 + psycopg |
| Packaging | uv |
| Lint / format | Ruff |
| Unit tests | pytest |
| Integration tests | pytest + Testcontainers |
| CI | GitHub Actions |

---

## Architecture

Follows the **Diplomat architecture** (a Ports & Adapters / Hexagonal variant): domain rules stay free of I/O; diplomats talk to the outside world.

```mermaid
graph LR
    subgraph external [External World]
        HTTPClient([HTTP Clients])
        PostgresExt[(Postgres)]
    end
    subgraph boundary [Boundary]
        Diplomats[Diplomats]
        Wire[Wire schemas]
        Adapters[Adapters]
        Db[db]
    end
    subgraph domain [Domain core]
        Controllers[Controllers]
        LogicLayer[Logic]
        Models[Models]
    end
    HTTPClient --> Diplomats
    Diplomats --> Wire
    Diplomats --> Adapters
    Diplomats --> Controllers
    Adapters --> Wire
    Adapters --> Models
    Controllers --> LogicLayer
    Controllers --> Models
    Controllers --> Db
    Db --> Adapters
    Db --> PostgresExt
    LogicLayer --> Models
```

## The Diplomat architecture

Diplomat is a variation of Ports & Adapters (Hexagonal Architecture), created at Nubank for its Clojure microservices. It keeps business rules separate from everything that talks to the outside world (HTTP, databases, message queues), so each part can change and be tested on its own.

It also adds a functional programming style: **pure business logic** is separated from **code with side effects**.

The name comes from a diplomat, who translates between two countries. Here, the two sides are the outside world and the internal domain of the service.

### Layers

| Layer | Responsibility |
|---|---|
| **models** | Internal domain data structures. They import nothing. |
| **wire** | Schemas for data that crosses a boundary: `in` (incoming, loose), `out` (outgoing, strict) and `db` (database rows, strict). Definitions only. |
| **logic** | Pure business rules. No I/O and no side effects. It should be the largest part of the application. |
| **adapters** | Pure functions that convert data between wire format and internal models. No business rules. |
| **controllers** | Orchestrate the flow: read data, decide using `logic`, then write the result. They work only with internal models. |
| **db** | Reads and writes the database, using adapters to convert rows. |
| **diplomat** | Entry and exit points: HTTP server and client, message consumers and producers. They convert data with adapters and call controllers. No business logic. |

### Dependency rules

Each layer may only import the layers below it in this table:

| Layer | May import |
|---|---|
| models | nothing |
| wire | models |
| logic | models |
| adapters | wire, models |
| db | adapters, wire, models |
| diplomat (out) | adapters, wire, models |
| controllers | logic, models, db, diplomat (out) |
| diplomat (in) | adapters, wire, controllers, models |

Controllers never import adapters, and `logic` never imports anything related to I/O.

### Data flow

```mermaid
sequenceDiagram
    participant C as Client
    participant H as FastAPI diplomat
    participant Ctrl as Controller
    participant L as Logic
    participant R as Postgres repo
    C->>H: POST /links {"url":"..."}
    H->>Ctrl: create_short_link(url, repo)
    Ctrl->>L: normalize + build Link
    Ctrl->>R: save(link)
    H-->>C: 201 {code, short_url, ...}
    C->>H: GET /{code}
    H->>Ctrl: get_short_link(code, repo)
    Ctrl->>R: find_by_code(code)
    H-->>C: 302 Location: target_url
```

```
External → wire/in → adapter → model → logic → model → adapter → wire/out → External
```

---

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/links` | Create a short link |
| `GET` | `/{code}` | Redirect to the target URL (`302`) |
| — | `/docs` | OpenAPI / Swagger UI |

### Examples

```bash
# Create
curl -s http://127.0.0.1:8000/links \
  -H 'Content-Type: application/json' \
  -d '{"url":"www.google.com"}'
```

```json
{
  "code": "KgfmTuw",
  "short_url": "http://localhost:8000/KgfmTuw",
  "target_url": "https://www.google.com/",
  "created_at": "2026-12-12T23:41:09.802997Z"
}
```

```bash
# Redirect
curl -s -o /dev/null -w "%{http_code} %{redirect_url}\n" \
  http://127.0.0.1:8000/KgfmTuw
```

---

## Project layout

```text
src/py_url_shortner_diplomat/
  models/          # domain
  logic/           # pure rules
  wire/            # in / out / db schemas
  adapters/        # wire ↔ model
  controllers/     # use cases
  db/              # Postgres repository + migrate
  diplomat/        # FastAPI app
  components.py    # wiring (fake vs Postgres repo)
  main.py          # process entry
migrations/        # SQL
tests/
  unit/
  integration/     # Testcontainers Postgres
```

---

## Quick start

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- Docker (Postgres locally, and for integration tests)

### Setup

```bash
cp .env.example .env
uv sync --group dev
make db_initial_setup   # docker compose up + migrations
```

Set `ENV=prod` in `.env` to use Postgres; default `dev` uses an in-memory fake repo.

### Run

```bash
make start_server
# → http://127.0.0.1:8000  (docs at /docs)
```

### Tests

```bash
uv run pytest tests/unit -v
uv run pytest tests/integration -v -rs
```

Integration tests start ephemeral Postgres via Testcontainers. On Colima/macOS you may need:

```bash
export TESTCONTAINERS_RYUK_DISABLED=true
# and, if needed, DOCKER_SOCKET_OVERRIDE
```

### Lint / format

```bash
uv format
uv run ruff check src tests
```

CI runs format check, Ruff, unit tests, and integration tests on every PR.

### Run the app container (against local Postgres)

Postgres stays on the host via Compose; the API runs in an image.

```bash
make db_initial_setup

docker build -t shortener:local .

docker run --rm -p 8000:8000 \
  -e ENV=prod \
  -e BASE_URL=http://localhost:8000/ \
  -e POSTGRES_USER=shortener \
  -e POSTGRES_PASSWORD=shortener \
  -e POSTGRES_DB=shortener \
  -e POSTGRES_ENV=host.docker.internal \
  -e POSTGRES_PORT=5432 \
  shortener:local
```

## Motivation

Practice Diplomat-style boundaries in a small real service: pure `logic`, thin diplomats, and tests that don’t need the full stack for domain rules — plus Postgres integration tests that mirror production wiring.
```