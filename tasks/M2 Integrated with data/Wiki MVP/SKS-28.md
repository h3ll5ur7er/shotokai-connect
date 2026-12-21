---
id: SKS-28
title: Wiki articles with a rich-text editor
type: feature
status: in-progress
priority: medium
labels: [wiki, wiki-mvp, frontend, backend, m2]
---

WK-01: members write articles with a title and practically unlimited rich-text content ([[Wiki module]]).

Done when a member can create, edit and read an article with headings, lists, tables and internal links, and a new article is visible to all members and marked as unreviewed (first half of acceptance scenario AC-6, [[Acceptance scenarios]]).

- [x] Article model: title, content, status, author, timestamps ([[Domain model]])
- [ ] API to create, read, update and list articles
- [ ] Rich-text editor with headings, lists, tables and links to other articles
- [ ] Content is sanitized on the server
- [ ] Article view shows author, creation time, last change and last editor
- [x] Unreviewed content is clearly marked
- [x] All articles that are not deleted are visible to members, whatever their status
- [ ] Logical deletion; deleted articles are hidden from normal readers
- [ ] Editing rights for other people's articles as decided in [[SKS-5]]
- [ ] Readable and editable on a phone
- [ ] Tests
- [ ] Each version records the format of its content

Depends on [[SKS-9]], [[SKS-5]] and [[SKS-17]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-48: ContentEngine cleans content when it is stored. The application escapes everything else when it shows it. A content security policy forbids inline script.
- [ ] TH-60: A save names the version it is based on; a stale save is refused and nothing is lost.

Progress, 21 December 2026: articles are stored and can be read in the application, with their state shown as "Geprüft", "Ungeprüft", "In Prüfung"; the wording waits for [[SKS-5]]. The text is plain with paragraphs. Open: everything about writing, the editor and the format.
