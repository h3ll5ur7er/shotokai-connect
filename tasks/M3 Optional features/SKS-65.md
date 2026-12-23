---
id: SKS-65
title: Glossary of karate terms, used by the search
type: feature
status: review
priority: medium
labels: [m3, wiki, training]
---

Idea F-20 on [[Feature ideas]], now with a concrete reason: the language model of the search does not know karate terms. "Fusstritt" does not find a note that only says "Mae-Geri", and "Form" does not find "Kata" ([[SKS-57]]). A glossary that pairs each Japanese term with its German descriptions and spellings closes that gap exactly and predictably.

Done when a search for a German description finds the texts that use the Japanese term, and the other way round.

- [ ] Ask the club: who maintains the glossary (the Technical Commission?), and is there a list to start from
- [x] Glossary entries: term, spellings, German descriptions
- [x] The search widens a search text by the glossary before comparing
- [x] A screen to maintain the glossary
- [ ] Later: show the entry when a term appears in an article (the original idea F-20)

Built on 23 December 2026 (US-42, US-43), described on [[Development]]:

- An entry is a term with other words for it; spellings and German descriptions are not told apart, because the search treats them alike.
- The search widens a search text inside SearchAccess, so the wiki search and the note search both use it. A new entry works at once.
- Everyone reads the glossary under Wiki → Glossar; the Technical Commission and training leaders keep it (`glossary.write`, a working assumption).
- The demo data carry ten entries as a first proposal. On the real stack "Fusstritt" then finds the Mae-Geri and Yoko-Geri notes, and "Formular" finds nothing.

Open:

- [ ] Have the club correct the ten entries and the spellings ("Zuki" or "Tsuki")
- [ ] A way to load a list of terms at once, if the club has one
