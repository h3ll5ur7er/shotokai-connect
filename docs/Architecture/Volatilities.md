# Volatilities

The architecture is decomposed by **volatility**, not by function (IDesign method, [[Process and milestones]]). A volatility is something that is likely to change over the life of the system, or that differs between users of it at the same time. Each volatility is enclosed in one service, so that when it changes, the change stays inside that service.

The list comes from four sources: the open decisions of the specification, its extension backlog, the brainstorm on [[Feature ideas]], and the gaps found while writing the [[User stories]].

[TOC]

## What is not volatile

The nature of the business is stable, and the architecture may rely on it: a club holds trainings on dates, someone leads each training, people attend, attendance is counted. Members write down what they know, and others read, find and check it. If one of these changed, it would be a different product.

A decomposition along "training module" and "wiki module" mirrors the table of contents of the specification. Those two are functions, not volatilities: almost everything that is likely to change cuts across them or sits inside one of them. Iteration 0 was built that way; see [[Architecture/Iterations]].

## The volatilities

Axis: **time** means it changes for this club over the years; **users** means different people or groups need it differently at the same time.

| ID | What varies | Evidence | Axis | Enclosed by |
| --- | --- | --- | --- | --- |
| V-01 | **Who may see and do what.** The permission matrix, rules that depend on the object (my session, my article), visibility of single fields such as leader names. | Open decisions on access, self-assignment, reports, wiki editing ([[SKS-2]], [[SKS-4]], [[SKS-5]]); the specification contradicts itself here. | Time, users | Security |
| V-02 | **How a person proves who they are.** Link by e-mail, password, an external identity provider. | Open decision on authentication ([[SKS-7]]) | Time | Security |
| V-03 | **Where member data comes from.** Entered by hand, imported, synchronized from ClubDesk or a successor. | BL-01, F-34 | Time | MembershipManager, DirectoryAccess |
| V-04 | **What must be kept, hidden or deleted, and when.** Retention periods, erasure, consent, minors. | Data protection requirement with no periods defined ([[SKS-11]]); F-32, F-33 | Time, users | RetentionEngine |
| V-05 | **How the plan is derived.** Training days, times, locations, half-year boundaries, holidays, breaks, further training types. | Open decision on training ([[SKS-3]]); BL-06; F-08 | Time, users | SchedulingEngine |
| V-06 | **The life of a session.** Who staffs it and how, cancel, move, swap, substitute, volunteer in the holidays, what makes it held. | Open decisions; BL-04; F-05, F-06, F-14 | Time | TrainingManager |
| V-07 | **How attendance gets into the system.** Leader ticks names; later perhaps offline, announced beforehand, imported, moved between sessions. | F-02, F-05, F-11, F-12, F-34 | Time | AttendanceManager, web application |
| V-08 | **What counts.** What is a visit, whether leading counts, which sessions count, which periods, new measures such as averages or a decline. | TR-03 against the open decision on statistics ([[SKS-4]]); BL-05, BL-07; F-07, F-10 | Time, users | CountingEngine |
| V-09 | **The life of an article.** The states, who moves an article between them, what review means, a separate approval for publication, moderation. | Open decision on the wiki ([[SKS-5]]); BL-08; F-22, F-26 | Time | KnowledgeManager |
| V-10 | **How content is written, stored and shown.** The editor, the stored format, what is allowed in it, how versions are compared, how terms are normalized. | Build-or-reuse check ([[SKS-9]]); F-20, F-21, F-25 | Time | ContentEngine |
| V-11 | **How content is found.** Search technology, ranking, spelling variants, languages. | WK-02; F-20 | Time | SearchAccess |
| V-12 | **Where media live and what is accepted.** Volume, object storage, external hosts; type and size limits; quota. | Open decision on media ([[SKS-6]]) | Time | MediaAccess |
| V-13 | **Who is told what, when, and how.** Reminders, cancellations, review notices, digests; e-mail, calendar, push. | BL-02, BL-03, BL-09; F-03, F-09, F-23, F-31 | Time, users | NotificationManager, MessageAccess |
| V-14 | **Which outside systems take part.** ClubDesk, calendars, the homepage, a mail provider. | BL-01, BL-02, BL-08; [[SKS-8]] | Time | One access service per outside system |
| V-15 | **Which clients exist.** The web application; later an installed app, calendar programs, the public homepage, import jobs. | F-09, F-30; BL-08 | Time, users | Client layer; managers know no client |
| V-16 | **Where the data is stored.** Tables and queries of the database. | Low, but cheap to enclose | Time | The access services |
| V-17 | **Where and by whom the system is run.** Host, provider, operator. | Open decision on operations ([[SKS-7]]) | Time | Deployment: containers, Compose, environment file |
| V-18 | **Language and formats of the user interface.** | F-36 | Users | Web application |

## What follows from the list

- **Permissions are the most volatile part** and the least settled. They get one place (Security) and are data, not code spread over endpoints.
- **Rules are separated from sequences.** How a plan is derived (V-05) and what counts (V-08) are rules and become engines. The life of a session (V-06), the capture of attendance (V-07) and the life of an article (V-09) are sequences of steps and become managers. V-06 and V-07 shared one manager until the call chains showed that they have nothing in common but the storage ([[Architecture/Iterations]]).
- **Telling people things (V-13) cuts across both modules.** It gets its own manager, fed by events, so that neither module needs to know who is told what.
- **Every outside system gets its own access service** (V-14), so that ClubDesk or a mail provider can be replaced or switched off without touching a workflow.
- **The person is shared ground.** Membership, roles and retention (V-03, V-04) belong to neither module.

The services that result: [[Architecture/Services]].
