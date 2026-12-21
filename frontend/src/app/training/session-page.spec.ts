import { ComponentFixture, TestBed } from '@angular/core/testing';

import { DemoWorld } from '../demo/demo-world';
import { A_TRAINING_DAY, buttonNamed, provideDemo, textOf } from '../../testing/demo';
import { SessionPage } from './session-page';

/** Upcoming sessions of the demo world: 0 Marco leads, 1 open, 5 cancelled. */
async function show(
  signedInAs: string,
  pick: (world: DemoWorld) => string,
): Promise<[ComponentFixture<SessionPage>, HTMLElement]> {
  TestBed.configureTestingModule({ providers: provideDemo(signedInAs) });
  const fixture = TestBed.createComponent(SessionPage);
  fixture.componentRef.setInput('id', pick(TestBed.inject(DemoWorld)));
  await fixture.whenStable();
  return [fixture, fixture.nativeElement as HTMLElement];
}

const upcoming = (index: number) => (world: DemoWorld) =>
  world.sessions(A_TRAINING_DAY, '2027-12-31')[index].id;
const firstHeld = (world: DemoWorld) => world.sessions('2027-01-01', '2027-01-13')[0].id;

async function press(fixture: ComponentFixture<unknown>, button: HTMLElement | undefined) {
  button!.click();
  await fixture.whenStable();
}

const staffingButtons = (page: HTMLElement) =>
  [buttonNamed(page, 'Ich übernehme'), buttonNamed(page, 'Ich trage mich aus')].filter(Boolean);

describe('SessionPage', () => {
  it('shows when, where, the state and who leads', async () => {
    const [, page] = await show('Anna Keller', upcoming(0));

    expect(textOf(page.querySelector('.summary'))).toBe(
      'Training Erwachsene Donnerstag, 14. Januar 2027 19:00–20:30 · Turnhalle B Besetzt',
    );
    expect(textOf(page.querySelector('.leaders'))).toBe('Marco Frei');
  });

  it('lets a leader take over an open session, then withdraw again', async () => {
    const [fixture, page] = await show('Sara Vogel', upcoming(1));
    expect(textOf(page)).toContain('Noch keine Leitung eingetragen.');

    await press(fixture, buttonNamed(page, 'Ich übernehme'));
    expect(textOf(page.querySelector('.leaders'))).toBe('Sara Vogel');
    expect(textOf(page.querySelector('.summary'))).toContain('Besetzt');

    await press(fixture, buttonNamed(page, 'Ich trage mich aus'));
    expect(textOf(page)).toContain('Noch keine Leitung eingetragen.');
  });

  it('lets a second leader join a staffed session', async () => {
    const [fixture, page] = await show('Sara Vogel', upcoming(0));

    await press(fixture, buttonNamed(page, 'Ich übernehme'));

    expect(textOf(page.querySelector('.leaders'))).toBe('Marco Frei Sara Vogel');
  });

  it('offers a member nothing to change', async () => {
    const [, page] = await show('Anna Keller', upcoming(1));

    expect(page.querySelectorAll('button')).toHaveLength(0);
  });

  it('offers nothing on a cancelled session, and tells the reason', async () => {
    const [, page] = await show('Sara Vogel', upcoming(5));

    expect(textOf(page.querySelector('.summary'))).toContain('Abgesagt Grund: Halle gesperrt');
    expect(staffingButtons(page)).toEqual([]);
  });

  it('offers nothing on a session that was held', async () => {
    const [, page] = await show('Sara Vogel', firstHeld);

    expect(textOf(page.querySelector('.summary'))).toContain('Durchgeführt');
    expect(staffingButtons(page)).toEqual([]);
  });

  it('says so when the session does not exist', async () => {
    const [, page] = await show('Anna Keller', () => 'gibt-es-nicht');

    expect(textOf(page.querySelector('[role=alert]'))).toBe('Das wurde nicht gefunden.');
    expect(page.querySelector('.summary')).toBeNull();
  });

  describe('the note', () => {
    it('shows a member what the training is about', async () => {
      const [, page] = await show('Anna Keller', upcoming(0));

      expect(textOf(page.querySelector('.note-text'))).toMatch(/^Schwerpunkt: Mae-Geri/);
      expect(page.querySelector('textarea')).toBeNull();
    });

    it('says so when there is none', async () => {
      const [, page] = await show('Anna Keller', upcoming(1));

      expect(textOf(page.querySelector('.note'))).toBe('Keine Notiz.');
    });

    it('lets a leader write it, and confirms', async () => {
      const [fixture, page] = await show('Sara Vogel', upcoming(1));
      const field = page.querySelector('textarea')!;
      expect(textOf(page.querySelector('label[for=notiz-text]'))).toContain('Vor dem Training');

      field.value = 'Kumite am Partner';
      await press(fixture, buttonNamed(page, 'Notiz speichern'));

      expect(textOf(page.querySelector('.saved'))).toBe('Gespeichert.');
      expect(TestBed.inject(DemoWorld).session(upcoming(1)(TestBed.inject(DemoWorld))).note).toBe(
        'Kumite am Partner',
      );
    });
  });

  describe('attendance', () => {
    it('shows who led and who took part in a held training', async () => {
      const [, page] = await show('Anna Keller', firstHeld);

      const card = textOf(page.querySelector('.attendance'));

      expect(card).toMatch(
        /^6 haben teilgenommen Geleitet von Eva Steiner Mitglieder Anna Keller, David Wyss/,
      );
      expect(card).toMatch(/Erfasst von Eva Steiner, Montag, 4\. Januar 2027$/);
    });

    it('names the guests', async () => {
      const [, page] = await show(
        'Anna Keller',
        (world) => world.sessions('2027-01-01', '2027-01-13')[1].id,
      );

      expect(textOf(page.querySelector('.attendance'))).toContain('Gäste Noah (Schnuppern)');
    });

    it('offers a leader to record today, and to correct afterwards', async () => {
      const [, today] = await show('Marco Frei', upcoming(0));
      const link = today.querySelector<HTMLAnchorElement>('.attendance a')!;
      expect(textOf(today.querySelector('.attendance'))).toBe(
        'Noch nicht erfasst. Anwesenheit erfassen',
      );
      expect(link.getAttribute('href')).toMatch(/\/anwesenheit$/);

      TestBed.resetTestingModule();
      const [, held] = await show('Marco Frei', firstHeld);
      expect(textOf(held.querySelector('.attendance a'))).toBe('Anwesenheit korrigieren');
    });

    it('offers no recording to a member, for a training that lies ahead, or a cancelled one', async () => {
      const [, asMember] = await show('Anna Keller', upcoming(0));
      expect(asMember.querySelector('.attendance a')).toBeNull();

      TestBed.resetTestingModule();
      const [, ahead] = await show('Marco Frei', upcoming(2));
      expect(ahead.querySelector('.attendance a')).toBeNull();

      TestBed.resetTestingModule();
      const [, cancelled] = await show('Marco Frei', upcoming(5));
      expect(cancelled.querySelector('.attendance')).toBeNull();
    });
  });
});
