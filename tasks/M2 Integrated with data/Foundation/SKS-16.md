---
id: SKS-16
title: Implement personal login and sessions
type: feature
status: todo
priority: high
labels: [backend, frontend, security, m2]
---

The specification requires a personal login and encrypted transport ([[Nonfunctional requirements]]). The method is decided in [[SKS-7]]; the proposal is on [[Architecture/Backend]].

Done when a member can sign in and out on a phone and a desktop, and every API endpoint except login and health rejects requests without a valid session.

- [ ] Login and logout in the backend
- [ ] Session in a secure, HTTP-only cookie; protection against cross-site request forgery
- [ ] Account activation or invitation flow
- [ ] Reset or re-send flow by e-mail; SMTP configuration
- [ ] Rate limiting on login
- [ ] Login screen, session handling and redirect in the frontend
- [ ] Tests, including rejected access without a session
- [ ] A password is always available; login never depends on mail delivery alone
- [ ] Revoke the sessions of a person at once
- [ ] Outcome of the spike [[SKS-53]] applied

Depends on [[SKS-13]], [[SKS-14]] and [[SKS-7]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-01: Personal accounts only. Let every authorized person on site record, so that sharing a login has no point. Sessions can be listed and ended.
- [ ] TH-04: Random server-side sessions in a cookie that scripts cannot read, sent over HTTPS only, renewed at sign-in, with expiry and revocation.
- [ ] TH-05: Same-site cookies plus a check that the request comes from the application. Reading requests never change anything.
- [ ] TH-12: One fixed address. Mails never ask for a password and link only to that address.
- [ ] TH-13: Slow password hashing, limits per account and address, a minimum length, a check against known leaked passwords.
- [ ] TH-14: Tokens are long, random, single-use, short-lived and stored only as a hash.
- [ ] TH-40: The sender domain is protected (SPF, DKIM, DMARC).
- [ ] TH-41: Mails carry no personal data of other people. Links are single-use and short-lived.
- [ ] TH-42: A password always works. Failed deliveries are recorded and shown. The provider can be replaced.
- [ ] TH-43: Mail goes only to addresses of existing accounts. The answer is always the same. Requests are limited.
