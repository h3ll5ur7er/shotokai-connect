---
id: SKS-13
title: Scaffold the backend API with generated OpenAPI
type: feature
status: in-progress
priority: high
labels: [backend, m2]
---

Create the backend service as described on [[Architecture/Backend]], in the stack chosen in [[SKS-1]].

Done when the service starts against PostgreSQL, serves a health endpoint and its OpenAPI description, and CI fails when the committed OpenAPI file is out of date.

- [x] Project setup, dependency management, configuration from environment variables
- [x] Database connection and migrations
- [x] Health endpoint
- [x] OpenAPI at `/api/openapi.json`; export it to a committed file
- [x] One error format with stable error codes
- [x] Test setup with a real PostgreSQL
- [x] CI check: OpenAPI file is current
- [x] Packages by layer: `api`, `jobs`, `managers`, `engines`, `access`, `utilities` ([[Architecture/Services]])
- [x] A test on the imports that fails when a layer rule is broken
- [ ] Events utility: events stored with the change and delivered afterwards
- [ ] Engines import nothing but plain data types; a manager operation is the unit of work that access services, Audit and Events join

Depends on [[SKS-12]].

Countermeasures from the threat analysis ([[Threat register]]):

- [x] TH-06: Strict request models: unknown fields are refused, sizes are bounded. The caller comes from the session, never from the request.
- [ ] TH-09: One error format with codes and no internals. The same answer for unknown and for forbidden.
- [x] TH-16: Only Security creates the caller context, from the session. A test on the imports forbids endpoints from calling anything but managers and Security.
- [x] TH-23: Parameters only, never text pasted into queries. Access services are the only code that talks to the database.
- [ ] TH-37: Only managers create events, inside the process. Events have IDs and subscribers are safe to repeat.
- [ ] TH-38: Events carry IDs only. Delivered events are removed after a set time.
- [ ] TH-39: Limited retries, then the event is set aside and shown on the operator page.
- [x] TH-50: API answers are marked as not to be stored. Signing out clears what the application kept.

Progress, 21 December 2026: the skeleton is built with the training and wiki slices ([[Development]]). Open: the Events utility, left out until a use case publishes an event; the `jobs` package, left out until there is a timed job. The API answers "not found" for unknown objects but does not yet give the same answer for objects a caller may not see, because no such object exists yet (TH-09).
