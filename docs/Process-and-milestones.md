# Process and milestones

How the project gets from the specification to running software. Phase 1 is design work and ends with GUI mockups; coding follows in four milestones.

[TOC]

## Phase 1: design before code

| Step | What happens | Result | Task | State |
| --- | --- | --- | --- | --- |
| 1 Brainstorm | Which further features would be handy in an application like this? | [[Feature ideas]] | [[SKS-45]] | First pass, to review |
| 2 User stories | A story with acceptance criteria for every major use case | [[User stories]] | [[SKS-46]] | First pass, to review |
| 3 Architecture | Find the volatilities, encapsulate them, get a service architecture (IDesign method). Challenge it with stressors and quantify it with residuality theory. | [[Architecture/Volatilities]], [[Architecture/Services]], [[Architecture/Residuality-analysis]] | [[SKS-47]], [[SKS-48]] | Iteration 3 |
| 4 Complexity | Place each service in a Cynefin domain to find missing constraints | [[Architecture/Cynefin-assessment]] | [[SKS-49]] | First pass, to review |
| **Gate** | **The architecture is good enough to continue** | Decision recorded on [[Architecture/Iterations]] | | **Passed on 13 December 2026** |
| 5 Call chains | For each user story: which services are touched, in which order, by whom | [[Call chains]] | [[SKS-50]] | First pass, to review |
| 6 STRIDE | A STRIDE analysis for every hop of the call chains | [[Threat analysis]], [[Chain threats]], [[Threat register]] | [[SKS-51]] | First pass, to review |
| 7 Mockups | GUI mockups to find blind spots in architecture and design | [[Mockups]] | [[SKS-10]] | First set, to review |

Rules for this phase:

- **The architecture process is iterative.** Each iteration is recorded on [[Architecture/Iterations]] with what changed and why. Steps 3 and 4 are repeated whenever user stories, stressors, call chains, threats or mockups show a gap.
- **Everything is documented in this wiki.** A result that is only in someone's head or in a chat does not count.
- **Brainstormed features are candidates, not scope.** They feed the volatility analysis, because they show where the product is likely to grow. They become scope only when the club picks them.

```mermaid
flowchart TD
  brainstorm[1 Brainstorm] --> stories[2 User stories]
  stories --> arch[3 Architecture<br>volatilities, services, residuality]
  arch --> cynefin[4 Cynefin per service]
  cynefin --> gate{Happy with the<br>architecture?}
  gate -- no --> arch
  gate -- yes --> chains[5 Call chains]
  chains --> stride[6 STRIDE per hop]
  stride -- gap found --> arch
  stride --> mockups[7 GUI mockups]
  mockups -- blind spot --> stories
  mockups --> m0[M0 Spikes]
  m0 --> m1[M1 Clickable mock]
  m1 --> m2[M2 Integrated with data]
  m2 --> m3[M3 Optional features]
```

## Coding milestones

> [!NOTE]
> On 21 December 2026 the project owner decided not to wait for the club over the holidays: a skeleton of the whole stack was built ahead of M0, with two use cases cut through all layers and a demo for the club ([[Development]]). It takes work from M1 (scaffold, first screens with demo data) and M2 (backend, contract, hosting) and answers part of the spikes. The milestones stay as they are; the skeleton is either the start of M1 and M2 or thrown away ([[SKS-63]]).

| Milestone | Purpose | Contains | Done when |
| --- | --- | --- | --- |
| **M0 Spiking and derisking** | Remove the technical unknowns before committing to a design | The spikes that the Cynefin assessment calls for: [[SKS-52]] to [[SKS-58]], plus the checks [[SKS-8]] and [[SKS-9]] | Every spike has a written finding and the decisions it informs are made |
| **M1 Clickable mock** | A proof of concept people can click through, with mock data and no backend | Repository and Angular scaffold ([[SKS-12]], [[SKS-14]]), the training and wiki flows ([[SKS-59]], [[SKS-60]]), walk-through with the club ([[SKS-61]]) | The club has clicked through the core use cases and the feedback is recorded |
| **M2 Integrated with data** | The real thing: backend, database, login, permissions, hosting | Epics `Foundation`, `Training MVP` and `Wiki MVP` | The acceptance scenarios pass on the production system |
| **M3 Advanced optional features** | Comfort, integrations and picked ideas | Epics `Phase 2` and `Extension backlog`, plus picked [[Feature ideas]] | Per feature |

The task folders follow the milestones: `Phase 1 Architecture`, `Decisions`, `M0 Spikes`, `M1 Clickable mock`, `M2 Integrated with data` and `M3 Optional features`.

> [!NOTE]
> M2 holds both MVPs of the specification. The training module comes first; the wiki module is estimated and delivered separately, as the specification asks. If the wiki should move to its own milestone, split M2.

The feature tasks in M2 describe a feature end to end, screens included. Screens built in M1 with mock data are ticked off there; M2 then connects them to the backend.

## How this maps to the specification

The specification recommends its own sequence ([[Product overview]]). It fits into the plan like this:

| Specification | Here |
| --- | --- |
| 1 Clarify the open business decisions | Epic `Decisions`, running alongside phase 1. The Cynefin assessment shows which decisions block which service. |
| 2 Clickable UI drafts for calendar, attendance, reports and wiki | Step 7 (mockups) and M1 (clickable mock) |
| 3 Estimate and implement the training MVP | M2, first part |
| 4 Estimate the wiki MVP separately | M2, second part |
| 5 Integrations by priority | M3 |

## Methods used

| Method | Used for | Reference |
| --- | --- | --- |
| IDesign, volatility-based decomposition | Deriving services from what is likely to change, not from the list of functions | Juval Löwy, *Righting Software* |
| Residuality theory | Stressing the architecture and measuring whether it improved | Barry O'Reilly, *Residues: Time, Change, and Uncertainty in Software Architecture* |
| Cynefin | Judging how well understood each service's problem is, and which constraints are missing | Dave Snowden |
| STRIDE | Threats per hop: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege | Microsoft threat modelling |
