import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';

import { PersonaChoice } from './persona-choice';

export const PERSONA_HEADER = 'X-SKS-Persona';

/** Tells the API which person the browser acts as (demo sign-in). */
export const personaInterceptor: HttpInterceptorFn = (request, next) => {
  const persona = inject(PersonaChoice).id();
  return next(persona ? request.clone({ setHeaders: { [PERSONA_HEADER]: persona } }) : request);
};
