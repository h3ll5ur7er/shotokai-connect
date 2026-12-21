import { AttendanceDraft } from './attendance-draft';

/**
 * Keeps what was ticked on this device until it is saved. A closed tab, a reload or
 * a hall without reception then costs nothing: the entries are there the next time.
 * Only ids and guest names are kept, and they are removed once saved.
 */
const key = (sessionId: string) => `sks.attendance.${sessionId}`;

export function keptDraft(sessionId: string): AttendanceDraft | undefined {
  const kept = localStorage.getItem(key(sessionId));
  return kept ? (JSON.parse(kept) as AttendanceDraft) : undefined;
}

export function keepDraft(sessionId: string, draft: AttendanceDraft): void {
  localStorage.setItem(key(sessionId), JSON.stringify(draft));
}

export function forgetDraft(sessionId: string): void {
  localStorage.removeItem(key(sessionId));
}
