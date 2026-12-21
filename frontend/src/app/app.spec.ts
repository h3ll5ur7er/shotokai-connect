import { TestBed } from '@angular/core/testing';

import { PersonaChoice } from './core/persona-choice';
import { provideDemo, textOf } from '../testing/demo';
import { App } from './app';

describe('App', () => {
  async function show(signedInAs?: string) {
    TestBed.configureTestingModule({ providers: provideDemo(signedInAs) });
    const fixture = TestBed.createComponent(App);
    await fixture.whenStable();
    return [fixture, fixture.nativeElement as HTMLElement] as const;
  }

  it('carries the club name and logo, and a way past the header for keyboards', async () => {
    const [, page] = await show();

    expect(textOf(page.querySelector('.brand'))).toBe('Shotokai Connect');
    expect(page.querySelector('.brand img')!.getAttribute('src')).toBe('logo.png');
    expect(page.querySelector('a.skip')!.getAttribute('href')).toBe('#inhalt');
    expect(page.querySelector('main')!.id).toBe('inhalt');
  });

  it('shows no navigation while nobody is signed in', async () => {
    const [, page] = await show();

    expect(page.querySelector('nav')).toBeNull();
  });

  it('shows navigation and name once signed in', async () => {
    const [, page] = await show('Eva Steiner');

    expect([...page.querySelectorAll('nav a')].map(textOf)).toEqual(['Start', 'Kalender', 'Wiki']);
    expect(textOf(page.querySelector('.who .name'))).toBe('Eva Steiner');
  });

  it('forgets the person on "Wechseln"', async () => {
    const [fixture, page] = await show('Eva Steiner');

    page.querySelector<HTMLButtonElement>('.who button')!.click();
    await fixture.whenStable();

    expect(TestBed.inject(PersonaChoice).id()).toBeNull();
    expect(page.querySelector('nav')).toBeNull();
  });
});
