# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Status

Planning stage: no code, Docker files, or tests exist yet, so there are no build, lint, or test commands. `docs/plan.md` is the source of truth for scope, features, milestones, and the definition of done. Read it before starting work.

The project is **Turtle Tracker**: a local, zero-budget, weekend-sized app. It replays real sea turtle tracks through a CDC pipeline and shows them moving live on a map, with alerts when a turtle enters or leaves a protected zone.

## Git

- All turtle work happens on the `turtle_watch` branch. Don't commit to or merge into `main_2026` unless asked.
- `.gitignore` contains `*.md` and `.claude`. New Markdown files (including this one) are ignored unless force-added with `git add -f`. Already-tracked files (`README.md`, `docs/plan.md`) are unaffected.
- Older commits contain an unrelated project (SEA Forest Monitor: GCP/BigQuery/dbt). Ignore it.

## Planned architecture (chosen stack)

```
Replayer → Postgres → Debezium Server → Redpanda → FastAPI → Browser (Leaflet)
```

- **Replayer** (Python): reads the cleaned turtle CSV (`turtle_id, timestamp, latitude, longitude`, from Movebank's Mediterranean loggerhead dataset). It inserts rows into Postgres in compressed time, with replay speed set by an env var.
- **Postgres**: logical replication enabled. The positions table is the CDC source.
- **Debezium Server** (not Kafka Connect): configured entirely through a mounted `application.properties`, so no connector-registration REST call is needed. Use `ExtractNewRecordState` and disable JSON schemas, so messages are flat rows. Use `quay.io/debezium/*` images.
- **Redpanda** (Kafka-compatible, plus Redpanda Console for inspecting topics) in place of Kafka.
- **FastAPI**: consumes the topic with `aiokafka` (async, shares the event loop). It keeps each turtle's last zone in memory to detect enter/leave events, then pushes positions and alerts to the browser over SSE (one-way). It also serves the HTML page.
- **Frontend**: a single HTML file with plain Leaflet. Map with dots, fading trails, and zone rectangles on the left (~3/4). Zone counters and the alert feed (newest first) on the right (~1/4).
- **Zones**: 2–3 rectangles checked with plain bounding-box math. Define them once (e.g. `zones.json`) and share them between the backend and the map.

## Constraints from the plan

- Only two custom Python components: the replayer and one FastAPI app. Everything else uses ready-made images.
- `docker compose up` must start the whole system.
- Out of scope: other species, Elasticsearch, auth, cloud deployment, dashboard charts, email/SMS alerts.
- If behind schedule, drop trails or counters first. Keep the live map and alerts.
