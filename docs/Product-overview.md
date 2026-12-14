# Product overview

[TOC]

## Starting point

Today the club plans its training leaders in an Excel sheet and records attendance with Google Forms. Shotokai Connect brings both into one responsive web application. In addition, a wiki lets members document their karate knowledge; the Technical Commission checks contributions for gross technical errors without levelling individual perspectives.

## Benefits and success criteria

| Benefit | Success criterion |
| --- | --- |
| Less duplicate maintenance | One training session connects planning and attendance. |
| Transparency | Authorized people see status, history and reports. |
| Knowledge retention | Contributions are searchable, versioned and can carry media. |
| Room to grow | ClubDesk, calendars and the homepage can be integrated later. |

## Scope and delivery packages

The specification uses four priorities:

- **MVP** is the first productive version of the training module.
- **Wiki-MVP** is the feature set needed when the wiki module is introduced. It can be built and estimated separately.
- **Phase 2** is comfort and integrations.
- **Backlog** is for later review. It is not a delivery commitment.

| Package | Contains | Tasks |
| --- | --- | --- |
| MVP Training | Adult trainings on Monday, Tuesday and Thursday, half-year planning, responsible leaders, attendance, guests, roles, basic reports, holidays and cancellations, history | Epics `Foundation` and `Training MVP` in `M2 Integrated with data` |
| Wiki-MVP (estimated separately) | Articles and media, tags and full-text search, status, review, versions, permissions | Epic `Wiki MVP` in `M2 Integrated with data` |
| Phase 2 | Reminders, substitution, ClubDesk, ICS, exports, deeper statistics | Epic `Phase 2` in `M3 Optional features` |
| Backlog | Youth trainings, activity warnings, homepage publication, wiki comfort features | Epic `Extension backlog` in `M3 Optional features` |

Details: [[Training module]], [[Wiki module]], [[Extension backlog]].

## Sequence recommended by the specification

The project follows its own plan, which takes this sequence in: [[Process and milestones]]. The specification recommends this order:

1. Clarify the open business decisions together with the club: [[Open decisions]].
2. Create clickable UI drafts for calendar, attendance, reports and wiki: [[SKS-10]].
3. Estimate and implement the training MVP on its own.
4. Estimate the wiki MVP on its own.
5. Add integrations by priority.

The backlog features are not part of a binding first delivery.

## Design principles

- **Calm, clear, usable on a phone.** The application should make club life easier, not create more administration.
- Recording attendance on a phone right after training must take only a few steps.
- The wiki review corrects gross technical errors only. Personal views, training approaches and style are not editorially unified.
- Permissions are enforced on the server, not only by hiding buttons: [[Roles and permissions]].

## About the specification

- It is based on the requirements formulated in the club, plus suggestions that are marked as recommendations.
- Example names and example values in it are fictitious.
- One suggestion was explicitly flagged by the club as invented by an AI and moved to the backlog: prefilling attendance from an earlier training ([[SKS-44]]).
