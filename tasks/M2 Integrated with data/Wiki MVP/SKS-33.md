---
id: SKS-33
title: Article versions with diff and restore
type: feature
status: backlog
priority: medium
labels: [wiki, wiki-mvp, frontend, backend, m2]
---

WK-04: every article change is documented with person, date, time and version; earlier versions can be viewed; ideally differences are highlighted and a version can be restored ([[Wiki module]]).

Done when every save creates a version, the version list shows who changed what and when, and an earlier version can be opened. Diff and restore are "ideally" in the specification: agree with the club whether they are part of the Wiki-MVP.

- [ ] Version model: article, number, content, editor, time, approval ([[Domain model]])
- [ ] Every change creates a version
- [ ] Version list per article
- [ ] View an earlier version
- [ ] Highlight text differences between two versions
- [ ] Restore a version as a new version; who may is decided in [[SKS-5]]
- [ ] The approved version is identifiable and never overwritten
- [ ] Tests

Depends on [[SKS-28]].
