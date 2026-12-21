import { Injectable, inject } from '@angular/core';

import { Article, ArticleFinding, Me, Persona, Session } from '../api/generated';
import { IdentityGateway, TrainingGateway, WikiGateway } from '../core/gateways';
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
}

@Injectable()
export class DemoWikiGateway extends WikiGateway {
  private readonly world = inject(DemoWorld);

  find(search: string): Promise<ArticleFinding[]> {
    return answer(() => this.world.findArticles(search));
  }

  article(id: string): Promise<Article> {
    return answer(() => this.world.article(id));
  }
}
