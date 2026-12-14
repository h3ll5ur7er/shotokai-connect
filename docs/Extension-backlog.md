# Extension backlog

Extensions beyond the two MVPs. Phase 2 is comfort and integrations. Backlog items are for later review and are **not** a delivery commitment.

| ID | Priority | Extension and acceptance goal | Task |
| --- | --- | --- | --- |
| BL-01 | Phase 2 | **ClubDesk.** Synchronize member master data. Check interface capability and data sovereignty. | [[SKS-35]] |
| BL-02 | Phase 2 | **ICS / calendar.** Invitation to the training leader; a change of leader sends an update or a cancellation. A one-time ICS download is not enough for automatic updates. | [[SKS-36]] |
| BL-03 | Phase 2 | **Reminders.** Automatic reminders for open leader slots and missing attendance lists, with configurable lead time. | [[SKS-37]] |
| BL-04 | Phase 2 | **Swap and substitution.** Training swap or substitution with confirmation and history. | [[SKS-38]] |
| BL-05 | Phase 2 | **Statistics.** Export as CSV and Excel, charts, comparison periods, average attendance. | [[SKS-39]] |
| BL-06 | Backlog | **Youth and children's trainings.** Only after alignment with the youth team. | [[SKS-41]] |
| BL-07 | Last priority | **Declining attendance.** Detect a drop in training visits. Thresholds, exceptions, data protection and who may be notified must be defined first. | [[SKS-42]] |
| BL-08 | Backlog | **Homepage publication.** Optionally publish approved wiki articles to shotokai.ch. Check a separate publication approval and the CMS interface. | [[SKS-43]] |
| BL-09 | Phase 2 / Backlog | **Wiki comfort.** Comments, report an error, related articles, favourites, media library, categories and review notifications. | [[SKS-40]] |
| (TR-02) | Backlog | **Attendance preselection.** Take the participants of an earlier training as a preselection. Moved to the backlog by the club. | [[SKS-44]] |

## What the MVPs should keep open

One success criterion of the product is room to grow: ClubDesk, calendars and the homepage can be integrated later ([[Product overview]]). For the MVPs this means:

- A person carries an optional external reference for ClubDesk ([[Domain model]]).
- A training session has a type, so that youth trainings do not need a new model.
- Leader assignments have stable IDs and a change history, so that calendar invitations and swaps can build on them.
- The technical feasibility of the integrations is checked early: [[SKS-8]].
