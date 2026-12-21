import { HttpErrorResponse } from '@angular/common/http';

import { ProblemError, messageFor } from './problem';

describe('messageFor', () => {
  it('explains a known code in German', () => {
    expect(messageFor(new ProblemError('session-cancelled'))).toBe('Dieses Training ist abgesagt.');
  });

  it('reads the code from a problem response of the API', () => {
    const response = new HttpErrorResponse({ status: 403, error: { code: 'forbidden' } });

    expect(messageFor(response)).toBe('Dafür fehlt dir die Berechtigung.');
  });

  it('names a missing connection', () => {
    expect(messageFor(new HttpErrorResponse({ status: 0 }))).toBe('Keine Verbindung zum Server.');
  });

  it('stays polite about everything else', () => {
    expect(messageFor(new Error('boom'))).toContain('nicht geklappt');
    expect(messageFor(new ProblemError('brand-new-code'))).toContain('nicht geklappt');
  });
});
