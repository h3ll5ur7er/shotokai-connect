# Residuality analysis

The architecture is challenged with stressors and its quality is quantified, following Barry O'Reilly's residuality theory ([[Process and milestones]], [[SKS-48]]). This page holds the stressors, what each did to the architecture, and the measurement.

[TOC]

## The method in short

- We cannot predict what will happen to a system in a club run by volunteers. So we do not rank risks by probability. We collect **stressors**: any fact or event in the environment that the design has not accounted for, likely or absurd.
- For each stressor we ask what is left of the architecture when it hits. What is left is a **residue**. We change the design so that the residue is something the club can live with.
- Many different stressors push the system into the same few states (**attractors**). A design that survives the stressors we thought of therefore tends to survive others we did not think of. That is the claim to test.
- The test: take a **new set of stressors that played no part in the design**, and count how many the naive architecture survives (X) and how many the reworked one survives (Y). With S stressors in the set, the **residual index** is Ri = (Y − X) / S. Above zero, the rework made the architecture better at surviving the unforeseen; at or below zero, it did not.

References: Barry O'Reilly, *Residues: Time, Change, and Uncertainty in Software Architecture*; "An Introduction to Residuality Theory" ([paper](https://www.sciencedirect.com/science/article/pii/S1877050920305585)); the formula as given in [these book notes](https://danlebrero.com/2025/08/20/residues-time-uncertainty-change-software-architecture-summary/). A second form, (Y − X) / (Y + X), also circulates; this page uses the first.

## What was compared

| | Architecture | Described on |
| --- | --- | --- |
| Iteration 0, naive | Backend modules `core`, `people`, `training`, `wiki` along the two modules of the specification; each module with its endpoints, logic and tables; permissions mapped in one place and checked per endpoint; an audit table; Compose with proxy, database and an encrypted off-site backup | [[Architecture/Iterations]] |
| Iteration 1 | Services by volatility: three managers, three engines, five access services, Security and Audit | [[Architecture/Iterations]] |
| Iteration 2, current | Iteration 1 plus the residues of the design stressors below | [[Architecture/Services]] |

## Design stressors

28 stressors, applied to iteration 1. **Result** says what happened to iteration 1: *holds* (it already had an answer), *bends* (it had the right place but lacked a mechanism), *breaks* (no place for it, or data or function is lost). **Residue** is what iteration 2 took from it.

| ID | Stressor | Result | Residue in iteration 2 |
| --- | --- | --- | --- |
| S1 | The club settles the permission matrix differently from the draft, and changes it again after a season; leader names become hidden, later visible. | Bends | The policy is data in Security and also decides which fields a person sees. |
| S2 | ClubDesk becomes the master of member data, or the club replaces ClubDesk with another tool. | Bends | DirectoryAccess for the outside directory; a person carries a generic outside reference; MembershipManager reconciles. |
| S3 | A member demands that all their data be deleted; a parent withdraws consent for photos of a child. | Breaks | RetentionEngine; an erase sequence in MembershipManager; MediaAccess can withdraw a file; a consent mark on the person. |
| S4 | The dojo has no mobile reception. Attendance cannot be saved where it is taken. | Breaks | Attendance changes are repeatable commands with client-given IDs; the web application caches the member list and queues entries. |
| S5 | Leaders do not record attendance. They forget, or keep using the old form. | Breaks | "Held" and "attendance recorded" are separate facts; missing lists are visible; an import path exists; NotificationManager is the place for reminders. |
| S6 | A leader falls ill at five o'clock; the school closes the gym for a week at short notice. | Breaks | Managers publish events; NotificationManager and MessageAccess tell people; sessions can be cancelled in bulk by date range or location. |
| S7 | Mid half-year the training day or the hall changes for good. | Bends | Sessions own their time and place; slots have a validity period; SchedulingEngine can re-plan from a date and report the difference. |
| S8 | The youth section joins: other leaders, parents, other visibility rules, stricter care for data. | Breaks | Role assignments can carry a scope; slots belong to a training type. |
| S9 | The Technical Commission stops reviewing; the queue grows for months. | Holds | Unreviewed articles stay visible by design. Added: the waiting time is shown. |
| S10 | Two members fight over an article; or someone posts something abusive or unlawful. | Breaks | KnowledgeManager can lock an article and hide a version, with reason and log (US-41). |
| S11 | Someone uploads a huge video, or a video of children without consent; the disk fills. | Breaks | Media on their own volume with a total quota; files can be withdrawn; linking large videos is the default. |
| S12 | The volunteer who runs the server leaves, or the hosting provider closes. | Breaks | Accounts belong to the club; a runbook; a restore that has been tried; an administrator can be created from the command line (US-53). |
| S13 | A leader's account is taken over; attendance is vandalized and the member list is copied. | Bends | Sessions can be revoked and accounts disabled at once; the audit keeps old values so changes can be undone; the roster for recording shows names only. |
| S14 | Mails from the application land in spam or are rejected. | Breaks | A password is always a second way to sign in; MessageAccess reports failures; the mail provider can be replaced. |
| S15 | The club wants to count differently: leading counts as a visit, guests count, per weekday. | Holds | CountingEngine. Added as a rule: derived numbers are never stored. |
| S16 | Another club wants to use the application. | Holds | One installation per club, as a decision. |
| S17 | The editor library is abandoned, or the build-or-reuse check picks an existing wiki. | Bends | Each version records the format of its content; ArticleAccess is the only place that knows where articles live. |
| S18 | Search must handle Japanese terms, kanji and typing errors that the database search cannot. | Holds | SearchAccess encloses the technology; ContentEngine owns the normalization. |
| S19 | A subsidy rule demands that attendance be kept for years while data protection demands deletion. | Breaks | Same residue as S3: retention rules per kind of data in RetentionEngine. |
| S20 | Leaders use different calendar programs, which treat updates and cancellations differently; some use none. | Bends | A leader assignment has a stable ID and a revision counter; delivery is enclosed in MessageAccess. |
| S21 | Two committee members change the same session at the same moment. | Breaks | Sessions carry a version number; a stale change is refused, not silently applied. |
| S22 | Summer time, leap years, a session moved across the half-year boundary, holidays that differ by commune. | Holds | SchedulingEngine works on local dates; holidays are data. |
| S23 | A guest typed in by name later becomes a member; a member changes their name; an import creates duplicates. | Breaks | An entry holds a person or a guest name plus the name as shown; guest entries can be linked to a person; identities can be merged. |
| S24 | The board wants approved articles on the public homepage and a public sign-up for trial trainings. | Bends | Public pages are a separate client with their own narrow entry; publishing copies the approved version. |
| S25 | The developer stops; the next one has other skills; the framework has a major release every year. | Bends | Generated API client, a test for the layer rules, documentation in this wiki, common technology. |
| S26 | A pandemic returns: limited group sizes, registration beforehand, contact lists that must be deleted after two weeks. | Breaks | An attendance entry has a state; a location can be an online meeting; short retention is a rule in RetentionEngine. |
| S27 | An update with a faulty migration destroys data. | Bends | A database dump is taken before every migration. |
| S28 | A leader records the list on the wrong session. | Bends | A list can be moved to another session (US-19). |

Of the 28, iteration 1 held under 5, bent under 10 and broke under 13.

## Attractors

The stressors gather around seven states. Each names the residues that answer it.

| Attractor | Stressors | Answered by |
| --- | --- | --- |
| **A. The club's rules keep moving**: who may do what, what counts | S1, S8, S10, S13, S15, S24 | Policy as data in Security, scopes, field visibility, CountingEngine |
| **B. People come, change and go** | S2, S3, S19, S23 | MembershipManager, RetentionEngine, linkable identities |
| **C. Reality departs from the plan** | S5, S7, S21, S22, S28 | Sessions own their data, separate facts for held and recorded, versions, re-planning |
| **D. Something happened and people must know** | S5, S6, S14, S20 | Events, NotificationManager, MessageAccess |
| **E. The ground under the content shifts** | S10, S11, S17, S18, S24 | ContentEngine, ArticleAccess, MediaAccess, SearchAccess |
| **F. The people it depends on are gone** | S9, S12, S16, S25, S27 | Unreviewed content stays usable; Compose, runbook, club-owned accounts, tried restore |
| **G. The client is not where or what we assumed** | S4, S24, S26 | Thin clients, repeatable commands, a separate public entry |

## Incidence matrix

Which services of iteration 2 carry the residue of which stressor. Iteration 3 later split TrainingManager, the column under most pressure, into TrainingManager and AttendanceManager ([[Architecture/Iterations]]). A row with many marks is a stressor that reaches far; a column with many marks is a service under much pressure; services that are often marked together are coupled, whether or not they call each other.

WA web application · MM MembershipManager · TM TrainingManager · KM KnowledgeManager · NM NotificationManager · SE SchedulingEngine · CE CountingEngine · CoE ContentEngine · RE RetentionEngine · MA MemberAccess · TA TrainingAccess · AA ArticleAccess · MdA MediaAccess · SA SearchAccess · MsA MessageAccess · DA DirectoryAccess · Sec Security · Aud Audit · Evt Events · Ops deployment and operations

| | WA | MM | TM | KM | NM | SE | CE | CoE | RE | MA | TA | AA | MdA | SA | MsA | DA | Sec | Aud | Evt | Ops | Sum |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| S1 | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  | 2 |
| S2 |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  | 3 |
| S3 |  | ● |  |  |  |  |  |  | ● |  |  | ● | ● |  |  |  |  |  |  |  | 4 |
| S4 | ● |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | 3 |
| S5 |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2 |
| S6 |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  | ● |  |  |  | ● |  | 4 |
| S7 |  |  | ● |  |  | ● |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | 3 |
| S8 | ● |  |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  | 4 |
| S9 |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |
| S10 |  |  |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  | ● |  |  |  | 3 |
| S11 |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  | ● | 2 |
| S12 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | 1 |
| S13 |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  | ● | ● |  |  | 3 |
| S14 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  | ● |  |  |  | 2 |
| S15 |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |
| S16 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | 1 |
| S17 |  |  |  |  |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  | 2 |
| S18 |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  | 2 |
| S19 |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | 1 |
| S20 |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  | ● |  |  |  |  |  | 3 |
| S21 | ● |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | 3 |
| S22 |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 |
| S23 |  | ● |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  | 3 |
| S24 |  |  |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  | ● |  |  |  | 3 |
| S25 | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | 2 |
| S26 | ● |  | ● |  |  | ● |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | 4 |
| S27 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | 1 |
| S28 |  |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | 2 |
| **Sum** | **6** | **3** | **7** | **3** | **3** | **4** | **1** | **2** | **3** | **4** | **6** | **4** | **2** | **1** | **3** | **1** | **6** | **1** | **1** | **5** | **66** |

What the matrix shows:

- **No stressor reaches more than 4 of the 20 services; the average is 2.4.** A quarter of the stressors (7) stay inside a single service. The matrix is filled to 12 percent. Change stays local.
- **Under most pressure: TrainingManager (7), then the web application, TrainingAccess and Security (6 each), then operations (5).** These need the most tests and the most care. For the web application it confirms the rule that it holds no business logic: whatever lives there is hit by one stressor in five.
- **TrainingManager and TrainingAccess are hit together four times**, the web application and TrainingManager three times. Attendance capture is the tightest knot in the system; a change there usually touches screen, sequence and storage at once. It is the first candidate for a spike ([[SKS-55]]).
- **Security is hit together with seven different services.** It is a hub. A fault there spreads; it gets its own spike ([[SKS-54]]).
- **CountingEngine, SearchAccess, DirectoryAccess, Audit and Events are each hit once.** They enclose their volatility well.
- **Operations is hit by 5 stressors, and software answers almost none of them.** About a fifth of what threatens this system is solved by ownership, a runbook and a tried restore.

## Residual index

### The test set

20 stressors written by a separate agent that was given only the business description and had not seen any architecture, any of the design stressors or this wiki. They were not edited.

### How survival was judged

An architecture **survives** a stressor if it already has the concept or mechanism the answer needs, so that answering is configuration, data, operations, or filling in a place that exists. It **fails** if a concept has to be invented, or if function or data is lost. Where the outcome for iteration 0 depended on a point that was still undecided, it was counted as survived, which lowers the index.

### Result

| No. | Test stressor | Like | Iteration 0 | Iteration 2 | Reason |
| --- | --- | --- | :-: | :-: | --- |
| T1 | The youth subsidy scheme demands attendance per child in its own format, with dates of birth and a certified leader per session. | S8 in part | Fails | Fails | Scopes exist in iteration 2, but neither has leader qualifications or outside report formats. |
| T2 | Leaders are paid per training led; they dispute reassignments, cancellations and co-led trainings. | New | Survives | Survives | Planned and actual leader and the audit exist in both; the counting rule is one place to change. |
| T3 | The only operator disappears with all knowledge and passwords. | S12 | Fails | Survives | Club-owned accounts, runbook, administrator from the command line. |
| T4 | The Technical Commission shrinks to one absent person; the queue grows. | S9 | Survives | Survives | Unreviewed articles stay visible by design. |
| T5 | Leaders enter eight weeks of attendance from memory in one evening. | S5 in part | Survives | Survives | Both know when an entry was made; neither can know whether it is true. Iteration 2 shows missing lists earlier. |
| T6 | Two senior instructors overwrite each other's article; one approves his own versions; the other demands removal of all his articles. | S10 in part | Fails | Survives | Lock and hide; "approver is not the editor" is a rule on the object in the policy. |
| T7 | One trial visitor is typed in three spellings, joins, and wants those trainings counted. | S23 | Fails | Survives | Guest entries can be linked to a person. |
| T8 | A former member demands erasure of everything, including logs and articles. | S3 | Fails | Survives | RetentionEngine and the erase sequence. |
| T9 | After an injury, insurer and lawyer ask who led, who was present, and when it was recorded. | New | Survives | Survives | The audit shows what was entered and changed when, in both. The leader's qualification is missing in both (see T1). |
| T10 | Scanned book pages and a video with children in articles; a claim letter arrives; worse once published. | S11, S24 in part | Fails | Survives | Withdraw a file, hide a version, consent mark, separate approval for publication. |
| T11 | Phone videos fill the disk; the backup has been failing silently. | S11 | Survives | Survives | Size limits and a backup alarm existed in iteration 0; iteration 2 adds the quota and the separate volume. |
| T12 | Leader and assistant record the same training on two phones; one sends its list the next morning. | S4, S21 | Fails | Survives | Version numbers and repeatable commands: the late list is not applied silently. |
| T13 | A leader posts his login in the group chat so that anyone can do the list. | New | Fails | Fails | Neither discourages or detects a shared login. |
| T14 | An expelled member keeps access for weeks, downloads data and changes records. | S13 in part | Survives | Survives | Deactivation and the audit exist in both; iteration 2 limits what the roster exposes and makes undoing easier. |
| T15 | ClubDesk data does not fit personal logins: families share an e-mail address, duplicates, name changes. | S2 in part | Fails | Fails | Iteration 2 can reconcile and merge, but both assume one person per e-mail address. |
| T16 | Mail providers reject the server's mail. | S14 | Survives | Survives | Counted as survived for iteration 0 because its login method was undecided. |
| T17 | The commune reassigns the gym; days and halls change; the hall closes for three months. | S7 | Fails | Survives | Re-planning from a date and bulk changes. |
| T18 | No reception in the dojo. | S4 | Fails | Survives | Cached member list and queued entries. |
| T19 | A published article goes viral; tens of thousands of visitors arrive. | S24 in part | Survives | Survives | In both, public traffic goes to the homepage, not to this server. |
| T20 | The server is seized together with the backup disk next to it. | New | Survives | Survives | Encrypted off-site backups in both. Neither encrypts the data on the server itself. |

| | Stressors (S) | Iteration 0 survives (X) | Iteration 2 survives (Y) | Ri = (Y − X) / S |
| --- | :-: | :-: | :-: | :-: |
| All test stressors | 20 | 9 | 17 | **+0.40** |
| Without the 9 that repeat a design stressor (T3, T4, T7, T8, T11, T12, T16, T17, T18) | 11 | 6 | 8 | **+0.18** |

### Reading the result

- **The index is positive on both counts.** The rework improved the architecture's chance against stressors nobody designed for, which is what the method sets out to show.
- **The honest number is the lower one.** Nine test stressors repeat a design stressor, so iteration 2 survives them by construction. On the eleven that are new or only partly covered, two more are survived than before (T6, T10).
- **That nine of twenty independent stressors repeat the design set is itself a finding.** Two sources thinking separately arrived at the same events. The stressors are gathering around the attractors above, and further stressors are likely to land there too.
- **Three stressors defeat both iterations** (T1, T13, T15). They are the weak points listed on [[Architecture/Services]] and the input for iteration 3.

### Limits of this measurement

- The stressors were independent; **the judging was not**. The same author designed iteration 2 and judged survival. A second person should repeat the judgement for at least the eleven new stressors.
- Both stressor sets come from language models. People from the club will know stressors neither set contains. The next test set should come from them: one evening with the committee and the Technical Commission is enough.
- A test set can be used once. T1 to T20 are design stressors from now on; measuring iteration 3 needs a new set.
- Survival here means the design has an answer, not that the answer is built or tried.

## Next round

1. Done: the gate was passed on 13 December 2026, and the call chains and the threat analysis led to iteration 3 ([[Architecture/Iterations]]).
2. Still open from the three failures: accounts that are not one person with one address (T15), qualifications of leaders (T1, T9), and making recording so easy for the person on site that sharing a login has no point (T13).
3. Collect a fresh test set from the club.
