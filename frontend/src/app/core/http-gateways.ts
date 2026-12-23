import { Injectable, inject } from '@angular/core';

import {
  Api,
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
import { getAttendance } from '../api/generated/fn/attendance/get-attendance';
import { getRecordingSheet } from '../api/generated/fn/attendance/get-recording-sheet';
import { recordAttendance } from '../api/generated/fn/attendance/record-attendance';
import { findNotes } from '../api/generated/fn/training/find-notes';
import { setSessionNote } from '../api/generated/fn/training/set-session-note';
import { getMe } from '../api/generated/fn/identity/get-me';
import { listPersonas } from '../api/generated/fn/identity/list-personas';
import { getSession } from '../api/generated/fn/training/get-session';
import { listSessions } from '../api/generated/fn/training/list-sessions';
import { takeOverSession } from '../api/generated/fn/training/take-over-session';
import { withdrawFromSession } from '../api/generated/fn/training/withdraw-from-session';
import { addGlossaryEntry } from '../api/generated/fn/wiki/add-glossary-entry';
import { changeGlossaryEntry } from '../api/generated/fn/wiki/change-glossary-entry';
import { findArticles } from '../api/generated/fn/wiki/find-articles';
import { getArticle } from '../api/generated/fn/wiki/get-article';
import { listGlossary } from '../api/generated/fn/wiki/list-glossary';
import { removeGlossaryEntry } from '../api/generated/fn/wiki/remove-glossary-entry';
import { AttendanceGateway, IdentityGateway, TrainingGateway, WikiGateway } from './gateways';

/** The gateways on the real API, through the generated client. */

@Injectable()
export class HttpIdentityGateway extends IdentityGateway {
  private readonly api = inject(Api);

  personas(): Promise<Persona[]> {
    return this.api.invoke(listPersonas);
  }

  me(): Promise<Me> {
    return this.api.invoke(getMe);
  }
}

@Injectable()
export class HttpTrainingGateway extends TrainingGateway {
  private readonly api = inject(Api);

  sessions(from: string, to: string): Promise<Session[]> {
    return this.api.invoke(listSessions, { from, to });
  }

  session(id: string): Promise<Session> {
    return this.api.invoke(getSession, { session_id: id });
  }

  takeOver(id: string): Promise<Session> {
    return this.api.invoke(takeOverSession, { session_id: id });
  }

  withdraw(id: string): Promise<Session> {
    return this.api.invoke(withdrawFromSession, { session_id: id });
  }
  setNote(id: string, text: string): Promise<Session> {
    return this.api.invoke(setSessionNote, { session_id: id, body: { text } });
  }

  findNotes(search: string): Promise<NoteFinding[]> {
    return this.api.invoke(findNotes, { q: search });
  }
}

@Injectable()
export class HttpAttendanceGateway extends AttendanceGateway {
  private readonly api = inject(Api);

  attendance(sessionId: string): Promise<Attendance> {
    return this.api.invoke(getAttendance, { session_id: sessionId });
  }

  sheet(sessionId: string): Promise<RecordingSheet> {
    return this.api.invoke(getRecordingSheet, { session_id: sessionId });
  }

  record(sessionId: string, commands: AttendanceCommand[]): Promise<Attendance> {
    return this.api.invoke(recordAttendance, { session_id: sessionId, body: { commands } });
  }
}

@Injectable()
export class HttpWikiGateway extends WikiGateway {
  private readonly api = inject(Api);

  find(search: string): Promise<ArticleFinding[]> {
    return this.api.invoke(findArticles, { q: search });
  }

  article(id: string): Promise<Article> {
    return this.api.invoke(getArticle, { article_id: id });
  }

  glossary(): Promise<GlossaryEntry[]> {
    return this.api.invoke(listGlossary);
  }

  addTerm(entry: GlossaryEntryIn): Promise<GlossaryEntry> {
    return this.api.invoke(addGlossaryEntry, { body: entry });
  }

  changeTerm(id: string, entry: GlossaryEntryIn): Promise<GlossaryEntry> {
    return this.api.invoke(changeGlossaryEntry, { entry_id: id, body: entry });
  }

  async removeTerm(id: string): Promise<void> {
    await this.api.invoke(removeGlossaryEntry, { entry_id: id });
  }
}
