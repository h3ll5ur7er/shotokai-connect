---
id: SKS-24
title: Record attendance on a phone
type: feature
status: todo
priority: high
labels: [training, mvp, frontend, backend, m2]
---

TR-02 and step 4 of the workflow: the attendance list is linked to the session and recorded on a phone after the training ends, in few steps ([[Training module]]). This screen replaces the Google Form and decides whether the application is accepted in daily use.

Done when the first half of acceptance scenario AC-3 passes: a training leader records three members and one guest on a smartphone ([[Acceptance scenarios]]).

- [ ] Attendance model: session, person or guest name, timestamp ([[Domain model]])
- [ ] API to read and save the attendance list of a session
- [ ] Entry from today's session in as few taps as possible
- [ ] Multi-select from the member list, with a quick filter by name
- [ ] Free text names for guests and trial participants
- [ ] The person who led the training is recorded separately from the participants (actual leader)
- [ ] Correct and delete entries afterwards
- [ ] Permission checks: who may edit which session ([[SKS-3]])
- [ ] Members can read attendance lists
- [ ] Changes are written to the history ([[SKS-26]])
- [ ] Tests, including an end-to-end test at phone size
- [ ] Each change is a repeatable command with an ID given by the client; the session carries a version number and a stale change is refused
- [ ] Works with poor reception as decided in [[SKS-55]]
- [ ] Move a list to another session
- [ ] An entry stores the name as shown and can be linked to a person later
- [ ] Built in AttendanceManager, apart from TrainingManager ([[Architecture/Services]])
- [ ] The recording sheet carries who can lead, so that a co-leader can be named without a connection
- [ ] A lasting notice on the start view while entries wait to be sent

Depends on [[SKS-21]] and [[SKS-17]]. Drafts from [[SKS-10]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-07: Commands carry an ID and are safe to repeat. Changes to shared objects carry a version number.
- [ ] TH-36: Server time decides. The reported time is stored next to it.
- [ ] TH-44: The cache holds names and IDs only, expires, and is cleared at sign-out.
- [ ] TH-45: Each command is checked on arrival against the session and the permission of that moment.
- [ ] TH-46: The screen shows plainly what has not been sent. A held session without a list stays visible.
- [ ] TH-54: The list shows who recorded it and when; late lists are marked. Members can read the lists. Corrections are audited.
- [ ] TH-55: Object rule and state rule in the manager. Nothing can be recorded before a session starts.
- [ ] TH-56: Names only. Limited to the leader's scope once training types differ.
- [ ] TH-57: A name only, with a length limit. Guest names follow a retention rule.
