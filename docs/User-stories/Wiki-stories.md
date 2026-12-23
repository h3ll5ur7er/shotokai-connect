# Wiki stories

User stories of the wiki module. Format and actors: [[User stories]]. Requirements: [[Wiki module]].

[TOC]

## Write

### US-30 Write an article (core C5)

As a **member**, I want to write an article with a title and formatted text, so that my karate knowledge is kept for the club.

- The editor supports headings, lists, tables and links to other articles, and has no practical length limit.
- After saving, the article is visible to all members and clearly marked as unreviewed.
- The article shows me as author, with creation time, last change and last editor.
- Writing works on a phone; long articles are comfortable on a larger screen.

Source: WK-01, WK-03 · Scenario: AC-6 · Milestone: M2 · **Open:** whether an article is visible while it is being written ([[SKS-5]])

### US-31 Add media

As an **author**, I want to add images, graphics and videos to an article, so that movements can be shown and not only described.

- I can upload a file or link external media, and place it in the text.
- Files of a disallowed type or size are refused with an understandable message before I wait for an upload.
- Media are only delivered to signed-in members.
- I confirm that I may use the material and that the people shown agree.

Source: WK-01, section 8 · Milestone: M2 · **Open:** limits, rights, consent, storage ([[SKS-6]])

### US-32 Tag an article

As an **author**, I want to give an article several free tags, so that it can be found with others on the same topic.

- While typing I am offered existing tags.
- Spelling variants lead to the same tag: "Mae-Geri" and "Mae Geri" are one.
- A tag page lists all articles carrying it.

Source: WK-02 · Scenario: AC-5 · Milestone: M2

### US-38 Change a published article (core C5)

As a **member**, I want to improve an article that is already approved, so that knowledge can grow together.

- My change creates a new version that needs review.
- Until it is approved, readers still find the approved version, marked as reviewed, and can see that a newer unreviewed version exists.
- The article shows as "in revision".
- If someone else saved while I was writing, my save is refused, my text is not lost, and I can see what changed.

Source: WK-01, WK-03, WK-04 · Scenario: AC-7 · Milestone: M2 · **Open:** who may change other people's articles ([[SKS-5]])

### US-40 Delete and restore an article

As an **author**, I want to remove an article of mine, so that outdated or mistaken content disappears.

- A deleted article is hidden from readers and from search, not destroyed.
- An authorized person can restore it with its versions.

Source: section 5 · Milestone: M2 · **Open:** who may delete and restore, how long deleted articles are kept ([[SKS-5]], [[SKS-11]])

## Find and read

### US-33 Find articles (core C7)

As a **member**, I want to search for a term such as "Mae-Geri", so that I find everything the club has written about it.

- The search covers titles, text and tags.
- I get matching tags and matching text passages from several articles, with the hit highlighted.
- Spelling variants find the same results.
- I can filter the results by tag and by status.

Source: WK-02 · Scenario: AC-5 · Milestone: M2

### US-42 Find a technique by another word for it

As a **member**, I want to search with the German word I know, so that I also find what is written under the Japanese term, and the other way round.

- "Fusstritt" finds texts that only say "Mae-Geri"; "Mae-Geri" finds texts that only say "Fusstritt nach vorne".
- It works in the wiki and in the training notes.
- I can read which terms the search knows, and what other words it knows for each.

Source: idea F-20, finding of [[SKS-57]] · Milestone: built in the skeleton ([[SKS-65]])

### US-43 Keep the glossary of terms

As a **member of the Technical Commission**, I want to add, change and remove terms and the other words for them, so that the search knows the club's vocabulary.

- An entry is a term with at least one other word: another spelling or a German description.
- A term stands in the glossary once, whatever the spelling.
- A change works in the search at once.
- Who keeps the glossary is not decided; training leaders may too, for now.

Source: idea F-20 · Milestone: built in the skeleton ([[SKS-65]])

### US-34 Read an article and know its standing

As a **member**, I want to see at once whether what I read was reviewed, so that I can judge how far to rely on it.

- Every article shows its status. Unreviewed content is marked clearly and without alarm.
- I see author, dates and last editor.

Source: section 5, WK-01 · Scenario: AC-6 · Milestone: M2

### US-39 See how an article changed

As a **member**, I want to open earlier versions of an article, so that I can follow how it developed.

- The version list shows number, person, date and time, and which version was approved by whom.
- I can open an old version.
- Ideally I can compare two versions with differences highlighted.
- An authorized person can restore an old version; that creates a new version.

Source: WK-04 · Milestone: M2 · **Open:** whether diff and restore are part of the Wiki-MVP ([[SKS-33]])

## Review

### US-35 Submit for review

As an **author**, I want to hand in my article for review, so that the Technical Commission knows it is ready.

- One action moves the article to "in review".
- I can see that it is waiting and since when.

Source: WK-03 · Milestone: M2

### US-36 Approve an article (core C6)

As a **reviewer**, I want to approve a submitted version, so that members know it contains no gross technical errors.

- I see a queue of versions waiting for review, oldest first.
- For a changed article I see what changed since the approved version.
- Approving marks the version as published. My name and the time are stored with the decision.
- The screen reminds me of the principle: gross technical errors only, no unifying of views or style.
- Nobody without the TK role can approve, whatever they try.

Source: WK-03, WK-04 · Scenario: AC-6, AC-8 · Milestone: M2 · **Open:** approving one's own version ([[SKS-5]])

### US-37 Suggest corrections

As a **reviewer**, I want to return a version with a reason, so that the author can fix a technical error themselves.

- I must give a reason.
- The author sees the reason on the article.
- The article stays visible and unreviewed; nothing is lost.

Source: WK-03 · Milestone: M2

### US-41 Intervene in a problem article

As a **reviewer or administrator**, I want to lock an article or hide a single version, so that unlawful or abusive content can be stopped at once.

- Locking prevents further edits; hiding removes a version from readers without destroying the history.
- Both need a reason and are logged.

Source: not in the specification; found through stressors ([[Architecture/Residuality-analysis]]) · Milestone: M2 candidate · **Open:** ([[SKS-5]])
