# Acceptance scenarios

The specification gives the developer eight scenarios for acceptance. The numbers `AC-1` to `AC-8` were added here for reference. Each scenario should end up as an automated end-to-end test.

| No. | Scenario | Module | Requirement | Tasks |
| --- | --- | --- | --- | --- |
| AC-1 | A half-year is generated. All Monday, Tuesday and Thursday sessions appear; excluded holiday dates do not appear as active trainings. | Training | TR-01 | [[SKS-19]], [[SKS-20]] |
| AC-2 | An unstaffed session can be staffed by the committee and reassigned afterwards. The change is logged. | Training | TR-01, TR-04 | [[SKS-22]], [[SKS-26]] |
| AC-3 | A training leader records three members and one guest on a smartphone. The report counts the visits correctly. | Training | TR-02, TR-03 | [[SKS-24]], [[SKS-25]] |
| AC-4 | The quarterly report and a free period return traceable results. Cancelled trainings do not count. | Training | TR-03 | [[SKS-25]] |
| AC-5 | A member searching for "Mae-Geri" finds matching tags as well as text passages in several articles. | Wiki | WK-02 | [[SKS-30]], [[SKS-31]] |
| AC-6 | A new wiki article is visible but marked as unreviewed. The TK can approve it. | Wiki | WK-03 | [[SKS-28]], [[SKS-32]] |
| AC-7 | A change to an approved article creates a new version that needs review, without overwriting the approved one. | Wiki | WK-03, WK-04 | [[SKS-32]], [[SKS-33]] |
| AC-8 | Users without permission cannot run protected editing actions, not even through direct URLs or API calls. | Both | Permissions | [[SKS-17]] |

The acceptance of each module is tracked in [[SKS-27]] (training) and [[SKS-34]] (wiki).
