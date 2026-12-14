# Training chains

Call chains of the training use cases C1 to C4. Conventions, the hop types and the findings are on [[Call chains]]. The threats at each hop are on [[Chain threats]].

[TOC]

## C1 Plan a half-year

Story: US-10 on [[User stories]] · Actor: Committee member · Hops: 19

Two requests: a preview that changes nothing, and the confirmation. The plan is computed again at confirmation, never taken from the preview.

```mermaid
sequenceDiagram
  autonumber
  actor P as Committee member
  participant WA as Web application
  participant API as API endpoint
  participant SEC as Security
  participant TM as TrainingManager
  participant SE as SchedulingEngine
  participant TA as TrainingAccess
  participant AUD as Audit
  participant EVT as Events
  Note over P,EVT: Preview
  P->>WA: Choose the half-year, ask for a preview
  WA->>API: Request the preview for the period
  API->>SEC: Who is calling?
  API->>TM: previewPlan(caller, period)
  TM->>SEC: May the caller generate plans?
  TM->>TA: Read slots, holidays, breaks and the sessions that exist in the period
  TM->>SE: plan(period, rules, existing sessions): sessions to create, dates left out and why
  TM->>WA: The preview
  Note over P,EVT: Confirmation
  P->>WA: Confirm
  WA->>API: Request the generation for the period
  API->>SEC: Who is calling?
  API->>TM: generatePlan(caller, period)
  TM->>SEC: May the caller generate plans?
  TM->>TA: Read the rules and the existing sessions again
  TM->>SE: plan(...) again
  TM->>TA: Store the new sessions, each with its origin
  TM->>AUD: Plan generated: who, period, number of sessions
  TM->>EVT: PlanGenerated
  TM->>WA: Summary
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| | **Preview** | | | |
| 1 | Committee member | Web application | Choose the half-year, ask for a preview | H1 |
| 2 | Web application | API endpoint | Request the preview for the period | H2 |
| 3 | API endpoint | Security | Who is calling? | H3 |
| 4 | API endpoint | TrainingManager | previewPlan(caller, period) | H4 |
| 5 | TrainingManager | Security | May the caller generate plans? | H5 |
| 6 | TrainingManager | TrainingAccess | Read slots, holidays, breaks and the sessions that exist in the period | H7 |
| 7 | TrainingManager | SchedulingEngine | plan(period, rules, existing sessions): sessions to create, dates left out and why | H6 |
| 8 | TrainingManager | Web application | The preview | H13 |
| | **Confirmation** | | | |
| 9 | Committee member | Web application | Confirm | H1 |
| 10 | Web application | API endpoint | Request the generation for the period | H2 |
| 11 | API endpoint | Security | Who is calling? | H3 |
| 12 | API endpoint | TrainingManager | generatePlan(caller, period) | H4 |
| 13 | TrainingManager | Security | May the caller generate plans? | H5 |
| 14 | TrainingManager | TrainingAccess | Read the rules and the existing sessions again | H7 |
| 15 | TrainingManager | SchedulingEngine | plan(...) again | H6 |
| 16 | TrainingManager | TrainingAccess | Store the new sessions, each with its origin | H7 |
| 17 | TrainingManager | Audit | Plan generated: who, period, number of sessions | H9 |
| 18 | TrainingManager | Events | PlanGenerated | H10 |
| 19 | TrainingManager | Web application | Summary | H13 |

Notes:

- SchedulingEngine reads nothing itself. The manager hands it the rules and the existing sessions.
- A session that was moved to another date keeps its origin, so a second generation does not create it again on the original date.
- Who may generate is open ([[SKS-3]]).

## C2 Staff a training

Story: US-13 on [[User stories]] · Actor: Committee member · Hops: 14

The same chain serves a leader who enters themselves (US-14, US-15); only the object rule at step 7 differs. The list of people who can be chosen is read beforehand through a reading chain like C7.

```mermaid
sequenceDiagram
  autonumber
  actor P as Committee member
  participant WA as Web application
  participant API as API endpoint
  participant SEC as Security
  participant TM as TrainingManager
  participant NM as NotificationManager
  participant MA as MemberAccess
  participant TA as TrainingAccess
  participant MSA as MessageAccess
  participant AUD as Audit
  participant EVT as Events
  P->>WA: Open the session, choose a leader, save
  WA->>API: Change the leaders of the session: person, expected version, command ID
  API->>SEC: Who is calling?
  API->>TM: staffSession(caller, session, change)
  TM->>SEC: May the caller staff sessions at all?
  TM->>TA: Read the session
  TM->>SEC: May the caller put this person on this session?
  TM->>MA: Does the person exist and are they active?
  TM->>TA: Staff the session: assignment with its own ID and revision, refused if the version is stale
  TM->>AUD: Leaders before and after
  TM->>EVT: LeaderChanged: session ID, assignment ID, revision
  TM->>WA: The session, with the fields the caller may see
  EVT-)NM: LeaderChanged (M3: invitation or update)
  NM->>MSA: Send to the leader (M3)
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| 1 | Committee member | Web application | Open the session, choose a leader, save | H1 |
| 2 | Web application | API endpoint | Change the leaders of the session: person, expected version, command ID | H2 |
| 3 | API endpoint | Security | Who is calling? | H3 |
| 4 | API endpoint | TrainingManager | staffSession(caller, session, change) | H4 |
| 5 | TrainingManager | Security | May the caller staff sessions at all? | H5 |
| 6 | TrainingManager | TrainingAccess | Read the session | H7 |
| 7 | TrainingManager | Security | May the caller put this person on this session? | H5 |
| 8 | TrainingManager | MemberAccess | Does the person exist and are they active? | H7 |
| 9 | TrainingManager | TrainingAccess | Staff the session: assignment with its own ID and revision, refused if the version is stale | H7 |
| 10 | TrainingManager | Audit | Leaders before and after | H9 |
| 11 | TrainingManager | Events | LeaderChanged: session ID, assignment ID, revision | H10 |
| 12 | TrainingManager | Web application | The session, with the fields the caller may see | H13 |
| 13 | Events | NotificationManager | LeaderChanged (M3: invitation or update) (later, not in the same request) | H10 |
| 14 | NotificationManager | MessageAccess | Send to the leader (M3) | H11 |

Notes:

- The status open or staffed is not stored; it follows from the assignments.
- Whether leaders may enter themselves is open ([[SKS-2]]). The policy holds the rule; the chain does not change.

## C3 Record attendance

Story: US-18 on [[User stories]] · Actor: Training leader · Hops: 21

Three stretches in time: loading the sheet while there is a connection, recording in the hall with or without one, and sending when a connection exists. Corrections (US-19) use the last stretch.

```mermaid
sequenceDiagram
  autonumber
  actor P as Training leader
  participant WA as Web application
  participant DEV as Phone storage
  participant API as API endpoint
  participant SEC as Security
  participant AM as AttendanceManager
  participant MA as MemberAccess
  participant TA as TrainingAccess
  participant AUD as Audit
  participant EVT as Events
  Note over P,EVT: Before the training, with a connection
  WA->>API: Request the recording sheet for today's session
  API->>SEC: Who is calling?
  API->>AM: getRecordingSheet(caller, session)
  AM->>SEC: May the caller record for this session?
  AM->>TA: Read the session and its entries so far
  AM->>MA: The roster: names and IDs only
  AM->>WA: The sheet
  WA->>DEV: Keep the sheet
  Note over P,EVT: In the hall, possibly without a connection
  P->>WA: Tick members, type guests, name who led, save
  WA->>DEV: Queue one command per change, each with its own ID
  Note over P,EVT: As soon as there is a connection
  WA->>API: Send the queued commands
  API->>SEC: Who is calling?
  API->>AM: applyCommands(caller, session, commands)
  AM->>TA: Read the session
  AM->>SEC: May the caller record for this session, now?
  AM->>MA: Were the persons active on the day? Names as shown
  AM->>TA: Add and remove participants, safe to repeat by command ID. Set who led. Mark the session as recorded and held
  AM->>AUD: One entry per command, with server time and the time the phone reported
  AM->>EVT: AttendanceRecorded: session ID
  AM->>WA: The list as it now stands, merged with what others entered
  WA->>DEV: Remove the commands that arrived
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| | **Before the training, with a connection** | | | |
| 1 | Web application | API endpoint | Request the recording sheet for today's session | H2 |
| 2 | API endpoint | Security | Who is calling? | H3 |
| 3 | API endpoint | AttendanceManager | getRecordingSheet(caller, session) | H4 |
| 4 | AttendanceManager | Security | May the caller record for this session? | H5 |
| 5 | AttendanceManager | TrainingAccess | Read the session and its entries so far | H7 |
| 6 | AttendanceManager | MemberAccess | The roster: names and IDs only | H7 |
| 7 | AttendanceManager | Web application | The sheet | H13 |
| 8 | Web application | Phone storage | Keep the sheet | H12 |
| | **In the hall, possibly without a connection** | | | |
| 9 | Training leader | Web application | Tick members, type guests, name who led, save | H1 |
| 10 | Web application | Phone storage | Queue one command per change, each with its own ID | H12 |
| | **As soon as there is a connection** | | | |
| 11 | Web application | API endpoint | Send the queued commands | H2 |
| 12 | API endpoint | Security | Who is calling? | H3 |
| 13 | API endpoint | AttendanceManager | applyCommands(caller, session, commands) | H4 |
| 14 | AttendanceManager | TrainingAccess | Read the session | H7 |
| 15 | AttendanceManager | Security | May the caller record for this session, now? | H5 |
| 16 | AttendanceManager | MemberAccess | Were the persons active on the day? Names as shown | H7 |
| 17 | AttendanceManager | TrainingAccess | Add and remove participants, safe to repeat by command ID. Set who led. Mark the session as recorded and held | H7 |
| 18 | AttendanceManager | Audit | One entry per command, with server time and the time the phone reported | H9 |
| 19 | AttendanceManager | Events | AttendanceRecorded: session ID | H10 |
| 20 | AttendanceManager | Web application | The list as it now stands, merged with what others entered | H13 |
| 21 | Web application | Phone storage | Remove the commands that arrived | H12 |

Notes:

- Commands are per entry, not a whole list. Two phones recording the same training merge: adding the same person twice gives one entry.
- The queue must survive a new sign-in. A session can expire while the phone is offline.
- What happens to commands that arrive for a session cancelled in the meantime is open ([[SKS-3]]).
- This chain touches the most services of all: the knot the stress test pointed at.

## C4 Evaluate participation

Story: US-21 on [[User stories]] · Actor: Committee member · Hops: 9

A reading chain. A member reading their own numbers (US-22) uses the same chain; Security answers step 5 with "only your own". Opening the sessions behind a number is the same chain with a person named.

```mermaid
sequenceDiagram
  autonumber
  actor P as Committee member
  participant WA as Web application
  participant API as API endpoint
  participant SEC as Security
  participant AM as AttendanceManager
  participant CE as CountingEngine
  participant MA as MemberAccess
  participant TA as TrainingAccess
  P->>WA: Choose the period
  WA->>API: Request the participation report: from, to
  API->>SEC: Who is calling?
  API->>AM: evaluate(caller, period)
  AM->>SEC: May the caller read reports, and about whom?
  AM->>TA: The facts of the period: sessions held and cancelled, entries, who led
  AM->>CE: count(facts, counting rules)
  AM->>MA: Names of the persons counted, former members included
  AM->>WA: Visits and trainings led per person, and the rule used
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| 1 | Committee member | Web application | Choose the period | H1 |
| 2 | Web application | API endpoint | Request the participation report: from, to | H2 |
| 3 | API endpoint | Security | Who is calling? | H3 |
| 4 | API endpoint | AttendanceManager | evaluate(caller, period) | H4 |
| 5 | AttendanceManager | Security | May the caller read reports, and about whom? | H5 |
| 6 | AttendanceManager | TrainingAccess | The facts of the period: sessions held and cancelled, entries, who led | H7 |
| 7 | AttendanceManager | CountingEngine | count(facts, counting rules) | H6 |
| 8 | AttendanceManager | MemberAccess | Names of the persons counted, former members included | H7 |
| 9 | AttendanceManager | Web application | Visits and trainings led per person, and the rule used | H13 |

Notes:

- Nothing is stored. The numbers are counted from the facts each time.
- Security answers with a restriction, not with yes or no. The manager hands the restriction to TrainingAccess.
