---
id: SKS-9
title: Evaluate an established wiki component against a custom build
type: chore
status: todo
priority: medium
labels: [decision, wiki, m0]
---

The specification requires this check before the wiki is implemented: does an established wiki component cover the editor, search, media and version functions at lower cost ([[Nonfunctional requirements]]).

The review workflow with the Technical Commission, the "unreviewed" marking and the rule that an approved version survives later edits are specific ([[Wiki module]]). An option only qualifies if it supports them or can be extended to.

Done when the decision and its reasons are in the decision table on [[Architecture]].

- [ ] List the requirements WK-01 to WK-04 as evaluation criteria
- [ ] Option A: custom wiki module in the application, with a rich-text editor library
- [ ] Option B: an existing self-hosted wiki next to the application, with shared login
- [ ] Compare effort, hosting effort, login and role integration, review workflow, search
- [ ] Choose the rich-text editor for option A and the stored content format
- [ ] Record the decision on [[Architecture]] and [[Architecture/Frontend]]

Blocks the `Wiki MVP` epic.
