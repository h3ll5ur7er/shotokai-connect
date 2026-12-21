import {
  Article,
  ArticleFinding,
  ArticleStatus,
  Attendance,
  AttendanceCommand,
  Me,
  NoteFinding,
  Permission,
  Persona,
  RecordingSheet,
  Role,
  Session,
  SessionStatus,
} from '../api/generated';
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
    pastNotes: string[];
    upcomingNotes: string[];
    pastAttendance: string[][];
    pastGuests: string[][];
  };
  articles: { title: string; author: string; status: string; tags: string[]; body: string }[];
}

interface SessionRecord extends Omit<Session, 'status' | 'present'> {
  held: boolean;
  cancelled: boolean;
  /** Who was there, by id. Undefined until attendance is recorded. */
  attendance?: {
    ledBy: string[];
    members: string[];
    guests: { id: string; name: string }[];
    recordedBy: string;
    recordedAt: string;
  };
}

const MAX_NOTE = 2000;
const MAX_GUEST_NAME = 80;
const MAX_FINDINGS = 20;
const PASSAGE_LENGTH = 240;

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

/** Lower case, without accents and without anything but letters and digits: "Mae-Geri" is "maegeri". */
export function normalize(text: string): string {
  return text
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[^a-z0-9]/g, '');
}

export class DemoWorld {
  private readonly people: Me[];
  private readonly records: SessionRecord[];
  private readonly articles: Article[];

  constructor(
    data: DemoData,
    private readonly today: IsoDay,
  ) {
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
    this.articles = data.articles
      .map((article, index) => ({
        id: `demo-article-${index + 1}`,
        title: article.title,
        body: article.body,
        tags: [...article.tags],
        status: article.status as ArticleStatus,
        author: this.named(article.author),
        updatedAt: `${today}T12:00:00Z`,
      }))
      .sort((a, b) => a.title.localeCompare(b.title));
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

  // --- training notes

  setNote(id: string, text: string, personId: string | null): Session {
    this.may(personId, 'notes.write');
    const note = text.trim();
    if (note.length > MAX_NOTE) {
      throw new ProblemError('invalid');
    }
    const record = this.record(id);
    record.note = note;
    return this.answer(record);
  }

  /** Sessions whose note holds every word of the search text, latest first. */
  findNotes(search: string): NoteFinding[] {
    const listing = search.trim() === '';
    const words = wordsOf(search);
    if (!listing && words.length === 0) {
      return [];
    }
    return this.records
      .filter((record) => record.note)
      .sort((a, b) => b.day.localeCompare(a.day) || b.startTime.localeCompare(a.startTime))
      .flatMap((record) => {
        const passages = passagesOf(record.note);
        const passage = listing
          ? passages[0]
          : passages.find((candidate) => holdsAll(candidate, words));
        return passage === undefined ? [] : [{ session: this.answer(record), passage }];
      })
      .slice(0, MAX_FINDINGS);
  }

  // --- attendance

  /** Who led and who took part. Until recorded: the planned leaders, and nobody else. */
  attendance(sessionId: string): Attendance {
    const record = this.record(sessionId);
    const attended = record.attendance;
    return structuredClone({
      ledBy: attended ? this.names(attended.ledBy) : record.leaders,
      members: this.names(attended?.members ?? []),
      guests: [...(attended?.guests ?? [])].sort((a, b) => a.name.localeCompare(b.name)),
      recorded: attended !== undefined,
      recordedBy: attended ? this.names([attended.recordedBy])[0] : null,
      recordedAt: attended?.recordedAt ?? null,
    });
  }

  sheet(sessionId: string, personId: string | null): RecordingSheet {
    this.may(personId, 'attendance.record');
    return {
      session: this.session(sessionId),
      roster: this.people.map((person) => ({
        id: person.id,
        displayName: person.displayName,
        canLead: person.permissions.includes('session.lead'),
      })),
      attendance: this.attendance(sessionId),
    };
  }

  /** Applies changes to an attendance list, by the rules of the backend. */
  recordAttendance(
    sessionId: string,
    commands: AttendanceCommand[],
    personId: string | null,
  ): Attendance {
    const recorder = this.may(personId, 'attendance.record');
    const record = this.record(sessionId);
    if (record.cancelled) {
      throw new ProblemError('session-cancelled');
    }
    if (record.day > this.today) {
      throw new ProblemError('session-not-started');
    }
    commands.forEach((command) => this.check(command));

    const attended = (record.attendance ??= {
      ledBy: record.leaders.map((leader) => leader.id),
      members: [],
      guests: [],
      recordedBy: recorder.id,
      recordedAt: '',
    });
    for (const { kind, personId: person, entryId, guestName } of commands) {
      const without = (ids: string[]) => ids.filter((id) => id !== person);
      switch (kind) {
        case 'add-member':
          if (!attended.ledBy.includes(person!)) {
            attended.members = [...without(attended.members), person!];
          }
          break;
        case 'remove-member':
          attended.members = without(attended.members);
          break;
        case 'add-leader':
          attended.members = without(attended.members);
          attended.ledBy = [...without(attended.ledBy), person!];
          break;
        case 'remove-leader':
          attended.ledBy = without(attended.ledBy);
          break;
        case 'add-guest':
          if (!attended.guests.some((guest) => guest.id === entryId)) {
            attended.guests.push({ id: entryId!, name: guestName!.trim() });
          }
          break;
        case 'remove-guest':
          attended.guests = attended.guests.filter((guest) => guest.id !== entryId);
          break;
      }
    }
    attended.recordedBy = recorder.id;
    attended.recordedAt = new Date().toISOString();
    record.held = true;
    return this.attendance(sessionId);
  }

  private check(command: AttendanceCommand): void {
    const guest = command.kind === 'add-guest' || command.kind === 'remove-guest';
    const name = command.guestName?.trim() ?? '';
    const known = this.people.some((person) => person.id === command.personId);
    const adding = command.kind === 'add-member' || command.kind === 'add-leader';
    if (
      (guest && !command.entryId) ||
      (command.kind === 'add-guest' && (!name || name.length > MAX_GUEST_NAME)) ||
      (!guest && !command.personId) ||
      (adding && !known)
    ) {
      throw new ProblemError('invalid');
    }
  }

  // --- wiki

  /**
   * Articles whose title, tags or text hold every word of the search text, in any
   * spelling. Simpler than the backend, which also ranks; the findings are the same.
   */
  findArticles(search: string): ArticleFinding[] {
    const listing = search.trim() === '';
    const words = wordsOf(search);
    if (!listing && words.length === 0) {
      return [];
    }
    return this.articles.flatMap((article) => {
      const passages = passagesOf(article.body);
      const heading = `${article.title} ${article.tags.join(' ')}`;
      // Found by title or tags, an article shows how it begins.
      const passage =
        listing || holdsAll(heading, words)
          ? passages[0]
          : passages.find((candidate) => holdsAll(candidate, words));
      if (passage === undefined) {
        return [];
      }
      const { id, title, tags, status, author } = article;
      return [structuredClone({ id, title, tags, status, author, passage })];
    });
  }

  article(id: string): Article {
    const article = this.articles.find((candidate) => candidate.id === id);
    if (!article) {
      throw new ProblemError('not-found');
    }
    return structuredClone(article);
  }

  // --- inner workings

  private named(name: string): { id: string; displayName: string } {
    const { id, displayName } = this.people.find((person) => person.displayName === name)!;
    return { id, displayName };
  }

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
    const attended = record.attendance;
    return structuredClone({
      id: record.id,
      day: record.day,
      startTime: record.startTime,
      endTime: record.endTime,
      location: record.location,
      leaders: record.leaders,
      cancellationReason: record.cancellationReason,
      note: record.note,
      present: attended ? attended.members.length + attended.guests.length : null,
      status: statusOf(record),
    });
  }

  private may(personId: string | null, permission: Permission): Me {
    const person = this.me(personId);
    if (!person.permissions.includes(permission)) {
      throw new ProblemError('forbidden');
    }
    return person;
  }

  private names(ids: string[]): { id: string; displayName: string }[] {
    return this.people
      .filter((person) => ids.includes(person.id))
      .map(({ id, displayName }) => ({ id, displayName }));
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
          note: '',
          held: false,
          cancelled: false,
        });
      }
    }
    return records;
  }

  private bringToLife(data: DemoData, today: IsoDay): void {
    const rules = data.sessions;
    const turn = <T>(pattern: T[], index: number) => pattern[index % pattern.length];
    const idsOf = (names: string[]) =>
      this.people.filter((person) => names.includes(person.displayName)).map(({ id }) => id);

    // Every session before today was led, noted and attended.
    const past = this.records.filter((record) => record.day < today);
    past.forEach((record, index) => {
      const leaders = turn(rules.pastLeaders, index);
      record.leaders = this.names(idsOf(leaders));
      record.note = turn(rules.pastNotes, index);
      record.held = true;
      record.attendance = {
        ledBy: idsOf(leaders),
        members: idsOf(turn(rules.pastAttendance, index).filter((name) => !leaders.includes(name))),
        guests: turn(rules.pastGuests, index).map((name, n) => ({
          id: `${record.id}-guest-${n}`,
          name,
        })),
        recordedBy: this.named(leaders[0]).id,
        recordedAt: `${record.day}T20:45:00Z`,
      };
    });

    // From today on: some staffed, some open, one cancelled, a few with a note.
    const upcoming = this.records.filter((record) => record.day >= today);
    upcoming.slice(0, rules.staffedAhead).forEach((record, index) => {
      if (index === rules.cancelledUpcoming.index) {
        record.cancelled = true;
        record.cancellationReason = rules.cancelledUpcoming.reason;
        return;
      }
      record.leaders = this.names(idsOf(turn(rules.upcomingLeaders, index)));
      if (record.leaders.length > 0) {
        record.note = rules.upcomingNotes[index] ?? '';
      }
    });
  }
}

/** The words of a search text that are long enough to compare, normalized. */
function wordsOf(search: string): string[] {
  return search
    .split(/\s+/)
    .map(normalize)
    .filter((word) => word.length >= 3);
}

/**
 * A text cut into passages as the backend cuts it: sentences gathered up to
 * PASSAGE_LENGTH characters, paragraphs never joined.
 */
export function passagesOf(text: string): string[] {
  const passages: string[] = [];
  for (const paragraph of text.split(/\n\s*\n/)) {
    let current = '';
    for (const sentence of paragraph.trim().split(/(?<=[.!?])\s+/)) {
      if (current && current.length + 1 + sentence.length > PASSAGE_LENGTH) {
        passages.push(current);
        current = sentence;
      } else {
        current = `${current} ${sentence}`.trim();
      }
    }
    if (current) {
      passages.push(current);
    }
  }
  return passages;
}

function holdsAll(passage: string, words: string[]): boolean {
  const normalized = normalize(passage);
  return words.every((word) => normalized.includes(word));
}
