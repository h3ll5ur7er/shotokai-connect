import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';

import { PersonaChoice } from './persona-choice';

/** Leads to the sign-in while nobody is chosen. Convenience only: the backend decides. */
export const signedIn: CanActivateFn = () =>
  inject(PersonaChoice).id() ? true : inject(Router).parseUrl('/anmelden');
