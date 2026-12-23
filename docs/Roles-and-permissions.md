# Roles and permissions

[TOC]

## User groups

| Group | German | What they do |
| --- | --- | --- |
| Member / trainee | Vereinsmitglied / Trainierende | May read the training calendar and the attendance lists, read wiki content and write their own articles. The specification adds "(Nicht-Mitglieder)" to trainees, so people who train without being members may belong here too. |
| Training leader | Trainingsleiter/in (TL) | May record, correct and delete attendance for trainings. |
| Committee of leaders and assistant leaders | TL-/TLA-Gremium | Creates, changes and removes leader assignments in the calendar. |
| Technical Commission | Technische Kommission (TK) | Checks wiki contributions for gross technical errors and approves versions. Independent of the training roles. |
| Administration | Administration | Manages accounts, master data, roles and system configuration. Who exactly is responsible is open. |

Roles can be combined: one person can be a member, a training leader and a TK member at once.

## Permission matrix

| Function | Member | Training leader | TL-/TLA committee | TK |
| --- | --- | --- | --- | --- |
| Read calendar and attendance | Yes | Yes | Yes | Yes |
| See and change leader assignments | No | Yes | Yes | No |
| Edit attendance | No | Yes | Only if training leader | No |
| Read wiki, write own contributions | Yes | Yes | Yes | Yes |
| Approve wiki versions | No | No | No | Yes |
| Keep the glossary of karate terms | No | Yes | No | Yes |

Administration is not part of the matrix in the specification. Treat it as a separate role for accounts, master data, roles and configuration.

## Rules

- **Server-side enforcement.** Permissions must be enforced on the server, not only by hiding buttons. Users without permission must not be able to run protected actions through direct URLs or API calls (AC-8 on [[Acceptance scenarios]]).
- A person's effective permissions are the union of their roles.

## Unclear points in the specification

These need an answer from the club before the permission model is final. They are tracked in [[SKS-2]], [[SKS-3]], [[SKS-4]] and [[SKS-5]].

- **Leader names.** Members may read the calendar, but the matrix says they may not see leader assignments. The open question is whether all members see the calendar while only the committee sees who leads, and how leaders see their own sessions.
- **Self-assignment.** May training leaders enter themselves for open sessions, or only the committee? TR-01 says every committee member can create, change and remove entries; the matrix also gives training leaders that right.
- **Attendance corrections.** Who is responsible for corrections: only the leader of that training, or any training leader?
- **Reports.** Who may read person-related reports is not decided.
- **Wiki editing.** Whether everyone may change other people's articles, and who may delete and restore, is not decided.
- **Glossary.** The specification does not know the glossary of karate terms ([[SKS-65]]). The row in the matrix is a working assumption: the Technical Commission and training leaders keep it, everyone reads it.
- **Assistant leaders.** Assistant leaders (TLA) appear only as part of the committee. Whether they may record attendance when they lead a holiday training is not stated; the matrix says committee members edit attendance only if they are training leaders.

Implementation: [[SKS-17]].
