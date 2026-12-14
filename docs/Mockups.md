# Mockups

GUI mockups of the core use cases, drawn before any code to find blind spots in the architecture and the design. Step 7 of phase 1 ([[Process and milestones]], [[SKS-10]]).

> [!NOTE]
> These are drawings, not software. Names, dates, times, places and numbers are fictitious. The user interface is German ([[Glossary]]). The clickable version with mock data follows in M1 ([[SKS-59]], [[SKS-60]]).

[TOC]

## How they are made

The mockups are SVG files in `docs/Mockups/`, drawn by a script: [[tools/mockups/generate.py]]. To change a mockup, change the script and run it again. A second script, [[tools/mockups/lint.py]], measures every label with the real font and flags text that overflows its box or collides with a neighbour.

Design guideline of the specification: calm, clear, usable on a phone. What the drawings fix so far:

- One accent colour. Everything else is ink on warm white.
- The four session states each have their own shape, not only their own colour: a ring for open, a filled dot for staffed, a tick for held, a cross for cancelled. A dashed ring marks optional dates in the holidays.
- "Geprüft" and "Ungeprüft" are labels on the article, worded without alarm.
- Phone first for everything a member or leader does. Desktop for planning, writing, reviewing and administration.

## Phone

### 01 Anmelden

![Anmelden](Mockups/01-anmelden.svg)

US-01, chain P1. A password, and a link by e-mail as the second way in. No self-registration.

### 02 Start

![Start](Mockups/02-start.svg)

US-18, US-23, US-14, US-22. The start view of a training leader: today's training with the one button that matters, my next sessions, sessions without a leader, my own numbers. This is feature idea F-01; drawing it showed how much it shortens the way to recording attendance.

### 03 Kalender, Liste

![Kalender als Liste](Mockups/03-kalender-liste.svg)

US-12, chain C7 pattern. All four states in one list. Leader names are shown here as a leader sees them; what a member sees is open ([[SKS-2]]).

### 04 Training

![Training](Mockups/04-training.svg)

US-13, US-14, US-16, US-17, US-24, chain C2. An open session: take it, assign someone, move, cancel, and the history below.

### 05 Anwesenheit erfassen

![Anwesenheit erfassen](Mockups/05-anwesenheit.svg)

US-18, US-19, chain C3. Shown without a connection: entries wait and the screen says so. Who led is kept apart from who attended. Guests are typed in.

### 06 Auswertung

![Auswertung](Mockups/06-auswertung.svg)

US-21, US-22, chain C4. Quarter, half-year, year or free period. Visits and trainings led per person; a person who left still appears.

### 09 Wiki, Suche

![Suche im Wiki](Mockups/09-wiki-suche.svg)

US-33, chain C7. One term, several spellings, matching tags above matching passages.

### 10 Wiki, Artikel

![Artikel](Mockups/10-wiki-artikel.svg)

US-34, US-38. An approved article with a newer version waiting for review.

## Desktop

### 07 Kalender, Monat

![Kalender als Monat](Mockups/07-kalender-monat.svg)

US-12, US-13, chain C2. The committee's view for staffing a half-year. The column "geplant" and the mark "abwesend" are feature ideas F-07 and F-06, drawn to see whether the club wants them.

### 08 Halbjahr planen

![Halbjahr planen](Mockups/08-halbjahr-planen.svg)

US-10, chain C1. The preview before anything is stored: what is created, what is left out and why.

### 11 Wiki, Artikel bearbeiten

![Artikel bearbeiten](Mockups/11-wiki-editor.svg)

US-30, US-31, US-32, US-38, chain C5. Editor, tags with a hint for an existing spelling, the confirmation for media, and the two actions "Speichern" and "Zur Prüfung einreichen".

### 12 Wiki, Prüfung

![Prüfung](Mockups/12-wiki-pruefung.svg)

US-35 to US-37, chain C6. The queue with waiting times, the comparison with the approved version, the principle of the review, and the decision on exactly one version.

### 13 Personen und Rollen

![Personen und Rollen](Mockups/13-personen-rollen.svg)

US-02, US-03, chain P2. Combined roles, a member who left, and the last sign-in, which makes forgotten accounts visible (threat TH-67).

## Check against stories and chains

For each screen: does a service deliver every piece of data on it, and may this role see it?

| Screen | Data on it | Delivered by | Finding |
| --- | --- | --- | --- |
| 02 Start | Today's session, my sessions, open sessions, my numbers | TrainingManager and AttendanceManager | Three requests to two managers before the first screen is complete. See blind spot 1. |
| 03 Kalender | Sessions, state, leader names, number present | TrainingManager through TrainingAccess | The number present is attendance data on a list of the other manager. Both use the same access service, so no rule is broken. |
| 04 Training | Session, leaders, history | TrainingManager, Audit | Covered by chain C2. The reason of a cancellation is shown to all members; the person typing it must know. |
| 05 Anwesenheit | Roster, planned leaders, people who can lead, entries so far | AttendanceManager | The recording sheet needs more than names: who can lead. See blind spot 3. |
| 06 Auswertung | Counts, names, former members | AttendanceManager, CountingEngine | Covered by chain C4. The drill-down has no screen yet. |
| 07 Monat | As 03, plus planned trainings per leader, absence | TrainingManager | "Geplant" is a count over assignments and needs no engine. "Abwesend" has no data behind it: feature idea F-06. |
| 08 Halbjahr | Sessions to create, dates left out with reason, optional dates, per month | TrainingManager, SchedulingEngine | Covered by chain C1. The engine must return the reasons, not only the dates. |
| 09 Suche | Tags with counts, spelling variants found, passages, state | KnowledgeManager, SearchAccess, ContentEngine | Covered by chain C7. |
| 10 Artikel | Approved version, notice of a newer one, author and editor, media | KnowledgeManager, ArticleAccess, MediaAccess | Which version a reader gets first is not decided. See blind spot 5. |
| 11 Editor | Content, tags, upload limits, base version, time of the last automatic save | KnowledgeManager | Saving automatically has no place in the architecture. See blind spot 2. |
| 12 Prüfung | Queue with waiting time, comparison including media | KnowledgeManager, ContentEngine | Comparing must cover media and structure, not only text. See blind spot 6. |
| 13 Personen | Persons, state, roles, last sign-in | MembershipManager, MemberAccess, Security | Last sign-in is personal data about use. See blind spot 7. |

## Blind spots found

What drawing the screens showed that stories, architecture and threat analysis had missed. They are the first input for iteration 4 ([[Architecture/Iterations]]).

| No. | Blind spot | Seen on | Consequence |
| :-: | --- | --- | --- |
| 1 | **The start view is put together from two managers.** With the rule "one action, one manager", the first screen needs several requests, on a phone, possibly with bad reception. | 02 | Accept and keep the start sheet on the phone like the recording sheet, or allow one reading operation that only gathers. To decide in M1 ([[SKS-59]]). |
| 2 | **Saving automatically while writing is not a version.** Every stored change is a version (WK-04). An editor that saves by itself would fill the history; one that does not loses text when the phone sleeps. | 11 | A working copy is needed. Proposal: keep it in the browser only, under the same rules as the phone's storage, so that the backend gets no new concept. To try in [[SKS-56]]. |
| 3 | **The recording sheet needs to know who can lead,** to name a co-leader without a connection. | 05 | The sheet carries names, IDs and a flag. Slightly more data on the phone (threat TH-56). Into [[SKS-24]]. |
| 4 | **Nothing on the start view says that entries are still waiting to be sent.** A leader who closes the application after training would not notice. | 02, 05 | A lasting notice wherever the leader looks first. Into [[SKS-59]] and [[SKS-24]]. |
| 5 | **Which version does a reader see first?** The mockup shows the approved one with a notice of the newer one. The specification says both that the approved version stays and that everything is visible whatever its state. | 10 | Decision of the club ([[SKS-5]]). |
| 6 | **A comparison of versions must show a new video or a changed table,** not only changed words. | 12 | Raises the bar for the content spike ([[SKS-56]]). |
| 7 | **Showing the last sign-in makes forgotten accounts visible, and records how often someone uses the application.** | 13 | Only for the administration, and part of the data protection rules ([[SKS-11]]). |
| 8 | **The names of the article states do not fit what members see.** "Veröffentlicht" suggests that other articles are not visible, yet all are. The mockups say "Geprüft" and "Ungeprüft". | 09, 10, 12 | Wording to agree with the club ([[SKS-5]]); then into [[Glossary]]. |
| 9 | **With accounts that act for several persons, every screen needs to show as whom one is acting.** Not drawn. | 02 | Waits for [[SKS-7]] and [[SKS-53]]. |
| 10 | **A cancellation reason is public inside the club.** | 03, 04 | A hint at the field; a length limit like the guest name. Into [[SKS-23]]. |

## Not drawn yet

- What a member without a leading role sees: calendar without leader names, start view without "du leitest"
- The sessions behind a number in the report
- Version list and an old version of an article
- Moving a session, and moving an attendance list to another session
- Linking a guest's entries to a person
- A refused save because someone else was faster
- Settings: slots, locations, holidays, breaks
- Empty states on the first day, and error messages
- Phone versions of the desktop screens, where a reviewer or the committee would want them

They are drawn when the first set has been reviewed, or directly in the clickable mock.
