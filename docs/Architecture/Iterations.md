# Iterations

The record of how the architecture developed. The architecture process is iterative ([[Process and milestones]]): each iteration states what it was based on, what changed and why, and what it left open. The current state is always on [[Architecture/Services]]; this page is its history.

[TOC]

## Overview

| Iteration | Basis | Managers | Engines | Access | Result |
| --- | --- | :-: | :-: | :-: | --- |
| 0 Naive | The two modules of the specification | | | | Replaced |
| 1 Volatility-based | [[Architecture/Volatilities]] | 3 | 3 | 5 | Broke under 13 of 28 stressors |
| 2 After the stress test | 28 design stressors | 4 | 4 | 7 | Passed the gate. Residual index +0.40 (+0.18 on new stressors) |
| 3 After call chains and threat analysis | 10 call chains, 162 hops, 72 threats | 5 | 4 | 7 | Current. Not measured yet |
| 4 | Mockups, the clickable mock, stressors from the club | | | | Not started |

## Iteration 0: naive

**Basis.** The specification describes a training module and a wiki module. The first architecture mirrored that.

```text
backend/app/
  core/        configuration, database, security, audit
  people/      persons, roles, administration
  training/    settings, sessions, leaders, attendance, reports
  wiki/        articles, versions, tags, search, review, media
```

Each module had its endpoints, its logic and its tables. Roles were mapped to permissions in one place and checked per endpoint; object rules lived next to the business logic. One audit table. Notifications were postponed to Phase 2.

**Why it was replaced.** It is a decomposition by function. What is likely to change does not follow the module borders: permissions, people, notifications and retention cut across both modules, and inside `training` the rules for planning and counting were mixed with the sequence of steps. In the test on [[Architecture/Residuality-analysis]] it survives 9 of 20 unforeseen stressors.

**What was kept.** The technology proposal ([[Architecture/Backend]], [[Architecture/Frontend]], [[Architecture/Deployment]]), one deployable backend, the audit table, the generated API contract.

## Iteration 1: volatility-based

**Basis.** The 18 volatilities on [[Architecture/Volatilities]], found in the open decisions, the extension backlog, the brainstorm and the user stories.

**Structure.**

- Clients: web application, timer
- Managers: MembershipManager, TrainingManager, KnowledgeManager
- Engines: SchedulingEngine, CountingEngine, ContentEngine
- Resource access: MemberAccess, TrainingAccess, ArticleAccess, MediaAccess, SearchAccess
- Utilities: Security, Audit, Configuration, Diagnostics

**Changes against iteration 0.**

| Change | Reason |
| --- | --- |
| Layers of managers, engines and access services replace the modules | Separate what changes for different reasons: sequences, rules, storage |
| Permission decisions move out of the modules into Security | V-01 is the most volatile and least settled part |
| Planning rules and counting rules become engines | V-05 and V-08 change without the sequence of steps changing |
| Search and media get their own access services | V-11 and V-12 can change technology on their own |
| People become shared ground with their own manager | V-03 belongs to neither module |

**What the stress test found.** Of 28 design stressors it held under 5, bent under 10 and broke under 13. It had no place for telling people that something happened, none for deleting or keeping data by rule, none for an outside member directory, and it assumed a stable connection, a single editor at a time and a guest who stays a guest.

## Iteration 2: after the stress test

**Basis.** The residues of the 28 design stressors.

**Changes against iteration 1.**

| Change | From stressors | Reason |
| --- | --- | --- |
| NotificationManager, Events and MessageAccess added | S5, S6, S14, S20 | Telling people cuts across both modules; managers must not call each other |
| RetentionEngine added; erase sequence in MembershipManager | S3, S19, S26 | Nobody owned deletion and retention |
| DirectoryAccess added; generic outside reference on the person | S2 | The member directory is an outside system that can be replaced |
| Security: policy as data, field visibility, scopes on role assignments, revocable sessions, password always available | S1, S8, S13, S14 | Permissions move, groups differ, mail fails |
| Attendance as repeatable commands; version numbers on sessions; client queue | S4, S21 | No reception, two editors |
| "Held" and "attendance recorded" separated; list can be moved; bulk changes; re-plan from a date | S5, S6, S7, S28 | Reality departs from the plan |
| Entries linkable to a person; name as shown is copied; entry has a state | S23, S26 | Guests become members; attendance may be announced |
| Moderation in KnowledgeManager; format recorded per version; publishing copies the approved version | S10, S17, S24 | Disputes, editor change, public traffic |
| Media on their own volume with quota; files can be withdrawn | S3, S11 | A full disk must not stop the training module |
| Operations: club-owned accounts, runbook, administrator from the command line, dump before migration | S12, S25, S27 | The system must outlive its operator |
| Further clients named: feeds and public pages, import and sync jobs | S2, S24 | Managers must not assume the web application |

**Measurement.** Against 20 stressors written independently of the design: iteration 0 survives 9, iteration 2 survives 17. Residual index +0.40; +0.18 on the eleven stressors that do not repeat a design stressor. Details and limits: [[Architecture/Residuality-analysis]].

**Complexity.** Four services are blocked by missing decisions, five questions need a probe: [[Architecture/Cynefin-assessment]].

**Left open.**

- T15: an account is assumed to be one person with one e-mail address.
- T1, T9: a person has no qualifications; there are no outside report formats.
- T13: nothing discourages or detects a shared login.
- The judgement of survival was made by the designer and should be repeated by a second person.
- No call chain has been traced yet, so it is not shown that each core use case passes through the services without breaking a rule of the structure.

## Gate

Before call chains and STRIDE ([[SKS-50]], [[SKS-51]]) are worked out on it, iteration 2 needs an explicit decision: good enough to continue, or rework first.

| Date | Decision | By | Notes |
| --- | --- | --- | --- |
| 13 December 2026 | Iteration 2 is good enough to trace call chains on | Project owner | The three open failures are carried forward, not reworked first |

## Iteration 3: after call chains and threat analysis

**Basis.** Ten call chains with 162 hops ([[Call chains]]) and the STRIDE analysis of each hop, 72 threats ([[Threat analysis]]). The chains were traced on iteration 2; what they exposed was changed at once.

**Changes against iteration 2, from the call chains.**

| Change | Found in | Reason |
| --- | --- | --- |
| TrainingManager is split: TrainingManager for the plan and the life of a session, AttendanceManager for recording and evaluating | C1, C2 against C3, C4 | One manager enclosed two volatilities whose chains share no collaborator but the storage. It was also the service under most pressure in the stress test. |
| Engines are pure: they call nothing | C1, C4 to C7 | No chain needed an engine to read data. The rule that allowed it only made engines harder to test. |
| A manager operation is the unit of work | All changing chains | Nothing said who holds the stored change, the audit entry and the event together. |
| Security keeps accounts, sessions, role assignments and the policy; MemberAccess keeps persons; an account is not a person | All chains | Security needed roles on every request and would have had to call an access service, against the rules. |
| Signing in and regaining access belong to MembershipManager | P1 | The use case had no manager. |
| Security is asked twice and answers with more than yes or no | C2, C3, C4, C7, C8 | The object rule needs the object; reports and searches need a restriction; answers need a list of visible fields. |
| A session keeps its origin | C1 | Generating a plan again could not recognise a session that had been moved. |
| "Held" is a stored fact | C3, C4 | Two managers need it and must agree. |
| Audit can write on its own for refusals; it stores two times for entries from a phone | C8, C3 | A refusal is recorded although its unit of work is undone; a phone's clock is not evidence. |
| Review decisions name the exact version | C6 | Otherwise unseen text is approved. |
| Each manager maintains its own settings | US-05 | System settings had no owner. |

**Changes from the threat analysis.**

| Change | Threats |
| --- | --- |
| Uploaded files are never delivered so that a browser runs them with the application's rights | TH-28 |
| The database user of the application can add to the audit, not change it | TH-26, TH-34 |
| Events carry IDs only; the recovery mail bypasses Events | TH-38, TH-14 |
| Only Security creates the caller | TH-16, TH-06 |
| The phone's storage is a resource with rules of its own | TH-44, TH-56 |
| Requests are limited at the proxy and in Security | TH-10, TH-13, TH-43 |
| Outside media load only from an allow list or after a click | TH-61 |
| "Not found" and "not allowed" are one answer | TH-09, TH-49 |

**Check against the guidelines of the method.** Five managers is the upper end of what IDesign recommends for a system without subsystems. The split was made anyway because the two halves change for different reasons and are tried by different people (the committee and the leaders). If the count grows further, the wiki services become a subsystem of their own.

**Not measured.** Iteration 3 has no residual index. The test set of iteration 2 is spent, and a new one should come from the club ([[SKS-48]]).

**Left open.**

- T15, families and shared addresses: the structure now allows an account to act for several persons; sign-in and audit for that case are not designed ([[SKS-53]]).
- T1, T9, qualifications of leaders: open ([[SKS-3]]).
- T13, shared logins: an organisational answer is proposed, the decision is open ([[SKS-2]]).
- The judgement of survival and the threat analysis were both made by the designer. Each needs a second person.
- Public pages, calendar feeds and the outside directory have no call chain and no threat analysis. They must get both before they are built.

## Iteration 4

Not started. Inputs so far:

1. Ten blind spots from the mockups ([[Mockups]]). Three touch the structure: the start view is put together from two managers; writing needs a working copy that is not a version; the recording sheet needs to know who can lead.
2. What the clickable mock shows in the hands of leaders, authors and reviewers ([[SKS-61]]).
3. The findings of the spikes ([[SKS-52]] to [[SKS-58]]).
4. A fresh set of stressors from the club, and the first measurement of the current architecture against them.
5. What building the skeleton showed: where the two permission questions are asked, three modules that belong to no layer, passages as the unit of search ([[Development]]).
