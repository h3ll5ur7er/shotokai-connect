# Open decisions

The specification lists decisions that must be made before the effort can be estimated. Each is tracked as a task in the `Decisions` epic. When a decision is made, record the answer and its reason on the page it affects and close the task.

## From the specification

| Topic | To clarify | Task | Affects |
| --- | --- | --- | --- |
| Access (Zugriff) | May all members see the calendar while only the committee sees the leader names? How do leaders see their own sessions? | [[SKS-2]] | [[Roles and permissions]], [[Training module]] |
| Self-assignment (Selbstbesetzung) | May training leaders enter themselves for open sessions, or only the committee? | [[SKS-2]] | [[Roles and permissions]] |
| Training | Exact times and locations, exceptions, co-leads, responsibility for attendance corrections. | [[SKS-3]] | [[Training module]], [[Domain model]] |
| Statistics (Statistik) | Who sees person-related reports? Does leading also count as participation? | [[SKS-4]] | [[Training module]] |
| Wiki | May everyone change other people's articles? Who may delete and restore? | [[SKS-5]] | [[Wiki module]] |
| Media (Medien) | Upload limits, usage rights, consent, visibility and storage location. | [[SKS-6]] | [[Wiki module]], [[Nonfunctional requirements]] |
| Operations (Betrieb) | Hosting, authentication, backup, support, budget and migration scope. | [[SKS-7]] | [[Architecture]] |
| Integrations (Integrationen) | Technically check ClubDesk access, calendar delivery and the CMS of shotokai.ch. | [[SKS-8]] | [[Extension backlog]] |

## Further points left open in the text

| Topic | To clarify | Task |
| --- | --- | --- |
| Administration | Who is responsible for accounts, master data, roles and configuration? | [[SKS-7]] |
| Wiki deletion | Restore and retention of logically deleted articles. | [[SKS-5]] |
| Wiki component | Does an established wiki component cover editor, search, media and versions at lower cost? | [[SKS-9]] |
| Data protection | Deletion and retention periods; handling of minors and of photos and videos. | [[SKS-11]] |
| Session status | What marks a session as held, and how sessions in school breaks behave. | [[SKS-3]] |
| Non-members | Do trainees who are not club members get an account? | [[SKS-2]] |

## Found while writing user stories and stressing the architecture

| Topic | To clarify | Task | Found in |
| --- | --- | --- | --- |
| Generating a half-year | The committee or the administration? | [[SKS-3]] | US-10 |
| Cancellation | Is a reason needed, who is told, what happens to attendance already recorded? | [[SKS-3]] | US-16 |
| Guests who join | Can a guest's earlier visits be linked to the person? | [[SKS-3]] | US-18, stressor S23 |
| Own numbers | Does a member always see their own counts? | [[SKS-4]] | US-22 |
| Drafts | Is a new article visible while it is still being written? | [[SKS-5]] | US-30 |
| Own versions | May a reviewer approve a version they wrote? | [[SKS-5]] | US-36, stressor T6 |
| Problem content | Who may lock an article or hide a version? | [[SKS-5]] | US-41, stressor S10 |
| Shared addresses | Can several people, for example a family, use one e-mail address? May a parent act for a child? | [[SKS-7]] | Stressor T15 |
| Recording by others | May an assistant or another leader record attendance for a session they did not lead? | [[SKS-2]] | Stressor T13 |
| Leader qualifications | Must the system know whether a leader was certified on the day? | [[SKS-3]] | Stressors T1, T9 |
| Ownership of accounts | Do domain, hosting and mail accounts belong to the club? | [[SKS-7]] | US-53, stressor S12 |
| Reception | Is there mobile reception or Wi-Fi in the halls? | [[SKS-3]] | Stressor S4 |
| Late attendance | What happens to attendance that arrives for a session cancelled in the meantime? | [[SKS-3]] | Chain C3 |
| Two versions | What does the search show for an article with an approved version and a newer unreviewed one? | [[SKS-5]] | Chain C5 |
| Refused save | How is an author helped when someone else saved first? | [[SKS-5]] | Chain C5 |
| Outside media | Which outside hosts may load by themselves in an article, if any? | [[SKS-6]] | Threat TH-61 |
| Reading reports | Should reading person-related reports be recorded? | [[SKS-11]] | Threat analysis |
| Guest names | How long are names of guests kept? | [[SKS-11]] | Threat TH-57 |
| First version shown | Does a reader first see the approved version or the newest? | [[SKS-5]] | Mockup 10 |
| Names of the states | "Geprüft" and "Ungeprüft" in place of "Veröffentlicht" and "Neu"? | [[SKS-5]] | Mockups 09, 10, 12 |
| Last sign-in | May the administration see when a member last signed in? | [[SKS-11]] | Mockup 13 |
| Planned load and absence | Should staffing show planned trainings per leader and who is away? | [[SKS-45]] | Mockup 07 |

## Technical decisions

| Topic | To decide | Task |
| --- | --- | --- |
| Training notes | Who may write the note of a session: every leader and assistant (assumed), or only who leads it? One text for plan and review (assumed), or two? | [[SKS-3]] |
| Recording attendance | Assumed in the skeleton: every leader and assistant may record any session, from the day of the training on; recording is what makes a session held. | [[SKS-2]], [[SKS-3]] |
| Skeleton | When the club's answers are in: build on the skeleton, or start again? | [[SKS-63]] |
| Glossary of karate terms | Assumed in the skeleton: the Technical Commission and training leaders keep it. Who should? Is there a list of terms to start from, and how does the club write them ("Zuki" or "Tsuki")? | [[SKS-65]] |

## Decided

| Date | Decision | Recorded on |
| --- | --- | --- |
| 13 December 2026 | Architecture iteration 2 is good enough to trace call chains on. | [[Architecture/Iterations]] |
| 21 December 2026 | Stack: FastAPI with uv, PostgreSQL with pgvector, Angular with nvm and npm, Traefik, Docker Compose. A skeleton is built without waiting for the club. | [[Architecture]], [[Development]] |
| 21 December 2026 | The look follows shotokai.ch; the application speaks Swiss High German. | [[Architecture/Frontend]] |
| 22 December 2026 | The search also compares by meaning, with the language model BAAI/bge-m3 run locally. Member texts do not leave the server. | [[Development]] |
| 23 December 2026 | A glossary of karate terms widens the search, because the language model does not know the terms. | [[Development]] |
