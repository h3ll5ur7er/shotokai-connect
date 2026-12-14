---
id: SKS-55
title: "Spike: recording attendance with poor reception"
type: chore
status: todo
priority: high
labels: [m0, frontend, training]
---

Recording attendance is the tightest knot of the system and decides whether it is used ([[Architecture/Residuality-analysis]], stressors S4, S21, T12, T18). Whether it works in the club's halls has to be tried there.

Question: can a leader record attendance in the hall on their own phone, with no or bad reception, without losing or doubling entries?

Done when the approach is chosen and written on [[Architecture/Frontend]], and the reception in each hall is known.

- [ ] Measure reception and Wi-Fi in each training hall
- [ ] Prototype: installable web application, cached member list, queued entries with client-given IDs
- [ ] Two phones record the same session, one offline; check the merged result
- [ ] Behaviour on the common phones and browsers of the leaders
- [ ] What the leader sees while entries are waiting to be sent
- [ ] Decide whether per-entry commands or a versioned list merges better
- [ ] Write the finding
