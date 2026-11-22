# Turtle Tracker — Live Sea Turtle CDC Streaming Platform

## 1\. Goal

A local Docker app that replays real sea turtle tracks through a CDC pipeline and shows them moving live on a map, with alerts when a turtle enters or leaves a protected zone.

Weekend fun project. Small, finishable, zero budget.

## 2\. Data

- Source: Movebank Data Repository (free, public)  
- Dataset: "Satellite Tracking of Oceanic Loggerhead Turtles in the Mediterranean"  
- Fields kept: turtle\_id, timestamp, latitude, longitude  
- Argos location class used only to drop low-quality (jumpy) points

## 3\. Features

### Map (Leaflet, single HTML page)

- One dot per turtle  
- Fading trail behind each turtle

### Zones & Alerts

- 2–3 protected zones drawn as rectangles  
- Alert messages, e.g. "Turtle 7 entered Zone A at 10:42"  
- Live counter per zone, e.g. "Zone A: 3 turtles inside"

### Layout

- Left \~3/4: map with dots, trails, zone rectangles  
- Right \~1/4: zone counters on top, alert feed below (newest first)

## 4\. Shortcuts (keep it weekend-sized)

- Ready-made Docker images for Postgres, Kafka, Debezium  
- Only two Python pieces: replayer \+ one FastAPI app  
- Rectangle zones instead of real boundaries  
- Alerts on the page only (no email/SMS)

## 5\. Out of Scope

- Other species (sharks, whales)  
- Elasticsearch / searchable history  
- Login and user accounts  
- Cloud deployment  
- Fancy dashboard charts

## 6\. Milestones

- [ ] Docker Compose up: Postgres, Kafka, Debezium  
- [ ] Download and clean turtle data  
- [ ] Replayer inserting positions into Postgres  
- [ ] Confirm events flowing into Kafka topic  
- [ ] FastAPI app consuming Kafka  
- [ ] Live map with dots and trails  
- [ ] Zones, enter/leave alerts, live counters  
- [ ] Side panel layout  
- [ ] README

## 7\. Definition of Done

- `docker compose up` starts everything  
- Browser shows turtles moving with trails  
- Zone counters update and alerts appear on crossings  
- Short README explains how it works

## 8\. Risks & Fallback

- Debezium ↔ Postgres setup may take a few hours the first time  
- If behind schedule: drop trails or counters first; keep live map \+ alerts