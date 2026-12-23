# Feature ideas

Features that are **not** in the specification but could be handy in an application like this. This is the result of the brainstorm in phase 1 ([[Process and milestones]], [[SKS-45]]).

> [!IMPORTANT]
> Nothing on this page is scope. The ideas are candidates for the club to pick from, and input for the architecture: they show where the product is likely to grow ([[Architecture/Volatilities]]). The extensions the specification itself lists are on [[Extension backlog]].

[TOC]

## How to read the tables

- **Effort** is a rough guess: S is days, M is one to two weeks, L is more.
- **Verdict** is a recommendation: *prepare* means do not build it, but keep the door open in the data model or architecture now, because doing so later is expensive; *M3 candidate* means worth offering to the club; *later* means only on demand; *avoid* means the cost or the risk outweighs the benefit.

## Training

| ID | Idea | Why it is handy | Effort | Verdict |
| --- | --- | --- | --- | --- |
| F-01 | **Personal start page.** My next trainings as leader, my open attendance lists, my visits this half-year, sessions that still need a leader. | One tap from login to the thing a person most likely wants. Makes the phone use case fast. | S | M3 candidate, cheap enough for M2 |
| F-02 | **Works with poor reception.** The attendance screen keeps working without a connection and sends the list when the phone is online again. | Dojos are often in basements or gym halls with bad reception, and attendance is recorded right there. | M | Prepare: decide in [[SKS-55]] |
| F-03 | **Short-notice cancellation notice.** When a training is cancelled on the day, members are told by e-mail or push. | Nobody stands in front of a closed hall. The specification only covers reminders for leaders (BL-03). | M | M3 candidate |
| F-04 | **Training log.** *Picked and built as training notes ([[SKS-64]]).* The leader notes in a line or two what was trained and links wiki articles. | "What did we do last Thursday?" Connects the two modules and gives the wiki a reason to be used. | S | M3 candidate |
| F-05 | **Announce absence or attendance beforehand.** Members can say they come or do not come. | Leaders can prepare; the attendance list is prefilled. Changes the character of the tool, so the club must want it. | M | Later. Prepare: an attendance entry gets a state. |
| F-06 | **Leader availability.** Leaders enter when they are away. | Staffing a half-year gets easier; nobody is asked for dates they cannot do. | S | M3 candidate |
| F-07 | **Fairness overview.** Planned and held trainings per leader for the half-year, next to each other. | Shows whether the load is spread evenly while the plan is still being made. Falls out of the reports almost for free. | S | M3 candidate |
| F-08 | **Other event types.** Seminars, gradings, camps, club events in the same calendar, optionally with registration. | One calendar for the club instead of two. | M | Later. Prepare: session type exists already. |
| F-09 | **Calendar subscription for members.** A personal read-only calendar address with all trainings. | Members see trainings and cancellations in their own calendar. Simpler than the invitations of BL-02 and complements them. | S | M3 candidate |
| F-10 | **Grades and gradings.** Current kyu or dan grade per member, date of the last grading, trainings since then. | Karate-specific and often asked: "how often have I trained since my last grading?" | M | Later. Personal data, needs [[SKS-11]]. |
| F-11 | **Guest follow-up.** A guest who came several times is flagged; a guest who joins is linked to their earlier visits. | Trial trainings are how the club grows. Without linking, a new member's first visits are lost in free text. | S | Prepare: keep guest entries linkable to a person |
| F-12 | **Move an attendance list to another session.** | Recording on the wrong day will happen. Fixing it should not mean typing the list again. | S | M2, part of [[SKS-24]] |
| F-13 | **Export for compensation or subsidies.** Trainings led per person as a list for the treasurer; attendance lists in the form youth sport subsidies need. | The count of trainings led probably exists for exactly this. Youth subsidies only matter with BL-06. | S | With BL-05 and BL-06 |
| F-14 | **Bulk changes.** Cancel or relocate all sessions in a date range or at one location. | A hall is closed for renovation, a school blocks the gym for a week. | S | M2 candidate, see stressors in [[Architecture/Residuality-analysis]] |

## Wiki

| ID | Idea | Why it is handy | Effort | Verdict |
| --- | --- | --- | --- | --- |
| F-20 | **Term glossary.** Japanese terms with spelling variants, meaning and pronunciation, linked automatically from articles. | The Mae-Geri problem of the specification, solved at the root: one term, many spellings. | M | Partly built ([[SKS-65]]): terms with other words for them, used by the search. Meaning, pronunciation and links from articles are still M3 candidates. |
| F-21 | **Article templates.** Technique, kata, seminar notes, training idea. | Lowers the barrier to start writing and makes articles comparable without unifying their content. | S | M3 candidate |
| F-22 | **Private draft.** An author can work on an article before anyone sees it. | The specification makes new articles visible at once. Some people will not start writing in public. | S | Ask the club ([[SKS-5]]) |
| F-23 | **Follow and digest.** Follow a tag or an article; a weekly mail with what is new. | A wiki nobody is reminded of dies quietly. Overlaps with BL-09 (review notifications). | M | M3 candidate |
| F-24 | **Syllabus pages.** Grading programme per grade with links to the articles and videos that explain each item. | Gives the wiki a structure members already think in. | M | Later; can be done as normal articles first |
| F-25 | **Print and PDF.** A clean print view of an article. | Handouts for seminars and for members who prefer paper. | S | M3 candidate |
| F-26 | **Moderation tools.** Lock an article, hide a single version, with a reason. | Needed the first time something inappropriate or unlawful is posted. The specification has no answer for that case. | S | M2 candidate, see [[Architecture/Residuality-analysis]] |
| F-27 | **Seminar notes linked to an event.** | Knowledge from seminars is what gets lost fastest. Needs F-08. | S | Later |

## Platform

| ID | Idea | Why it is handy | Effort | Verdict |
| --- | --- | --- | --- | --- |
| F-30 | **Installable app.** The web application can be added to the home screen and opens like an app. | No app store, yet one tap away on the phone. Prerequisite for push notices and for F-02. | S | M2 candidate |
| F-31 | **Own profile and notification settings.** Members maintain their e-mail address and choose which messages they get. | Fewer requests to the administration; notifications without an off switch get ignored or resented. | S | With the first notification feature |
| F-32 | **Photo and video consent per member.** A flag the uploader can check; for minors set by a parent or the administration. | The specification demands special care for minors and media but offers no mechanism. | S | Prepare: decide with [[SKS-6]] and [[SKS-11]] |
| F-33 | **Data export and deletion for a person.** Everything stored about one member in one file; deletion on request. | Data protection law gives members these rights. Doing it by hand in the database is slow and error-prone. | M | M2 for the mechanism, see [[SKS-11]] |
| F-34 | **Bulk import.** Members from a spreadsheet; past attendance from the Google Forms export. | The first day with an empty application decides whether people switch. Covers the migration question of [[SKS-7]]. | S | M2 candidate |
| F-35 | **Feedback button.** A short message to the administration from any screen. | Cheapest way to learn what does not work in the first weeks. | S | M2 candidate |
| F-36 | **Further languages.** French or English next to German. | Only if the club has members who need it. | M | Later. Prepare: texts live in translation files. |
| F-37 | **Operator status page.** Last backup, disk usage, failed mails, version. | The volunteer who runs the server sees problems before the members do. | S | M2 candidate, part of [[SKS-18]] |

## Considered and not recommended

| Idea | Why not |
| --- | --- |
| Health notes or emergency contacts per member | Sensitive personal data with a high duty of care; the benefit does not justify holding it in a self-hosted club tool. |
| Chat or forum | The club already has channels for that; it would compete with the wiki for attention and need moderation. |
| Membership fees and payments | This is what ClubDesk is for. Duplicating it creates the double maintenance the project wants to remove. |
| Several clubs in one installation | One installation per club is simpler and safer; the Compose setup makes a second installation cheap. |
| Points, badges, rankings for attendance | Public rankings of attendance conflict with the purpose limitation of the data and with the calm design guideline. |

## What the brainstorm tells the architecture

Patterns across the ideas, taken up on [[Architecture/Volatilities]]:

- **Notifications keep coming back** (F-03, F-23, F-31, and BL-02, BL-03, BL-09 of the specification). Who is told what, when, and through which channel will change often.
- **The calendar will hold more than adult trainings** (F-08, BL-06).
- **Attendance may be captured in more ways** than the leader ticking names (F-02, F-05, F-11, F-12).
- **The person record grows** (F-10, F-32, F-33) and so does the weight of data protection.
- **Reports get new consumers and formats** (F-07, F-13, BL-05).
- **The two modules will link to each other** (F-04, F-27), although they are delivered separately.
