---
id: SKS-10
title: Create GUI mockups for calendar, attendance, reports and wiki
type: chore
status: review
priority: high
labels: [design, frontend, phase-1]
---

Step 7 of phase 1 ([[Process and milestones]]): GUI mockups before any code, to find blind spots in the architecture and the design. They are drawings, not software; the coded, clickable version follows in M1 ([[SKS-59]], [[SKS-60]]). This is also step 2 of the sequence the specification recommends ([[Product overview]]). Design guideline: calm, clear, usable on a phone.

Result: 13 mockups on [[Mockups]], phone for members and leaders, desktop for planning, writing, reviewing and administration, with ten blind spots recorded. Drawn by [[tools/mockups/generate.py]].

Done when every core use case of [[User stories]] has a mockup at the size it is mostly used at, the mockups have been checked against the [[Call chains]], and the blind spots found are recorded and fed back into stories and architecture.

- [x] Calendar: list view and calendar view with the four status markers
- [x] Leader assignment for a session
- [x] Attendance on a phone: few steps, multi-select of members, guest names
- [x] Reports with period filters
- [x] Wiki: article view with the unreviewed marker, editor, search results, review
- [ ] Walk through the drafts with the club
- [ ] Record feedback and changed requirements in the wiki
- [x] Start view of a training leader
- [x] Sign-in and the state "no connection, entries waiting"
- [x] Check each mockup against its user story and call chain: is every piece of data on the screen delivered by a service, and may this role see it
- [x] Record blind spots on [[Architecture/Iterations]]
- [x] Render the mockups and check them by eye; three cramped spots fixed
- [ ] Review the mockups with the project owner
- [ ] Draw the screens listed as "not drawn yet" on [[Mockups]], or leave them to the clickable mock
