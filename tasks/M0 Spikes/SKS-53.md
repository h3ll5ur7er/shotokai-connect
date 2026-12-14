---
id: SKS-53
title: "Spike: sign-in that works for every member"
type: chore
status: todo
priority: high
labels: [m0, security]
---

Signing in is a Complex question ([[Architecture/Cynefin-assessment]]): whether members cope and whether mail arrives cannot be reasoned out. The stress test showed that login must not depend on mail alone (S14, T16) and that one e-mail address may belong to several people (T15).

Question: which sign-in works for all members, including those who share an address, with one mail provider the club can afford?

Done when a login method is recommended to [[SKS-7]] with evidence.

- [ ] Send login and reset mails through a candidate mail provider to the common Swiss and international mailboxes; record what arrives where
- [ ] Sender domain setup needed for delivery
- [ ] Prototype: password plus one-time link, session cookie, revoke a session
- [ ] Model an account that is not one person with one address: shared family address, parent acting for a child
- [ ] Try it with three club members who are not technical
- [ ] Write the finding on [[Architecture/Backend]]
