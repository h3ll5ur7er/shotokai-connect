# Training stories

User stories of the training module. Format and actors: [[User stories]]. Requirements: [[Training module]].

[TOC]

## Plan

### US-10 Generate a half-year (core C1)

As a **committee member**, I want to generate all regular trainings of a half-year in one step, so that nobody has to enter several dozen dates by hand.

- I choose a half-year (1 January to 30 June, or 1 July to 31 December) and see a preview before anything is saved.
- Every Monday, Tuesday and Thursday of the period gets a session with the configured time and location.
- Public holidays produce no active session. Dates in a training break are not active trainings, but leaders can still volunteer for them (US-15).
- Generating the same half-year again creates no duplicates and leaves sessions that were edited or staffed untouched.

Source: TR-01 · Scenario: AC-1 · Milestone: M2 · **Open:** who may generate ([[SKS-3]])

### US-11 Maintain the schedule settings

As an **administrator**, I want to maintain training days, times, locations, public holidays and training breaks, so that the generated plan matches reality without a developer.

- Regular slots have a weekday, start and end time, location and training type.
- Public holidays are single dates; training breaks are date ranges.
- Changing a setting does not change sessions that already exist, unless I apply the change to them on purpose.

Source: TR-01 · Milestone: M2

### US-12 See the training calendar

As a **member**, I want to see the upcoming trainings as a list and as a calendar, so that I know when and where training takes place and whether it is on.

- Each session shows date, time, location and status. Open, staffed, cancelled and held sessions are told apart at a glance, not by colour alone.
- The list starts at today. I can switch between list and month view and filter by period and status.
- It works on a phone.
- I see leader names only if my roles allow it.

Source: TR-01 · Milestone: M2 · **Open:** leader names for members ([[SKS-2]])

## Staff

### US-13 Staff a training (core C2)

As a **committee member**, I want to enter who leads a session and change it later, so that every training has a responsible person.

- I can add, change and remove the responsible people of a session. A session without a leader stays open and is easy to find.
- A session can have more than one responsible person.
- Each change is stored with who made it and when.
- The status follows by itself: open without a leader, staffed with one.

Source: TR-01, TR-04 · Scenario: AC-2 · Milestone: M2 · **Open:** co-leads ([[SKS-3]])

### US-14 Take an open training myself

As a **training leader**, I want to enter myself for an open session, so that open dates get filled without going through the committee.

- On an open session I can enter myself with one tap, also on a phone.
- I can withdraw again; the session is then open again and the change is logged.

Source: open decision "Selbstbesetzung" · Milestone: M2 · **Open:** whether leaders may do this at all ([[SKS-2]])

### US-15 Volunteer for a holiday training

As a **training leader or assistant leader**, I want to enter myself for a date in the school holidays, so that a voluntary training can take place.

- Dates in a training break are visible as optional.
- When I enter myself, the date becomes an active, staffed session that members see in the calendar.
- When I withdraw and nobody else is entered, it is no longer an active training.

Source: TR-01 · Milestone: M2 · **Open:** how break dates are represented ([[SKS-3]])

### US-23 See my own sessions

As a **training leader**, I want to see the sessions I am responsible for, so that I do not miss one.

- A filter or start view shows my upcoming sessions and my held sessions that still lack an attendance list.

Source: open decision "Zugriff" · Milestone: M2

## Hold

### US-16 Cancel a training

As a **committee member or the responsible training leader**, I want to cancel a single session, so that members do not come in vain and the session is not counted.

- I can cancel with an optional reason and undo the cancellation.
- A cancelled session stays visible, marked as cancelled.
- A cancelled session never counts in reports.
- The cancellation is logged.

Source: TR-01, TR-03 · Scenario: AC-4 · Milestone: M2 · **Open:** who may cancel, who is told ([[SKS-3]])

### US-17 Move a training

As a **committee member**, I want to move a single session to another date, time or location, so that an exception does not need a cancellation plus a new entry.

- The moved session keeps its leaders and its history.
- The calendar shows that it was moved.

Source: TR-01 · Milestone: M2 · **Open:** what moving covers ([[SKS-3]])

## Record

### US-18 Record attendance (core C3)

As a **training leader**, I want to record who trained on my phone right after the training, so that attendance is captured once, in a minute, where it happens.

- From the start view I reach today's session in one tap.
- I tick members in a list that I can filter by typing part of a name.
- I add guests and trial participants by typing their names.
- I state who led the training; leaders are stored separately from participants.
- Saving takes one tap and confirms clearly. The session then counts as held.
- A session with a saved list shows who recorded it and when.

Source: TR-02 · Scenario: AC-3 · Milestone: M2

### US-19 Correct attendance

As a **training leader**, I want to add, remove and correct entries after saving, so that mistakes do not stay in the statistics.

- I can change the list of a past session, including guest names.
- A list recorded on the wrong session can be moved to the right one without typing it again.
- Every correction is logged with the old and the new value.

Source: TR-02, TR-04 · Milestone: M2 · **Open:** who may correct which session, and until when ([[SKS-3]])

### US-20 Read an attendance list

As a **member**, I want to see who attended a training, so that attendance is transparent in the club.

- On a held session I see the leaders, the participants and the guests.
- I cannot change anything.

Source: section 3, permission matrix · Milestone: M2

## Evaluate

### US-21 See visits and trainings led (core C4)

As a **member of the committee**, I want to see per person how many trainings they visited and how many they led in a period, so that participation and the leaders' load are visible.

- I choose a quarter, a half-year, a calendar year or any from and to date.
- Only held sessions count. Cancelled sessions do not.
- Leading or co-leading a training is counted as led, not as a visit.
- People who have left the club still appear in periods in which they trained.
- From each number I can open the sessions behind it.

Source: TR-03, TR-04 · Scenario: AC-3, AC-4 · Milestone: M2 · **Open:** who may see whose numbers; whether leading also counts as a visit ([[SKS-4]])

### US-22 See my own numbers

As a **member**, I want to see my own visits for a period, so that I know where I stand.

- I see my own counts and the sessions behind them, whatever the decision on wider report access.

Source: derived from TR-03 · Milestone: M2 · **Open:** ([[SKS-4]])

### US-24 Trace a change

As a **committee member**, I want to see who changed a leader assignment or an attendance entry and when, so that questions can be answered from facts.

- A session shows its history: who, when, what, old and new value.
- History cannot be edited or deleted in the application.

Source: TR-04 · Scenario: AC-2 · Milestone: M2

## Notes

Not in the specification; asked for informally by the club and picked from the [[Feature ideas]] (F-04).

### US-25 Note what a training is about

As a **training leader**, I want to write down the focus of a session beforehand and adjust it afterwards, so that I can prepare and others know what was trained.

- On a session I write a short note; I can change it or take it away.
- Before the training it says what is planned, afterwards what was done. It is one text.
- Everyone who sees the calendar can read the note.
- The change is recorded with who made it.

Source: informal request, F-04 · Milestone: built in the skeleton ([[SKS-64]]) · **Open:** who may write notes, and whether plan and review should be two texts ([[SKS-3]])

### US-26 Find when something was last trained

As a **training leader**, I want to search the notes for a technique or kata, so that I know when we last did it.

- I type a term; the trainings whose note holds it are listed, the latest first.
- Spelling variants find the same: "Heian Shodan", "heian-shodan".
- Each finding shows the day, who led, and the passage of the note.
- Without a search text I see the latest notes.

Source: informal request · Milestone: built in the skeleton ([[SKS-64]]) · **Open:** whether the search should understand meaning ([[SKS-57]])
