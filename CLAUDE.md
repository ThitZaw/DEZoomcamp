# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Status

Planning stage: no code, Docker files, or tests exist yet, so there are no build, lint, or test commands. `docs/plan.md` is the source of truth for scope, features, milestones, and the definition of done. Read it before starting work.

The project is **Turtle Tracker**: a local, zero-budget, weekend-sized app. It replays real sea turtle tracks through a CDC pipeline and shows them moving live on a map, with alerts when a turtle enters or leaves a protected zone.

## Git

- All turtle work happens on the `turtle_watch` branch. Don't commit to or merge into `main_2026` unless asked.
- `.gitignore` contains `*.md` and `.claude`. New Markdown files (including this one) are ignored unless force-added with `git add -f`. Already-tracked files (`README.md`, `docs/plan.md`) are unaffected.
- Older commits contain an unrelated project (SEA Forest Monitor: GCP/BigQuery/dbt). Ignore it.

## Constraints from the plan

-everything will use docker 
-use `docker compose up` must start the whole system.
- Out of scope: other species, Elasticsearch, auth, cloud deployment, dashboard charts, email/SMS alerts.
- If behind schedule, drop trails or counters first. Keep the live map and alerts.
