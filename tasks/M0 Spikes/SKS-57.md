---
id: SKS-57
title: "Spike: search for karate terms in PostgreSQL"
type: chore
status: in-progress
priority: medium
labels: [m0, wiki, backend]
---

The acceptance scenario AC-5 depends on spelling variants: "Mae-Geri", "Mae Geri", "maegeri". German text with Japanese terms is not what database search is tuned for.

Question: does PostgreSQL full-text search with a normalization step find all variants in titles, text and tags, with highlighted passages, or is another search needed?

Done when the finding is written on [[Architecture/Backend]] and AC-5 passes on sample data.

- [x] Sample articles in German with Japanese terms in several spellings
- [x] Normalization rule for hyphens, spaces, case, long vowels
- [ ] German full-text configuration plus the normalized terms
- [ ] Typing errors: trigram search
- [ ] Highlighted passages in results
- [ ] Decide: sufficient, or what would be needed

Finding so far, 21 December 2026, from the skeleton: the project owner chose pgvector, so the search does not use PostgreSQL full-text search but vectors per passage. With vectors built from letter triples, spelling variants and compound words are found reliably, and several words are found wherever they stand in a passage. Two limits: typing errors are found only by luck, and meaning is not understood ("Fusstritt" does not find "Mae-Geri"). Still to decide: whether the club wants search by meaning. That needs a language model for German, either run locally (a few hundred megabytes in the image) or called at a provider (member texts leave the server). Only two functions in `engines/content.py` would change.
