---
id: SKS-57
title: "Spike: search for karate terms in PostgreSQL"
type: chore
status: todo
priority: medium
labels: [m0, wiki, backend]
---

The acceptance scenario AC-5 depends on spelling variants: "Mae-Geri", "Mae Geri", "maegeri". German text with Japanese terms is not what database search is tuned for.

Question: does PostgreSQL full-text search with a normalization step find all variants in titles, text and tags, with highlighted passages, or is another search needed?

Done when the finding is written on [[Architecture/Backend]] and AC-5 passes on sample data.

- [ ] Sample articles in German with Japanese terms in several spellings
- [ ] Normalization rule for hyphens, spaces, case, long vowels
- [ ] German full-text configuration plus the normalized terms
- [ ] Typing errors: trigram search
- [ ] Highlighted passages in results
- [ ] Decide: sufficient, or what would be needed
