---
id: SKS-20
title: Generate the training sessions of a half-year
type: feature
status: in-progress
priority: high
labels: [training, mvp, backend, frontend, m2]
---

TR-01: half-years run from 1 January to 30 June and from 1 July to 31 December, and the regular adult trainings on Monday, Tuesday and Thursday are generated automatically ([[Training module]]). Step 1 of the workflow.

Done when acceptance scenario AC-1 passes: a half-year is generated, all Monday, Tuesday and Thursday sessions appear, and excluded holiday dates do not appear as active trainings ([[Acceptance scenarios]]).

- [ ] Session model: date, time, location, type, status, leaders ([[Domain model]])
- [x] Generation from the regular slots of [[SKS-19]] for a chosen half-year
- [x] Public holidays are excluded
- [ ] Sessions in training breaks are handled as decided in [[SKS-3]], so that leaders and assistants can still volunteer
- [x] Generating twice creates no duplicates and does not overwrite sessions that were edited
- [x] Preview before generating, so that holidays and breaks can be checked
- [ ] Screen to trigger the generation, with permission check
- [x] Tests, including both half-year boundaries and a leap year
- [ ] Sessions keep their own time and location; slots have a validity period
- [ ] Re-plan from a date after a change of day or hall, with a preview of what changes

Depends on [[SKS-19]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-51: Each generated session keeps its origin and is created once. The plan is computed again at confirmation. Generated sessions that nobody touched can be removed again.

Progress, 21 December 2026: SchedulingEngine, TrainingManager and the routes to preview and generate a half-year are built and tested (AC-1 at the level of engine and API). Dates in training breaks are reported as optional and not created; volunteering for them waits for [[SKS-3]]. Open: the screen, the session type, validity of slots, re-planning.
