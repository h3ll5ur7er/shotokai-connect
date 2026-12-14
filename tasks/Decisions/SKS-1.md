---
id: SKS-1
title: Confirm the backend stack and technical baseline
type: chore
status: todo
priority: high
labels: [decision, backend]
---

Decide the backend language and framework so that scaffolding can start. Both candidates generate OpenAPI from the endpoint code.

- **Python with FastAPI** (recommended): fastest to build and easiest to hand over.
- **Rust with axum and utoipa**: one small binary and compile-time safety, at the cost of development speed.

The comparison and the reasons are on [[Architecture/Backend]]. The spike [[SKS-52]] tries both and provides the evidence.

Done when the choice is recorded in the decision table on [[Architecture]] and the "proposal" notes on the architecture pages are updated.

- [ ] Choose FastAPI or Rust
- [ ] Confirm PostgreSQL as database and as search engine for the wiki
- [ ] Confirm Angular Material as component library ([[Architecture/Frontend]])
- [ ] Confirm the repository layout (`frontend/`, `backend/`, `deploy/`)
- [ ] Update [[Architecture]] and its subpages
