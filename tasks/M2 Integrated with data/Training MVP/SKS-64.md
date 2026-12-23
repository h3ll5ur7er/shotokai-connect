---
id: SKS-64
title: Training notes with search for when something was last trained
type: feature
status: review
priority: medium
labels: [training, frontend, backend, m2]
---

Asked for informally by the club; idea F-04 on [[Feature ideas]]. Before a training the leader notes what the focus will be; afterwards the notes answer "when was the last time someone did X?" (US-25 and US-26 on [[User-stories/Training-stories]]).

Done when the club has tried it and the open points below are settled.

- [x] A note per session, written and changed by those who may lead; read by everyone who sees the calendar
- [x] Shown on the session, in the calendar list and on the start page
- [x] Notes are indexed in the search index, next to the wiki articles
- [x] Search page: the trainings whose note holds the term, latest first, with the passage
- [x] Spelling variants find the same
- [x] Changes are recorded in the audit log
- [x] In the demo build, with fictitious notes
- [x] Tests in every layer, including on PostgreSQL
- [ ] Confirm with the club: who may write, and one text or two (plan and review) ([[SKS-3]])
- [x] Decide whether the search should understand meaning ([[SKS-57]])
- [ ] Protect against two people overwriting each other's note
- [ ] Links from a note to wiki articles

Built on 21 December 2026. The search compares spelling, as in the wiki: "Heian Shodan" finds "heian-shodan", but "Tritt" does not find "Mae-Geri".

22 December 2026: the note search now also finds by meaning. It answers "zu zweit üben" with the kumite trainings, but not "Fusstritt" with a note that says "Mae-Geri": the model does not know karate terms ([[SKS-65]]).

23 December 2026: with the glossary ([[SKS-65]]) the note search answers "Fusstritt" with the trainings that say "Mae-Geri" or "Yoko-Geri".
