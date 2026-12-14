---
id: SKS-58
title: "Spike: one-command hosting and a restore by a second person"
type: chore
status: todo
priority: medium
labels: [m0, infra]
---

The hosting goal is that anyone with a host that runs Docker can operate the application ([[Architecture/Deployment]]). Whether someone else can run it is a Complex question ([[Architecture/Cynefin-assessment]]); the stress test showed that the system must outlive its operator (S12, T3).

Question: can a second person, with the written steps only, bring up a hello-world version over HTTPS and restore it from a backup onto another host?

Done when a second person has done both without help and the gaps in the steps are fixed.

- [ ] Compose file with proxy, a placeholder backend, PostgreSQL and a backup job
- [ ] Automatic TLS certificate on a real domain
- [ ] Media on their own volume with a quota
- [ ] Backup encrypted to off-site storage; dump before migration
- [ ] Written steps for install, update and restore
- [ ] A second person installs and restores from the steps alone
- [ ] Candidate hosts in Switzerland or the EU with cost per month, for [[SKS-7]]
- [ ] Accounts for host, domain and mail belong to the club, use a second factor, and two people have access (TH-71)
