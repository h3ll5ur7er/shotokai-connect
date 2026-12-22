# Architecture

The architecture is developed iteratively in phase 1 ([[Process and milestones]]). It is currently at **iteration 3**: iteration 2 passed the gate, and the call chains and the threat analysis have been worked into it. Next are the mockups.

[TOC]

## Goals

- A modern Angular frontend.
- A backend whose API is described by OpenAPI generated from the code, so that the frontend client is generated and never written by hand.
- The whole backend is easy to host: containerized, started with Docker Compose on a single host.
- Small and maintainable. The application serves one club; it must not need a platform team, and it must outlive the volunteer who built it.
- Change stays local. What is likely to change is enclosed in one service each.

## How the architecture is derived

| Step | Question | Page |
| --- | --- | --- |
| Volatilities | What is likely to change? | [[Architecture/Volatilities]] |
| Services | Which service encloses which volatility, and who may call whom? | [[Architecture/Services]] |
| Stress test | What is left when unforeseen things happen, and did the rework help? | [[Architecture/Residuality-analysis]] |
| Complexity | Which services are understood, which need a probe, which lack a decision? | [[Architecture/Cynefin-assessment]] |
| History | What changed between iterations and why? | [[Architecture/Iterations]] |
| Call chains | Which services does each use case touch, in which order? | [[Call chains]] |
| Threats | What can go wrong at each hop, and what answers it? | [[Threat analysis]] |

## The architecture in one picture

Logical services in layers, all running in one backend process:

```mermaid
flowchart TB
  clients[Clients<br>web application, timer, later feeds and jobs]
  managers[Managers<br>Membership, Training, Attendance, Knowledge, Notification]
  engines[Engines<br>Scheduling, Counting, Content, Retention]
  access[Resource access<br>Member, Training, Article, Media, Search, Message, Directory]
  resources[(Resources<br>PostgreSQL, media volume, mail provider, later ClubDesk)]
  utilities[Utilities<br>Security, Audit, Events, Configuration, Diagnostics]
  clients --> managers --> engines
  managers --> access --> resources
  utilities -.- clients
  utilities -.- managers
  utilities -.- access
```

And how it is hosted:

```mermaid
flowchart LR
  user[Browser or phone] -->|HTTPS| proxy[Reverse proxy<br>TLS, serves the frontend]
  subgraph compose[Docker Compose on one host]
    proxy -->|/api| api[Backend<br>all services in one process]
    api --> db[(PostgreSQL)]
    api --> media[(Media volume<br>with quota)]
    backup[Backup job] --> db
    backup --> media
  end
  api -->|e-mail| smtp[Mail provider]
  backup -->|encrypted copies| offsite[Off-site storage]
```

## Where it stands

| Measure | Value | Source |
| --- | --- | --- |
| Services | 5 managers, 4 engines, 7 access services, 5 utilities | [[Architecture/Services]] |
| Reach of a stressor (iteration 2) | 2.4 of 20 services on average, 4 at most | [[Architecture/Residuality-analysis]] |
| Residual index against the naive architecture (iteration 2) | +0.40 on 20 independent stressors, +0.18 on the 11 that were new | [[Architecture/Residuality-analysis]] |
| Stressors it does not survive | 3 of 20: shared e-mail addresses, leader qualifications, shared logins | [[Architecture/Services]] |
| Call chains | 10 chains, 162 hops, no rule of the structure broken after 16 findings were worked in | [[Call chains]] |
| Threats | 72 found, each with an answer and a task; none closed, nothing is built | [[Threat register]] |
| Services blocked by a missing decision | 4: permissions, counting, retention, parts of membership | [[Architecture/Cynefin-assessment]] |
| Questions that need a probe | 5, covered by M0 and M1 | [[Architecture/Cynefin-assessment]] |

## Technology

The specification prescribes no technology. The stack was set by the project owner on 21 December 2026 and is built as a skeleton ([[Development]]).

| Part | Choice | Page |
| --- | --- | --- |
| Frontend | Angular single-page application in Swiss High German, mobile first, Node from nvm and packages from npm | [[Architecture/Frontend]] |
| Backend | Python with FastAPI, managed with uv; OpenAPI written from the code without starting a server | [[Architecture/Backend]] |
| Contract | `api/openapi.json`; the Angular client is generated from it | [[Development]] |
| Database | PostgreSQL with pgvector for the search | [[Architecture/Backend]] |
| Search | By spelling and by meaning, merged; the language model BAAI/bge-m3 runs locally in Ollama and is optional | [[Development]] |
| Hosting | Docker Compose with Traefik as reverse proxy, one command | [[Architecture/Deployment]] |

## Repository layout

```text
frontend/    Angular application
backend/     API service, migrations, tests
api/         openapi.json, the contract between the two
demo/        fictitious demo data for the backend seed and the frontend demo
deploy/      proxy configuration
docs/        Wiki (this)
tasks/       Tasks
```

## Decisions

| Decision | Status | Choice and reason |
| --- | --- | --- |
| Decomposition | Iteration 3; gate passed on 13 December 2026 | **By volatility** (IDesign), not by the two modules of the specification. Reasons on [[Architecture/Iterations]]. |
| Deployment unit | Built | **One backend process.** Services are logical; their borders are enforced by code structure and tests. Keeps hosting to one Compose file. |
| Tenancy | Decided in iteration 2 | **One installation per club.** |
| Backend language and framework | Decided by the project owner, 21 December 2026 ([[SKS-1]]) | **FastAPI**, managed with uv. Comparison on [[Architecture/Backend]]. |
| Database | Decided, 21 December 2026 | **PostgreSQL with pgvector.** Relational data with history and reporting; the search stores two vectors per passage. |
| Search by meaning | Decided by the project owner, 22 December 2026 | **BAAI/bge-m3, run locally in Ollama**, next to the search by spelling. No text leaves the server, and the application works without the model. What it finds and what it costs: [[Development]]. |
| API contract | Built | **OpenAPI written from the backend code** is the single source of truth; the Angular client is generated from it with ng-openapi-gen. A test fails when the committed contract is out of date. |
| Reverse proxy | Decided, 21 December 2026 | **Traefik**, configured from a file so that it needs no access to the Docker socket. |
| Component library | Decided while building | **None for now.** Plain HTML and CSS with the club's colours and fonts as custom properties. A library is added when a screen needs a component that is costly to build well, such as a date picker. |
| Sign-in | Stand-in built; real one open, [[SKS-7]] | **Demo sign-in:** the client says which person it acts as. Off by default, and never for real data ([[SKS-16]]). |
| Wiki: build or reuse | Open, [[SKS-9]] | The specification asks to check an established wiki component first. ArticleAccess encloses the outcome. |
| Authentication | Open, [[SKS-7]]; spike [[SKS-53]] | A password is always available; login must not depend on mail delivery alone. |
| Media storage | Open, [[SKS-6]] | Proposal: files on their own volume with a quota, delivered through the API in a way no browser executes; large videos linked. |
| Hosting location | Open, [[SKS-7]]; spike [[SKS-58]] | Any host that runs Docker; accounts owned by the club. |

## Principles

- **Permissions are decided in one place, in the backend**, for every request. The frontend hides what a user may not do, but that is convenience, not protection ([[Roles and permissions]]).
- **The clients hold no business rules,** and only Security says who is calling.
- **Engines are pure.** They compute from what a manager hands them.
- **History is data, not logging.** Changes to leader assignments, attendance and articles are stored with person and time ([[Domain model]]).
- **Nothing is hard-deleted by a normal action.** People are deactivated, articles are hidden. Real deletion follows the rules of the RetentionEngine, once [[SKS-11]] has defined them.
- **Derived numbers are never stored.**
- **Configuration over code** for training days, times, locations, holidays, breaks and permissions.

[SUBPAGES]
