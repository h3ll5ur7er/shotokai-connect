import { HttpErrorResponse } from '@angular/common/http';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { Router } from '@angular/router';

import { AttendanceGateway } from '../core/gateways';
import { DemoWorld } from '../demo/demo-world';
import { A_TRAINING_DAY, buttonNamed, provideDemo, textOf } from '../../testing/demo';
import { AttendancePage } from './attendance-page';

/** Today's training of the demo world: Marco Frei is planned to lead, nothing is recorded. */
function todaysSession(): string {
  return TestBed.inject(DemoWorld).sessions(A_TRAINING_DAY, A_TRAINING_DAY)[0].id;
}

async function show(
  signedInAs = 'Marco Frei',
): Promise<[ComponentFixture<AttendancePage>, HTMLElement]> {
  TestBed.configureTestingModule({ providers: provideDemo(signedInAs) });
  const fixture = TestBed.createComponent(AttendancePage);
  fixture.componentRef.setInput('id', todaysSession());
  await fixture.whenStable();
  return [fixture, fixture.nativeElement as HTMLElement];
}

function row(page: HTMLElement, name: string): HTMLLabelElement {
  return [...page.querySelectorAll<HTMLLabelElement>('.roster label')].find((label) =>
    textOf(label).startsWith(name),
  )!;
}

async function tick(fixture: ComponentFixture<unknown>, page: HTMLElement, ...names: string[]) {
  for (const name of names) {
    row(page, name).querySelector('input')!.click();
  }
  await fixture.whenStable();
}

async function addGuest(fixture: ComponentFixture<unknown>, page: HTMLElement, name: string) {
  page.querySelector<HTMLInputElement>('#gast-name')!.value = name;
  page.querySelector('form')!.dispatchEvent(new Event('submit', { cancelable: true }));
  await fixture.whenStable();
}

async function save(fixture: ComponentFixture<unknown>, page: HTMLElement) {
  buttonNamed(page, 'Speichern')!.click();
  await fixture.whenStable();
}

describe('AttendancePage', () => {
  it('says which training is recorded', async () => {
    const [, page] = await show();

    expect(textOf(page.querySelector('h1'))).toBe('Anwesenheit');
    expect(textOf(page)).toContain('Donnerstag, 14. Januar 2027 · 19:00–20:30 · Turnhalle B');
  });

  it('suggests the planned leader as the one who led, and offers those who can lead', async () => {
    const [, page] = await show();

    const chips = [...page.querySelectorAll('.chips button')];

    expect(chips.map(textOf)).toEqual([
      'Eva Steiner',
      'Marco Frei',
      'Peter Graf',
      'Sara Vogel',
      'Tim Baumann',
    ]);
    expect(
      chips.filter((chip) => chip.getAttribute('aria-pressed') === 'true').map(textOf),
    ).toEqual(['Marco Frei']);
  });

  it('lists everyone to tick, and shows who leads instead of a tick', async () => {
    const [, page] = await show();

    expect(page.querySelectorAll('.roster li')).toHaveLength(11);
    expect(textOf(row(page, 'Marco Frei'))).toBe('Marco Frei leitet');
    expect(row(page, 'Marco Frei').querySelector('input')!.disabled).toBe(true);
    expect(textOf(page.querySelector('.summary'))).toBe('0 Mitglieder · 0 Gäste');
  });

  it('narrows the list while typing a name', async () => {
    const [fixture, page] = await show();
    const field = page.querySelector<HTMLInputElement>('#name-suchen')!;

    field.value = 'mei';
    field.dispatchEvent(new Event('input'));
    await fixture.whenStable();

    expect([...page.querySelectorAll('.roster li')].map(textOf)).toEqual(['Jonas Meier']);
  });

  it('records three members and a guest, then returns to the training', async () => {
    const [fixture, page] = await show();
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigate').mockResolvedValue(true);
    const session = todaysSession();

    await tick(fixture, page, 'Anna Keller', 'David Wyss', 'Mia Suter');
    await addGuest(fixture, page, 'Noah');
    expect(textOf(page.querySelector('.summary'))).toBe('3 Mitglieder · 1 Gast');
    await save(fixture, page);

    const recorded = TestBed.inject(DemoWorld).attendance(session);
    expect(recorded.members.map((m) => m.displayName)).toEqual([
      'Anna Keller',
      'David Wyss',
      'Mia Suter',
    ]);
    expect(recorded.guests.map((g) => g.name)).toEqual(['Noah']);
    expect(recorded.ledBy.map((l) => l.displayName)).toEqual(['Marco Frei']);
    expect(navigate).toHaveBeenCalledWith(['/kalender', session]);
  });

  it('moves a person from participant to leader when they led', async () => {
    const [fixture, page] = await show();
    await tick(fixture, page, 'Tim Baumann');

    buttonNamed(page, 'Tim Baumann')!.click();
    await fixture.whenStable();

    expect(textOf(row(page, 'Tim Baumann'))).toBe('Tim Baumann leitet');
    expect(textOf(page.querySelector('.summary'))).toBe('0 Mitglieder · 0 Gäste');
  });

  it('removes a guest again', async () => {
    const [fixture, page] = await show();
    await addGuest(fixture, page, 'Noah');
    await addGuest(fixture, page, '   ');
    expect([...page.querySelectorAll('.guests li > span:first-child')].map(textOf)).toEqual([
      'Noah',
    ]);

    buttonNamed(page, 'Entfernen')!.click();
    await fixture.whenStable();

    expect(page.querySelector('.guests')).toBeNull();
  });

  it('shows what is already recorded, to correct it', async () => {
    TestBed.configureTestingModule({ providers: provideDemo('Marco Frei') });
    const world = TestBed.inject(DemoWorld);
    const held = world.sessions('2027-01-01', '2027-01-13')[0];
    const fixture = TestBed.createComponent(AttendancePage);
    fixture.componentRef.setInput('id', held.id);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    vi.spyOn(TestBed.inject(Router), 'navigate').mockResolvedValue(true);

    expect(textOf(page.querySelector('.summary'))).toBe('6 Mitglieder · 0 Gäste');
    await tick(fixture, page, 'Anna Keller');
    await save(fixture, page);

    expect(world.attendance(held.id).members.map((m) => m.displayName)).not.toContain(
      'Anna Keller',
    );
    expect(world.attendance(held.id).members).toHaveLength(5);
  });

  describe('without a connection', () => {
    it('keeps the entries on the device and says so', async () => {
      const [fixture, page] = await show();
      const gateway = TestBed.inject(AttendanceGateway);
      gateway.record = () => Promise.reject(new HttpErrorResponse({ status: 0 }));
      await tick(fixture, page, 'Anna Keller');

      await save(fixture, page);

      expect(textOf(page.querySelector('.save [role=alert]'))).toBe('Keine Verbindung zum Server.');
      expect(textOf(page.querySelector('.kept'))).toContain('bleiben auf diesem Gerät');
      expect(row(page, 'Anna Keller').querySelector('input')!.checked).toBe(true);
    });

    it('brings unsaved entries back when the page is opened again, until they are saved', async () => {
      const [fixture, page] = await show();
      await tick(fixture, page, 'Anna Keller', 'Mia Suter');
      const session = todaysSession();

      const again = TestBed.createComponent(AttendancePage);
      again.componentRef.setInput('id', session);
      await again.whenStable();
      const reopened = again.nativeElement as HTMLElement;

      expect(textOf(reopened)).toContain('Sie sind wieder da.');
      expect(textOf(reopened.querySelector('.summary'))).toBe('2 Mitglieder · 0 Gäste');

      vi.spyOn(TestBed.inject(Router), 'navigate').mockResolvedValue(true);
      await save(again, reopened);
      expect(localStorage.getItem(`sks.attendance.${session}`)).toBeNull();
    });
  });

  it('tells someone who may not record that they may not', async () => {
    const [, page] = await show('Anna Keller');

    expect(textOf(page.querySelector('[role=alert]'))).toBe('Dafür fehlt dir die Berechtigung.');
    expect(page.querySelector('.roster')).toBeNull();
  });
});
