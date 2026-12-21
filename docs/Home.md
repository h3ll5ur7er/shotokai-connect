# Home

**Shotokai Connect** is a responsive web application for the karate club Shotokai. It replaces the Excel sheet used to plan training leaders and the Google Forms used to record attendance, and adds a club-internal wiki for karate knowledge.

Two modules, one club, one workflow:

| Module | Covers |
| --- | --- |
| **01 Training** | Half-year planning, leader assignment, attendance, statistics |
| **02 Wiki** | Articles, media, search, technical review |

## Where to start

| Page | What it answers |
| --- | --- |
| [[Product overview]] | Why the product exists and what is in which delivery package |
| [[Process and milestones]] | The plan: design steps of phase 1, the gate, coding milestones M0 to M3 |
| [[Training module]] | Requirements TR-01 to TR-04 and the training workflow |
| [[Wiki module]] | Requirements WK-01 to WK-04 and the article lifecycle |
| [[Roles and permissions]] | User groups and the permission matrix |
| [[Domain model]] | Business objects and their relations |
| [[Nonfunctional requirements]] | Mobile use, security, data protection, media, operations |
| [[Acceptance scenarios]] | The scenarios the club uses to accept the delivery |
| [[Open decisions]] | What must be clarified with the club before estimating |
| [[Extension backlog]] | Phase 2 and later ideas BL-01 to BL-09 |
| [[Feature ideas]] | Brainstormed features beyond the specification; candidates, not scope |
| [[User stories]] | A story with acceptance criteria for every major use case |
| [[Architecture]] | Volatilities, services, stress test, complexity, technology, deployment |
| [[Call chains]] | Each core use case traced through the services, hop by hop |
| [[Threat analysis]] | STRIDE for every hop, with the register of threats and their answers |
| [[Mockups]] | GUI mockups of the core use cases, and the blind spots they exposed |
| [[Development]] | What is built, how the code is organised, how to run and change it |
| [[Glossary]] | German club terms and the English names used in code and docs |

## Status

- The requirements are a **draft for alignment** (Fachkonzept version 1.0, 12 December 2026). Open decisions are marked as such and tracked as tasks in the `Decisions` epic.
- The project is in **phase 1: design before code** ([[Process and milestones]]). Brainstorm, user stories, the architecture (iteration 3), the complexity assessment, the call chains and the threat analysis are written. A first set of GUI mockups is drawn. All of it waits for review by the club.
- A report for the club on where the project stands is in `report/`.
- **A skeleton is built** while the club's answers are out: backend, frontend, contract, proxy and database, with the training calendar and the wiki search cut through all layers, and a backend-free demo for the club to try ([[Development]]). Whether the project builds on it or starts again is decided when the answers are in ([[SKS-63]]).
- Work is planned as tasks in the epics `Phase 1 Architecture`, `Decisions`, `M0 Spikes`, `M1 Clickable mock`, `M2 Integrated with data` and `M3 Optional features`.

## Source

The requirements come from the German specification [[docs/Shotokai_Fachkonzept.docx|Shotokai_Fachkonzept.docx]] (client: Karateverein Shotokai, addressed to the developer). The wiki restates it in English and is the place to keep it current; the Word file stays as the original reference. Where the wiki adds an interpretation or a technical proposal that the specification does not contain, it says so.

Conventions:

- Requirement IDs (`TR-01`, `WK-03`, `BL-05`) are the ones of the specification. Acceptance scenarios (`AC-1` …), user stories (`US-10` …), feature ideas (`F-01` …), volatilities (`V-01` …), stressors (`S1` …, `T1` …), call chains (`C1` …), hop types (`H1` …) and threats (`TH-01` …) were numbered here.
- Documentation and code are in English. The user interface is German; see [[Glossary]] for the terms.
