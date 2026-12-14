# Wiki chains

Call chains of the wiki use cases C5 to C7. Conventions, the hop types and the findings are on [[Call chains]]. The threats at each hop are on [[Chain threats]].

[TOC]

## C5 Contribute knowledge

Story: US-30, US-38 on [[User stories]] · Actor: Author · Hops: 21

Two requests: adding a file (US-31), and saving the article. A new article and a change to an existing one (US-38) run through the same chain; for a published article the approved version stays untouched at step 17.

```mermaid
sequenceDiagram
  autonumber
  actor P as Author
  participant WA as Web application
  participant API as API endpoint
  participant SEC as Security
  participant KM as KnowledgeManager
  participant COE as ContentEngine
  participant AA as ArticleAccess
  participant MDA as MediaAccess
  participant SA as SearchAccess
  participant AUD as Audit
  participant EVT as Events
  Note over P,EVT: Add a file
  P->>WA: Choose an image or a video
  WA->>API: Send the file
  API->>SEC: Who is calling?
  API->>KM: addMedia(caller, file)
  KM->>SEC: May the caller upload?
  KM->>MDA: Accept the file: type by content, size, quota. Remove metadata. Store under a generated name
  KM->>AUD: File added
  KM->>WA: The ID of the file
  Note over P,EVT: Save the article
  P->>WA: Write, tag, save
  WA->>API: Send title, content, format, tags and the version the text is based on
  API->>SEC: Who is calling?
  API->>KM: saveVersion(caller, article, draft)
  KM->>AA: Read the article, if it exists
  KM->>SEC: May the caller create an article, or change this one?
  KM->>COE: Clean the content, normalize the tags, pull out links, file references and plain text
  KM->>MDA: Do the referenced files exist?
  KM->>AA: Store the new version, refused if the base version is stale. Status new or in revision. The approved version stays
  KM->>SA: Index title, plain text, tags and status
  KM->>AUD: Version stored
  KM->>EVT: ArticleChanged: article ID, version
  KM->>WA: The article as stored
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| | **Add a file** | | | |
| 1 | Author | Web application | Choose an image or a video | H1 |
| 2 | Web application | API endpoint | Send the file | H2 |
| 3 | API endpoint | Security | Who is calling? | H3 |
| 4 | API endpoint | KnowledgeManager | addMedia(caller, file) | H4 |
| 5 | KnowledgeManager | Security | May the caller upload? | H5 |
| 6 | KnowledgeManager | MediaAccess | Accept the file: type by content, size, quota. Remove metadata. Store under a generated name | H8 |
| 7 | KnowledgeManager | Audit | File added | H9 |
| 8 | KnowledgeManager | Web application | The ID of the file | H13 |
| | **Save the article** | | | |
| 9 | Author | Web application | Write, tag, save | H1 |
| 10 | Web application | API endpoint | Send title, content, format, tags and the version the text is based on | H2 |
| 11 | API endpoint | Security | Who is calling? | H3 |
| 12 | API endpoint | KnowledgeManager | saveVersion(caller, article, draft) | H4 |
| 13 | KnowledgeManager | ArticleAccess | Read the article, if it exists | H7 |
| 14 | KnowledgeManager | Security | May the caller create an article, or change this one? | H5 |
| 15 | KnowledgeManager | ContentEngine | Clean the content, normalize the tags, pull out links, file references and plain text | H6 |
| 16 | KnowledgeManager | MediaAccess | Do the referenced files exist? | H8 |
| 17 | KnowledgeManager | ArticleAccess | Store the new version, refused if the base version is stale. Status new or in revision. The approved version stays | H7 |
| 18 | KnowledgeManager | SearchAccess | Index title, plain text, tags and status | H7 |
| 19 | KnowledgeManager | Audit | Version stored | H9 |
| 20 | KnowledgeManager | Events | ArticleChanged: article ID, version | H10 |
| 21 | KnowledgeManager | Web application | The article as stored | H13 |

Notes:

- The author is the caller established at step 11, never a name in the request.
- ContentEngine reads nothing itself; it gets the text and returns the cleaned text and what it found in it.
- Files that no version refers to are removed by a timed job.
- Open: what the search shows for an article with an approved version and a newer unreviewed one ([[SKS-5]]). And how an author is helped when their save is refused as stale.

## C6 Review knowledge

Story: US-36, US-37 on [[User stories]] · Actor: Reviewer · Hops: 21

Reading the waiting version with its differences, then deciding. Approving and returning with a reason (US-37) are the same chain. Submitting (US-35), deleting, restoring (US-40), locking and hiding (US-41) follow the second half with another action name.

```mermaid
sequenceDiagram
  autonumber
  actor P as Reviewer
  participant WA as Web application
  participant API as API endpoint
  participant SEC as Security
  participant KM as KnowledgeManager
  participant NM as NotificationManager
  participant COE as ContentEngine
  participant AA as ArticleAccess
  participant SA as SearchAccess
  participant MSA as MessageAccess
  participant AUD as Audit
  participant EVT as Events
  Note over P,EVT: Read
  P->>WA: Open the review queue, open a version
  WA->>API: Request the waiting version and its comparison with the approved one
  API->>SEC: Who is calling?
  API->>KM: getReview(caller, article, version)
  KM->>SEC: May the caller review?
  KM->>AA: Read the waiting and the approved version
  KM->>COE: compare(approved, waiting)
  KM->>WA: Both versions and their differences
  Note over P,EVT: Decide
  P->>WA: Approve, or return with a reason
  WA->>API: Send the decision: article, exact version number, approve or return, reason
  API->>SEC: Who is calling?
  API->>KM: decide(caller, article, version, decision)
  KM->>AA: Read the article and that version
  KM->>SEC: May the caller approve this version?
  KM->>AA: Record the decision with person and time. On approval, make this the approved version. Set the status
  KM->>SA: Update the status in the index
  KM->>AUD: Decision
  KM->>EVT: VersionApproved or VersionReturned
  KM->>WA: The article
  EVT-)NM: VersionApproved or VersionReturned (M3: the author is told)
  NM->>MSA: Send to the author (M3)
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| | **Read** | | | |
| 1 | Reviewer | Web application | Open the review queue, open a version | H1 |
| 2 | Web application | API endpoint | Request the waiting version and its comparison with the approved one | H2 |
| 3 | API endpoint | Security | Who is calling? | H3 |
| 4 | API endpoint | KnowledgeManager | getReview(caller, article, version) | H4 |
| 5 | KnowledgeManager | Security | May the caller review? | H5 |
| 6 | KnowledgeManager | ArticleAccess | Read the waiting and the approved version | H7 |
| 7 | KnowledgeManager | ContentEngine | compare(approved, waiting) | H6 |
| 8 | KnowledgeManager | Web application | Both versions and their differences | H13 |
| | **Decide** | | | |
| 9 | Reviewer | Web application | Approve, or return with a reason | H1 |
| 10 | Web application | API endpoint | Send the decision: article, exact version number, approve or return, reason | H2 |
| 11 | API endpoint | Security | Who is calling? | H3 |
| 12 | API endpoint | KnowledgeManager | decide(caller, article, version, decision) | H4 |
| 13 | KnowledgeManager | ArticleAccess | Read the article and that version | H7 |
| 14 | KnowledgeManager | Security | May the caller approve this version? | H5 |
| 15 | KnowledgeManager | ArticleAccess | Record the decision with person and time. On approval, make this the approved version. Set the status | H7 |
| 16 | KnowledgeManager | SearchAccess | Update the status in the index | H7 |
| 17 | KnowledgeManager | Audit | Decision | H9 |
| 18 | KnowledgeManager | Events | VersionApproved or VersionReturned | H10 |
| 19 | KnowledgeManager | Web application | The article | H13 |
| 20 | Events | NotificationManager | VersionApproved or VersionReturned (M3: the author is told) (later, not in the same request) | H10 |
| 21 | NotificationManager | MessageAccess | Send to the author (M3) | H11 |

Notes:

- A decision names one version. If a newer version exists, the article stays in revision and the reviewer is told.
- Whether a reviewer may approve a version they wrote is open ([[SKS-5]]). The rule sits in the policy.

## C7 Find knowledge

Story: US-33 on [[User stories]] · Actor: Member · Hops: 8

The pattern of every reading chain: establish the caller, ask Security what they may see, hand that restriction to the access service.

```mermaid
sequenceDiagram
  autonumber
  actor P as Member
  participant WA as Web application
  participant API as API endpoint
  participant SEC as Security
  participant KM as KnowledgeManager
  participant COE as ContentEngine
  participant SA as SearchAccess
  P->>WA: Type 'Mae-Geri'
  WA->>API: Request the search: term, tag filter, status filter
  API->>SEC: Who is calling?
  API->>KM: search(caller, term, filters)
  KM->>SEC: May the caller read articles, and which not?
  KM->>COE: Normalize the term the way tags and the index are normalized
  KM->>SA: query(term, filters, restriction): articles, matching tags, passages
  KM->>WA: The results
```

| No. | From | To | What happens | Hop type |
| :-: | --- | --- | --- | :-: |
| 1 | Member | Web application | Type "Mae-Geri" | H1 |
| 2 | Web application | API endpoint | Request the search: term, tag filter, status filter | H2 |
| 3 | API endpoint | Security | Who is calling? | H3 |
| 4 | API endpoint | KnowledgeManager | search(caller, term, filters) | H4 |
| 5 | KnowledgeManager | Security | May the caller read articles, and which not? | H5 |
| 6 | KnowledgeManager | ContentEngine | Normalize the term the way tags and the index are normalized | H6 |
| 7 | KnowledgeManager | SearchAccess | query(term, filters, restriction): articles, matching tags, passages | H7 |
| 8 | KnowledgeManager | Web application | The results | H13 |

Notes:

- The term is normalized by the same rule at indexing (C5, step 15) and at searching. Both go through ContentEngine.
- Deleted articles and hidden versions are left out inside SearchAccess, not filtered from the results afterwards.
