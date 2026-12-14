---
id: SKS-56
title: "Spike: rich-text content from editor to stored, cleaned and compared versions"
type: chore
status: todo
priority: medium
labels: [m0, wiki]
---

The content pipeline is Complicated ([[Architecture/Cynefin-assessment]]): good libraries exist, and a mistake is a security hole. Works together with the build-or-reuse check [[SKS-9]].

Question: which editor and which stored format carry headings, lists, tables, internal links and embedded media, can be cleaned safely on the server, and can be compared between versions?

Done when editor and format are recommended to [[SKS-9]] and written on [[Architecture/Frontend]].

- [ ] Two editor candidates in a bare Angular page
- [ ] Stored format: cleaned HTML or a structured document; record the format per version
- [ ] Server-side cleaning; try known attack strings
- [ ] Internal links that survive a renamed article
- [ ] Compare two versions and show the difference
- [ ] Editing on a phone
- [ ] Write the finding
- [ ] A working copy while writing that is not a version: in the browser only, or on the server
- [ ] The comparison shows new media and changed tables, not only changed words
