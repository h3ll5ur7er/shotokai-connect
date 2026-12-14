# Threat register

All 72 threats found in the STRIDE analysis ([[Threat analysis]], [[SKS-51]]), each with its answer, the service that carries the answer, and the task in which it is built. The first task named is the one whose checklist holds the countermeasure.

A threat is closed when its answer is built and a test shows it. None is closed yet.

[TOC]

## H1 Person to web application

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-01 | S | Someone else acts on a signed-in phone, or several people use one login. | Personal accounts only. Let every authorized person on site record, so that sharing a login has no point. Sessions can be listed and ended. | Security | [[SKS-16]], [[SKS-2]] |
| TH-03 | T, E | The application is altered in the browser to show hidden actions or send other data. | The client is never trusted. Every rule is applied again in the backend. | All managers | [[SKS-17]] |
| TH-02 | R | A person denies having entered or changed something. | Every change is recorded with account, session and server time. | Audit | [[SKS-26]] |

## H2 Web application to API endpoint, over the internet and through the proxy

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-04 | S | A session cookie is stolen, guessed or fixed in advance. | Random server-side sessions in a cookie that scripts cannot read, sent over HTTPS only, renewed at sign-in, with expiry and revocation. | Security | [[SKS-16]] |
| TH-05 | S | Another website makes the browser send a changing request with the member's session. | Same-site cookies plus a check that the request comes from the application. Reading requests never change anything. | API layer | [[SKS-16]] |
| TH-12 | S | A fake site or a forged mail collects passwords. | One fixed address. Mails never ask for a password and link only to that address. | Security, MessageAccess | [[SKS-16]], [[SKS-53]] |
| TH-06 | T | A request carries IDs of other objects, extra fields or an oversized body. | Strict request models: unknown fields are refused, sizes are bounded. The caller comes from the session, never from the request. | API layer | [[SKS-13]] |
| TH-07 | T | A changing request is sent twice: double tap, retry, a queued command sent again. | Commands carry an ID and are safe to repeat. Changes to shared objects carry a version number. | Managers, access services | [[SKS-24]], [[SKS-22]] |
| TH-08 | I | Personal data or secrets leak in transit, in addresses or in logs. | HTTPS only with strict transport security. No personal data or tokens in addresses. Logs hold no bodies and no cookies. | Proxy, Diagnostics | [[SKS-15]], [[SKS-13]] |
| TH-09 | I | Error messages reveal internals, or whether an account or an object exists. | One error format with codes and no internals. The same answer for unknown and for forbidden. | API layer | [[SKS-13]], [[SKS-16]] |
| TH-10 | D | A flood of requests, sign-in attempts or large bodies makes the application unusable. | Rate limits at the proxy per address and in Security per account. Size limits and timeouts. | Proxy, Security | [[SKS-15]], [[SKS-16]] |
| TH-11 | E | An endpoint is reachable without the permission it needs. | Every manager operation declares its permission. A test walks all endpoints and fails for one without. Refuse by default. | Security | [[SKS-17]] |

## H3 Security establishes who is calling

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-13 | S | Passwords are guessed, or reused from a leak elsewhere. | Slow password hashing, limits per account and address, a minimum length, a check against known leaked passwords. | Security | [[SKS-16]] |
| TH-14 | S | A sign-in link is intercepted, guessed or used twice. | Tokens are long, random, single-use, short-lived and stored only as a hash. | Security | [[SKS-16]], [[SKS-53]] |
| TH-15 | E | A deactivated person, or one who lost a role, keeps working in an existing session. | Account state and roles are read on every request. Deactivation and role changes end the sessions. | Security | [[SKS-17]], [[SKS-16]] |

## H4 API endpoint to manager

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-16 | E | An endpoint bypasses the manager, or passes on a caller taken from the request. | Only Security creates the caller context, from the session. A test on the imports forbids endpoints from calling anything but managers and Security. | API layer | [[SKS-13]] |

## H5 Manager to Security: may they do this

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-17 | E | The action is allowed in general but not on this object, and only the general rule is checked. | Two questions on every operation: the action, then this object. A test per object rule. | Security, managers | [[SKS-17]], [[SKS-54]] |
| TH-18 | T, E | The policy is changed wrongly or on purpose, and a role can do too much. | Policy changes are for the administration only, are audited, and a test guards the shipped defaults. | Security | [[SKS-17]], [[SKS-54]] |
| TH-20 | E, R | An administrator gives roles to themselves or to others unnoticed. | Role changes are audited and visible in a list of accounts with their roles. | Security, Audit | [[SKS-17]] |
| TH-19 | I | An answer contains fields the caller may not see, such as leader names or addresses. | Security names the visible fields; managers return nothing else. Tests per role on the answers. | Security, managers | [[SKS-17]], [[SKS-54]] |

## H6 Manager to engine

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-21 | T | Planning or counting rules are changed, and plans or numbers differ silently. | Rule changes are audited with their date. Plans are previewed. Numbers can be traced to sessions and state the rule used. | Managers, Audit | [[SKS-19]], [[SKS-25]] |
| TH-22 | D | A huge period, article or comparison keeps an engine busy. | Bounds on periods and sizes. | Managers | [[SKS-25]], [[SKS-33]] |

## H7 Manager to access service to PostgreSQL

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-23 | T | Search terms, names or filters are executed as database commands. | Parameters only, never text pasted into queries. Access services are the only code that talks to the database. | Access services | [[SKS-13]] |
| TH-24 | T | Two writers overwrite each other. | Version numbers; a stale change is refused. One unit of work per manager operation. | Access services | [[SKS-22]], [[SKS-24]], [[SKS-28]] |
| TH-26 | T, R | Someone with access to the host changes records or history directly. | Few people have host access. The database user of the application can add to the audit but not change or delete it. | Deployment, Audit | [[SKS-26]], [[SKS-15]] |
| TH-25 | I | The database is reachable from outside, its password is in the repository, or backups can be read. | The database is not published. Secrets live in the environment file on the host. Backups are encrypted. | Deployment | [[SKS-15]], [[SKS-18]] |
| TH-27 | D | A full disk or a stopped database stops everything. | Media on their own volume with a quota. The operator page shows disk usage. Backups and a tried restore. | Deployment | [[SKS-18]], [[SKS-15]] |

## H8 Manager to MediaAccess to media volume

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-28 | T, E | A file that looks like an image contains script and runs in other members' browsers. | Types are checked by content against a short allow list; images are re-encoded. Files are delivered so that a browser never executes them, apart from the application's own pages. | MediaAccess, proxy | [[SKS-29]] |
| TH-32 | T | A crafted file name writes outside the media folder. | Files are stored under generated names; the name given by the client is never used on disk. | MediaAccess | [[SKS-29]] |
| TH-29 | I | Files are fetched without permission by guessing or sharing their address. | Delivery only through the API with a session. Unguessable IDs. No public addresses. | MediaAccess | [[SKS-29]] |
| TH-31 | I | Photos carry the place and device they were taken with. | Metadata is removed on upload. | MediaAccess | [[SKS-29]] |
| TH-30 | D | Uploads fill the volume. | Limit per file, total quota, limit per person and day. | MediaAccess | [[SKS-29]] |

## H9 Manager to Audit

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-33 | R | A change happens without an audit entry. | The entry is written in the same unit of work as the change. A test per changing operation. | Audit | [[SKS-26]] |
| TH-36 | R | A time reported by a phone is taken as the truth for a late entry. | Server time decides. The reported time is stored next to it. | Audit | [[SKS-24]], [[SKS-26]] |
| TH-34 | T | Audit entries are changed or removed. | Append-only in the API and by database rights. Part of the backup. | Audit | [[SKS-26]] |
| TH-35 | I | The audit keeps personal data without limit and is read too widely. | Reading the audit needs its own permission. Retention follows the rules of the club. | Audit, RetentionEngine | [[SKS-26]], [[SKS-11]] |

## H10 Manager to Events to a subscribing manager

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-37 | S, T | An event is forged, or handled twice. | Only managers create events, inside the process. Events have IDs and subscribers are safe to repeat. | Events | [[SKS-13]] |
| TH-38 | I | Events carry personal data or secrets and stay in the database. | Events carry IDs only. Delivered events are removed after a set time. | Events | [[SKS-13]] |
| TH-39 | D | An event that cannot be handled blocks the others or is retried without end. | Limited retries, then the event is set aside and shown on the operator page. | Events, Diagnostics | [[SKS-13]], [[SKS-18]] |

## H11 Manager to MessageAccess to the mail provider to a mailbox

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-40 | S | Mail is forged in the club's name. | The sender domain is protected (SPF, DKIM, DMARC). | MessageAccess, operations | [[SKS-16]], [[SKS-53]] |
| TH-41 | I | Mail is read by whoever shares the mailbox, or by providers on the way. | Mails carry no personal data of other people. Links are single-use and short-lived. | NotificationManager, MessageAccess | [[SKS-16]] |
| TH-43 | I, D | The recovery form is used to send mail to strangers or to find out who has an account. | Mail goes only to addresses of existing accounts. The answer is always the same. Requests are limited. | MembershipManager | [[SKS-16]] |
| TH-42 | D | Mail does not arrive; sign-in and notices fail without anyone noticing. | A password always works. Failed deliveries are recorded and shown. The provider can be replaced. | MessageAccess | [[SKS-16]], [[SKS-53]] |

## H12 Web application to the phone's storage

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-44 | I | The cached member list is read on a lost, shared or sold phone. | The cache holds names and IDs only, expires, and is cleared at sign-out. | Web application | [[SKS-24]], [[SKS-55]] |
| TH-45 | T | Queued commands are changed on the phone, or sent after the person lost the permission. | Each command is checked on arrival against the session and the permission of that moment. | AttendanceManager | [[SKS-24]] |
| TH-47 | T | An old cached version of the application talks to a newer backend. | The API contract is versioned. The application updates itself and the backend refuses what it does not understand with a clear message. | Web application, API layer | [[SKS-14]], [[SKS-55]] |
| TH-46 | D, R | The browser clears its storage; entries never arrive, and the leader believes they are saved. | The screen shows plainly what has not been sent. A held session without a list stays visible. | Web application | [[SKS-24]], [[SKS-55]], [[SKS-23]] |

## H13 The answer: manager to API endpoint to web application to screen

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-48 | T, E | Text entered by one member runs as script in another member's browser: article content, guest names, reasons, tags, search passages. | ContentEngine cleans content when it is stored. The application escapes everything else when it shows it. A content security policy forbids inline script. | ContentEngine, web application, proxy | [[SKS-28]], [[SKS-14]], [[SKS-56]] |
| TH-49 | I | Search results, tag pages, comparisons or reports reveal hidden versions, deleted articles or erased people. | The restriction is given to the access service, not applied afterwards. Tests for each kind of hidden object. | Managers, access services | [[SKS-31]], [[SKS-32]] |
| TH-50 | I | Answers are kept by the browser or the proxy and shown to the next person on a shared computer. | API answers are marked as not to be stored. Signing out clears what the application kept. | API layer, proxy | [[SKS-13]], [[SKS-15]] |

## Particular to a use case

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-51 | T, D | A plan is generated twice or for the wrong period, or confirmed on an outdated preview; the calendar is flooded. | Each generated session keeps its origin and is created once. The plan is computed again at confirmation. Generated sessions that nobody touched can be removed again. | TrainingManager, SchedulingEngine | [[SKS-20]] |
| TH-52 | S, T | Someone enters another person as leader without their knowledge, or removes them. | The change is audited. Leaders see their own sessions. A notice on assignment follows with the notifications. | TrainingManager | [[SKS-22]], [[SKS-36]] |
| TH-53 | T | A person who has left, or who is no leader, is entered as leader. | The person is checked at assignment. Deactivation removes them from future sessions. | TrainingManager | [[SKS-22]] |
| TH-54 | T, R | People are recorded who were not there, or lists are filled in from memory weeks later. It matters once numbers decide money or gradings. | The list shows who recorded it and when; late lists are marked. Members can read the lists. Corrections are audited. | AttendanceManager | [[SKS-24]], [[SKS-25]] |
| TH-55 | T | Attendance is recorded for a session the person does not lead, a cancelled one, or one in the future. | Object rule and state rule in the manager. Nothing can be recorded before a session starts. | AttendanceManager | [[SKS-24]] |
| TH-56 | I | The member list on every leader's phone exposes more people than the leader needs. | Names only. Limited to the leader's scope once training types differ. | AttendanceManager, Security | [[SKS-24]] |
| TH-57 | T, I | The guest field is used for long text or for personal details of people who never agreed to be stored. | A name only, with a length limit. Guest names follow a retention rule. | AttendanceManager | [[SKS-24]], [[SKS-11]] |
| TH-58 | I | Reports and their drill-down show a person's attendance pattern to people who should not see it. | Security answers for whom the caller may read: everyone or themselves. The drill-down follows the same answer. | AttendanceManager, Security | [[SKS-25]], [[SKS-4]] |
| TH-59 | T | A counting rule is changed later and past numbers change with it. | Rule changes are audited with their date; a report states the rule it used. | AttendanceManager | [[SKS-25]] |
| TH-60 | T | An author saves over a newer version they never saw. | A save names the version it is based on; a stale save is refused and nothing is lost. | KnowledgeManager, ArticleAccess | [[SKS-28]], [[SKS-33]] |
| TH-61 | I | Embedded media from outside hosts tell those hosts who reads which article. | Outside media load only from an allow list, or after a click. | ContentEngine | [[SKS-29]], [[SKS-6]] |
| TH-62 | T | Abusive, unlawful or copyrighted material is posted. | The uploader confirms the right to use it. An article can be locked, a version hidden, a file withdrawn. | KnowledgeManager | [[SKS-32]], [[SKS-29]] |
| TH-63 | E | A reviewer approves their own version, or an author approves by calling the API directly. | The role is checked, and the object rule that the approver is not the editor, if the club decides so. | Security | [[SKS-32]], [[SKS-5]] |
| TH-64 | T | The article changes between reading and approving; text is approved that nobody reviewed. | A decision names the exact version. Versions never change. | KnowledgeManager | [[SKS-32]] |
| TH-65 | D | Very long or very broad searches slow the database for everyone. | Limits on term length, time and result size; paging. | KnowledgeManager, SearchAccess | [[SKS-31]] |
| TH-66 | D, R | Refused attempts are not recorded, or are recorded so eagerly that the audit can be flooded. | Refusals of changing actions are recorded in their own unit of work, and repeated ones are counted, not listed. | Audit | [[SKS-17]], [[SKS-26]] |
| TH-67 | E | A member leaves or is expelled and the account stays active because nobody feels responsible. | A list of accounts with roles and last sign-in for regular review. Later the member directory deactivates by itself. | MembershipManager | [[SKS-17]], [[SKS-35]] |

## Outside the call chains

Not a hop of any use case, but part of the same system: building, hosting and operating it.

| No. | STRIDE | What can go wrong | Answer | Where | Tasks |
| :-: | :-: | --- | --- | --- | --- |
| TH-68 | T, E | An outdated image or library lets an attacker into the host. | Pinned images, containers that do not run as root, a notice when updates are due. | Deployment | [[SKS-15]], [[SKS-12]] |
| TH-69 | I | Secrets end up in the repository, in an image or in logs. | Secrets only in the environment file on the host. A check for secrets in the pipeline. | Deployment | [[SKS-12]], [[SKS-15]] |
| TH-70 | I, T | Backup copies are stolen or altered. | Encrypted, stored away from the server, restored once as a test. | Deployment | [[SKS-18]] |
| TH-71 | S, E | The account for the host, the domain or the mail provider is taken over, or leaves with its owner. | The accounts belong to the club, use a second factor, and two people have access. | Operations | [[SKS-58]], [[SKS-7]] |
| TH-72 | E | The command that creates an administrator is used by someone with access to the host. | Access to the host is full trust and kept to few people. Use of the command is audited. | Security, operations | [[SKS-17]] |
