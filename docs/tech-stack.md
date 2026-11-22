# Turtle Tracker: Tech Stack Decision

**Related document:** [`plan.md`](plan.md)
**Decision:** Option C: Redpanda + Debezium Server
**Constraints:** everything runs in Docker, and one `docker compose up` starts the whole system. Zero budget.

## Data flow

```
Replayer → Postgres → Debezium Server → Redpanda → FastAPI → Browser (Leaflet)
```

1. **Replayer** reads the cleaned turtle CSV and inserts one row at a time into Postgres, in compressed time.
2. **Postgres** stores every position. Its write-ahead log (WAL) is the CDC source.
3. **Debezium Server** reads the WAL and publishes each new row to Redpanda.
4. **Redpanda** holds the ordered stream of position messages.
5. **FastAPI** consumes the stream, detects zone enter/leave events, and pushes positions and alerts to the browser.
6. **Browser** shows dots, fading trails and zone rectangles, with zone counters and an alert feed.

## Containers

| Service | Image | Ready-made or own |
|---|---|---|
| `postgres` | `quay.io/debezium/postgres` (logical replication on) | ready-made |
| `debezium` | `quay.io/debezium/server` + mounted `application.properties` | ready-made + config |
| `redpanda` | Redpanda (Kafka-compatible) | ready-made |
| `console` | Redpanda Console, for inspecting topics | ready-made |
| `replayer` | Python | own Dockerfile |
| `api` | Python, FastAPI (also serves the HTML page) | own Dockerfile |

Data cleaning is a one-off pandas script, run as a one-shot container (`docker compose run`). It drops low-quality Argos points, keeps `turtle_id, timestamp, latitude, longitude`, and outputs a clean CSV that is committed to the repo.

## Detailed choices

| Decision | Choice | Why |
|---|---|---|
| Broker | Redpanda instead of Kafka | lighter and faster to start; any Kafka client works unchanged; Console makes debugging easy |
| CDC runtime | Debezium Server instead of Kafka Connect | configured from a file, so no connector-registration step after startup |
| Message shape | `ExtractNewRecordState` SMT, JSON schemas off | messages are flat `{turtle_id, ts, lat, lon}` |
| Kafka client | `aiokafka` | async; shares FastAPI's event loop |
| Server → browser | Server-Sent Events (SSE) | one-way traffic; browser reconnects automatically |
| Zone check | bounding-box math; zones defined once in `zones.json` | rectangles only; backend and map share one definition |
| Zone state | in-memory dict in FastAPI | fine for a replay; resets on restart |
| Replay timing | compressed time, speed set by `REPLAY_SPEED` env var | Argos tracks span months |
| Frontend | one HTML file, plain Leaflet from a CDN | no build step |
| Trails | one polyline per turtle, last N points, fading opacity | cheap to draw |
| Map tiles | CARTO Positron or Esri Ocean | free; good-looking sea |
| Startup order | Compose `healthcheck` + `depends_on: condition: service_healthy` | replayer waits for Postgres and Debezium |

## Options considered

- **A: Apache Kafka + Kafka Connect.** The textbook setup, but heavier, and it needs an extra connector-registration step.
- **B: Redpanda + Kafka Connect.** Lighter, but still has the registration step.
- **D: add a stream processor** (Quix Streams, Bytewax, Flink, RisingWave). A possible later version. Too much for v1, and it breaks the "two Python pieces" rule.
- **Fallback: Postgres `LISTEN/NOTIFY`, no broker.** Only if Debezium blocks progress, because it is no longer real CDC.

To use Apache Kafka instead of Redpanda, swap the broker image. Debezium Server and `aiokafka` work the same with either.

## Verification

- `docker compose ps`: all services healthy.
- `psql`: the positions table is filling up.
- Redpanda Console: flat JSON messages appear on `turtle.public.positions`.
- `curl -N localhost:8000/events`: SSE stream of positions and alerts.
- Browser: dots move with trails, counters change, and alerts appear on zone crossings.
