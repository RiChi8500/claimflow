# ClaimFlow — Claims Operations Workspace

A functional, local web application demonstrating the workflow of a claims administration team. ClaimFlow uses fictional sample data and is an independent, AI-assisted portfolio project inspired by general claims-administration processes, not software belonging to a former employer.

## What it demonstrates

- Creating a claim with title, category, claimant, description and priority.
- Searching by claim number, title, claimant or owner; filtering by status and priority.
- Assigning a queue owner, documenting decisions, and moving claims through validated statuses.
- A persistent SQLite database, a request/response JSON API, and recorded activity history.
- An operational dashboard with live derived metrics.
- Automated data validation and API tests; a GitHub Actions test workflow.

## Run locally

Requires Python 3.12+; no third-party packages.

```sh
python server.py
```

Open http://127.0.0.1:8000 in your browser. The first run creates a local SQLite database with six fictional records. Stop the local server with Ctrl+C. Do not enter personal or employer information.

## Test

```sh
python -m unittest discover -v
```

Six tests cover creation and persistence, validated transitions, activity logging, input validation, lookups, and an HTTP round trip. CI configuration is provided; remote CI has not yet run.

## Architecture

Browser UI (HTML/CSS/JavaScript) → Python HTTP JSON API → SQLite claims and events tables.

```mermaid
flowchart LR
  UI[Claims workspace] --> API[JSON HTTP API]
  API --> V[Validation and transition rules]
  V --> DB[(SQLite)]
  DB --> API
  API --> UI
```

### Workflow

```mermaid
flowchart LR
  S[Submitted] --> R[Under review]
  R --> A[Awaiting information]
  A --> R
  R --> P[Approved]
  R --> X[Rejected]
  P --> C[Closed]
  X --> C
```

### API

| Endpoint | Purpose |
|---|---|
| GET /api/claims | List claims |
| POST /api/claims | Create a claim in Submitted status |
| GET /api/claims/:id | Read claim details, allowed transitions, and history |
| PATCH /api/claims/:id | Update allowed status, owner, priority or notes |

## Portfolio case study

See [business requirements](business-requirements.md) and [interview walkthrough](interview-walkthrough.md).

## Scope and limitations

This is a local proof of concept for learning, not a production service. It does not implement authentication, authorization, multi-user identity, encryption at rest, backups, a tamper-resistant audit log, document uploads, notifications, or verified service-level deadlines. Do not expose it publicly or use real claim information without appropriate security work. Data remains local to the SQLite database. All sample identities and requests are fictional. No business impact or production deployment is claimed.
