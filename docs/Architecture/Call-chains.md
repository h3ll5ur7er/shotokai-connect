# Call chains

A call chain traces one use case through the architecture: which services are touched, in which order, and by whom. It shows that the services of [[Services]] carry the use case without breaking a rule of the structure, and it gives the threat analysis its unit of work: the hop. Step 5 of phase 1 ([[Process and milestones]], [[SKS-50]]).

The chains were traced on iteration 2. What they exposed was fixed at once; the pages show the chains on the result, iteration 3 ([[Iterations]]).

[TOC]

## The chains

| Chains | Page |
| --- | --- |
| C1 Plan a half-year, C2 Staff a training, C3 Record attendance, C4 Evaluate participation | [[Training chains]] |
| C5 Contribute knowledge, C6 Review knowledge, C7 Find knowledge | [[Wiki chains]] |
| C8 Keep the wrong people out, P1 Sign in and regain access, P2 A member leaves | [[Platform chains]] |

C1 to C8 are the core use cases of [[User stories]]. P1 and P2 are not core, but their structure differs from all others: P1 is where a caller comes into being, P2 is the one place where a manager reacts to another.

## How to read a chain

- Each numbered arrow is one **hop**. The numbers in the diagram, in the table below it and on [[Chain threats]] are the same.
- A hop has a **type**. Hops of one type have the same threats, so each type is analysed once on [[Threat analysis]].
- The web application reaches the API endpoint over the internet and through the reverse proxy. The proxy is not drawn; it is part of hop type H2.
- An access service and its resource are drawn as one. The database or the volume behind it is part of hop types H7 and H8.
- The answer travels back the way the request came. It is drawn as one arrow from the manager to the web application (H13).
- A manager operation is one **unit of work**: everything it stores, the audit entry and the event are written together or not at all.
- An arrow with an open head happens later, outside the request.

| Type | Hop | Crosses a trust boundary |
| :-: | --- | --- |
| H1 | Person to web application | Yes: a person and their device |
| H2 | Web application to API endpoint, over the internet and through the proxy | Yes: the main boundary |
| H3 | Security establishes who is calling | No |
| H4 | API endpoint to manager | No |
| H5 | Manager to Security: may they do this | No |
| H6 | Manager to engine | No |
| H7 | Manager to access service to PostgreSQL | Yes: process to database |
| H8 | Manager to MediaAccess to media volume | Yes: files from outside reach the disk |
| H9 | Manager to Audit | No |
| H10 | Manager to Events to a subscribing manager | No, but later in time |
| H11 | Manager to MessageAccess to the mail provider to a mailbox | Yes: leaves the system |
| H12 | Web application to the phone's storage | Yes: data at rest on a private device |
| H13 | The answer: manager to API endpoint to web application to screen | Yes: back across the main boundary |

## Which chain touches which service

| Chain | Use case | Story | Hops | SEC | MM | TM | AM | KM | NM | SE | CE | COE | MA | TA | AA | MDA | SA | MSA | AUD | EVT |
| :-: | --- | --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| C1 | Plan a half-year | US-10 | 19 | ● |  | ● |  |  |  | ● |  |  |  | ● |  |  |  |  | ● | ● |
| C2 | Staff a training | US-13 | 14 | ● |  | ● |  |  | ● |  |  |  | ● | ● |  |  |  | ● | ● | ● |
| C3 | Record attendance | US-18 | 21 | ● |  |  | ● |  |  |  |  |  | ● | ● |  |  |  |  | ● | ● |
| C4 | Evaluate participation | US-21 | 9 | ● |  |  | ● |  |  |  | ● |  | ● | ● |  |  |  |  |  |  |
| C5 | Contribute knowledge | US-30, US-38 | 21 | ● |  |  |  | ● |  |  |  | ● |  |  | ● | ● | ● |  | ● | ● |
| C6 | Review knowledge | US-36, US-37 | 21 | ● |  |  |  | ● | ● |  |  | ● |  |  | ● |  | ● | ● | ● | ● |
| C7 | Find knowledge | US-33 | 8 | ● |  |  |  | ● |  |  |  | ● |  |  |  |  | ● |  |  |  |
| C8 | Keep the wrong people out | US-50 | 17 | ● |  | ● | ● |  |  |  |  |  |  | ● |  |  |  |  | ● |  |
| P1 | Sign in and regain access | US-01 | 18 | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |
| P2 | A member leaves | US-03 | 14 | ● | ● | ● |  |  |  |  |  |  | ● | ● |  |  |  |  | ● | ● |
| | **Chains touching it** | | | **10** | **2** | **4** | **3** | **3** | **2** | **1** | **1** | **3** | **4** | **6** | **2** | **1** | **3** | **3** | **8** | **6** |

SEC Security · MM MembershipManager · TM TrainingManager · AM AttendanceManager · KM KnowledgeManager · NM NotificationManager · SE SchedulingEngine · CE CountingEngine · COE ContentEngine · MA MemberAccess · TA TrainingAccess · AA ArticleAccess · MDA MediaAccess · SA SearchAccess · MSA MessageAccess · AUD Audit · EVT Events

What the table shows:

- **Security is in every chain**, and in most of them twice: who is calling, and may they. It is the hub the stress test predicted.
- **Audit is in every chain that changes something** and in none that only reads.
- **Each engine is called by exactly one manager.** SchedulingEngine and CountingEngine appear in one chain each, ContentEngine in three. None reads data itself.
- **No chain needs two managers in one request.** Where a second manager takes part (C2, C6, P2), it does so later, through an event.
- **RetentionEngine and DirectoryAccess are touched by no chain.** That is expected: no core use case needs them, and both wait for a decision ([[SKS-11]], [[SKS-8]]). They are not built before a use case calls for them.
- **NotificationManager and MessageAccess appear only after events**, except for the recovery mail in P1.
- **The 162 hops are of 13 types.** 130 of them belong to the eight core use cases.

## Check against the rules of the structure

Every hop was checked against the rules on [[Services]].

| Rule | Result |
| --- | --- |
| Clients call managers only | Holds. The API endpoint also asks Security who is calling, which every layer may. Sign-in had no manager on iteration 2 (finding 4). |
| One user action calls one manager | Holds. A screen that shows a session with its attendance makes two requests (finding 14). |
| Managers do not call each other | Holds. Two reactions through events (finding 11). |
| Engines call no manager and no other engine | Holds, and more: no engine calls anything (finding 1). |
| Access services do not call each other | Holds. |
| Nobody calls upwards | Broken on iteration 2: Security needed roles that MemberAccess kept (finding 3). Fixed. |
| Every operation states its permission and Security decides | Holds, as two questions (finding 5). |

## Findings

What tracing the chains exposed. "Changed" means iteration 3 has it; the reasons are also on [[Iterations]].

| No. | Finding | Found in | Consequence |
| :-: | --- | --- | --- |
| 1 | **No engine ever needed an access service.** In every chain the manager fetched the data and the engine only computed. | C1, C4, C5, C6, C7 | Changed: engines are pure. They call nothing and keep nothing, which makes them the easiest part to test. |
| 2 | **Nothing said who holds a change together.** A change touches an access service, the audit and an event. | C1 to C3, C5, C6 | Changed: the manager operation is the unit of work; access services, Audit and Events join it. |
| 3 | **Security needs roles on every request, but MemberAccess kept them.** A utility would have had to call an access service. | All | Changed: Security keeps accounts, sign-in data, sessions, role assignments and the policy. MemberAccess keeps persons. An account is no longer the same thing as a person. |
| 4 | **Signing in belonged to no manager.** | P1 | Changed: MembershipManager owns sign-in and recovery. On every other request the API endpoint asks Security who is calling. |
| 5 | **"May they?" is two questions with a richer answer than yes or no.** First the action, before anything is read; then this object, once it is known. The answer can be a restriction ("only your own") and a list of visible fields. | C2, C3, C4, C7, C8 | Changed: the contract of Security. Tried in [[SKS-54]]. |
| 6 | **TrainingManager enclosed two volatilities with separate collaborators.** Planning and staffing use SchedulingEngine and never the roster; recording and evaluating use the roster and CountingEngine and never the planning rules. | C1, C2 against C3, C4 | Changed: split into TrainingManager (the plan and the life of a session) and AttendanceManager (recording and evaluating). Five managers. |
| 7 | **Generating a plan again could not recognise its own earlier sessions** once one had been moved. | C1 | Changed: a session keeps its origin (slot and original date) as a record of where it came from, not as a link that changes it. |
| 8 | **"Held" had no home.** Both managers need it; computing it in two places would let them disagree. | C3, C4 | Changed: held is a stored fact on the session, set when attendance is recorded or by an explicit action. |
| 9 | **A refusal must be recorded although its unit of work is undone.** | C8 | Changed: Audit can also write on its own, for refusals. |
| 10 | **A review decision must name the exact version.** Otherwise text is approved that arrived after the reviewer read. | C6 | Changed: decisions and submissions carry the version number. |
| 11 | **Two places where one manager reacts to another:** a person is deactivated and must leave future sessions; later, erasing a person. | P2 | Accepted, through events only. The events are listed below. |
| 12 | **System settings had no owner.** | US-05 | Changed: each manager maintains the settings of its own behaviour. Configuration only stores them. |
| 13 | **Queued attendance can outlive the session that created it.** | C3 | The web application keeps the queue through a new sign-in. Into [[SKS-55]]. |
| 14 | **One screen can need two managers.** | C2, C3 | Accepted: two requests. The alternative, a manager that calls another, is worse. |
| 15 | **Uploaded files that no version refers to stay forever.** | C5 | A timed job removes them. Into [[SKS-29]]. |
| 16 | **The time a phone reports cannot be trusted, and the server only knows when the entry arrived.** | C3 | Both are stored; the server's time decides. |

Open questions the chains raised, added to the decision tasks:

- What does the search show for an article with an approved version and a newer unreviewed one? ([[SKS-5]])
- How is an author helped when their save is refused because someone else saved first? ([[SKS-5]])
- What happens to attendance that arrives for a session cancelled in the meantime? ([[SKS-3]])

## Events

The events the chains publish. An event carries IDs, never personal data.

| Event | Published by | Handled by | Carries |
| --- | --- | --- | --- |
| PlanGenerated | TrainingManager | NotificationManager (M3) | Period |
| LeaderChanged | TrainingManager | NotificationManager (M3: invitation, update, cancellation) | Session ID, assignment ID, revision |
| SessionCancelled, SessionMoved | TrainingManager | NotificationManager (M3) | Session ID |
| AttendanceRecorded | AttendanceManager | NotificationManager (M3: stops the reminder) | Session ID |
| ArticleChanged | KnowledgeManager | NotificationManager (M3: followers) | Article ID, version |
| VersionApproved, VersionReturned | KnowledgeManager | NotificationManager (M3: the author) | Article ID, version |
| PersonDeactivated | MembershipManager | TrainingManager | Person ID |

## The other stories

Every story that has no chain of its own follows one that has.

| Story | Follows | With this difference |
| --- | --- | --- |
| US-11 Maintain the schedule settings | C2 | TrainingManager stores planning rules; no event |
| US-12 See the calendar, US-23 My sessions | C7 | TrainingManager reads TrainingAccess; Security names the visible fields |
| US-14 Take a training, US-15 Volunteer | C2 | Object rule: only oneself |
| US-16 Cancel, US-17 Move | C2 | Events SessionCancelled, SessionMoved |
| US-19 Correct attendance | C3 | The last stretch only; moving a list is one more command |
| US-20 Read an attendance list | C4 | No engine |
| US-22 My own numbers | C4 | Security answers "only your own" |
| US-24 Trace a change | C7 | The manager reads the Audit |
| US-31 Add media, US-32 Tag | C5 | Part of the chain |
| US-34 Read an article, US-39 Versions | C6, first half | Files are delivered through MediaAccess |
| US-35 Submit, US-40 Delete and restore, US-41 Lock and hide | C6, second half | Another action name and object rule |
| US-02 Manage people and roles | P2 | MembershipManager writes to MemberAccess and Security |
| US-04 Data of a person, erasure | P2 | Each manager handles its own data by the rule of RetentionEngine. Waits for [[SKS-11]] |
| US-05 Settings | C2 | The manager whose behaviour the setting changes |
| US-51 to US-53 Operations | None | Not a use case of the application |
| US-60 to US-65 Later extensions | Not traced | Traced when an extension is picked |
