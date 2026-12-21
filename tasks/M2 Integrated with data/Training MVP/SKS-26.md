---
id: SKS-26
title: Change history for leader assignments and attendance
type: feature
status: in-progress
priority: medium
labels: [training, mvp, backend, frontend, m2]
---

TR-04: store traceably who changed a leader assignment or an attendance entry, and when ([[Training module]]). Approach on [[Architecture/Backend]].

Done when every change to a leader assignment or an attendance entry can be looked up with person, time and old and new value, and the "is logged" part of acceptance scenario AC-2 passes ([[Acceptance scenarios]]).

- [ ] Audit table: who, when, object, action, old and new value
- [x] Written in the same transaction as the change
- [x] Hooked into leader assignment ([[SKS-22]]), session changes ([[SKS-23]]) and attendance ([[SKS-24]])
- [ ] History view on the session detail, for authorized roles
- [ ] History entries cannot be edited through the API
- [ ] Retention as defined in [[SKS-11]]
- [ ] Tests
- [ ] A test proves that history cannot be changed or deleted through the API

The audit mechanism should exist before [[SKS-22]] is finished.

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-02: Every change is recorded with account, session and server time.
- [ ] TH-26: Few people have host access. The database user of the application can add to the audit but not change or delete it.
- [ ] TH-33: The entry is written in the same unit of work as the change. A test per changing operation.
- [ ] TH-34: Append-only in the API and by database rights. Part of the backup.
- [ ] TH-35: Reading the audit needs its own permission. Retention follows the rules of the club.

Progress, 21 December 2026: an audit table exists and leader changes, generated plans and written articles are recorded in the unit of work of the change. Entries hold who, when, action, subject and a detail, not yet old and new value. No history view and no separate database rights yet.

21 December 2026: attendance commands and note changes are recorded too, one entry per command.
