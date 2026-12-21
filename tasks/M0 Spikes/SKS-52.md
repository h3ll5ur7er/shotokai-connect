---
id: SKS-52
title: "Spike: API contract from backend code to generated Angular client"
type: chore
status: done
priority: high
labels: [m0, backend, frontend]
---

Try the central promise of the stack: endpoints written once in the backend produce an OpenAPI description, and the Angular client is generated from it. Settles [[SKS-1]].

Question: is the generated client good enough to use without hand-written types, and how do FastAPI and Rust with utoipa compare in practice?

Done when the finding is written on [[Architecture/Backend]] and [[SKS-1]] can be closed.

- [x] Three endpoints of TrainingManager in FastAPI: list sessions, staff a session, add a participant
- [ ] The same three in Rust with axum and utoipa
- [x] Generate the TypeScript client from each and call it from a bare Angular page
- [ ] Compare: effort, quality of the description, error format, enums and dates in the client
- [x] A check that fails when the description and the client are out of step
- [x] Try the layer rule test on the imports ([[Architecture/Services]])
- [x] Write the finding and the recommendation

Closed on 21 December 2026. The stack was decided by the project owner before the spike ([[SKS-1]]), so the Rust half and the comparison were dropped. The FastAPI half was built for real in the skeleton: routes produce `api/openapi.json` without a server, ng-openapi-gen generates the Angular client, a backend test fails when the committed contract is out of date, and a test on the imports guards the layer rules. Finding: the generated client is good enough to use without hand-written types; enums and dates arrive as string types. Written up on [[Development]].
