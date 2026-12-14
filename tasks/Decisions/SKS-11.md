---
id: SKS-11
title: Define data protection rules for retention, deletion and minors
type: chore
status: todo
priority: medium
labels: [decision, privacy]
---

The specification requires purpose-bound personal data, limited access, defined deletion and retention periods, and special care for minors and for photos and videos ([[Nonfunctional requirements]]). None of the periods is defined yet.

Done when a data protection page in the wiki states the rules and the implementation tasks reference it.

- [ ] List the personal data the application holds and its purpose
- [ ] Retention of attendance data and of the change history
- [ ] What happens to a person's data when they leave the club, given that historical reports must stay correct (TR-04)
- [ ] Retention of deleted wiki articles and media
- [ ] Rules for photos and videos, especially of minors (with [[SKS-6]])
- [ ] Confirm the applicable law and whether a privacy notice is needed in the application
- [ ] Write the wiki page
- [ ] Rules in a form the RetentionEngine can apply: per kind of data, a period and an action (keep, hide, make anonymous, delete)
- [ ] Should reading person-related reports be recorded
- [ ] How long are guest names kept (threat TH-57)
- [ ] May the administration see when a member last signed in (mockup 13)
