import { Injectable, inject } from '@angular/core';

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
import { AttendanceGateway, IdentityGateway, TrainingGateway, WikiGateway } from '../core/gateways';
import { PersonaChoice } from '../core/persona-choice';
import { DemoWorld } from './demo-world';

/** The gateways on the in-memory world. Failures arrive as rejected promises, as from the API. */

function answer<T>(produce: () => T): Promise<T> {
  return new Promise((resolve) => resolve(produce()));
}

@Injectable()
export class DemoIdentityGateway extends IdentityGateway {
  private readonly world = inject(DemoWorld);
  private readonly choice = inject(PersonaChoice);

  personas(): Promise<Persona[]> {
    return answer(() => this.world.personas());
  }

  me(): Promise<Me> {
    return answer(() => this.world.me(this.choice.id()));
  }
}

@Injectable()
export class DemoTrainingGateway extends TrainingGateway {
  private readonly world = inject(DemoWorld);
  private readonly choice = inject(PersonaChoice);

  sessions(from: string, to: string): Promise<Session[]> {
    return answer(() => this.world.sessions(from, to));
  }

  session(id: string): Promise<Session> {
    return answer(() => this.world.session(id));
  }

  takeOver(id: string): Promise<Session> {
    return answer(() => this.world.takeOver(id, this.choice.id()));
  }

  withdraw(id: string): Promise<Session> {
    return answer(() => this.world.withdraw(id, this.choice.id()));
  }
  setNote(id: string, text: string): Promise<Session> {
    return answer(() => this.world.setNote(id, text, this.choice.id()));
  }

  findNotes(search: string): Promise<NoteFinding[]> {
    return answer(() => this.world.findNotes(search));
  }
}

@Injectable()
export class DemoAttendanceGateway extends AttendanceGateway {
  private readonly world = inject(DemoWorld);
  private readonly choice = inject(PersonaChoice);

  attendance(sessionId: string): Promise<Attendance> {
    return answer(() => this.world.attendance(sessionId));
  }

  sheet(sessionId: string): Promise<RecordingSheet> {
    return answer(() => this.world.sheet(sessionId, this.choice.id()));
  }

  record(sessionId: string, commands: AttendanceCommand[]): Promise<Attendance> {
    return answer(() => this.world.recordAttendance(sessionId, commands, this.choice.id()));
  }
}

@Injectable()
export class DemoWikiGateway extends WikiGateway {
  private readonly world = inject(DemoWorld);
  private readonly choice = inject(PersonaChoice);

  find(search: string): Promise<ArticleFinding[]> {
    return answer(() => this.world.findArticles(search));
  }

  article(id: string): Promise<Article> {
    return answer(() => this.world.article(id));
  }

  glossary(): Promise<GlossaryEntry[]> {
    return answer(() => this.world.glossary());
  }

  addTerm(entry: GlossaryEntryIn): Promise<GlossaryEntry> {
    return answer(() => this.world.addTerm(entry, this.choice.id()));
  }

  changeTerm(id: string, entry: GlossaryEntryIn): Promise<GlossaryEntry> {
    return answer(() => this.world.changeTerm(id, entry, this.choice.id()));
  }

  removeTerm(id: string): Promise<void> {
    return answer(() => this.world.removeTerm(id, this.choice.id()));
  }
}
