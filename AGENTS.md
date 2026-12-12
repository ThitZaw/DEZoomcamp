# AGENTS.md

Instructions for AI coding agents (Codex, Claude Code and others) working in
this repository. Read this file first in every new session.

## 1. Project

**SEA Forest Monitor**: a geospatial data engineering portfolio project for
the Data Engineering Zoomcamp 2026. It measures historical tree-cover loss
(2001–2025) in up to five Southeast Asian countries and shows it on a
dashboard.

Source of truth (read these before doing any work):

| File | What it holds |
|---|---|
| `docs/plan.md` | Project plan v1.0: scope, metrics, data-quality rules (DQ-01 to DQ-08), acceptance criteria |
| `docs/tech-stack.md` | Tech stack decision v1.0 (Option B: GCP / Zoomcamp stack) and the zero-cost rules |
| `docs/process.md` | How work is done: GitHub issues one at a time, acceptance criteria, regular commits |

If these files and this one disagree, the `docs/` files win for project
content. This file wins for how to work.

## 2. Current status

- Planning is finished and the tech stack has been chosen.
- **Next step: data validation** (see "Open Items" in `docs/tech-stack.md`).
- No pipeline code exists yet.

Update this section when the status changes.

## 3. Chosen stack (summary)

Terraform → Google Earth Engine (Python API) → Google Cloud Storage →
BigQuery → dbt Core → Looker Studio. Orchestration is Kestra running in
**local Docker only**. The public dashboard reads from a Google Sheet so it
stays free after the GCP Free Trial ends. CI runs on GitHub Actions and
never calls GCP.

Do not add any technology or infrastructure that is not in
`docs/tech-stack.md` unless the owner asks for it.

## 4. Hard rules

1. **Zero cost.** Nothing may create a charge. Never suggest or use the
   paid services listed in `docs/tech-stack.md` §2.4 (Compute Engine VMs,
   Composer, Dataproc, Dataflow, Cloud SQL, BI Engine, Looker Studio Pro,
   dbt Cloud paid, and so on). Never tell the owner to upgrade the GCP
   Free Trial.
2. **No secrets in git.** Service-account keys, `.env` files and
   credentials stay out of the repo. Store them as Kestra secrets or
   outside the project folder.
3. **Missing data is never zero.** Missing values stay `NULL` (plan §7).
4. **Reruns must be idempotent.** The natural key is
   `(country_iso3, year, dataset_version)`.

## 5. Git workflow

- Work **only on the `main_2026` branch**.
- **Do not create new branches.** Commit and push straight to
  `main_2026`.
- Do not open pull requests unless the owner asks.
- Only commit or push when the owner asks.
- `.gitignore` ignores every `*.md` file, with exceptions for
  `AGENTS.md` and `CLAUDE.md`. Files under `docs/` that are already
  tracked keep working. A **new** Markdown file must be added with
  `git add -f <file>`, or given its own `!` exception in `.gitignore`.

## 6. How the owner likes to work

- **Plan before code.** When asked for options or a plan, give options
  with plain explanations and a recommendation. Do not write code until
  the owner asks for it.
- **Explain simply.** Use plain language and short steps. Avoid jargon,
  or explain it the first time it appears.
- Keep scope small. It is a portfolio project, not a production system.
- When a choice is genuinely the owner's, ask. Otherwise pick a
  sensible default and say what you picked.
