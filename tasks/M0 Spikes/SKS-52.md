---
id: SKS-52
title: "Spike: API contract from backend code to generated Angular client"
type: chore
status: todo
priority: high
labels: [m0, backend, frontend]
---

Try the central promise of the stack: endpoints written once in the backend produce an OpenAPI description, and the Angular client is generated from it. Settles [[SKS-1]].

Question: is the generated client good enough to use without hand-written types, and how do FastAPI and Rust with utoipa compare in practice?

Done when the finding is written on [[Architecture/Backend]] and [[SKS-1]] can be closed.

- [ ] Three endpoints of TrainingManager in FastAPI: list sessions, staff a session, add a participant
- [ ] The same three in Rust with axum and utoipa
- [ ] Generate the TypeScript client from each and call it from a bare Angular page
- [ ] Compare: effort, quality of the description, error format, enums and dates in the client
- [ ] A check that fails when the description and the client are out of step
- [ ] Try the layer rule test on the imports ([[Architecture/Services]])
- [ ] Write the finding and the recommendation
