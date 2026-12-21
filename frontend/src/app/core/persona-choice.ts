import { Injectable, signal } from '@angular/core';

const STORAGE_KEY = 'sks.persona';

/**
 * Demo sign-in: remembers which person the browser acts as.
 * A stand-in until real sign-in exists (task SKS-16).
 */
@Injectable({ providedIn: 'root' })
export class PersonaChoice {
  private readonly chosen = signal<string | null>(localStorage.getItem(STORAGE_KEY));

  readonly id = this.chosen.asReadonly();

  choose(personId: string): void {
    localStorage.setItem(STORAGE_KEY, personId);
    this.chosen.set(personId);
  }

  clear(): void {
    localStorage.removeItem(STORAGE_KEY);
    this.chosen.set(null);
  }
}
