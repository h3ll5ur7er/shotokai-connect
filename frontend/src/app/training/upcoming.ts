import { Session } from '../api/generated';

/** Questions the screens ask about sessions. Pure, so they are tested without a screen. */

export function ledBy(session: Session, personId: string | undefined): boolean {
  return session.leaders.some((leader) => leader.id === personId);
}

export interface MonthGroup {
  month: string;
  sessions: Session[];
}

/** Sessions in the order given, cut into months. `monthOf` names the month of a day. */
export function byMonth(sessions: Session[], monthOf: (day: string) => string): MonthGroup[] {
  const groups: MonthGroup[] = [];
  for (const session of sessions) {
    const month = monthOf(session.day);
    if (groups.at(-1)?.month !== month) {
      groups.push({ month, sessions: [] });
    }
    groups.at(-1)!.sessions.push(session);
  }
  return groups;
}
