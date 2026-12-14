---
id: SKS-12
title: Set up the repository structure, tooling and CI
type: chore
status: todo
priority: high
labels: [infra, m1]
---

Create the skeleton that the backend, frontend and deployment tasks fill ([[Architecture]]). First task of M1 ([[Process and milestones]]); the backend part can wait for M2.

Done when a fresh clone can be linted and tested with documented commands and CI runs them on every push.

- [ ] Folders `frontend/`, `backend/`, `deploy/` with a short README each
- [ ] Root README: what the project is, how to start it locally
- [ ] `.gitignore`, `.editorconfig`, line endings
- [ ] Formatting and linting for both sides, runnable locally and in CI
- [ ] CI pipeline: lint, test, build images
- [ ] Document the development workflow in the wiki

Depends on [[SKS-1]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-69: Secrets only in the environment file on the host. A check for secrets in the pipeline.
