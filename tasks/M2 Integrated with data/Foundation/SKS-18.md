---
id: SKS-18
title: Set up backups and a tested restore procedure
type: feature
status: todo
priority: medium
labels: [infra, m2]
---

The specification requires adequate data backup and recoverability ([[Nonfunctional requirements]]). Approach on [[Architecture/Deployment]]; frequency, retention and target come from [[SKS-7]].

Done when a restore from a backup onto a clean host has been carried out and the procedure is in the wiki.

- [ ] `backup` service: scheduled database dump and copy of the media volume
- [ ] Encryption and off-site copy
- [ ] Retention: delete old backups
- [ ] Alert or visible status when a backup fails
- [ ] Restore procedure, written and tested once
- [ ] Wiki page for operations
- [ ] Database dump before every migration
- [ ] Operator status page: last backup, disk usage, failed mails
- [ ] Runbook for handing over operation (US-53)

Depends on [[SKS-15]]. Must be in place before go-live ([[SKS-27]]).

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-27: Media on their own volume with a quota. The operator page shows disk usage. Backups and a tried restore.
- [ ] TH-70: Encrypted, stored away from the server, restored once as a test.
