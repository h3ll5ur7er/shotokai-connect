---
id: SKS-21
title: Training calendar with list and calendar views
type: feature
status: in-progress
priority: high
labels: [training, mvp, frontend, backend, m2]
---

TR-01: a list view and a calendar view in which open, staffed, cancelled and held trainings are clearly marked ([[Training module]]). This is the entry point of the training module, also on a phone.

Done when a member can browse the sessions of a half-year in both views on a phone and a desktop and can tell the status of each at a glance.

- [x] API: sessions by period, with status and the fields the user may see
- [x] List view, grouped by month, starting at today
- [ ] Calendar view by month
- [x] Status markers that do not rely on colour alone
- [x] Filters: period, status, "my sessions" for leaders
- [ ] Session detail with leaders and a link to the attendance list
- [ ] Leader names are shown only to roles allowed to see them ([[SKS-2]])
- [ ] Tests

Depends on [[SKS-20]]. Drafts from [[SKS-10]].

Progress, 21 December 2026: the calendar as a list with the four states, filters and the session page are built, against the API and in the demo. Leader names are shown to everyone, a working assumption until [[SKS-2]]. Open: month view, link to the attendance list.
