# Training module

The training module is the **MVP**: the first productive version of Shotokai Connect. It covers the regular adult trainings on Monday, Tuesday and Thursday.

[TOC]

## Workflow

| Step | Action | Result |
| --- | --- | --- |
| 1 · Plan | Generate the half-year; check public holidays and breaks | Training sessions exist |
| 2 · Staff | Training leaders enter who leads; free sessions stay open | Responsibility is clear |
| 3 · Hold | The training takes place or is cancelled | Session status is current |
| 4 · Record | The training leader selects members and enters guests | Attendance list is saved |
| 5 · Evaluate | Reports by period and person | Visits and led trainings are visible |

```mermaid
flowchart LR
  plan[1 Plan<br>generate half-year] --> staff[2 Staff<br>enter leaders]
  staff --> hold[3 Hold<br>takes place or cancelled]
  hold --> record[4 Record<br>attendance and guests]
  record --> evaluate[5 Evaluate<br>reports]
```

## Session status

The calendar must clearly mark four states. The specification names them but does not define the transitions; the diagram is the working interpretation.

```mermaid
stateDiagram-v2
  [*] --> open: generated
  open --> staffed: leader entered
  staffed --> open: leader removed
  open --> cancelled: cancelled
  staffed --> cancelled: cancelled
  staffed --> held: training took place
  open --> held: took place without a planned leader
  held --> [*]
  cancelled --> [*]
```

| Status | German | Meaning |
| --- | --- | --- |
| open | offen | No responsible leader yet |
| staffed | besetzt | At least one responsible leader is entered |
| cancelled | abgesagt | Does not take place; never counts in reports |
| held | durchgeführt | Took place; the only status that counts in reports |

> [!NOTE]
> Not specified and to be settled in [[SKS-3]]: what marks a session as held (saving the attendance list, an explicit action, or the date passing), and how sessions in school breaks are represented. Sessions excluded for holidays must not appear as active trainings, yet leaders and assistants may volunteer for sessions during school holidays.

## TR-01 Training calendar

Priority: MVP

- Half-years run from 1 January to 30 June and from 1 July to 31 December. The regular adult trainings on Monday, Tuesday and Thursday are generated automatically.
- Each session stores date, time, location, status and the responsible person or people. Time and location are configured centrally.
- The leader fields may stay empty. Every member of the committee of training leaders and assistant leaders (TL-/TLA-Gremium) can create, change and remove entries.
- Single sessions can be cancelled, moved or excluded. Public holidays and training breaks (school holidays) are taken into account. During school holidays, leaders and assistant leaders can enter themselves voluntarily.
- A list view and a calendar view exist. Open, staffed, cancelled and held trainings are clearly marked.

Tasks: [[SKS-19]], [[SKS-20]], [[SKS-21]], [[SKS-22]], [[SKS-23]].

## TR-02 Attendance

Priority: MVP

- The attendance list is linked directly to the training session. It is recorded on a phone after the training ends.
- Members are picked by multi-select from the member list. Guests and people on a trial training (Schnuppernde) are entered as free text names.
- Entries can be saved, corrected and deleted. The person leading the training is recorded separately from the participants.

Task: [[SKS-24]].

> [!NOTE]
> The specification also lists an optional suggestion: take the participants of an earlier training as a preselection. The club marked it as invented by the AI that helped draft the document and as backlog material, because it would rarely be useful. It is tracked as [[SKS-44]] and is not part of the MVP.

## TR-03 Reports

Priority: MVP

- Per person, show the number of training visits and the number of trainings led.
- Predefined filters for quarter, half-year and calendar year, plus a freely chosen from and to date.
- Only trainings that were actually held count. Cancelled sessions are left out.
- Leading or co-leading a training is not counted as a training visit.

Task: [[SKS-25]].

> [!IMPORTANT]
> The last rule is stated in TR-03, but the list of open decisions still asks whether leading also counts as participation, and who may see person-related reports. Treat both as unconfirmed until [[SKS-4]] is closed.

## TR-04 History and data care

Priority: MVP

- Store traceably who changed a leader assignment or an attendance entry, and when.
- Former members continue to appear correctly in historical reports.

Tasks: [[SKS-26]], and the member status handling in [[SKS-17]].

## Acceptance

Scenarios AC-1 to AC-4 and AC-8 on [[Acceptance scenarios]] cover this module. The rollout is tracked in [[SKS-27]].

## Related

- User stories US-10 to US-24: [[User-stories/Training-stories]]
- Who may do what: [[Roles and permissions]]
- Data: [[Domain model]]
- Later extensions for this module: BL-02 to BL-07 on [[Extension backlog]]
