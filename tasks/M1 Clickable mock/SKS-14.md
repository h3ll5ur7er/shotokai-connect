---
id: SKS-14
title: Scaffold the Angular frontend
type: feature
status: in-progress
priority: high
labels: [frontend, m1]
---

Create the Angular application as described on [[Architecture/Frontend]].

First task of M1 ([[Process and milestones]]). Done when the application builds, shows a responsive shell with navigation in German, can be installed on a phone, and reads its data through one interface that is served by mock data now and by the generated API client in M2.

- [x] New Angular project: standalone components, signals, zoneless change detection
- [x] Component library and theme following the design guideline: calm, clear, usable on a phone
- [x] Responsive shell with navigation for training, wiki and administration
- [ ] Lazy routes for `training`, `wiki`, `admin`
- [x] Data access behind one interface per manager; mock implementation for M1
- [x] API client generated from the backend's OpenAPI file, with a script and a CI check (M2, pipeline from [[SKS-52]])
- [ ] Installable on a phone (web app manifest)
- [ ] German locale with Swiss date and time formats; texts in translation files
- [x] Central error handling that maps error codes to understandable German messages
- [ ] Accessibility baseline: keyboard operation, contrast, labelled fields
- [ ] Unit test and end-to-end test setup

Depends on [[SKS-12]]. The connection to the backend follows with [[SKS-13]] in M2.

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-47: The API contract is versioned. The application updates itself and the backend refuses what it does not understand with a clear message.

Progress, 21 December 2026: Angular 22 application in the look of shotokai.ch, with gateways as the interface to the backend, the generated client behind them and a demo build that swaps in an in-memory backend ([[Development]]). Deviations: no component library for now (plain HTML and CSS); texts stand in the templates, not in translation files, until a second language is wanted. Open: administration area, web app manifest, end-to-end tests, a measured contrast check.

21 December 2026: the frame now has three sizes: navigation at the thumb on a phone, in the header on a tablet, as a column on the left on a desktop, where pages use two columns and lists read as table rows. The administration area still does not exist.
