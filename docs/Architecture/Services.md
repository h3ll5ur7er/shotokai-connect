# Services

The service architecture, derived from the [[Architecture/Volatilities]] with the IDesign method. This page shows the **current iteration (3)**: iteration 2 reworked after the stress test on [[Architecture/Residuality-analysis]], then corrected by what the [[Call chains]] and the [[Threat analysis]] exposed. How it got here is on [[Architecture/Iterations]].

> [!IMPORTANT]
> A service here is a **logical** unit with a contract. All services run in **one backend process** and ship in one container image. The boundaries are enforced by the code structure and by tests, not by the network. That keeps the hosting goal: one host, one Compose file ([[Architecture/Deployment]]).

[TOC]

## Layers

```mermaid
flowchart TB
  subgraph clients[Clients]
    web[Web application<br>Angular, installable]
    timer[Timer<br>scheduled jobs]
    feeds[Feeds and public pages<br>later]
    jobs[Import and sync jobs<br>later]
  end
  subgraph managers[Managers: sequences of use cases]
    mm[MembershipManager]
    tm[TrainingManager]
    am[AttendanceManager]
    km[KnowledgeManager]
    nm[NotificationManager]
  end
  subgraph engines[Engines: rules, pure]
    se[SchedulingEngine]
    ce[CountingEngine]
    coe[ContentEngine]
    re[RetentionEngine]
  end
  subgraph access[Resource access]
    ma[MemberAccess]
    ta[TrainingAccess]
    aa[ArticleAccess]
    mda[MediaAccess]
    sa[SearchAccess]
    msa[MessageAccess]
    da[DirectoryAccess<br>later]
  end
  subgraph resources[Resources]
    db[(PostgreSQL)]
    vol[(Media volume)]
    smtp[Mail provider]
    cd[ClubDesk<br>later]
  end
  subgraph utilities[Utilities: used by clients, managers and access services]
    sec[Security]
    aud[Audit]
    evt[Events]
    cfg[Configuration]
    diag[Diagnostics]
  end
  clients --> managers
  managers --> engines
  managers --> access
  access --> resources
  tm -. events .-> nm
  am -. events .-> nm
  km -. events .-> nm
  mm -. events .-> tm
```

## Rules of the structure

1. Clients call managers for every use case. One user action calls one manager. The only other thing an API endpoint does is ask Security who is calling.
2. Managers call engines, access services and utilities. Managers never call each other; they publish events, and another manager may react later.
3. **Engines are pure.** They receive data, return a result, call nothing and keep nothing. The manager fetches what an engine needs.
4. Access services talk to their resource. They do not call each other.
5. Nobody calls upwards. A utility never calls an access service, an engine or a manager.
6. **A manager operation is one unit of work.** What it stores through access services, its audit entry and its events are written together or not at all.
7. Access services offer business verbs such as "staff session" or "add participant", not table operations.
8. **Security decides, in two questions.** Every manager operation states the permission it needs, and Security is asked before anything is read. Once the object is known, Security is asked again about this object. Its answer is yes or no, a restriction such as "only your own", and the fields the caller may see. No rule about who may do what lives anywhere else.
9. **Only Security creates the caller,** from the session. No code accepts a caller from a request.
10. Managers return only what the caller may see. "Not found" and "not allowed" are the same answer for anything the caller may not see.

A test checks rules 1 to 5 on the imports of the code and fails the build when one is broken. A second test walks all endpoints and fails for one without a stated permission.

## Clients

| Client | What it is | Milestone |
| --- | --- | --- |
| Web application | The Angular application for all roles. Installable on a phone; holds no business rules. It keeps the recording sheet and queues attendance commands when there is no connection. The phone's storage is its own resource: names and IDs only, with an expiry, cleared at sign-out. | M1 with mock data, M2 with the backend |
| Timer | Starts scheduled work: reminders, retention runs, removing unused files, sync. A timer is a client like any other: it calls a manager. | M2 for clean-up, M3 for the rest |
| Feeds and public pages | Calendar subscriptions and published articles. Read-only, with their own narrow entry and no session. Needs its own call chain and threat analysis first. | M3 |
| Import and sync jobs | Bulk import of members and past attendance; ClubDesk sync. | M2 for import, M3 for sync |

## Managers

| Manager | Owns the sequence of | Encloses | Stories |
| --- | --- | --- | --- |
| **MembershipManager** | Signing in and regaining access; creating, changing, deactivating and erasing people; assigning roles; linking a guest's entries to a person; importing and reconciling members | V-03 | US-01 to US-04, US-60 |
| **TrainingManager** | Planning a half-year; staffing, cancelling, moving and re-planning sessions; maintaining the planning rules; removing a person who left from future sessions | V-06 | US-10 to US-17, US-23, US-24 |
| **AttendanceManager** | Handing out the recording sheet; applying and correcting attendance commands; marking a session as recorded and held; evaluating participation | V-07 | US-18 to US-22 |
| **KnowledgeManager** | Writing, tagging, submitting, reviewing, publishing, revising, deleting, restoring and moderating articles; accepting files; searching; keeping the glossary of karate terms | V-09 | US-30 to US-43 |
| **NotificationManager** | Reacting to events and to the timer: deciding who is told what, when, and through which channel | V-13 | US-61, US-62 |

Each manager also maintains the settings of its own behaviour: planning rules in TrainingManager, counting rules in AttendanceManager, upload limits in KnowledgeManager, the policy in MembershipManager.

NotificationManager exists from M2 as the subscriber of events and does nothing with them yet. Reminders, invitations and digests are M3; they are added there without changing the other managers. The recovery mail is not a notification: MembershipManager sends it directly, so that no sign-in token passes through Events.

## Engines

All engines are pure functions of what the manager hands them.

| Engine | Rule it owns | Encloses | Called by |
| --- | --- | --- | --- |
| **SchedulingEngine** | From slots, holidays, breaks and the sessions that exist to the sessions to create; what a re-plan from a date changes and what it leaves alone | V-05 | TrainingManager |
| **CountingEngine** | From recorded facts to numbers: what is a visit, what is a training led, which sessions count | V-08 | AttendanceManager |
| **ContentEngine** | What an article may contain; cleaning content; which outside media may load; normalizing terms and tags; comparing versions | V-10 | KnowledgeManager |
| **RetentionEngine** | Which data of a person or an article is kept, hidden, made anonymous or deleted, and when | V-04 | Each manager, for its own data. Not built until [[SKS-11]] defines the rules. |

## Resource access

| Access service | Business verbs, for example | Resource | Encloses |
| --- | --- | --- | --- |
| **MemberAccess** | find person, list roster, change status, link entries to a person | PostgreSQL | V-16 |
| **TrainingAccess** | read planning rules, store plan, staff session, cancel session, add participant, remove participant, mark held, list facts for a period | PostgreSQL | V-16 |
| **ArticleAccess** | store version, set status, record review decision, hide version, list versions | PostgreSQL | V-16 |
| **MediaAccess** | accept file, deliver file, withdraw file, report usage | Media volume, later object storage | V-12 |
| **SearchAccess** | index text, remove from index, find text (widened by the glossary) | PostgreSQL with pgvector, and a language model served by Ollama | V-11 |
| **GlossaryAccess** | list terms, add term, change term, remove term | PostgreSQL. The same resource as the search, which reads the terms to widen a search text. | V-11 |
| **MessageAccess** | send message, report delivery failure | Mail provider, later calendar and push | V-13, V-14 |
| **DirectoryAccess** | read members of the outside directory | ClubDesk or a successor. Not built until a use case needs it. | V-14 |

TrainingAccess is used by two managers. That is intended: an access service is shared; a manager is not.

## Utilities

| Utility | Does |
| --- | --- |
| **Security** | Keeps accounts, sign-in data, sessions, role assignments and the policy. Establishes who is calling (V-02), ends sessions, limits attempts per account, and answers the two questions of rule 8 (V-01). An account is not a person: it can act for one or more persons. A role assignment can be limited to a scope such as a training type. The policy is data. |
| **Audit** | Records who changed what and when, with old and new value. Append-only, also by the rights of the database user. Written in the unit of work of the change; refusals are written on their own. For entries that come from a phone it stores the server's time and the time the phone reported. |
| **Events** | Lets a manager publish that something happened. Events are stored in the unit of work of the change and delivered afterwards, so none is lost and no manager waits for another. They carry IDs, never personal data or secrets. A subscriber is safe to call twice; an event that cannot be handled is set aside and shown to the operator. The events are listed on [[Call chains]]. |
| **Configuration** | Stores the settings the managers maintain. |
| **Diagnostics** | Logs without request bodies or cookies; health; the operator status: last backup, disk usage, failed messages, events set aside. |

## Design decisions and where they came from

| Decision | Reason | From |
| --- | --- | --- |
| Sessions are stored as their own records with their own time and location. Each keeps its origin, the slot and original date, as a record and not as a link that changes it. | A change of training day or hall must not rewrite history, and generating a plan again must recognise its own sessions. | Stressor S7; chain C1 |
| "Attendance recorded" and "held" are stored facts about a session. | Leaders who do not record must be visible; both managers must agree on what was held. | Stressor S5; chain C3 |
| Attendance changes are single commands per entry, each with an ID given by the client, safe to repeat. | Bad reception, double taps and two phones recording the same training must merge, not overwrite. | Stressors S4, S21, T12; chain C3 |
| Changes to a session's leaders and to an article name the version they are based on; a stale change is refused. | Two people editing at once. | Stressor S21; chains C2, C5 |
| An attendance entry points to a person or holds a guest name, plus a copy of the name as shown, and can be linked to a person later. | Guests become members; members leave; names change. | Stressors S23, T7 |
| An attendance entry has a state, today always "present". | Announcing attendance beforehand, or registration with a limit, would otherwise need a new model. | Stressor S26 |
| A leader assignment has a stable ID and a revision counter. | Calendar invitations need both to update and cancel correctly. | Stressor S20 |
| An account is separate from a person, and Security keeps the accounts. | Security needs roles on every request; families share an address. | Chain P1; stressor T15 |
| A role assignment can carry a scope. Unscoped today. | Youth trainings bring leaders and parents who may see only their group. | Stressor S8 |
| Each article version records the format of its content. Versions never change. | The editor or the stored format will change once in the life of the system. | Stressor S17 |
| A review decision names the exact version. | Text must not be approved that arrived after the reviewer read. | Chain C6 |
| Publishing outside the club copies the approved version. | Public traffic must not reach this server. | Stressors S24, T19 |
| A password is always available as a way to sign in. | Login must not depend on mail being delivered. | Stressors S14, T16 |
| Media sit on their own volume with a total quota, and are never delivered in a way that lets a browser run them with the application's rights. | A full disk must not stop attendance recording; an uploaded file must not act as a member. | Stressors S11, T11; threat analysis |
| Media from outside hosts load only from an allow list or after a click. | Outside hosts must not learn who reads what. | Threat analysis |
| Derived numbers are never stored. | Counting rules will change; stored counts would then be wrong. | Stressor S15; chain C4 |
| One installation serves one club. | A second club gets a second installation; no data of two clubs ever mixes. | Stressor S16 |
| Domain, hosting and mail accounts belong to the club, two people have access, and an administrator can be created from the server's command line. | The application must outlive the volunteer who set it up. | Stressors S12, T3; threat analysis |

## Mapping to code and deployment

| Layer | Backend package | Notes |
| --- | --- | --- |
| Clients | `api/` (HTTP endpoints), `jobs/` (timer, import) | An endpoint asks Security who is calling and makes one manager call. The OpenAPI description is generated from the endpoints. |
| Managers | `managers/` | One module per manager. Opens the unit of work. |
| Engines | `engines/` | Pure functions. No imports from `access/` or `utilities/`. |
| Resource access | `access/` | The only code that knows tables or outside interfaces |
| Utilities | `utilities/` | Security, Audit and Events have their own tables and reach them without an access service |

Technology per layer: [[Architecture/Backend]], [[Architecture/Frontend]], [[Architecture/Deployment]].

## Known weak points

Three stressors of the test set are still not survived. Iteration 3 moved one of them forward; all three wait for a decision of the club before the design can close them.

| Weak point | State | Waits for |
| --- | --- | --- |
| **Families share an e-mail address; a parent may need to act for a child** (T15) | The structure now allows it: an account can act for several persons. How sign-in and audit then work is not designed. | [[SKS-7]], spike [[SKS-53]] |
| **A person has no qualifications** (T1, T9). Subsidy schemes and insurers ask whether a leader was certified on the day. | Open. | [[SKS-3]] |
| **Nothing prevents a shared login** (T13). | The audit records the session, and sessions can be listed and ended. The real answer is to let every authorized person on site record, so that sharing has no point. | [[SKS-2]] |

Iteration 3 has not been measured. A residual index needs stressors the design has not seen, and the set used so far is spent ([[Architecture/Residuality-analysis]]).
