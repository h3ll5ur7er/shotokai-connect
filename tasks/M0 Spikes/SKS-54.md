---
id: SKS-54
title: "Spike: permissions as data with object rules, field visibility and scopes"
type: chore
status: todo
priority: high
labels: [m0, security, backend]
---

Security is the hub of the architecture and its policy is the most volatile part ([[Architecture/Volatilities]], V-01). The permission matrix is not settled and will change again.

Question: can the whole matrix of [[Roles and permissions]], including its open variants, be expressed as data that one component evaluates, so that a change of the club's mind is an edit, not a code change?

Done when both variants of each open decision in [[SKS-2]], [[SKS-4]] and [[SKS-5]] can be switched by changing data, and the finding is written on [[Architecture/Backend]].

- [ ] Policy model: role, action, object rule, visible fields, optional scope
- [ ] Express the matrix of the specification
- [ ] Express the variants: leader names hidden or shown; self-assignment or not; reports for all or for the committee; editing other people's articles or not
- [ ] Object rules: leads this session; wrote this article; approver is not the editor
- [ ] Field visibility: a session with and without leader names
- [ ] A test that walks all endpoints and fails for one without a declared permission
- [ ] Decide: own small model or a library
