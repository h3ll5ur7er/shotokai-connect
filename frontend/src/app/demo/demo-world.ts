import { Me, Permission, Persona, Role, Session, SessionStatus } from '../api/generated';
import { IsoDay, addDays, weekday } from '../core/dates';
import { ProblemError } from '../core/problem';

/**
 * The backend, played from memory: the demo build and the component tests use it.
 *
 * It reads demo/demo-data.json, the file the backend seed reads too, and brings the
 * calendar to life by the same rules (backend/src/shotokai_connect/demo.py). Where
 * the backend refuses something, the world refuses it with the same code.
 */

export interface DemoData {
  people: { id: string; name: string; roles: string[]; permissions: string[] }[];
  planningRules: {
    slots: { weekday: number; start: string; end: string; location: string }[];
    holidays: { day: string; name: string }[];
    breaks: { first: string; last: string; name: string }[];
  };
  sessions: {
    pastLeaders: string[][];
    upcomingLeaders: string[][];
    staffedAhead: number;
    cancelledUpcoming: { index: number; reason: string };
  };
}

interface SessionRecord extends Omit<Session, 'status'> {
  held: boolean;
  cancelled: boolean;
}

function statusOf(session: SessionRecord): SessionStatus {
  if (session.cancelled) {
    return 'cancelled';
  }
  if (session.held) {
    return 'held';
  }
  return session.leaders.length > 0 ? 'staffed' : 'open';
}

/** The half-year of a day and the one after it, as first and last day. */
function periodAround(today: IsoDay): [IsoDay, IsoDay] {
  const year = Number(today.slice(0, 4));
  return today.slice(5, 7) <= '06'
    ? [`${year}-01-01`, `${year}-12-31`]
    : [`${year}-07-01`, `${year + 1}-06-30`];
}

export class DemoWorld {
  private readonly people: Me[];
  private readonly records: SessionRecord[];

  constructor(data: DemoData, today: IsoDay) {
    this.people = data.people
      .map((person) => ({
        id: person.id,
        displayName: person.name,
        roles: person.roles as Role[],
        permissions: person.permissions as Permission[],
      }))
      .sort((a, b) => a.displayName.localeCompare(b.displayName));
    this.records = this.plan(data, today);
    this.bringToLife(data, today);
  }

  // --- people

  personas(): Persona[] {
    return this.people.map(({ id, displayName, roles }) => ({
      id,
      displayName,
      roles: [...roles],
    }));
  }

  me(personId: string | null): Me {
    const person = this.people.find((candidate) => candidate.id === personId);
    if (!person) {
      throw new ProblemError('unauthenticated');
    }
    return structuredClone(person);
  }

  // --- training

  sessions(from: IsoDay, to: IsoDay): Session[] {
    return this.records
      .filter((record) => record.day >= from && record.day <= to)
      .map((record) => this.answer(record));
  }

  session(id: string): Session {
    return this.answer(this.record(id));
  }

  takeOver(id: string, personId: string | null): Session {
    const [record, person] = this.staffable(id, personId);
    if (!record.leaders.some((leader) => leader.id === person.id)) {
      record.leaders = [...record.leaders, { id: person.id, displayName: person.displayName }].sort(
        (a, b) => a.displayName.localeCompare(b.displayName),
      );
    }
    return this.answer(record);
  }

  withdraw(id: string, personId: string | null): Session {
    const [record, person] = this.staffable(id, personId);
    record.leaders = record.leaders.filter((leader) => leader.id !== person.id);
    return this.answer(record);
  }

  // --- inner workings

  private record(id: string): SessionRecord {
    const record = this.records.find((candidate) => candidate.id === id);
    if (!record) {
      throw new ProblemError('not-found');
    }
    return record;
  }

  private staffable(id: string, personId: string | null): [SessionRecord, Me] {
    const person = this.me(personId);
    if (!person.permissions.includes('session.lead')) {
      throw new ProblemError('forbidden');
    }
    const record = this.record(id);
    if (record.cancelled) {
      throw new ProblemError('session-cancelled');
    }
    if (record.held) {
      throw new ProblemError('session-held');
    }
    return [record, person];
  }

  private answer(record: SessionRecord): Session {
    return structuredClone({
      id: record.id,
      day: record.day,
      startTime: record.startTime,
      endTime: record.endTime,
      location: record.location,
      leaders: record.leaders,
      cancellationReason: record.cancellationReason,
      status: statusOf(record),
    });
  }

  /** Every slot on every matching day, without public holidays and training breaks. */
  private plan(data: DemoData, today: IsoDay): SessionRecord[] {
    const rules = data.planningRules;
    const slots = [...rules.slots].sort((a, b) => a.start.localeCompare(b.start));
    const holidays = new Set(rules.holidays.map((holiday) => holiday.day));
    const inBreak = (monthDay: string) =>
      rules.breaks.some((b) => b.first <= monthDay && monthDay <= b.last);

    const [first, last] = periodAround(today);
    const records: SessionRecord[] = [];
    for (let day = first; day <= last; day = addDays(day, 1)) {
      const monthDay = day.slice(5);
      if (holidays.has(monthDay) || inBreak(monthDay)) {
        continue;
      }
      for (const slot of slots.filter((candidate) => candidate.weekday === weekday(day))) {
        records.push({
          id: `demo-${day}T${slot.start}`,
          day,
          startTime: `${slot.start}:00`,
          endTime: `${slot.end}:00`,
          location: slot.location,
          leaders: [],
          cancellationReason: null,
          held: false,
          cancelled: false,
        });
      }
    }
    return records;
  }

  private bringToLife(data: DemoData, today: IsoDay): void {
    const rules = data.sessions;
    const leadersNamed = (names: string[]) =>
      this.people
        .filter((person) => names.includes(person.displayName))
        .map(({ id, displayName }) => ({ id, displayName }));

    const past = this.records.filter((record) => record.day < today);
    past.forEach((record, index) => {
      record.held = true;
      record.leaders = leadersNamed(rules.pastLeaders[index % rules.pastLeaders.length]);
    });

    const upcoming = this.records.filter((record) => record.day >= today);
    upcoming.slice(0, rules.staffedAhead).forEach((record, index) => {
      if (index === rules.cancelledUpcoming.index) {
        record.cancelled = true;
        record.cancellationReason = rules.cancelledUpcoming.reason;
      } else {
        record.leaders = leadersNamed(rules.upcomingLeaders[index % rules.upcomingLeaders.length]);
      }
    });
  }
}
