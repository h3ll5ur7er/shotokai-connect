import {
  Article,
  ArticleFinding,
  ArticleStatus,
  Me,
  Permission,
  Persona,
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
  };
  articles: { title: string; author: string; status: string; tags: string[]; body: string }[];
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

  // --- wiki

  /**
   * Articles whose title, tags or text hold every word of the search text, in any
   * spelling. Simpler than the backend, which also ranks; the findings are the same.
   */
  findArticles(search: string): ArticleFinding[] {
    const listing = search.trim() === '';
    const words = search
      .split(/\s+/)
      .map(normalize)
      .filter((word) => word.length >= 3);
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

/** The sentences of a text, each a passage a finding can show. */
function passagesOf(body: string): string[] {
  return body
    .split(/\n\s*\n|(?<=[.!?])\s+/)
    .map((sentence) => sentence.trim())
    .filter(Boolean);
}

function holdsAll(passage: string, words: string[]): boolean {
  const normalized = normalize(passage);
  return words.every((word) => normalized.includes(word));
}
