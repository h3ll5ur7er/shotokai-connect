# Chain threats

The STRIDE analysis for every hop of every call chain ([[SKS-51]]). Each row is one hop of a chain on [[Training chains]], [[Wiki chains]] or [[Platform chains]]; the numbers match the diagrams there.

A cell lists the threats that apply at that hop, by their number in the [[Threat register]]. Threats in **bold** are particular to this hop of this use case; the others come with the type of the hop and are explained once on [[Threat analysis]]. An empty cell means the type of hop has no threat of that kind, for the reason given there.

S spoofing · T tampering · R repudiation · I information disclosure · D denial of service · E elevation of privilege

[TOC]

## C1 Plan a half-year

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Committee member → Web application | H1 | TH-01 | TH-03 |  |  |  | TH-03 |
| 2 | Web application → API endpoint | H2 | TH-04, TH-12 | TH-06 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 3 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 4 | API endpoint → TrainingManager | H4 |  |  |  |  |  | TH-16 |
| 5 | TrainingManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 6 | TrainingManager → TrainingAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 7 | TrainingManager → SchedulingEngine | H6 |  | TH-21, **TH-51** |  |  | TH-22, **TH-51** |  |
| 8 | TrainingManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 9 | Committee member → Web application | H1 | TH-01 | TH-03 | TH-02 |  |  | TH-03 |
| 10 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07, **TH-51** |  | TH-08, TH-09 | TH-10, **TH-51** | TH-11 |
| 11 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 12 | API endpoint → TrainingManager | H4 |  |  |  |  |  | TH-16 |
| 13 | TrainingManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 14 | TrainingManager → TrainingAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 15 | TrainingManager → SchedulingEngine | H6 |  | TH-21 |  |  | TH-22 |  |
| 16 | TrainingManager → TrainingAccess | H7 |  | TH-23, TH-24, TH-26, **TH-51** | TH-26 | TH-25 | TH-27, **TH-51** |  |
| 17 | TrainingManager → Audit | H9 |  | TH-34 | TH-33, TH-36 | TH-35 |  |  |
| 18 | TrainingManager → Events | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |
| 19 | TrainingManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |

Particular to this use case:

- **TH-51** A plan is generated twice or for the wrong period, or confirmed on an outdated preview; the calendar is flooded. *Answer:* Each generated session keeps its origin and is created once. The plan is computed again at confirmation. Generated sessions that nobody touched can be removed again. ([[SKS-20]])

## C2 Staff a training

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Committee member → Web application | H1 | TH-01 | TH-03 | TH-02 |  |  | TH-03 |
| 2 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 3 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 4 | API endpoint → TrainingManager | H4 |  |  |  |  |  | TH-16 |
| 5 | TrainingManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 6 | TrainingManager → TrainingAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 7 | TrainingManager → Security | H5 | **TH-52** | TH-18, **TH-52** | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 8 | TrainingManager → MemberAccess | H7 |  | TH-23, **TH-53** |  | TH-25 | TH-27 |  |
| 9 | TrainingManager → TrainingAccess | H7 |  | TH-23, TH-24, TH-26 | TH-26 | TH-25 | TH-27 |  |
| 10 | TrainingManager → Audit | H9 |  | TH-34 | TH-33, TH-36 | TH-35 |  |  |
| 11 | TrainingManager → Events | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |
| 12 | TrainingManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 13 | Events → NotificationManager | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |
| 14 | NotificationManager → MessageAccess | H11 | TH-40 |  |  | TH-41, TH-43 | TH-43, TH-42 |  |

Particular to this use case:

- **TH-52** Someone enters another person as leader without their knowledge, or removes them. *Answer:* The change is audited. Leaders see their own sessions. A notice on assignment follows with the notifications. ([[SKS-22]], [[SKS-36]])
- **TH-53** A person who has left, or who is no leader, is entered as leader. *Answer:* The person is checked at assignment. Deactivation removes them from future sessions. ([[SKS-22]])

## C3 Record attendance

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Web application → API endpoint | H2 | TH-04, TH-12 | TH-06 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 2 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 3 | API endpoint → AttendanceManager | H4 |  |  |  |  |  | TH-16 |
| 4 | AttendanceManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 5 | AttendanceManager → TrainingAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 6 | AttendanceManager → MemberAccess | H7 |  | TH-23 |  | TH-25, **TH-56** | TH-27 |  |
| 7 | AttendanceManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 8 | Web application → Phone storage | H12 |  | TH-45, TH-47 | TH-46 | TH-44, **TH-56** | TH-46 |  |
| 9 | Training leader → Web application | H1 | TH-01 | TH-03, **TH-54**, **TH-57** | TH-02, **TH-54** | **TH-57** |  | TH-03 |
| 10 | Web application → Phone storage | H12 |  | TH-45, TH-47 | TH-46 | TH-44 | TH-46 |  |
| 11 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 12 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 13 | API endpoint → AttendanceManager | H4 |  |  |  |  |  | TH-16 |
| 14 | AttendanceManager → TrainingAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 15 | AttendanceManager → Security | H5 |  | TH-18, **TH-55** | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 16 | AttendanceManager → MemberAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 17 | AttendanceManager → TrainingAccess | H7 |  | TH-23, TH-24, TH-26, **TH-55**, **TH-57** | TH-26 | TH-25, **TH-57** | TH-27 |  |
| 18 | AttendanceManager → Audit | H9 |  | TH-34, **TH-54** | TH-33, TH-36, **TH-54** | TH-35 |  |  |
| 19 | AttendanceManager → Events | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |
| 20 | AttendanceManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 21 | Web application → Phone storage | H12 |  | TH-45, TH-47 | TH-46 | TH-44 | TH-46 |  |

Particular to this use case:

- **TH-56** The member list on every leader's phone exposes more people than the leader needs. *Answer:* Names only. Limited to the leader's scope once training types differ. ([[SKS-24]])
- **TH-54** People are recorded who were not there, or lists are filled in from memory weeks later. It matters once numbers decide money or gradings. *Answer:* The list shows who recorded it and when; late lists are marked. Members can read the lists. Corrections are audited. ([[SKS-24]], [[SKS-25]])
- **TH-57** The guest field is used for long text or for personal details of people who never agreed to be stored. *Answer:* A name only, with a length limit. Guest names follow a retention rule. ([[SKS-24]], [[SKS-11]])
- **TH-55** Attendance is recorded for a session the person does not lead, a cancelled one, or one in the future. *Answer:* Object rule and state rule in the manager. Nothing can be recorded before a session starts. ([[SKS-24]])

## C4 Evaluate participation

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Committee member → Web application | H1 | TH-01 | TH-03 |  |  |  | TH-03 |
| 2 | Web application → API endpoint | H2 | TH-04, TH-12 | TH-06 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 3 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 4 | API endpoint → AttendanceManager | H4 |  |  |  |  |  | TH-16 |
| 5 | AttendanceManager → Security | H5 |  | TH-18 | TH-20 | TH-19, **TH-58** |  | TH-17, TH-18, TH-20 |
| 6 | AttendanceManager → TrainingAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 7 | AttendanceManager → CountingEngine | H6 |  | TH-21, **TH-59** |  |  | TH-22 |  |
| 8 | AttendanceManager → MemberAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 9 | AttendanceManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50, **TH-58** |  | TH-48 |

Particular to this use case:

- **TH-58** Reports and their drill-down show a person's attendance pattern to people who should not see it. *Answer:* Security answers for whom the caller may read: everyone or themselves. The drill-down follows the same answer. ([[SKS-25]], [[SKS-4]])
- **TH-59** A counting rule is changed later and past numbers change with it. *Answer:* Rule changes are audited with their date; a report states the rule it used. ([[SKS-25]])

## C5 Contribute knowledge

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Author → Web application | H1 | TH-01 | TH-03 | TH-02 |  |  | TH-03 |
| 2 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 3 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 4 | API endpoint → KnowledgeManager | H4 |  |  |  |  |  | TH-16 |
| 5 | KnowledgeManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 6 | KnowledgeManager → MediaAccess | H8 |  | TH-28, TH-32, **TH-62** |  | TH-29, TH-31 | TH-30 | TH-28 |
| 7 | KnowledgeManager → Audit | H9 |  | TH-34 | TH-33, TH-36 | TH-35 |  |  |
| 8 | KnowledgeManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 9 | Author → Web application | H1 | TH-01 | TH-03 | TH-02 |  |  | TH-03 |
| 10 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 11 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 12 | API endpoint → KnowledgeManager | H4 |  |  |  |  |  | TH-16 |
| 13 | KnowledgeManager → ArticleAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 14 | KnowledgeManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 15 | KnowledgeManager → ContentEngine | H6 |  | TH-21 |  | **TH-61** | TH-22 |  |
| 16 | KnowledgeManager → MediaAccess | H8 |  | TH-28, TH-32 |  | TH-29, TH-31 | TH-30 | TH-28 |
| 17 | KnowledgeManager → ArticleAccess | H7 |  | TH-23, TH-24, TH-26, **TH-60**, **TH-62** | TH-26 | TH-25 | TH-27 |  |
| 18 | KnowledgeManager → SearchAccess | H7 |  | TH-23, TH-24, TH-26 | TH-26 | TH-25 | TH-27 |  |
| 19 | KnowledgeManager → Audit | H9 |  | TH-34 | TH-33, TH-36 | TH-35 |  |  |
| 20 | KnowledgeManager → Events | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |
| 21 | KnowledgeManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |

Particular to this use case:

- **TH-62** Abusive, unlawful or copyrighted material is posted. *Answer:* The uploader confirms the right to use it. An article can be locked, a version hidden, a file withdrawn. ([[SKS-32]], [[SKS-29]])
- **TH-61** Embedded media from outside hosts tell those hosts who reads which article. *Answer:* Outside media load only from an allow list, or after a click. ([[SKS-29]], [[SKS-6]])
- **TH-60** An author saves over a newer version they never saw. *Answer:* A save names the version it is based on; a stale save is refused and nothing is lost. ([[SKS-28]], [[SKS-33]])

## C6 Review knowledge

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Reviewer → Web application | H1 | TH-01 | TH-03 |  |  |  | TH-03 |
| 2 | Web application → API endpoint | H2 | TH-04, TH-12 | TH-06 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 3 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 4 | API endpoint → KnowledgeManager | H4 |  |  |  |  |  | TH-16 |
| 5 | KnowledgeManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 6 | KnowledgeManager → ArticleAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 7 | KnowledgeManager → ContentEngine | H6 |  | TH-21 |  |  | TH-22 |  |
| 8 | KnowledgeManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 9 | Reviewer → Web application | H1 | TH-01 | TH-03 | TH-02 |  |  | TH-03 |
| 10 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07, **TH-64** |  | TH-08, TH-09 | TH-10 | TH-11 |
| 11 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 12 | API endpoint → KnowledgeManager | H4 |  |  |  |  |  | TH-16 |
| 13 | KnowledgeManager → ArticleAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 14 | KnowledgeManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20, **TH-63** |
| 15 | KnowledgeManager → ArticleAccess | H7 |  | TH-23, TH-24, TH-26, **TH-64** | TH-26 | TH-25 | TH-27 |  |
| 16 | KnowledgeManager → SearchAccess | H7 |  | TH-23, TH-24, TH-26 | TH-26 | TH-25 | TH-27 |  |
| 17 | KnowledgeManager → Audit | H9 |  | TH-34 | TH-33, TH-36 | TH-35 |  |  |
| 18 | KnowledgeManager → Events | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |
| 19 | KnowledgeManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 20 | Events → NotificationManager | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |
| 21 | NotificationManager → MessageAccess | H11 | TH-40 |  |  | TH-41, TH-43 | TH-43, TH-42 |  |

Particular to this use case:

- **TH-64** The article changes between reading and approving; text is approved that nobody reviewed. *Answer:* A decision names the exact version. Versions never change. ([[SKS-32]])
- **TH-63** A reviewer approves their own version, or an author approves by calling the API directly. *Answer:* The role is checked, and the object rule that the approver is not the editor, if the club decides so. ([[SKS-32]], [[SKS-5]])

## C7 Find knowledge

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Member → Web application | H1 | TH-01 | TH-03 |  |  |  | TH-03 |
| 2 | Web application → API endpoint | H2 | TH-04, TH-12 | TH-06 |  | TH-08, TH-09 | TH-10, **TH-65** | TH-11 |
| 3 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 4 | API endpoint → KnowledgeManager | H4 |  |  |  |  |  | TH-16 |
| 5 | KnowledgeManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 6 | KnowledgeManager → ContentEngine | H6 |  | TH-21 |  |  | TH-22 |  |
| 7 | KnowledgeManager → SearchAccess | H7 |  | TH-23 |  | TH-25 | TH-27, **TH-65** |  |
| 8 | KnowledgeManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |

Particular to this use case:

- **TH-65** Very long or very broad searches slow the database for everyone. *Answer:* Limits on term length, time and result size; paging. ([[SKS-31]])

## C8 Keep the wrong people out

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Person without the permission → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 2 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 3 | API endpoint → Person without the permission | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 4 | Person without the permission → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 5 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 6 | API endpoint → TrainingManager | H4 |  |  |  |  |  | TH-16 |
| 7 | TrainingManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 8 | TrainingManager → Audit | H9 |  | TH-34 | TH-33, TH-36, **TH-66** | TH-35 | **TH-66** |  |
| 9 | TrainingManager → Person without the permission | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 10 | Person without the permission → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 11 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 12 | API endpoint → AttendanceManager | H4 |  |  |  |  |  | TH-16 |
| 13 | AttendanceManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 14 | AttendanceManager → TrainingAccess | H7 |  | TH-23 |  | TH-25 | TH-27 |  |
| 15 | AttendanceManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 16 | AttendanceManager → Audit | H9 |  | TH-34 | TH-33, TH-36, **TH-66** | TH-35 | **TH-66** |  |
| 17 | AttendanceManager → Person without the permission | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |

Particular to this use case:

- **TH-66** Refused attempts are not recorded, or are recorded so eagerly that the audit can be flooded. *Answer:* Refusals of changing actions are recorded in their own unit of work, and repeated ones are counted, not listed. ([[SKS-17]], [[SKS-26]])

## P1 Sign in and regain access

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Member → Web application | H1 | TH-01 | TH-03 | TH-02 |  |  | TH-03 |
| 2 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 3 | API endpoint → MembershipManager | H4 |  |  |  |  |  | TH-16 |
| 4 | MembershipManager → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 5 | MembershipManager → Audit | H9 |  | TH-34 | TH-33, TH-36 | TH-35 |  |  |
| 6 | MembershipManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 7 | Member → Web application | H1 | TH-01 | TH-03 | TH-02 |  |  | TH-03 |
| 8 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 9 | API endpoint → MembershipManager | H4 |  |  |  |  |  | TH-16 |
| 10 | MembershipManager → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 11 | MembershipManager → MessageAccess | H11 | TH-40 |  |  | TH-41, TH-43 | TH-43, TH-42 |  |
| 12 | MembershipManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 13 | Member → Web application | H1 | TH-01 | TH-03 | TH-02 |  |  | TH-03 |
| 14 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 15 | API endpoint → MembershipManager | H4 |  |  |  |  |  | TH-16 |
| 16 | MembershipManager → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 17 | MembershipManager → Audit | H9 |  | TH-34 | TH-33, TH-36 | TH-35 |  |  |
| 18 | MembershipManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |

## P2 A member leaves

| No. | Hop | Type | S | T | R | I | D | E |
| :-: | --- | :-: | --- | --- | --- | --- | --- | --- |
| 1 | Administrator → Web application | H1 | TH-01 | TH-03 | TH-02 |  |  | TH-03 |
| 2 | Web application → API endpoint | H2 | TH-04, TH-05, TH-12 | TH-06, TH-07 |  | TH-08, TH-09 | TH-10 | TH-11 |
| 3 | API endpoint → Security | H3 | TH-13, TH-14 |  |  |  |  | TH-15 |
| 4 | API endpoint → MembershipManager | H4 |  |  |  |  |  | TH-16 |
| 5 | MembershipManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20, **TH-67** |
| 6 | MembershipManager → MemberAccess | H7 |  | TH-23, TH-24, TH-26 | TH-26 | TH-25 | TH-27 |  |
| 7 | MembershipManager → Security | H5 |  | TH-18 | TH-20 | TH-19 |  | TH-17, TH-18, TH-20 |
| 8 | MembershipManager → Audit | H9 |  | TH-34 | TH-33, TH-36 | TH-35 |  |  |
| 9 | MembershipManager → Events | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |
| 10 | MembershipManager → Web application | H13 |  | TH-48 |  | TH-49, TH-50 |  | TH-48 |
| 11 | Events → TrainingManager | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |
| 12 | TrainingManager → TrainingAccess | H7 |  | TH-23, TH-24, TH-26 | TH-26 | TH-25 | TH-27 |  |
| 13 | TrainingManager → Audit | H9 |  | TH-34 | TH-33, TH-36 | TH-35 |  |  |
| 14 | TrainingManager → Events | H10 | TH-37 | TH-37 |  | TH-38 | TH-39 |  |

Particular to this use case:

- **TH-67** A member leaves or is expelled and the account stays active because nobody feels responsible. *Answer:* A list of accounts with roles and last sign-in for regular review. Later the member directory deactivates by itself. ([[SKS-17]], [[SKS-35]])
