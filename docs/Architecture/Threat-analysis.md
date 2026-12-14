# Threat analysis

For every hop of the call chains: what could go wrong, before it breaks something in a dangerous way. Step 6 of phase 1 ([[Process and milestones]], [[SKS-51]]). The method is STRIDE: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege.

[TOC]

## How it is organised

The ten chains on [[Call chains]] have 162 hops of 13 types. Hops of one type face the same threats, so:

1. **Each hop type is analysed once**, with all six questions, on this page.
2. **Each hop of each chain** is then listed on [[Chain threats]] with the threats of its type that apply to it, plus the threats particular to that hop of that use case.
3. **Every threat has one entry** on the [[Threat register]], with its answer, the service that carries the answer and the task that builds it.

Threats are not ranked by likelihood. As in the stress test, the question is whether the design has an answer, not how probable the event is.

## Numbers

| | |
| --- | --- |
| Hops analysed | 162, of which 130 in the eight core use cases |
| Threats found | 72: 50 that come with a hop type, 17 particular to a use case, 5 outside the chains |
| By kind | Tampering 27, information disclosure 19, elevation of privilege 14, denial of service 11, spoofing 10, repudiation 8. A threat can be of two kinds. |
| Closed | None. Nothing is built yet. |

## Trust boundaries

```mermaid
flowchart LR
  subgraph device[A member's own device]
    browser[Web application]
    store[(Phone storage)]
  end
  subgraph host[The club's host]
    proxy[Reverse proxy]
    subgraph process[Backend process]
      api[API endpoints]
      svc[Managers, engines,<br>access services, utilities]
    end
    db[(PostgreSQL)]
    vol[(Media volume)]
    bk[Backup job]
  end
  mail[Mail provider]
  box[Mailboxes]
  off[(Off-site storage)]
  op[Operator]
  browser <-->|"1 internet"| proxy
  browser <-->|"2 at rest"| store
  proxy <--> api
  api <--> svc
  svc <-->|"3"| db
  svc <-->|"4 files from outside"| vol
  svc -->|"5 leaves the system"| mail --> box
  bk --> db
  bk --> vol
  bk -->|"6"| off
  op -->|"7 full trust"| host
```

| No. | Boundary | Why it matters |
| :-: | --- | --- |
| 1 | Internet, between the device and the host | Everything that arrives here can be forged. All identity and all permissions are established behind it. |
| 2 | Data at rest on a private device | The club controls neither the phone nor who else uses it. |
| 3 | Backend process to database | The database holds everything. Whoever reaches it directly passes every rule. |
| 4 | Files from outside onto the disk | The only place where content the club did not write is stored unchanged. |
| 5 | Mail leaving the system | Read by providers and by whoever shares the mailbox. |
| 6 | Backups leaving the host | A full copy of everything, outside the host's protection. |
| 7 | The operator | Access to the host is access to everything. No rule in the software holds here. |

Inside the backend process there is no trust boundary. The layers are kept apart by structure and tests, for the sake of change, not of security.

## The hop types

### H1 Person to web application

Crosses a trust boundary: Yes: a person and their device.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | TH-01 Someone else acts on a signed-in phone, or several people use one login. | Personal accounts only. Let every authorized person on site record, so that sharing a login has no point. Sessions can be listed and ended. |
| **T** Tampering | TH-03 The application is altered in the browser to show hidden actions or send other data. | The client is never trusted. Every rule is applied again in the backend. |
| **R** Repudiation | TH-02 A person denies having entered or changed something. | Every change is recorded with account, session and server time. |
| **I** Information disclosure | None. What the screen shows is covered at H13. | |
| **D** Denial of service | None. A person can only block themselves. | |
| **E** Elevation of privilege | TH-03 The application is altered in the browser to show hidden actions or send other data. | The client is never trusted. Every rule is applied again in the backend. |

### H2 Web application to API endpoint, over the internet and through the proxy

Crosses a trust boundary: Yes: the main boundary.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | TH-04 A session cookie is stolen, guessed or fixed in advance.<br>TH-05 Another website makes the browser send a changing request with the member's session.<br>TH-12 A fake site or a forged mail collects passwords. | Random server-side sessions in a cookie that scripts cannot read, sent over HTTPS only, renewed at sign-in, with expiry and revocation.<br>Same-site cookies plus a check that the request comes from the application. Reading requests never change anything.<br>One fixed address. Mails never ask for a password and link only to that address. |
| **T** Tampering | TH-06 A request carries IDs of other objects, extra fields or an oversized body.<br>TH-07 A changing request is sent twice: double tap, retry, a queued command sent again. | Strict request models: unknown fields are refused, sizes are bounded. The caller comes from the session, never from the request.<br>Commands carry an ID and are safe to repeat. Changes to shared objects carry a version number. |
| **R** Repudiation | None. Covered by the audit at H9. | |
| **I** Information disclosure | TH-08 Personal data or secrets leak in transit, in addresses or in logs.<br>TH-09 Error messages reveal internals, or whether an account or an object exists. | HTTPS only with strict transport security. No personal data or tokens in addresses. Logs hold no bodies and no cookies.<br>One error format with codes and no internals. The same answer for unknown and for forbidden. |
| **D** Denial of service | TH-10 A flood of requests, sign-in attempts or large bodies makes the application unusable. | Rate limits at the proxy per address and in Security per account. Size limits and timeouts. |
| **E** Elevation of privilege | TH-11 An endpoint is reachable without the permission it needs. | Every manager operation declares its permission. A test walks all endpoints and fails for one without. Refuse by default. |

### H3 Security establishes who is calling

Crosses a trust boundary: No.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | TH-13 Passwords are guessed, or reused from a leak elsewhere.<br>TH-14 A sign-in link is intercepted, guessed or used twice. | Slow password hashing, limits per account and address, a minimum length, a check against known leaked passwords.<br>Tokens are long, random, single-use, short-lived and stored only as a hash. |
| **T** Tampering | None. Sessions are kept on the server. | |
| **R** Repudiation | None. Sign-ins are audited at H9. | |
| **I** Information disclosure | None. See H2 for what answers reveal. | |
| **D** Denial of service | None. See H2. | |
| **E** Elevation of privilege | TH-15 A deactivated person, or one who lost a role, keeps working in an existing session. | Account state and roles are read on every request. Deactivation and role changes end the sessions. |

### H4 API endpoint to manager

Crosses a trust boundary: No.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | None. The caller was established at H3. | |
| **T** Tampering | None. Same process. | |
| **R** Repudiation | None. Covered at H9. | |
| **I** Information disclosure | None. Same process. | |
| **D** Denial of service | None. See H2. | |
| **E** Elevation of privilege | TH-16 An endpoint bypasses the manager, or passes on a caller taken from the request. | Only Security creates the caller context, from the session. A test on the imports forbids endpoints from calling anything but managers and Security. |

### H5 Manager to Security: may they do this

Crosses a trust boundary: No.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | None. The caller was established at H3. | |
| **T** Tampering | TH-18 The policy is changed wrongly or on purpose, and a role can do too much. | Policy changes are for the administration only, are audited, and a test guards the shipped defaults. |
| **R** Repudiation | TH-20 An administrator gives roles to themselves or to others unnoticed. | Role changes are audited and visible in a list of accounts with their roles. |
| **I** Information disclosure | TH-19 An answer contains fields the caller may not see, such as leader names or addresses. | Security names the visible fields; managers return nothing else. Tests per role on the answers. |
| **D** Denial of service | None. A lookup in memory. | |
| **E** Elevation of privilege | TH-17 The action is allowed in general but not on this object, and only the general rule is checked.<br>TH-18 The policy is changed wrongly or on purpose, and a role can do too much.<br>TH-20 An administrator gives roles to themselves or to others unnoticed. | Two questions on every operation: the action, then this object. A test per object rule.<br>Policy changes are for the administration only, are audited, and a test guards the shipped defaults.<br>Role changes are audited and visible in a list of accounts with their roles. |

### H6 Manager to engine

Crosses a trust boundary: No.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | None. Same process, no identity involved. | |
| **T** Tampering | TH-21 Planning or counting rules are changed, and plans or numbers differ silently. | Rule changes are audited with their date. Plans are previewed. Numbers can be traced to sessions and state the rule used. |
| **R** Repudiation | None. Engines change nothing. | |
| **I** Information disclosure | None. Engines keep nothing. | |
| **D** Denial of service | TH-22 A huge period, article or comparison keeps an engine busy. | Bounds on periods and sizes. |
| **E** Elevation of privilege | None. Engines decide no permissions. | |

### H7 Manager to access service to PostgreSQL

Crosses a trust boundary: Yes: process to database.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | None. One database user, reachable only inside the host. | |
| **T** Tampering | TH-23 Search terms, names or filters are executed as database commands.<br>TH-24 Two writers overwrite each other.<br>TH-26 Someone with access to the host changes records or history directly. | Parameters only, never text pasted into queries. Access services are the only code that talks to the database.<br>Version numbers; a stale change is refused. One unit of work per manager operation.<br>Few people have host access. The database user of the application can add to the audit but not change or delete it. |
| **R** Repudiation | TH-26 Someone with access to the host changes records or history directly. | Few people have host access. The database user of the application can add to the audit but not change or delete it. |
| **I** Information disclosure | TH-25 The database is reachable from outside, its password is in the repository, or backups can be read. | The database is not published. Secrets live in the environment file on the host. Backups are encrypted. |
| **D** Denial of service | TH-27 A full disk or a stopped database stops everything. | Media on their own volume with a quota. The operator page shows disk usage. Backups and a tried restore. |
| **E** Elevation of privilege | None. The database user has no rights beyond its tables. | |

### H8 Manager to MediaAccess to media volume

Crosses a trust boundary: Yes: files from outside reach the disk.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | None. The uploader is the caller of H3. | |
| **T** Tampering | TH-28 A file that looks like an image contains script and runs in other members' browsers.<br>TH-32 A crafted file name writes outside the media folder. | Types are checked by content against a short allow list; images are re-encoded. Files are delivered so that a browser never executes them, apart from the application's own pages.<br>Files are stored under generated names; the name given by the client is never used on disk. |
| **R** Repudiation | None. Uploads are audited at H9. | |
| **I** Information disclosure | TH-29 Files are fetched without permission by guessing or sharing their address.<br>TH-31 Photos carry the place and device they were taken with. | Delivery only through the API with a session. Unguessable IDs. No public addresses.<br>Metadata is removed on upload. |
| **D** Denial of service | TH-30 Uploads fill the volume. | Limit per file, total quota, limit per person and day. |
| **E** Elevation of privilege | TH-28 A file that looks like an image contains script and runs in other members' browsers. | Types are checked by content against a short allow list; images are re-encoded. Files are delivered so that a browser never executes them, apart from the application's own pages. |

### H9 Manager to Audit

Crosses a trust boundary: No.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | None. The caller comes from H3. | |
| **T** Tampering | TH-34 Audit entries are changed or removed. | Append-only in the API and by database rights. Part of the backup. |
| **R** Repudiation | TH-33 A change happens without an audit entry.<br>TH-36 A time reported by a phone is taken as the truth for a late entry. | The entry is written in the same unit of work as the change. A test per changing operation.<br>Server time decides. The reported time is stored next to it. |
| **I** Information disclosure | TH-35 The audit keeps personal data without limit and is read too widely. | Reading the audit needs its own permission. Retention follows the rules of the club. |
| **D** Denial of service | None. Covered for refusals in the chain C8. | |
| **E** Elevation of privilege | None. The audit grants nothing. | |

### H10 Manager to Events to a subscribing manager

Crosses a trust boundary: No, but later in time.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | TH-37 An event is forged, or handled twice. | Only managers create events, inside the process. Events have IDs and subscribers are safe to repeat. |
| **T** Tampering | TH-37 An event is forged, or handled twice. | Only managers create events, inside the process. Events have IDs and subscribers are safe to repeat. |
| **R** Repudiation | None. The change behind an event is audited at H9. | |
| **I** Information disclosure | TH-38 Events carry personal data or secrets and stay in the database. | Events carry IDs only. Delivered events are removed after a set time. |
| **D** Denial of service | TH-39 An event that cannot be handled blocks the others or is retried without end. | Limited retries, then the event is set aside and shown on the operator page. |
| **E** Elevation of privilege | None. A subscriber acts with its own fixed rights, not the caller's. | |

### H11 Manager to MessageAccess to the mail provider to a mailbox

Crosses a trust boundary: Yes: leaves the system.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | TH-40 Mail is forged in the club's name. | The sender domain is protected (SPF, DKIM, DMARC). |
| **T** Tampering | None. Mails carry no instructions the system acts on. | |
| **R** Repudiation | None. Sending is logged. | |
| **I** Information disclosure | TH-41 Mail is read by whoever shares the mailbox, or by providers on the way.<br>TH-43 The recovery form is used to send mail to strangers or to find out who has an account. | Mails carry no personal data of other people. Links are single-use and short-lived.<br>Mail goes only to addresses of existing accounts. The answer is always the same. Requests are limited. |
| **D** Denial of service | TH-43 The recovery form is used to send mail to strangers or to find out who has an account.<br>TH-42 Mail does not arrive; sign-in and notices fail without anyone noticing. | Mail goes only to addresses of existing accounts. The answer is always the same. Requests are limited.<br>A password always works. Failed deliveries are recorded and shown. The provider can be replaced. |
| **E** Elevation of privilege | None. A mail grants nothing but a single-use link. | |

### H12 Web application to the phone's storage

Crosses a trust boundary: Yes: data at rest on a private device.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | None. The phone is the person's own. | |
| **T** Tampering | TH-45 Queued commands are changed on the phone, or sent after the person lost the permission.<br>TH-47 An old cached version of the application talks to a newer backend. | Each command is checked on arrival against the session and the permission of that moment.<br>The API contract is versioned. The application updates itself and the backend refuses what it does not understand with a clear message. |
| **R** Repudiation | TH-46 The browser clears its storage; entries never arrive, and the leader believes they are saved. | The screen shows plainly what has not been sent. A held session without a list stays visible. |
| **I** Information disclosure | TH-44 The cached member list is read on a lost, shared or sold phone. | The cache holds names and IDs only, expires, and is cleared at sign-out. |
| **D** Denial of service | TH-46 The browser clears its storage; entries never arrive, and the leader believes they are saved. | The screen shows plainly what has not been sent. A held session without a list stays visible. |
| **E** Elevation of privilege | None. Commands are checked again on arrival. | |

### H13 The answer: manager to API endpoint to web application to screen

Crosses a trust boundary: Yes: back across the main boundary.

| | Threats | |
| --- | --- | --- |
| **S** Spoofing | None. The answer goes to the caller of H3. | |
| **T** Tampering | TH-48 Text entered by one member runs as script in another member's browser: article content, guest names, reasons, tags, search passages. | ContentEngine cleans content when it is stored. The application escapes everything else when it shows it. A content security policy forbids inline script. |
| **R** Repudiation | None. Reading is not audited. | |
| **I** Information disclosure | TH-49 Search results, tag pages, comparisons or reports reveal hidden versions, deleted articles or erased people.<br>TH-50 Answers are kept by the browser or the proxy and shown to the next person on a shared computer. | The restriction is given to the access service, not applied afterwards. Tests for each kind of hidden object.<br>API answers are marked as not to be stored. Signing out clears what the application kept. |
| **D** Denial of service | None. Answers are paged and bounded. | |
| **E** Elevation of privilege | TH-48 Text entered by one member runs as script in another member's browser: article content, guest names, reasons, tags, search passages. | ContentEngine cleans content when it is stored. The application escapes everything else when it shows it. A content security policy forbids inline script. |

## What the analysis changed in the architecture

Most answers are work inside one service and went into the checklist of a task. Eight needed a decision about the structure. They are part of iteration 3 ([[Iterations]]).

| No. | Decision | Because of |
| :-: | --- | --- |
| 1 | **Uploaded files are never delivered in a way that lets a browser run them with the application's rights.** They get their own address or strict headers at the proxy. | TH-28 |
| 2 | **The application's database user can add to the audit, not change or delete it.** | TH-34, TH-26 |
| 3 | **Events carry IDs only.** The recovery mail does not travel through Events. | TH-38, TH-14 |
| 4 | **Only Security creates the caller,** from the session. No other code accepts a caller from a request. | TH-16, TH-06 |
| 5 | **The phone's storage is treated as a resource of its own:** names and IDs only, an expiry, cleared at sign-out. | TH-44, TH-56 |
| 6 | **Requests are limited in two places:** per address at the proxy, per account in Security. | TH-10, TH-13, TH-43 |
| 7 | **Media from outside hosts do not load by themselves.** ContentEngine allows listed hosts or turns the embed into a click. | TH-61 |
| 8 | **"Not found" and "not allowed" are one answer** for anything the caller may not see. | TH-09, TH-49 |

## What stands out

- **Security carries the most.** 20 of the 72 answers are built in the sign-in and permission tasks ([[SKS-16]], [[SKS-17]]). If one part of the system gets a second reviewer and the most tests, it is this one.
- **Recording attendance is second** with 9 ([[SKS-24]]). It crosses the most boundaries: a private phone, its storage, the internet, and a delay in between.
- **Uploads are the sharpest technical risk.** It is the only place where a file from outside is stored and handed to other members' browsers (TH-28, TH-32, TH-29). Linking large videos instead of uploading them removes part of it.
- **The threats that worry most are not technical.** Attendance that was never true (TH-54), an account that nobody deactivates (TH-67), a shared login (TH-01), the operator's account (TH-71). The software can make each visible; only the club can prevent them. The control the specification already chose is transparency: members can read the lists.
- **Reading is not audited.** The analysis accepts that a member who may see a report can look at it without a trace. If the club wants reads of person-related reports recorded, that is a decision for [[SKS-11]].

## Limits

- The analysis was made by the designer of the architecture. A second person should go through the hop types, at least H2, H3, H5, H8 and H12.
- An answer in the register is an intention. A threat is closed when the answer is built and a test shows it.
- It covers the chains that were traced. A new use case, a new client such as public pages or calendar feeds, or a new outside system needs its own chain and its own analysis first.
- It does not replace an independent security test before the application holds real member data.
