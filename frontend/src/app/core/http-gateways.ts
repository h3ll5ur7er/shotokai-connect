import { Injectable, inject } from '@angular/core';

import { Api, Article, ArticleFinding, Me, Persona, Session } from '../api/generated';
import { getMe } from '../api/generated/fn/identity/get-me';
import { listPersonas } from '../api/generated/fn/identity/list-personas';
import { getSession } from '../api/generated/fn/training/get-session';
import { listSessions } from '../api/generated/fn/training/list-sessions';
import { takeOverSession } from '../api/generated/fn/training/take-over-session';
import { withdrawFromSession } from '../api/generated/fn/training/withdraw-from-session';
import { findArticles } from '../api/generated/fn/wiki/find-articles';
import { getArticle } from '../api/generated/fn/wiki/get-article';
import { IdentityGateway, TrainingGateway, WikiGateway } from './gateways';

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
}
