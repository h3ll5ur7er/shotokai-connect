import {
  Article,
  ArticleFinding,
  Attendance,
  AttendanceCommand,
  GlossaryEntry,
  GlossaryEntryIn,
  Me,
  NoteFinding,
  Persona,
  RecordingSheet,
  Session,
} from '../api/generated';

/**
 * What the screens need from the backend. Two implementations exist: one calls the
 * API through the generated client (http-gateways.ts), one answers from memory for
 * the demo build and for tests (demo/demo-gateways.ts). Which one is used is decided
 * in gateway-providers.ts, and nowhere else.
 */

export abstract class IdentityGateway {
  /** The people the demo sign-in offers. */
  abstract personas(): Promise<Persona[]>;
  /** The signed-in person with roles and permissions. */
  abstract me(): Promise<Me>;
}

export abstract class TrainingGateway {
  /** Sessions between two days (inclusive), by day and start time. */
  abstract sessions(from: string, to: string): Promise<Session[]>;
  abstract session(id: string): Promise<Session>;
  /** The signed-in person enters themselves as a leader. */
  abstract takeOver(id: string): Promise<Session>;
  /** The signed-in person removes themselves as a leader. */
  abstract withdraw(id: string): Promise<Session>;
  /** Says what a session is about. An empty text takes the note away. */
  abstract setNote(id: string, text: string): Promise<Session>;
  /** Sessions whose note holds the search text, latest first. Without a text: the latest notes. */
  abstract findNotes(search: string): Promise<NoteFinding[]>;
}

export abstract class AttendanceGateway {
  /** Who led and who took part. */
  abstract attendance(sessionId: string): Promise<Attendance>;
  /** What is needed to record: the session, the roster, and the list so far. */
  abstract sheet(sessionId: string): Promise<RecordingSheet>;
  /** Applies changes to the list. Safe to send again. */
  abstract record(sessionId: string, commands: AttendanceCommand[]): Promise<Attendance>;
}

export abstract class WikiGateway {
  /** Articles that hold the search text, best first. Without a text: all, by title. */
  abstract find(search: string): Promise<ArticleFinding[]>;
  abstract article(id: string): Promise<Article>;
  /** Karate terms with other words for them, by term. A search for one finds the others. */
  abstract glossary(): Promise<GlossaryEntry[]>;
  abstract addTerm(entry: GlossaryEntryIn): Promise<GlossaryEntry>;
  abstract changeTerm(id: string, entry: GlossaryEntryIn): Promise<GlossaryEntry>;
  abstract removeTerm(id: string): Promise<void>;
}
