import { InjectionToken } from '@angular/core';

import { IsoDay, isoDay } from './dates';

/** Today as a calendar day. A token, so that tests and the demo can pin the date. */
export const TODAY = new InjectionToken<() => IsoDay>('TODAY', {
  providedIn: 'root',
  factory: () => () => isoDay(new Date()),
});
