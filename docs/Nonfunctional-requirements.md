# Nonfunctional requirements

The requirements of the specification, each with where it is addressed.

| Area | Requirement | Addressed in |
| --- | --- | --- |
| Responsive, mobile | Responsive web application. Recording attendance on a phone is especially simple and takes few steps. | [[SKS-14]], [[SKS-24]], [[SKS-10]] |
| Login and security | Personal login, secure role checks, encrypted transport, adequate data backup. | [[SKS-16]], [[SKS-17]], [[SKS-15]], [[SKS-18]] |
| Data protection | Personal data is used for its purpose only, access is limited, deletion and retention periods are defined. Special care for minors and for photos and videos. | [[SKS-11]], [[SKS-6]] |
| Media uploads | File type and size limits, permissions and a suitable storage strategy. | [[SKS-6]], [[SKS-29]] |
| Operations and maintainability | Central master data, traceable logs, recoverability and a maintainable architecture. | [[SKS-19]], [[SKS-26]], [[SKS-18]], [[Architecture]] |
| Usability | Low-barrier operation, understandable error messages, consistent search and filter logic. | [[SKS-14]], [[SKS-27]], [[SKS-34]] |
| Build or reuse | Before implementation, check whether an established wiki component covers the editor, search, media and version functions at lower cost. | [[SKS-9]] |

## Hosting goal

Not part of the specification, but a project goal: the whole backend must be easy to host. It runs as containers with Docker Compose, so that one host and one command bring up the application. See [[Architecture/Deployment]].

## Working assumptions

These are not in the specification. They follow from its context and need confirmation in [[SKS-7]] and [[SKS-11]].

- The user interface is German, with Swiss formats for dates and times (the club's site is shotokai.ch). The time zone is Europe/Zurich.
- The club is in Switzerland, so the Swiss Federal Act on Data Protection applies to the personal data.
- Which school holidays and public holidays apply depends on the canton and is configured, not hard-coded: [[SKS-19]].
- A few hundred users at most. No high-availability setup is needed; a single small host is enough.
