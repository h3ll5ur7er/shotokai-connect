# Domain model

The business objects as the specification lists them. This is the business view; table and field names are decided during implementation.

[TOC]

## Objects

| Object | German | Essential information |
| --- | --- | --- |
| Person / member | Person / Mitglied | ID, name, membership status, roles, ClubDesk reference if any |
| Training session | Training | ID, date, time, location, type, status, planned and actual leader |
| Attendance | Anwesenheit | Training, person or guest name, timestamp, edit history |
| Article | Artikel | ID, title, content, status, tags, author, timestamps |
| Article version | Artikelversion | Article, version number, content, editor, approval |
| Medium | Medium | File or URL, type, assignment, rights, metadata |

## Relations

```mermaid
erDiagram
  PERSON ||--o{ ROLE_ASSIGNMENT : has
  PERSON ||--o{ TRAINING_LEADER : "leads (planned / actual)"
  TRAINING ||--o{ TRAINING_LEADER : "is led by"
  TRAINING ||--o{ ATTENDANCE : has
  PERSON |o--o{ ATTENDANCE : "attends (or guest name)"
  PERSON ||--o{ ARTICLE : authors
  ARTICLE ||--|{ ARTICLE_VERSION : has
  PERSON ||--o{ ARTICLE_VERSION : edits
  ARTICLE }o--o{ TAG : "tagged with"
  ARTICLE ||--o{ MEDIUM : embeds
  PERSON ||--o{ AUDIT_ENTRY : causes
```

`ROLE_ASSIGNMENT`, `TRAINING_LEADER`, `TAG` and `AUDIT_ENTRY` are not listed as objects in the specification. They follow from its requirements: combinable roles, several responsible people per session, tags with synonyms, and the change history.

## Notes per object

**Person / member**

- Former members stay in the data so that historical reports remain correct (TR-04). A person is deactivated, not deleted. Deletion and retention periods are a data protection question: [[SKS-11]].
- The ClubDesk reference prepares the later member sync (BL-01, [[SKS-35]]).
- Guests and people on a trial training are not persons. They are free text names on an attendance list.

**Training session**

- Type is "adult training" in the MVP. The field exists so that youth and children's trainings can follow (BL-06, [[SKS-41]]).
- Planned and actual leader are distinct: the plan says who should lead, the attendance record says who led. Reports count trainings led from what actually happened.
- A session can have more than one responsible person. How co-leads are modelled is open: [[SKS-3]].
- Status values: see [[Training module]].

**Attendance**

- Either a reference to a person or a guest name, never both.
- The leader of the training is recorded separately from the participants.
- Every change is traceable: who, when, what (TR-04).

**Article and article version**

- The article carries the current status; each change creates a version with person, date, time and number (WK-04).
- The approved version must survive later edits. A published article in revision therefore has two relevant versions: the approved one that readers see as reviewed, and the newer one waiting for review.
- An approval is stored with the approving person and the time.
- Status values: see [[Wiki module]].

**Medium**

- Either an uploaded file or a link to external media.
- Rights and consent matter, especially for photos and videos and for minors: [[SKS-6]], [[SKS-11]].
