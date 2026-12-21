---
id: SKS-22
title: Assign and change training leaders
type: feature
status: in-progress
priority: high
labels: [training, mvp, frontend, backend, m2]
---

TR-01 and step 2 of the workflow: each session stores the responsible person or people, the fields may stay empty, and every member of the committee of leaders and assistant leaders can create, change and remove entries ([[Training module]]).

Done when acceptance scenario AC-2 passes: an unstaffed session can be staffed by the committee and reassigned afterwards, and the change is logged ([[Acceptance scenarios]]).

- [ ] API to add, change and remove the responsible people of a session
- [x] Status follows: open without a leader, staffed with one
- [ ] Several responsible people per session, as decided in [[SKS-3]]
- [ ] Permission checks as decided in [[SKS-2]], including self-assignment
- [ ] Voluntary entries for sessions in school holidays
- [x] Quick assignment from the list view, usable on a phone
- [x] View of open sessions that still need a leader
- [x] Every change is written to the history ([[SKS-26]])
- [ ] Tests

Depends on [[SKS-21]] and [[SKS-17]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-24: Version numbers; a stale change is refused. One unit of work per manager operation.
- [ ] TH-52: The change is audited. Leaders see their own sessions. A notice on assignment follows with the notifications.
- [ ] TH-53: The person is checked at assignment. Deactivation removes them from future sessions.

Progress, 21 December 2026: leaders can enter and remove themselves, from the list, the start page and the session page; several leaders per session work. Open: assigning someone else, version numbers against stale changes, voluntary holiday sessions.
