# Turtle Tracker: Task Backlog

Background for every task: see [`plan.md`](plan.md) for scope and [`tech-stack.md`](tech-stack.md) for the chosen stack. The data flow is `Replayer → Postgres → Debezium Server → Redpanda → FastAPI → Browser (Leaflet)`. Everything runs in Docker, and `docker compose up` starts the whole system. A position row is `{turtle_id, ts, lat, lon}`.

## 1. Empty project with a passing test
Goal: A runnable project skeleton where one placeholder test passes inside Docker.
Description: Create the top-level folders (`replayer/`, `api/`, `data/`), a `docker-compose.yml`, and a Python Dockerfile with `pytest` installed. Add one trivial test and a way to run the tests in a container (e.g. `docker compose run --rm tests`), so the command exits green.

## 2. Postgres service with the positions table
Goal: `docker compose up postgres` starts a database with an empty `positions` table ready for CDC.
Description: Add a `postgres` service using `quay.io/debezium/postgres` (logical replication already on) and an init SQL script that creates `positions(id serial primary key, turtle_id text, ts timestamptz, lat double precision, lon double precision)`. Add a healthcheck (`pg_isready`), and set `REPLICA IDENTITY` so Debezium sees full rows.

## 3. Download and clean the turtle dataset
Goal: A committed `data/turtles_clean.csv` with only good-quality points and four columns.
Description: Get "Satellite Tracking of Oceanic Loggerhead Turtles in the Mediterranean" from the Movebank Data Repository, and write a cleaning script that runs in Docker. It drops low-quality Argos location classes, renames the columns to `turtle_id, ts, lat, lon`, and sorts by timestamp. Unit-test the cleaning function on a tiny hand-made sample.

## 4. Replayer that inserts positions into Postgres
Goal: A container that replays the clean CSV into the `positions` table in compressed time.
Description: Write a Python script that reads `data/turtles_clean.csv` in timestamp order and inserts one row at a time. It sleeps between rows according to a `REPLAY_SPEED` env var (e.g. 1 day of data = 1 second). Connection settings come from env vars. Unit-test the delay calculation without a database.

## 5. Redpanda broker and Console
Goal: `docker compose up redpanda console` gives a working Kafka-compatible broker and a web UI for it.
Description: Add a single-node `redpanda` service and a `console` service (Redpanda Console) pointed at it, with healthchecks. Expose the Console on a local port, and check that you can create a test topic and see messages in it.

## 6. Debezium Server streaming Postgres changes to Redpanda
Goal: New rows in `positions` appear as flat JSON messages on the topic `turtle.public.positions`.
Description: Add a `debezium` service using `quay.io/debezium/server` with a mounted `application.properties`: Postgres source, Kafka sink pointed at Redpanda, `ExtractNewRecordState` transform, and JSON schemas turned off. Verify by inserting a row by hand and seeing `{turtle_id, ts, lat, lon, ...}` in Redpanda Console.

## 7. Zone definitions and enter/leave logic
Goal: A pure Python module that turns a stream of positions into zone enter/leave events and per-zone counts.
Description: Define 2–3 rectangular zones in `zones.json` (`name, min_lat, max_lat, min_lon, max_lon`) in the Mediterranean. Write a function that takes a position, compares it with each turtle's previous zone, and returns events like "Turtle 7 entered Zone A at 10:42", plus current counts. It needs no Kafka or web code; cover it with unit tests (enter, leave, stay inside, move between zones).

## 8. FastAPI app consuming the topic
Goal: An `api` container that reads `turtle.public.positions` and keeps the latest state in memory.
Description: Create a FastAPI app with a Dockerfile, and start an `aiokafka` consumer on startup that reads flat position JSON from Redpanda. Keep each turtle's last position and recent points in memory, and expose a simple `GET /health` and `GET /state` for checking it. Broker address and topic come from env vars.

## 9. Server-Sent Events stream to the browser
Goal: `GET /events` pushes each new position and each zone alert to connected browsers in real time.
Description: Add an SSE endpoint to the FastAPI app that sends `position`, `alert` and `counts` events as JSON. It uses the zone module from task 7 if present, or a stub. Verify with `curl -N localhost:8000/events` while positions are flowing (or while feeding fake positions in a test).

## 10. Map page with live turtle dots
Goal: A single HTML page, served by FastAPI, showing one moving dot per turtle.
Description: Create `api/static/index.html` with plain Leaflet from a CDN and free tiles (CARTO Positron or Esri Ocean), centred on the Mediterranean. Connect to `/events` with `EventSource`, and create or move one marker per `turtle_id` on each `position` event.

## 11. Fading trails behind each turtle
Goal: Each turtle shows a short trail of its recent positions that fades with age.
Description: In the map page, keep the last N points per turtle and draw them as line segments whose opacity decreases with age. N is a constant at the top of the script. Make sure old segments are removed, so memory stays flat during a long replay.

## 12. Zones, counters and alert feed on the page
Goal: Zone rectangles on the map, a live count per zone, and a newest-first alert list.
Description: Load `zones.json` (served by FastAPI) and draw each zone as a labelled rectangle. Update a counter per zone (e.g. "Zone A: 3 turtles inside") on `counts` events, and prepend each `alert` event to a feed capped at a fixed length.

## 13. Side panel layout
Goal: Map on the left ~3/4 of the screen, with counters and alerts stacked in a right-hand panel ~1/4.
Description: Restyle the page with plain CSS (flex or grid) so the map fills the left area and the right panel shows zone counters on top and the scrolling alert feed below. It should still look reasonable on a narrow laptop window.

## 14. One-command startup
Goal: `docker compose up` on a clean checkout starts everything in the right order, and turtles appear on the map.
Description: Add healthchecks and `depends_on: condition: service_healthy` so the replayer starts only after Postgres, Redpanda and Debezium are ready, and the api after Redpanda. Put the tunable settings (replay speed, ports) in a `.env.example`. Test from `docker compose down -v` to a moving map.

## 15. README
Goal: A short README that explains what the project is, how it works, and how to run it.
Description: Write `README.md` with a one-paragraph overview, the data-flow diagram, the one-command run steps, the URLs (map, Redpanda Console), and dataset attribution for Movebank. Add a short "how CDC works here" section and the known limitations.
