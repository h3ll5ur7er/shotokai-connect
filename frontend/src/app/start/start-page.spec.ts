import { ComponentFixture, TestBed } from '@angular/core/testing';

import { buttonNamed, provideDemo, textOf } from '../../testing/demo';
import { StartPage } from './start-page';

async function show(
  signedInAs: string,
  today?: string,
): Promise<[ComponentFixture<StartPage>, HTMLElement]> {
  TestBed.configureTestingModule({ providers: provideDemo(signedInAs, today) });
  const fixture = TestBed.createComponent(StartPage);
  await fixture.whenStable();
  return [fixture, fixture.nativeElement as HTMLElement];
}

const headings = (page: HTMLElement) => [...page.querySelectorAll('h2')].map(textOf);

describe('StartPage', () => {
  it('greets by name on the day', async () => {
    const [, page] = await show('Marco Frei');

    expect(textOf(page.querySelector('h1'))).toBe('Hallo Marco Frei');
    expect(textOf(page)).toContain('Donnerstag, 14. Januar 2027');
  });

  it('puts the training a leader leads today first', async () => {
    const [, page] = await show('Marco Frei');

    expect(textOf(page.querySelector('.next'))).toBe(
      'Heute · du leitest Training Erwachsene Donnerstag, 14. Januar 2027 19:00–20:30 · Turnhalle B ' +
        'Schwerpunkt: Mae-Geri aus der Bewegung. Aufwärmen mit Hüftkreisen. Anwesenheit erfassen',
    );
  });

  it('leads straight to recording attendance on the day', async () => {
    const [, page] = await show('Marco Frei');

    const button = page.querySelector<HTMLAnchorElement>('.next a')!;

    expect(textOf(button)).toBe('Anwesenheit erfassen');
    expect(button.getAttribute('href')).toMatch(/^\/kalender\/demo-2027-01-14T19:00\/anwesenheit$/);
  });

  it('calls it the next training when it is not today', async () => {
    const [, page] = await show('Marco Frei', '2027-01-15');

    expect(textOf(page.querySelector('.next'))).toContain('Dein nächstes Training');
    expect(textOf(page.querySelector('.next'))).toContain('Montag, 18. Januar 2027');
  });

  it('lists a leader their further sessions and the sessions without a leader', async () => {
    const [, page] = await show('Marco Frei');

    expect(headings(page)).toEqual([
      'Training Erwachsene',
      'Meine nächsten Trainings',
      'Noch ohne Leitung',
    ]);
    const open = [...page.querySelectorAll('app-session-list')].at(-1)!;
    expect([...open.querySelectorAll('li')].every((row) => textOf(row).includes('Offen'))).toBe(
      true,
    );
  });

  it('takes over a session without a leader in place', async () => {
    const [fixture, page] = await show('Sara Vogel');
    const firstOpen = () =>
      textOf([...page.querySelectorAll('app-session-list')].at(-1)!.querySelector('li'));
    expect(firstOpen()).toContain('Mo., 18. Januar');

    buttonNamed(page, 'Übernehmen')!.click();
    await fixture.whenStable();

    expect(firstOpen()).not.toContain('Mo., 18. Januar');
    expect(textOf(page.querySelector('.next'))).toContain('Montag, 18. Januar 2027');
  });

  it('shows a member the next trainings, without cancelled ones and without anything to take over', async () => {
    const [, page] = await show('Anna Keller');

    expect(headings(page)).toEqual(['Nächste Trainings']);
    expect(page.querySelector('.next')).toBeNull();
    expect(buttonNamed(page, 'Übernehmen')).toBeUndefined();
    expect(textOf(page)).not.toContain('Abgesagt');
  });
});
