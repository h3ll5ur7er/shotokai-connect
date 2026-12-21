---
id: SKS-59
title: "Clickable mock: training flows with mock data"
type: feature
status: in-progress
priority: high
labels: [m1, frontend, training]
---

M1 of [[Process and milestones]]: the training screens as a working Angular application with mock data and no backend, so that leaders and committee members can try the core use cases C1 to C4 ([[User stories]]).

The mock data sits behind the same interface the generated API client will have, so that M2 replaces the data source and not the screens.

Done when a leader can click through recording attendance on their own phone, and a committee member through generating and staffing a half-year.

- [x] Start view by role
- [ ] Calendar as list and month, with the four status markers (US-12)
- [ ] Generate a half-year with preview (US-10)
- [ ] Staff, take, cancel and move a session (US-13 to US-17)
- [x] Record and correct attendance on a phone (US-18, US-19)
- [ ] Report with period filters and drill-down (US-21, US-22)
- [x] Switch role in the mock to see what each role sees
- [x] Mock data service with realistic names and a full half-year
- [ ] Decide how the start view gets its data from two managers: several requests with a kept start sheet, or one gathering operation
- [ ] A lasting notice while attendance entries wait to be sent
- [x] Views of a member without a leading role

Depends on [[SKS-14]] and the mockups [[SKS-10]]. The screens are reused by the M2 tasks [[SKS-20]] to [[SKS-25]].

Progress, 21 December 2026: the demo build (`make demo`) shows sign-in as any demo person, the start page, the calendar as a list and the session page with take over and withdraw. Open: month view, planning screen, cancel and move, attendance, report.

21 December 2026: attendance recording and training notes are in the demo build.
