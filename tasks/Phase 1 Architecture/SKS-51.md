---
id: SKS-51
title: STRIDE analysis for every hop of the call chains
type: chore
status: review
priority: high
labels: [phase-1, architecture, security]
---

Step 6 of phase 1 ([[Process and milestones]]): for each hop of the call chains from [[SKS-50]], ask what could go wrong, before it breaks something in a dangerous way. STRIDE: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege.

Result: 162 hops of 13 types examined, 72 threats found, each with an answer, a service and a task. Eight needed a decision about the structure and went into iteration 3. See [[Threat analysis]], [[Chain threats]] and [[Threat register]].

Done when a second person has gone through the analysis and the open decisions it raised are made. The threats themselves are closed in the M2 tasks that carry their countermeasures.

- [x] Page layout: hop, the six questions, threat, countermeasure, where it is implemented
- [x] Trust boundaries: browser to proxy, proxy to backend, backend to database, backend to media volume, backend to mail provider, backup to off-site storage
- [x] One analysis per hop type, all six questions
- [x] One analysis per core call chain C1 to C8, and for P1 and P2
- [x] Take in the stressors that are threats: S13, T13, T14 ([[Architecture/Residuality-analysis]])
- [x] Personal data: which hop exposes what to whom
- [x] Countermeasures linked to tasks in M2
- [x] Structural findings into iteration 3 ([[Architecture/Iterations]])
- [x] Threats outside the chains: building, hosting, operating
- [ ] Second person reviews the hop types, at least H2, H3, H5, H8 and H12
- [ ] Decide whether reading person-related reports is recorded ([[SKS-11]])
- [ ] Plan an independent security test before the application holds real member data
