import { EnvironmentProviders, Provider } from '@angular/core';
import { provideRouter } from '@angular/router';

import demoData from '../../../demo/demo-data.json';
import { routes } from '../app/app.routes';
import { TODAY } from '../app/core/clock';
import {
  AttendanceGateway,
  IdentityGateway,
  TrainingGateway,
  WikiGateway,
} from '../app/core/gateways';
import { PersonaChoice } from '../app/core/persona-choice';
import {
  DemoAttendanceGateway,
  DemoIdentityGateway,
  DemoTrainingGateway,
  DemoWikiGateway,
} from '../app/demo/demo-gateways';
import { DemoData, DemoWorld } from '../app/demo/demo-world';

/** A Thursday with a training that Marco Frei leads. */
export const A_TRAINING_DAY = '2027-01-14';

export function idOf(name: string): string {
  return (demoData as DemoData).people.find((person) => person.name === name)!.id;
}

/**
 * Providers for component tests: the in-memory world on a fixed day, with `signedInAs`
 * chosen in the demo sign-in (nobody if left out).
 */
export function provideDemo(
  signedInAs?: string,
  today = A_TRAINING_DAY,
): (Provider | EnvironmentProviders)[] {
  localStorage.clear();
  if (signedInAs) {
    localStorage.setItem('sks.persona', idOf(signedInAs));
  }
  return [
    provideRouter(routes),
    { provide: TODAY, useValue: () => today },
    { provide: DemoWorld, useFactory: () => new DemoWorld(demoData as DemoData, today) },
    { provide: IdentityGateway, useClass: DemoIdentityGateway },
    { provide: TrainingGateway, useClass: DemoTrainingGateway },
    { provide: AttendanceGateway, useClass: DemoAttendanceGateway },
    { provide: WikiGateway, useClass: DemoWikiGateway },
    PersonaChoice,
  ];
}

/** The text of an element as a reader meets it: its pieces in order, one blank between them. */
export function textOf(element: Element | null | undefined): string {
  if (!element) {
    return '';
  }
  const pieces: string[] = [];
  const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const piece = walker.currentNode.textContent?.replace(/\s+/g, ' ').trim();
    if (piece) {
      pieces.push(piece);
    }
  }
  return pieces.join(' ');
}

export function buttonNamed(root: HTMLElement, name: string): HTMLButtonElement | undefined {
  return [...root.querySelectorAll('button')].find((button) => textOf(button).startsWith(name));
}
