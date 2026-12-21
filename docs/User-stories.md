# User stories

A story with acceptance criteria for every major use case of the specification. Result of step 2 of phase 1 ([[Process and milestones]], [[SKS-46]]).

[TOC]

## Format

Each story has an ID, the sentence "As a … I want … so that …", acceptance criteria, and a line with its source in the specification, the acceptance scenario it covers and the milestone in which it is first usable with real data. Every story of M2 is first shown with mock data in M1.

Stories marked **open** depend on a decision the club has not made yet; the criteria then describe the working assumption.

## Actors

| Actor | Who | Roles on [[Roles and permissions]] |
| --- | --- | --- |
| Member | Anyone with an account who trains | Member |
| Training leader | Leads trainings and records attendance | Training leader |
| Committee member | Plans and staffs the half-year | TL-/TLA committee |
| Assistant leader | Assists; may volunteer for holiday sessions | Part of the committee |
| Author | A member who writes or edits an article | Member |
| Reviewer | Member of the Technical Commission | TK |
| Administrator | Manages people, roles and settings | Administration |
| Operator | Runs the server | None in the application |
| Guest | Trains without an account; appears only as a name | None |

One person usually holds several of these at once.

## Core use cases

The few use cases that are the essence of the product. The architecture must support each of them cleanly; they are the ones traced first as call chains ([[SKS-50]]).

| No. | Core use case | Story | Scenario |
| --- | --- | --- | --- |
| C1 | Plan a half-year | US-10 | AC-1 |
| C2 | Staff a training | US-13 | AC-2 |
| C3 | Record attendance | US-18 | AC-3 |
| C4 | Evaluate participation | US-21 | AC-4 |
| C5 | Contribute knowledge | US-30, US-38 | AC-7 |
| C6 | Review knowledge | US-36 | AC-6 |
| C7 | Find knowledge | US-33 | AC-5 |
| C8 | Keep the wrong people out | US-50 | AC-8 |

## Stories

| Area | Stories | Page |
| --- | --- | --- |
| Training | US-10 to US-26 | [[User-stories/Training-stories]] |
| Wiki | US-30 to US-41 | [[User-stories/Wiki-stories]] |
| Platform: accounts, security, operations, later extensions | US-01 to US-05, US-50 to US-53, US-60 to US-65 | [[User-stories/Platform-stories]] |

## Gaps found while writing

Writing the stories showed points the specification does not answer. They are added to the decision tasks.

| Gap | Story | Task |
| --- | --- | --- |
| Who generates a half-year: the committee or the administration? | US-10 | [[SKS-3]] |
| What a member sees of a session when leader names are hidden | US-12 | [[SKS-2]] |
| Whether a cancellation needs a reason and who is told | US-16 | [[SKS-3]] |
| What happens to recorded attendance when a session is cancelled afterwards | US-16 | [[SKS-3]] |
| Whether a guest can be linked to a person who joins later | US-18 | [[SKS-3]] |
| Whether a member sees their own numbers even if reports are restricted | US-21 | [[SKS-4]] |
| Whether a new article is visible while it is still being written | US-30 | [[SKS-5]] |
| Whether a reviewer may approve a version they wrote themselves | US-36 | [[SKS-5]] |
| How a member gets their account and what happens when they lose access to their e-mail | US-01 | [[SKS-7]] |

Each core use case is traced through the architecture on [[Call chains]], and every hop is examined on [[Threat analysis]].
