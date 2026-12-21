import { Article, ArticleFinding, Me, Persona, Session } from '../api/generated';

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
}

export abstract class WikiGateway {
  /** Articles that hold the search text, best first. Without a text: all, by title. */
  abstract find(search: string): Promise<ArticleFinding[]>;
  abstract article(id: string): Promise<Article>;
}
