---
id: SKS-47
title: Identify volatilities and derive the service architecture
type: chore
status: review
priority: high
labels: [phase-1, architecture]
---

Step 3 of phase 1 ([[Process and milestones]]), first half: document what is likely to change and enclose each volatility in a service (IDesign method).

The gate was passed on 13 December 2026: iteration 2 was good enough to trace call chains on. The chains and the threat analysis then led to iteration 3.

Done when iteration 3 is reviewed and the three weak points on [[Architecture/Services]] are closed or accepted.

- [x] List the volatilities with their evidence: [[Architecture/Volatilities]]
- [x] Iteration 1: managers, engines, access services, utilities
- [x] Iteration 2 after the stress test ([[SKS-48]]): [[Architecture/Services]]
- [x] Rules of the structure and the mapping to code and deployment
- [x] Record the iterations: [[Architecture/Iterations]]
- [x] Bring the technology pages in line ([[Architecture]], [[Architecture/Backend]], [[Architecture/Frontend]], [[Architecture/Deployment]])
- [x] Review with the project owner
- [x] Gate decision recorded: passed on 13 December 2026
- [x] Iteration 3 from the call chains ([[SKS-50]]) and the threat analysis ([[SKS-51]]): TrainingManager split, pure engines, Security keeps accounts and roles
- [ ] Review iteration 3 with the project owner
- [ ] Close the three weak points once [[SKS-2]], [[SKS-3]] and [[SKS-7]] are decided: shared addresses, leader qualifications, shared logins
- [ ] Iteration 4 from mockups, clickable mock and spikes
