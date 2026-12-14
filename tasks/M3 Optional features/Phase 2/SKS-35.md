---
id: SKS-35
title: Synchronize member master data with ClubDesk
type: feature
status: backlog
priority: low
labels: [phase-2, integration, backend, m3]
---

BL-01 ([[Extension backlog]]): synchronize member master data with ClubDesk. Interface capability and data sovereignty must be checked first ([[SKS-8]]).

Done when members and their status come from ClubDesk without manual double entry, and it is defined which system owns which field.

- [ ] Result of the feasibility check from [[SKS-8]]
- [ ] Define the leading system per field
- [ ] Import or synchronization using the ClubDesk reference of a person ([[Domain model]])
- [ ] Handle members who left: deactivate, keep history
- [ ] Log of what a synchronization changed
