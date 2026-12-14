---
id: SKS-14
title: Scaffold the Angular frontend
type: feature
status: todo
priority: high
labels: [frontend, m1]
---

Create the Angular application as described on [[Architecture/Frontend]].

First task of M1 ([[Process and milestones]]). Done when the application builds, shows a responsive shell with navigation in German, can be installed on a phone, and reads its data through one interface that is served by mock data now and by the generated API client in M2.

- [ ] New Angular project: standalone components, signals, zoneless change detection
- [ ] Component library and theme following the design guideline: calm, clear, usable on a phone
- [ ] Responsive shell with navigation for training, wiki and administration
- [ ] Lazy routes for `training`, `wiki`, `admin`
- [ ] Data access behind one interface per manager; mock implementation for M1
- [ ] API client generated from the backend's OpenAPI file, with a script and a CI check (M2, pipeline from [[SKS-52]])
- [ ] Installable on a phone (web app manifest)
- [ ] German locale with Swiss date and time formats; texts in translation files
- [ ] Central error handling that maps error codes to understandable German messages
- [ ] Accessibility baseline: keyboard operation, contrast, labelled fields
- [ ] Unit test and end-to-end test setup

Depends on [[SKS-12]]. The connection to the backend follows with [[SKS-13]] in M2.

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-47: The API contract is versioned. The application updates itself and the backend refuses what it does not understand with a clear message.
