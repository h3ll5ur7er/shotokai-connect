---
id: SKS-29
title: Media upload, embedding and external links
type: feature
status: backlog
priority: medium
labels: [wiki, wiki-mvp, frontend, backend, m2]
---

WK-01: images, graphics and videos can be embedded or uploaded, and external media can be linked ([[Wiki module]]). The nonfunctional requirements ask for file type and size limits, permissions and a suitable storage strategy ([[Nonfunctional requirements]]).

Done when an author can add an image and a video to an article within the limits of the media policy, and media are only delivered to signed-in members.

- [ ] Medium model: file or URL, type, assignment to an article, rights, metadata ([[Domain model]])
- [ ] Upload with file type and size limits enforced on the server
- [ ] Storage as decided in [[SKS-6]]; proposal on [[Architecture/Backend]]
- [ ] Delivery through the API with a permission check
- [ ] Embed images and videos in the editor
- [ ] Link and embed external media
- [ ] Uploader confirms usage rights and consent, as defined in [[SKS-6]]
- [ ] Media are included in the backup ([[SKS-18]])
- [ ] Tests, including rejected file types and sizes
- [ ] Total quota; a file can be withdrawn

Depends on [[SKS-28]] and [[SKS-6]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-28: Types are checked by content against a short allow list; images are re-encoded. Files are delivered so that a browser never executes them, apart from the application's own pages.
- [ ] TH-29: Delivery only through the API with a session. Unguessable IDs. No public addresses.
- [ ] TH-30: Limit per file, total quota, limit per person and day.
- [ ] TH-31: Metadata is removed on upload.
- [ ] TH-32: Files are stored under generated names; the name given by the client is never used on disk.
- [ ] TH-61: Outside media load only from an allow list, or after a click.
