---
id: SKS-20
title: Generate the training sessions of a half-year
type: feature
status: todo
priority: high
labels: [training, mvp, backend, frontend, m2]
---

TR-01: half-years run from 1 January to 30 June and from 1 July to 31 December, and the regular adult trainings on Monday, Tuesday and Thursday are generated automatically ([[Training module]]). Step 1 of the workflow.

Done when acceptance scenario AC-1 passes: a half-year is generated, all Monday, Tuesday and Thursday sessions appear, and excluded holiday dates do not appear as active trainings ([[Acceptance scenarios]]).

- [ ] Session model: date, time, location, type, status, leaders ([[Domain model]])
- [ ] Generation from the regular slots of [[SKS-19]] for a chosen half-year
- [ ] Public holidays are excluded
- [ ] Sessions in training breaks are handled as decided in [[SKS-3]], so that leaders and assistants can still volunteer
- [ ] Generating twice creates no duplicates and does not overwrite sessions that were edited
- [ ] Preview before generating, so that holidays and breaks can be checked
- [ ] Screen to trigger the generation, with permission check
- [ ] Tests, including both half-year boundaries and a leap year
- [ ] Sessions keep their own time and location; slots have a validity period
- [ ] Re-plan from a date after a change of day or hall, with a preview of what changes

Depends on [[SKS-19]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-51: Each generated session keeps its origin and is created once. The plan is computed again at confirmation. Generated sessions that nobody touched can be removed again.
