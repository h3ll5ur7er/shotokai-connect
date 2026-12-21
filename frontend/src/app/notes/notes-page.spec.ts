import { ComponentFixture, TestBed } from '@angular/core/testing';

import { provideDemo, textOf } from '../../testing/demo';
import { NotesPage } from './notes-page';

async function show(): Promise<[ComponentFixture<NotesPage>, HTMLElement]> {
  // A day late enough for several past trainings on the same subject.
  TestBed.configureTestingModule({ providers: provideDemo('Anna Keller', '2027-02-01') });
  const fixture = TestBed.createComponent(NotesPage);
  await fixture.whenStable();
  return [fixture, fixture.nativeElement as HTMLElement];
}

async function searchFor(fixture: ComponentFixture<NotesPage>, page: HTMLElement, text: string) {
  page.querySelector('input')!.value = text;
  page.querySelector('form')!.dispatchEvent(new Event('submit', { cancelable: true }));
  await fixture.whenStable();
}

const days = (page: HTMLElement) => [...page.querySelectorAll('li strong')].map(textOf);

describe('NotesPage', () => {
  it('asks the question it answers', async () => {
    const [, page] = await show();

    expect(textOf(page.querySelector('label'))).toBe('Wann haben wir das zuletzt trainiert?');
  });

  it('starts with the latest notes, the newest first', async () => {
    const [, page] = await show();

    expect(textOf(page.querySelector('.count'))).toBe('Die neuesten Notizen');
    expect(days(page)[0]).toBe('Donnerstag, 4. Februar 2027');
    expect(page.querySelectorAll('li').length).toBeGreaterThan(3);
  });

  it('answers when something was last trained: the latest training first, marked', async () => {
    const [fixture, page] = await show();

    await searchFor(fixture, page, 'heian shodan');

    expect(textOf(page.querySelector('.count'))).toMatch(
      /^\d+ Trainings zu «heian shodan», das neueste zuerst$/,
    );
    expect(days(page)[0]).toBe('Donnerstag, 4. Februar 2027');
    expect(days(page)[1]).toBe('Dienstag, 26. Januar 2027');
    expect(page.querySelector('li')!.classList).toContain('latest');
    expect(textOf(page.querySelector('li .passage'))).toContain('Heian Shodan');
  });

  it('shows who led and where, and leads to the training', async () => {
    const [fixture, page] = await show();

    await searchFor(fixture, page, 'Yoko-Geri');

    expect(textOf(page.querySelector('li .meta'))).toMatch(/^\S.+ · Turnhalle [AB]$/);
    expect(page.querySelector('li a')!.getAttribute('href')).toMatch(/^\/kalender\/demo-2027-/);
  });

  it('says so when it was never trained', async () => {
    const [fixture, page] = await show();

    await searchFor(fixture, page, 'Zebra');

    expect(textOf(page.querySelector('.count'))).toBe('Keine Notiz zu «Zebra»');
    expect(days(page)).toEqual([]);
  });
});
