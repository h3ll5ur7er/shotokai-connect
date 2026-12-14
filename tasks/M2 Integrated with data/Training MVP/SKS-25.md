---
id: SKS-25
title: Reports on training visits and trainings led per person
type: feature
status: todo
priority: medium
labels: [training, mvp, frontend, backend, m2]
---

TR-03 and step 5 of the workflow ([[Training module]]).

Done when acceptance scenario AC-4 and the second half of AC-3 pass: the quarterly report and a free period return traceable results, visits are counted correctly, and cancelled trainings do not count ([[Acceptance scenarios]]).

- [ ] Per person: number of training visits and number of trainings led
- [ ] Predefined filters: quarter, half-year, calendar year
- [ ] Free from and to date
- [ ] Only held trainings count; cancelled ones are left out
- [ ] Leading or co-leading is not counted as a visit (to be confirmed in [[SKS-4]])
- [ ] Former members appear correctly in past periods (TR-04)
- [ ] Traceable: from a number to the list of sessions behind it
- [ ] Who may see which report, as decided in [[SKS-4]]
- [ ] Usable on a phone
- [ ] Tests with fixed data sets

Depends on [[SKS-24]]. Export and charts are Phase 2 ([[SKS-39]]).

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-22: Bounds on periods and sizes.
- [ ] TH-58: Security answers for whom the caller may read: everyone or themselves. The drill-down follows the same answer.
- [ ] TH-59: Rule changes are audited with their date; a report states the rule it used.
