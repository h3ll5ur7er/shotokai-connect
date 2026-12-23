---
id: SKS-57
title: "Spike: search for karate terms in PostgreSQL"
type: chore
status: review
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
- [x] Decide: sufficient, or what would be needed

Finding so far, 21 December 2026, from the skeleton: the project owner chose pgvector, so the search does not use PostgreSQL full-text search but vectors per passage. With vectors built from letter triples, spelling variants and compound words are found reliably, and several words are found wherever they stand in a passage. Two limits: typing errors are found only by luck, and meaning is not understood ("Fusstritt" does not find "Mae-Geri"). Still to decide: whether the club wants search by meaning. That needs a language model for German, either run locally (a few hundred megabytes in the image) or called at a provider (member texts leave the server). Only two functions in `engines/content.py` would change.

Finding, 22 December 2026: the project owner chose BAAI/bge-m3, run locally. The search now compares by spelling and by meaning and merges the two rankings ([[Development]]).

What was measured with the real model on the demo texts (17 passages, 20 searches):

- Paraphrases in ordinary German are found: "Abstand zum Gegner", "zu zweit üben", "Muskeln lockern", "Prüfungsvorbereitung".
- Karate terms are not understood: "Fusstritt" does not find a note that only says "Mae-Geri". A glossary is the answer to that, not a model ([[SKS-65]]).
- Texts on another subject scored up to 0.50, real paraphrases from about 0.55. The threshold is 0.55.
- Served by Ollama: about 1.4 GB of memory in use, 30 to 50 ms per search. Served by text-embeddings-inference the same model held 10 to 15 GB, so that server was dropped.
- Spelling variants and typing errors stay with the search by spelling; typing errors are still found only by luck.

Open:

- [ ] Set the threshold again on real notes and articles of the club, with about 30 real questions
- [ ] Compare one or two other models on the same questions; the candidates were not tried
- [ ] Highlight the matching words in a passage

23 December 2026: the gap with karate terms is closed by a glossary, not by the model ([[SKS-65]]).
