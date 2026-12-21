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
    expect(page.querySelectorAll('button')).toHaveLength(0);
  });

  it('offers nothing on a session that was held', async () => {
    const [, page] = await show('Sara Vogel', firstHeld);

    expect(textOf(page.querySelector('.summary'))).toContain('Durchgeführt');
    expect(page.querySelectorAll('button')).toHaveLength(0);
  });

  it('says so when the session does not exist', async () => {
    const [, page] = await show('Anna Keller', () => 'gibt-es-nicht');

    expect(textOf(page.querySelector('[role=alert]'))).toBe('Das wurde nicht gefunden.');
    expect(page.querySelector('.summary')).toBeNull();
  });
});
