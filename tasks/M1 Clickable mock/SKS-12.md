---
id: SKS-12
title: Set up the repository structure, tooling and CI
type: chore
status: in-progress
priority: high
labels: [infra, m1]
---

Create the skeleton that the backend, frontend and deployment tasks fill ([[Architecture]]). First task of M1 ([[Process and milestones]]); the backend part can wait for M2.

Done when a fresh clone can be linted and tested with documented commands and CI runs them on every push.

- [ ] Folders `frontend/`, `backend/`, `deploy/` with a short README each
- [x] Root README: what the project is, how to start it locally
- [x] `.gitignore`, `.editorconfig`, line endings
- [x] Formatting and linting for both sides, runnable locally and in CI
- [ ] CI pipeline: lint, test, build images
- [x] Document the development workflow in the wiki

Depends on [[SKS-1]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-69: Secrets only in the environment file on the host. A check for secrets in the pipeline.

Progress, 21 December 2026: monorepo with `backend/`, `frontend/`, `api/`, `demo/`, `deploy/`, a Makefile for every command and [[Development]] in the wiki. A CI workflow is written (`.github/workflows/ci.yml`) but has not run on GitHub yet; tick the item when its first run is green. No check for secrets yet.
