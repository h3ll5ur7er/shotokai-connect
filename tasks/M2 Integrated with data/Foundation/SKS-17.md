---
id: SKS-17
title: Implement people, roles and server-side authorization
type: feature
status: in-progress
priority: high
labels: [backend, frontend, security, m2]
---

Member master data and the permission model of [[Roles and permissions]]. Roles are combinable. Permissions are enforced on the server, not only by hiding buttons.

Done when the administration can manage people and roles, every endpoint declares its required permission, and acceptance scenario AC-8 passes as an automated test ([[Acceptance scenarios]]).

- [ ] Person: name, membership status, optional ClubDesk reference ([[Domain model]])
- [x] Roles: member, training leader, assistant leader, committee, Technical Commission, administration
- [x] One place that maps roles to permissions
- [x] Permission check per endpoint; a test that fails for an endpoint without one
- [ ] Former members: deactivate instead of delete; they stay in historical reports (TR-04)
- [ ] Administration screens: list, create, edit, deactivate people; assign roles
- [ ] Frontend: hide actions the user may not perform; route guards
- [x] Tests per role for the permission matrix
- [ ] Policy as data in the Security utility: role, action, object rule, visible fields, optional scope ([[SKS-54]])
- [ ] Disable an account at once; the roster for recording attendance shows names only
- [ ] Link a guest's entries to a person; merge duplicate people
- [ ] An administrator can be created from the server's command line
- [ ] Security keeps accounts, sessions, role assignments and the policy; it is asked twice per operation and answers with yes or no, a restriction and the visible fields

Depends on [[SKS-16]]. The final matrix depends on [[SKS-2]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-03: The client is never trusted. Every rule is applied again in the backend.
- [x] TH-11: Every manager operation declares its permission. A test walks all endpoints and fails for one without. Refuse by default.
- [ ] TH-15: Account state and roles are read on every request. Deactivation and role changes end the sessions.
- [ ] TH-17: Two questions on every operation: the action, then this object. A test per object rule.
- [ ] TH-18: Policy changes are for the administration only, are audited, and a test guards the shipped defaults.
- [ ] TH-19: Security names the visible fields; managers return nothing else. Tests per role on the answers.
- [ ] TH-20: Role changes are audited and visible in a list of accounts with their roles.
- [ ] TH-66: Refusals of changing actions are recorded in their own unit of work, and repeated ones are counted, not listed.
- [ ] TH-67: A list of accounts with roles and last sign-in for regular review. Later the member directory deactivates by itself.
- [ ] TH-72: Access to the host is full trust and kept to few people. Use of the command is audited.

Progress, 21 December 2026: roles, the policy in one place (`utilities/security.py`) and the route walk exist in the skeleton. The policy is a table in code, not yet data the administration can change. Callers come from the demo sign-in until [[SKS-16]].
