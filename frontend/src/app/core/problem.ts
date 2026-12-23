import { HttpErrorResponse } from '@angular/common/http';

/** A failure the backend (or the demo) reports with a stable code. */
export class ProblemError extends Error {
  constructor(readonly code: string) {
    super(code);
  }
}

const MESSAGES: Record<string, string> = {
  unauthenticated: 'Bitte melde dich an.',
  forbidden: 'Dafür fehlt dir die Berechtigung.',
  'not-found': 'Das wurde nicht gefunden.',
  invalid: 'Die Eingabe ist ungültig.',
  'session-cancelled': 'Dieses Training ist abgesagt.',
  'session-held': 'Dieses Training hat bereits stattgefunden.',
  'session-not-started': 'Die Anwesenheit lässt sich erst am Trainingstag erfassen.',
  'term-exists': 'Diesen Begriff gibt es im Glossar schon.',
};

const UNEXPECTED = 'Das hat nicht geklappt. Bitte versuche es später noch einmal.';
const OFFLINE = 'Keine Verbindung zum Server.';

function codeOf(error: unknown): string | undefined {
  if (error instanceof ProblemError) {
    return error.code;
  }
  if (error instanceof HttpErrorResponse) {
    return (error.error as { code?: string } | null)?.code;
  }
  return undefined;
}

/** What to tell the person when something failed. */
export function messageFor(error: unknown): string {
  if (error instanceof HttpErrorResponse && error.status === 0) {
    return OFFLINE;
  }
  return MESSAGES[codeOf(error) ?? ''] ?? UNEXPECTED;
}
