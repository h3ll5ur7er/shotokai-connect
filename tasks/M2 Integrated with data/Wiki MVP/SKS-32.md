---
id: SKS-32
title: Review workflow with the Technical Commission
type: feature
status: backlog
priority: medium
labels: [wiki, wiki-mvp, frontend, backend, m2]
---

WK-03: the states new, in review, published, in revision and deleted; the author submits, the Technical Commission approves or suggests corrections with a reason ([[Wiki module]]). Only gross technical errors are corrected; personal views, training approaches and style are left alone.

Done when acceptance scenarios AC-6 and AC-7 pass: the TK can approve a new article, and a change to an approved article creates a new version that needs review without overwriting the approved one ([[Acceptance scenarios]]).

- [ ] Status model and allowed transitions, enforced on the server
- [ ] Author submits an article for review
- [ ] Review queue for the TK
- [ ] Approve; the decision is logged with person and time (WK-04)
- [ ] Suggest corrections with a reason; the author sees it
- [ ] Editing a published article puts it in revision; the approved version stays readable and marked as reviewed
- [ ] Only the TK role can approve
- [ ] A hint in the review screen stating the quality principle
- [ ] Tests for every transition and role
- [ ] Lock an article and hide a version, with reason and log (US-41)
- [ ] Rule on approving one's own version, as decided in [[SKS-5]]
- [ ] The queue shows how long each version has been waiting

Depends on [[SKS-28]], [[SKS-33]] and [[SKS-5]]. Review notifications are part of BL-09 ([[SKS-40]]).

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-62: The uploader confirms the right to use it. An article can be locked, a version hidden, a file withdrawn.
- [ ] TH-63: The role is checked, and the object rule that the approver is not the editor, if the club decides so.
- [ ] TH-64: A decision names the exact version. Versions never change.
