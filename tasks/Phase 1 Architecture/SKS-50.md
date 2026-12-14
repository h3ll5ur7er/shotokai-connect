---
id: SKS-50
title: Trace call chains for the user stories
type: chore
status: review
priority: high
labels: [phase-1, architecture]
---

Step 5 of phase 1 ([[Process and milestones]]): for each user story, which services are touched, in which order, and by whom. A call chain shows that the architecture supports the use case without breaking a rule of the structure ([[Architecture/Services]]).

Result: ten chains with 162 hops on [[Call chains]], [[Training chains]], [[Wiki chains]] and [[Platform chains]]. No rule of the structure is broken after 16 findings were worked in as iteration 3 ([[Architecture/Iterations]]).

Done when every core use case has a call chain as a sequence diagram in the wiki, the remaining stories are covered or shown to follow the same chain, and every rule break or awkward chain has led to a change or a recorded exception.

- [x] Page layout for a call chain: actor, client, hops in order, data passed, events published
- [x] C1 Plan a half-year (US-10)
- [x] C2 Staff a training (US-13)
- [x] C3 Record attendance (US-18), including the case without reception
- [x] C4 Evaluate participation (US-21)
- [x] C5 Contribute knowledge (US-30, US-38)
- [x] C6 Review knowledge (US-36)
- [x] C7 Find knowledge (US-33)
- [x] C8 Keep the wrong people out (US-50)
- [x] P1 Sign in and regain access (US-01), P2 A member leaves (US-03)
- [x] Remaining stories: own chain, or reference to the chain they share
- [x] Check each chain against the rules of the structure
- [x] Note services no chain touches, and managers that do too much
- [x] Feed findings into iteration 3 ([[Architecture/Iterations]])
- [x] List the events the chains publish
- [ ] Review with the project owner
- [ ] Trace chains for public pages, calendar feeds and the member directory before any of them is built
