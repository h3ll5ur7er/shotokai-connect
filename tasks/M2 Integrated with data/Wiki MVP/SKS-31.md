---
id: SKS-31
title: Full-text search with tag and status filters
type: feature
status: in-progress
priority: medium
labels: [wiki, wiki-mvp, frontend, backend, m2]
---

WK-02: full-text search over title, text and tags, with results that can be filtered by tag and status ([[Wiki module]]). Approach on [[Architecture/Backend]].

Done when acceptance scenario AC-5 passes: a member searching for "Mae-Geri" finds matching tags as well as text passages in several articles ([[Acceptance scenarios]]).

- [x] Search index over title, text and tags
- [x] The same normalization as the tags ([[SKS-30]]), so that spelling variants match
- [ ] Results show matching tags and text passages with the hit highlighted
- [ ] Filters by tag and status
- [x] Deleted articles are excluded for normal readers
- [ ] Search field reachable from every wiki page
- [ ] Filter behaviour consistent with the calendar and reports
- [ ] Tests

Depends on [[SKS-28]] and [[SKS-30]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-49: The restriction is given to the access service, not applied afterwards. Tests for each kind of hidden object.
- [ ] TH-65: Limits on term length, time and result size; paging.

Progress, 21 December 2026: search is built on pgvector. Articles are cut into passages, each stored as a vector; a search returns per article the passage that matches best. "Mae-Geri", "Mae Geri" and "maegeri" find the same (AC-5, tested on PostgreSQL). The vectors compare spelling, not meaning ([[SKS-57]]). Open: highlighting the hit, filters, paging.

22 December 2026: the search also compares by meaning with a language model, merged with the search by spelling. All of it sits behind SearchAccess; managers pass text ([[SKS-57]]).
