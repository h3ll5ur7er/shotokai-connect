# Backend

> [!NOTE]
> The stack is decided ([[SKS-1]]) and a skeleton is built ([[SKS-13]]). What exists and how to work on it: [[Development]]. This page keeps the reasons and the conventions; where it describes more than is built, it says so.

[TOC]

## Framework: FastAPI or Rust

Both candidates generate the OpenAPI description from the endpoint code, which is the property the project asks for.

| | Python: FastAPI | Rust: axum with utoipa |
| --- | --- | --- |
| OpenAPI | Built in; derived from type hints and Pydantic models, nothing to annotate separately | Derived from `#[utoipa::path]` annotations and `ToSchema` derives; annotations must be kept in step with the handlers |
| Development speed | High for CRUD, forms and reports | Lower; more code per endpoint, longer builds |
| Runtime | Needs a Python runtime in the image; more memory | One small static binary; very low memory |
| Safety | Runtime validation; type checker optional | Compile-time guarantees, including checked SQL with sqlx |
| Ecosystem for this app | Mature for migrations, e-mail, HTML sanitizing, calendar files, Excel export | Available, with fewer ready-made pieces |
| Who can maintain it | Easier to hand over to another volunteer or developer | Needs Rust experience |

**Decision (project owner, 21 December 2026): FastAPI.** The application is CRUD, rules and reports for a few hundred users. Performance and memory are not the constraint; the constraint is how quickly the features can be built and how easily someone else can take over. Rust is a sound choice if the maintainer prefers it. Nothing else on this page depends on the choice except the library names.

## Stack

| Concern | Choice |
| --- | --- |
| Language and framework | Python 3.14, FastAPI, Pydantic |
| Database access | SQLAlchemy (synchronous, with psycopg) and Alembic migrations |
| Database | PostgreSQL 17 with pgvector |
| Packaging and tooling | uv, ruff, mypy in strict mode, pytest, testcontainers for the tests on PostgreSQL |
| API description | `sks export-openapi` writes `api/openapi.json` without a server; the running service offers `/api/openapi.json` and interactive docs under `/api/docs` |
| Background work | Not built. Planned: a small in-process scheduler as the timer client, and delivery of stored events; no separate worker container. |

## API conventions

- All endpoints live under `/api`. The reverse proxy serves the frontend on the same origin, so no CORS setup is needed in production.
- Every endpoint declares its request and response models, so the generated OpenAPI is complete. A CI check fails when the committed OpenAPI file or the generated client is out of date.
- Errors use one format (RFC 9457 problem details) with a stable error code that the frontend maps to a German message.
- Every manager operation declares the permission it needs. A test walks all routes and fails for a route without one (AC-8 on [[Acceptance scenarios]]).
- Request models are strict: unknown fields are refused and sizes are bounded. The caller comes from the session, never from the request.
- Changing requests carry a command ID or the version they are based on, so that repeating them is safe and stale changes are refused.
- Answers are marked as not to be stored by browsers or the proxy.
- Timestamps are stored in UTC. Training dates and times are local to Europe/Zurich.

## Code structure

The packages follow the layers of [[Architecture/Services]], not the two modules of the specification.

```text
backend/src/shotokai_connect/
  api/         HTTP endpoints: one manager call each; the OpenAPI description comes from here
  managers/    membership, training, knowledge        (planned: attendance, notification)
  engines/     scheduling, content                    (planned: counting, retention)
  access/      training, articles, search             (planned: member, media, message, directory)
  utilities/   security, audit, database              (planned: events, configuration, diagnostics)
  domain/      plain data types and errors, shared by all layers
  schema.py, wiring.py, demo.py, cli.py, migrations/
```

Only what a use case needs is built; the planned parts follow with theirs.

A test reads the imports and fails when a layer rule is broken: an endpoint that calls an access service, a manager that imports another manager, an engine that imports anything but plain data types. A manager operation opens the unit of work; access services, Audit and Events join it. The wiki stays separately deliverable because KnowledgeManager, ContentEngine, ArticleAccess, MediaAccess and SearchAccess depend on nothing in the training services.

## Authentication

Open: [[SKS-7]]. The specification asks only for a personal login.

Proposal: accounts are created by the administration (later synchronized from ClubDesk). Members sign in with a password; a one-time link by e-mail is offered in addition and for recovery. A password is always available, because login must not depend on mail being delivered (stressor S14 on [[Architecture/Residuality-analysis]]). The session lives in a secure, HTTP-only cookie and can be revoked. This needs no extra service in the Compose setup. An external identity provider is possible but adds a component to host and operate.

Open from the stress test: an account is assumed to be one person with one e-mail address, which does not hold for families who share an address. To be tried in [[SKS-53]].

Implementation: [[SKS-16]].

## Authorization

Roles are combinable ([[Roles and permissions]]). The Security utility holds the policy as data and answers every question of the form: may this person do this action on this object, and which fields may they see? Rules that depend on the object, for example whether the user leads this training or wrote this article, are part of the policy too. Managers ask Security twice: for the action before anything is read, and for the object once it is known. The answer is yes or no, a restriction such as "only your own", and the fields the caller may see. No other code decides. Security keeps the role assignments itself; MemberAccess keeps persons. A role assignment can carry a scope such as a training type. The model is tried in [[SKS-54]].

Implementation: [[SKS-17]].

## Audit and history

One audit table records who changed what and when for leader assignments and attendance (TR-04). The database user of the application may add rows to it and nothing else. Refused attempts at changing actions are recorded too. Article history is the article versions themselves (WK-04). Implementation: [[SKS-26]], [[SKS-33]].

## Search

PostgreSQL full-text search over title, text and tags, with a normalization step so that "Mae-Geri" and "Mae Geri" match (WK-02). No separate search service. Implementation: [[SKS-31]].

## Media

Open: [[SKS-6]]. Proposal: uploaded files are stored on their own mounted volume with a total quota and delivered through the API, so that permissions apply to media as well and a full media volume cannot stop the database. File type and size limits are enforced on the server. A file can be withdrawn. Large videos are better linked from an external host than uploaded. Implementation: [[SKS-29]].
