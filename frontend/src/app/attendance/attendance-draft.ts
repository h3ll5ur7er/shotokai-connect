import { Attendance, AttendanceCommand } from '../api/generated';

/**
 * What a person has ticked on the recording screen, before it is saved.
 * Pure functions: the screen holds a draft, and these say what follows from it.
 */
export interface AttendanceDraft {
  /** Ids of those who led. */
  leaders: string[];
  /** Ids of the members who took part. */
  members: string[];
  /** Guests, each with the id the recording device gave it. */
  guests: { id: string; name: string }[];
}

export function draftOf(attendance: Attendance): AttendanceDraft {
  return {
    leaders: attendance.ledBy.map((person) => person.id),
    members: attendance.members.map((person) => person.id),
    guests: attendance.guests.map(({ id, name }) => ({ id, name })),
  };
}

/** Whoever leads is not also a participant: ticking as leader unticks as member. */
export function toggleLeader(draft: AttendanceDraft, personId: string): AttendanceDraft {
  const leads = draft.leaders.includes(personId);
  return {
    ...draft,
    leaders: leads ? draft.leaders.filter((id) => id !== personId) : [...draft.leaders, personId],
    members: draft.members.filter((id) => id !== personId),
  };
}

export function toggleMember(draft: AttendanceDraft, personId: string): AttendanceDraft {
  if (draft.leaders.includes(personId)) {
    return draft;
  }
  const present = draft.members.includes(personId);
  return {
    ...draft,
    members: present ? draft.members.filter((id) => id !== personId) : [...draft.members, personId],
  };
}

export function addGuest(draft: AttendanceDraft, id: string, name: string): AttendanceDraft {
  const trimmed = name.trim();
  return trimmed ? { ...draft, guests: [...draft.guests, { id, name: trimmed }] } : draft;
}

export function removeGuest(draft: AttendanceDraft, id: string): AttendanceDraft {
  return { ...draft, guests: draft.guests.filter((guest) => guest.id !== id) };
}

/**
 * The changes that turn the recorded list into the draft. Leaders first, because
 * adding a leader takes them off the participants.
 */
export function commandsFor(recorded: Attendance, draft: AttendanceDraft): AttendanceCommand[] {
  const before = draftOf(recorded);
  const added = (now: string[], then: string[]) => now.filter((id) => !then.includes(id));
  const guestIds = (guests: AttendanceDraft['guests']) => guests.map((guest) => guest.id);

  return [
    ...added(before.leaders, draft.leaders).map((personId): AttendanceCommand => ({
      kind: 'remove-leader',
      personId,
    })),
    ...added(draft.leaders, before.leaders).map((personId): AttendanceCommand => ({
      kind: 'add-leader',
      personId,
    })),
    ...added(before.members, draft.members).map((personId): AttendanceCommand => ({
      kind: 'remove-member',
      personId,
    })),
    ...added(draft.members, before.members).map((personId): AttendanceCommand => ({
      kind: 'add-member',
      personId,
    })),
    ...added(guestIds(before.guests), guestIds(draft.guests)).map((entryId): AttendanceCommand => ({
      kind: 'remove-guest',
      entryId,
    })),
    ...draft.guests
      .filter((guest) => !guestIds(before.guests).includes(guest.id))
      .map((guest): AttendanceCommand => ({
        kind: 'add-guest',
        entryId: guest.id,
        guestName: guest.name,
      })),
  ];
}
