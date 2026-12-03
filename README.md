# py-url-shortner-diplomat

A URL shortener in Python, built with the **Diplomat architecture**.

It uses FastAPI for the HTTP API and Postgres for storage, and is managed with `uv`. Kafka for click events is optional and may be added later.

This project is also a learning exercise: the goal is to apply the architecture in a small, real service.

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

```
External → wire/in → adapter → model → logic → model → adapter → wire/out → External
```
