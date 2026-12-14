---
id: SKS-19
title: Training settings for regular slots, locations, holidays and breaks
type: feature
status: todo
priority: high
labels: [training, mvp, backend, frontend, m2]
---

TR-01 requires that time and location are configured centrally and that public holidays and training breaks (school holidays) are taken into account ([[Training module]]). These settings are the input for generating a half-year ([[SKS-20]]).

Done when the administration can maintain the regular slots, the locations, and the holiday and break periods without a code change.

- [ ] Regular slots: weekday (Monday, Tuesday, Thursday), start and end time, location, training type
- [ ] Locations
- [ ] Public holidays: single dates
- [ ] Training breaks: date ranges such as school holidays
- [ ] API with permission checks (administration)
- [ ] Administration screens
- [ ] Tests

Values come from [[SKS-3]]. Depends on [[SKS-17]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-21: Rule changes are audited with their date. Plans are previewed. Numbers can be traced to sessions and state the rule used.
