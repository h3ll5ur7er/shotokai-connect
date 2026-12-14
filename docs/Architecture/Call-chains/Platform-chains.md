# Platform chains

The misuse case C8 and two chains that are not core use cases but differ in structure from all others. Conventions, the hop types and the findings are on [[Call chains]]. The threats at each hop are on [[Chain threats]].

[TOC]

## C8 Keep the wrong people out

Story: US-50 on [[User stories]] · Actor: Person without the permission · Hops: 17

The misuse case, in three attempts: without a session, with a session but without the permission, and with the permission for the action but not for this object. The person does not use the application; they call the API directly.

```mermaid
sequenceDiagram
  autonumber
  actor P as Person without the permission
  participant API as API endpoint
  participant SEC as Security
  participant TM as TrainingManager
  participant AM as AttendanceManager
  participant TA as TrainingAccess
  participant AUD as Audit
  Note over P,AUD: Without a session
  P->>API: A request to change the leaders of a session, sent directly
  API->>SEC: Who is calling? Nobody
  API->>P: Refused. Nothing else was reached
  Note over P,AUD: Signed in, without the permission
  P->>API: The same request, with their own session
  API->>SEC: Who is calling?
  API->>TM: staffSession(caller, session, change)
  TM->>SEC: May the caller staff sessions at all? No
  TM->>AUD: Refused attempt, in its own unit of work
  TM->>P: Refused, with the same answer whether or not the session exists
  Note over P,AUD: Allowed to record, but not for this session
  P->>API: A change to the attendance of a session they do not lead
  API->>SEC: Who is calling?
  API->>AM: applyCommands(caller, session, commands)
  AM->>SEC: May the caller record at all? Yes
  AM->>TA: Read the session
  AM->>SEC: For this session? No
  AM->>AUD: Refused attempt
  AM->>P: Refused. Nothing was changed
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| | **Without a session** | | | |
| 1 | Person without the permission | API endpoint | A request to change the leaders of a session, sent directly | H2 |
| 2 | API endpoint | Security | Who is calling? Nobody | H3 |
| 3 | API endpoint | Person without the permission | Refused. Nothing else was reached | H13 |
| | **Signed in, without the permission** | | | |
| 4 | Person without the permission | API endpoint | The same request, with their own session | H2 |
| 5 | API endpoint | Security | Who is calling? | H3 |
| 6 | API endpoint | TrainingManager | staffSession(caller, session, change) | H4 |
| 7 | TrainingManager | Security | May the caller staff sessions at all? No | H5 |
| 8 | TrainingManager | Audit | Refused attempt, in its own unit of work | H9 |
| 9 | TrainingManager | Person without the permission | Refused, with the same answer whether or not the session exists | H13 |
| | **Allowed to record, but not for this session** | | | |
| 10 | Person without the permission | API endpoint | A change to the attendance of a session they do not lead | H2 |
| 11 | API endpoint | Security | Who is calling? | H3 |
| 12 | API endpoint | AttendanceManager | applyCommands(caller, session, commands) | H4 |
| 13 | AttendanceManager | Security | May the caller record at all? Yes | H5 |
| 14 | AttendanceManager | TrainingAccess | Read the session | H7 |
| 15 | AttendanceManager | Security | For this session? No | H5 |
| 16 | AttendanceManager | Audit | Refused attempt | H9 |
| 17 | AttendanceManager | Person without the permission | Refused. Nothing was changed | H13 |

Notes:

- The first question is asked before anything is read, the second once the object is known.
- The refusal is recorded although the operation itself is undone. Audit therefore has a second way of writing, outside the unit of work.

## P1 Sign in and regain access

Story: US-01 on [[User stories]] · Actor: Member · Hops: 18

Not a core use case, but every other chain starts from it and its threats are different. Signing in is a use case of MembershipManager; on all later requests the API endpoint only asks Security who is calling.

```mermaid
sequenceDiagram
  autonumber
  actor P as Member
  participant WA as Web application
  participant API as API endpoint
  participant SEC as Security
  participant MM as MembershipManager
  participant MSA as MessageAccess
  participant AUD as Audit
  Note over P,AUD: Sign in
  P->>WA: Enter e-mail address and password
  WA->>API: Send the sign-in
  API->>MM: signIn(address, password)
  MM->>SEC: Check the password and the state of the account. Create a session
  MM->>AUD: Sign-in, or failed attempt
  MM->>WA: The session cookie. The same answer for a wrong password and an unknown address
  Note over P,AUD: Lost access
  P->>WA: Ask for a link
  WA->>API: Send the address
  API->>MM: requestAccess(address)
  MM->>SEC: If an account matches: create a single-use token
  MM->>MSA: Send the link to the address of the account
  MM->>WA: The same answer whether or not an account exists
  P->>WA: Open the link from the mail
  WA->>API: Send the token
  API->>MM: redeem(token)
  MM->>SEC: Check the token and use it up. Create a session
  MM->>AUD: Access regained
  MM->>WA: The session cookie, and the request to set a new password
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| | **Sign in** | | | |
| 1 | Member | Web application | Enter e-mail address and password | H1 |
| 2 | Web application | API endpoint | Send the sign-in | H2 |
| 3 | API endpoint | MembershipManager | signIn(address, password) | H4 |
| 4 | MembershipManager | Security | Check the password and the state of the account. Create a session | H3 |
| 5 | MembershipManager | Audit | Sign-in, or failed attempt | H9 |
| 6 | MembershipManager | Web application | The session cookie. The same answer for a wrong password and an unknown address | H13 |
| | **Lost access** | | | |
| 7 | Member | Web application | Ask for a link | H1 |
| 8 | Web application | API endpoint | Send the address | H2 |
| 9 | API endpoint | MembershipManager | requestAccess(address) | H4 |
| 10 | MembershipManager | Security | If an account matches: create a single-use token | H3 |
| 11 | MembershipManager | MessageAccess | Send the link to the address of the account | H11 |
| 12 | MembershipManager | Web application | The same answer whether or not an account exists | H13 |
| 13 | Member | Web application | Open the link from the mail | H1 |
| 14 | Web application | API endpoint | Send the token | H2 |
| 15 | API endpoint | MembershipManager | redeem(token) | H4 |
| 16 | MembershipManager | Security | Check the token and use it up. Create a session | H3 |
| 17 | MembershipManager | Audit | Access regained | H9 |
| 18 | MembershipManager | Web application | The session cookie, and the request to set a new password | H13 |

Notes:

- The recovery mail does not travel through Events: a token must not sit in the event store. MembershipManager calls MessageAccess directly.
- Security keeps accounts apart from persons. One account can act for several persons; whether the club needs that for families is open ([[SKS-7]], tried in [[SKS-53]]).

## P2 A member leaves

Story: US-03 on [[User stories]] · Actor: Administrator · Hops: 14

Not a core use case. It is traced because it is the one chain in which one manager reacts to another, through an event.

```mermaid
sequenceDiagram
  autonumber
  actor P as Administrator
  participant WA as Web application
  participant API as API endpoint
  participant SEC as Security
  participant MM as MembershipManager
  participant TM as TrainingManager
  participant MA as MemberAccess
  participant TA as TrainingAccess
  participant AUD as Audit
  participant EVT as Events
  P->>WA: Deactivate the person
  WA->>API: Send the new status
  API->>SEC: Who is calling?
  API->>MM: deactivate(caller, person)
  MM->>SEC: May the caller manage people?
  MM->>MA: Set the person inactive from today
  MM->>SEC: Disable the account and end its sessions
  MM->>AUD: Person deactivated
  MM->>EVT: PersonDeactivated: person ID
  MM->>WA: Done
  EVT-)TM: PersonDeactivated
  TM->>TA: Remove the person from future sessions
  TM->>AUD: Leaders before and after
  TM->>EVT: LeaderChanged for each session
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| 1 | Administrator | Web application | Deactivate the person | H1 |
| 2 | Web application | API endpoint | Send the new status | H2 |
| 3 | API endpoint | Security | Who is calling? | H3 |
| 4 | API endpoint | MembershipManager | deactivate(caller, person) | H4 |
| 5 | MembershipManager | Security | May the caller manage people? | H5 |
| 6 | MembershipManager | MemberAccess | Set the person inactive from today | H7 |
| 7 | MembershipManager | Security | Disable the account and end its sessions | H5 |
| 8 | MembershipManager | Audit | Person deactivated | H9 |
| 9 | MembershipManager | Events | PersonDeactivated: person ID | H10 |
| 10 | MembershipManager | Web application | Done | H13 |
| 11 | Events | TrainingManager | PersonDeactivated (later, not in the same request) | H10 |
| 12 | TrainingManager | TrainingAccess | Remove the person from future sessions | H7 |
| 13 | TrainingManager | Audit | Leaders before and after | H9 |
| 14 | TrainingManager | Events | LeaderChanged for each session | H10 |

Notes:

- Past sessions, attendance and articles are not touched. Reports still show the person.
- Erasing a person (US-04) will follow the same shape: an event, and each manager deals with its own data by the rule of the RetentionEngine. It waits for [[SKS-11]].
