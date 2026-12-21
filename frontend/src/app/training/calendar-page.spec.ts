import { ComponentFixture, TestBed } from '@angular/core/testing';

import { TrainingGateway } from '../core/gateways';
import { ProblemError } from '../core/problem';
import { buttonNamed, provideDemo, textOf } from '../../testing/demo';
import { CalendarPage } from './calendar-page';

async function show(signedInAs: string): Promise<[ComponentFixture<CalendarPage>, HTMLElement]> {
  TestBed.configureTestingModule({ providers: provideDemo(signedInAs) });
  const fixture = TestBed.createComponent(CalendarPage);
  await fixture.whenStable();
  return [fixture, fixture.nativeElement as HTMLElement];
}

async function press(fixture: ComponentFixture<unknown>, button: HTMLElement | undefined) {
  button!.click();
  await fixture.whenStable();
}

function rows(page: HTMLElement): string[] {
  return [...page.querySelectorAll('app-session-list li')].map(textOf);
}

describe('CalendarPage', () => {
  it('starts today and lists the coming sessions by month', async () => {
    const [, page] = await show('Anna Keller');

    expect([...page.querySelectorAll('h2')].map(textOf).slice(0, 2)).toEqual([
      'Januar 2027',
      'Februar 2027',
    ]);
    expect(rows(page)[0]).toContain('Do., 14. Januar heute');
    expect(rows(page)[0]).toContain('19:00–20:30 · Turnhalle B');
    expect(rows(page)[0]).toContain('Marco Frei');
    expect(rows(page)[0]).toContain('Besetzt');
  });

  it('shows a cancelled session with its reason', async () => {
    const [, page] = await show('Anna Keller');

    const cancelled = rows(page).find((row) => row.includes('Abgesagt'));

    expect(cancelled).toContain('Halle gesperrt');
  });

  it('offers taking over to those who may lead, and only on open sessions', async () => {
    const [, asMember] = await show('Anna Keller');
    expect(buttonNamed(asMember, 'Übernehmen')).toBeUndefined();

    TestBed.resetTestingModule();
    const [, asLeader] = await show('Sara Vogel');
    const withButton = rows(asLeader).filter((row) => row.includes('Übernehmen'));
    expect(withButton.length).toBeGreaterThan(0);
    expect(withButton.every((row) => row.includes('Offen'))).toBe(true);
  });

  it('takes over an open session in place', async () => {
    const [fixture, page] = await show('Sara Vogel');
    expect(rows(page)[1]).toContain('Noch keine Leitung');

    await press(fixture, buttonNamed(page, 'Übernehmen'));

    expect(rows(page)[1]).toContain('Sara Vogel');
    expect(rows(page)[1]).toContain('Besetzt');
  });

  it('narrows to open sessions, and to my own', async () => {
    const [fixture, page] = await show('Marco Frei');

    await press(fixture, buttonNamed(page, 'Offen'));
    expect(rows(page).every((row) => row.includes('Offen'))).toBe(true);
    expect(buttonNamed(page, 'Offen')!.getAttribute('aria-pressed')).toBe('true');

    await press(fixture, buttonNamed(page, 'Meine'));
    expect(rows(page).length).toBeGreaterThan(0);
    expect(rows(page).every((row) => row.includes('Marco Frei'))).toBe(true);
  });

  it('looks back, newest first, at sessions that were held', async () => {
    const [fixture, page] = await show('Anna Keller');

    await press(fixture, buttonNamed(page, 'Vergangene'));

    expect(rows(page)[0]).toContain('Di., 12. Januar');
    expect(rows(page).every((row) => row.includes('Durchgeführt'))).toBe(true);
  });

  it('says so when a filter leaves nothing', async () => {
    const [fixture, page] = await show('Anna Keller');

    await press(fixture, buttonNamed(page, 'Meine'));

    expect(textOf(page)).toContain('Keine Trainings für diese Auswahl.');
  });

  it('tells in plain words when taking over fails', async () => {
    const [fixture, page] = await show('Sara Vogel');
    const training = TestBed.inject(TrainingGateway);
    training.takeOver = () => Promise.reject(new ProblemError('session-cancelled'));

    await press(fixture, buttonNamed(page, 'Übernehmen'));

    expect(textOf(page.querySelector('[role=alert]'))).toBe('Dieses Training ist abgesagt.');
  });
});
