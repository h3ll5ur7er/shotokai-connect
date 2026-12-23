# Wiki module

In the wiki, members document their karate knowledge. The Technical Commission (TK) checks contributions for gross technical errors. The module is the **Wiki-MVP**: it can be built separately from the training module and is estimated on its own.

[TOC]

## Article lifecycle

| Status | German | Meaning |
| --- | --- | --- |
| new | Neu | Draft, visible |
| in review | In Review | The TK is checking it |
| published | Veröffentlicht | Approved |
| in revision | In Änderung | A new version is in progress |
| deleted | Gelöscht | Archived and hidden |

```mermaid
stateDiagram-v2
  [*] --> new: author creates
  new --> in_review: author submits
  in_review --> published: TK approves
  in_review --> new: TK suggests corrections
  published --> in_revision: someone edits
  in_revision --> in_review: author submits
  in_review --> in_revision: TK suggests corrections
  new --> deleted
  published --> deleted
  in_revision --> deleted
  deleted --> [*]
```

The specification lists the five states and the rules below; the transitions in the diagram are the working interpretation.

Rules:

- All articles that are not deleted are visible inside the club, whatever their status.
- Content that has not been reviewed is clearly marked as unreviewed.
- Deleted means logically deleted by default and hidden from normal readers. Restore and retention still have to be defined: [[SKS-5]].
- While a published article is being revised, its approved version stays available.

## WK-01 Articles and media

Priority: Wiki-MVP

- Members write articles with a title and practically unlimited rich-text content. Headings, lists, tables and internal links are supported.
- Images, graphics and videos can be embedded or uploaded. External media can be linked.
- Author, creation time, last change and the person who edited are shown.
- Articles can be developed together. The rules for editing other people's articles are still to be decided: [[SKS-5]].

Tasks: [[SKS-28]], [[SKS-29]].

## WK-02 Find and bundle

Priority: Wiki-MVP

- Tags are assigned freely and several per article. Tags are normalized, or synonyms are maintained, for example Mae-Geri and Mae Geri.
- Full-text search covers title, text and tags. Results can be filtered by tag and status.
- All contributions on a topic such as "Mae-Geri" can be found through tags or free text.

Tasks: [[SKS-30]], [[SKS-31]].

## WK-03 Review and quality principle

Priority: Wiki-MVP

- The states new, in review, published, in revision and deleted exist.
- The author submits an article for review. The Technical Commission can approve it or suggest corrections with a reason.
- Only gross technical errors are corrected. Personal views, training approaches and style are not editorially unified.
- An approved version is kept when the article is changed later. The revised version is reviewed again.

Task: [[SKS-32]].

## WK-04 Versions and traceability

Priority: Wiki-MVP

- Every article change is documented with person, date, time and version.
- Earlier versions can be viewed. Ideally text differences are highlighted and a version can be restored.
- The approval decision is logged with person and time.

Task: [[SKS-33]].

## Build or reuse

Before implementation, check whether an established wiki component covers the editor, search, media and version functions at lower cost. This is a requirement of the specification, not an afterthought: [[SKS-9]].

## Acceptance

Scenarios AC-5 to AC-8 on [[Acceptance scenarios]] cover this module. The rollout is tracked in [[SKS-34]].

## Related

- User stories US-30 to US-43: [[User-stories/Wiki-stories]]
- Who may do what: [[Roles and permissions]]
- Media limits and rights: [[Nonfunctional requirements]], [[SKS-6]]
- Later extensions for this module: BL-08 and BL-09 on [[Extension backlog]]
