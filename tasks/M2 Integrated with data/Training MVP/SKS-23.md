---
id: SKS-23
title: Cancel, move and exclude single sessions
type: feature
status: todo
priority: medium
labels: [training, mvp, frontend, backend, m2]
---

TR-01: single sessions can be cancelled, moved or excluded ([[Training module]]). Step 3 of the workflow: the training takes place or is cancelled, and the status is current.

Done when an authorized user can cancel, move and exclude a session, the calendar shows it, and cancelled sessions are left out of the reports.

- [ ] Cancel a session, with an optional reason; undo a cancellation
- [ ] Move a session, as defined in [[SKS-3]]
- [ ] Exclude a session so that it is not an active training
- [ ] Mark a session as held, as defined in [[SKS-3]]
- [ ] Permission checks
- [ ] A cancelled session with recorded attendance: decide and handle
- [ ] Changes are written to the history ([[SKS-26]])
- [ ] Tests
- [ ] Bulk cancel or relocate by date range or location
- [ ] "Held" and "attendance recorded" are separate facts; held sessions without a list are visible
- [ ] The cancellation reason is shown to all members: a hint at the field and a length limit

Depends on [[SKS-21]].
