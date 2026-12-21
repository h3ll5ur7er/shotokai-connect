import { WritableSignal } from '@angular/core';

import { messageFor } from './problem';

/**
 * Runs a change the person asked for. If it fails, the reason lands in `failure`
 * in words they can read. Tells whether it worked.
 */
export async function attempt(
  failure: WritableSignal<string>,
  change: () => Promise<unknown>,
): Promise<boolean> {
  failure.set('');
  try {
    await change();
    return true;
  } catch (error) {
    failure.set(messageFor(error));
    return false;
  }
}
