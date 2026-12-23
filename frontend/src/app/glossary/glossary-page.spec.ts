import { ComponentFixture, TestBed } from '@angular/core/testing';

import { DemoWorld } from '../demo/demo-world';
import { buttonNamed, provideDemo, textOf } from '../../testing/demo';
import { GlossaryPage } from './glossary-page';

async function show(signedInAs: string): Promise<[ComponentFixture<GlossaryPage>, HTMLElement]> {
  TestBed.configureTestingModule({ providers: provideDemo(signedInAs) });
  const fixture = TestBed.createComponent(GlossaryPage);
  await fixture.whenStable();
  return [fixture, fixture.nativeElement as HTMLElement];
}

async function press(fixture: ComponentFixture<unknown>, button: HTMLElement | undefined) {
  button!.click();
  await fixture.whenStable();
}

async function fillIn(
  fixture: ComponentFixture<unknown>,
  page: HTMLElement,
  term: string,
  otherWords: string,
) {
  page.querySelector<HTMLInputElement>('#begriff')!.value = term;
  page.querySelector<HTMLInputElement>('#andere')!.value = otherWords;
  page.querySelector('form')!.dispatchEvent(new Event('submit', { cancelable: true }));
  await fixture.whenStable();
}

const terms = (page: HTMLElement) => [...page.querySelectorAll('.entries strong')].map(textOf);
const rowOf = (page: HTMLElement, term: string) =>
  [...page.querySelectorAll<HTMLElement>('.entries li')].find((row) =>
    textOf(row).startsWith(term),
  )!;

describe('GlossaryPage', () => {
  it('lists the terms by name with the other words for them, and says how many', async () => {
    const [, page] = await show('Anna Keller');

    expect(textOf(page.querySelector('.count'))).toBe('10 Begriffe');
    expect(terms(page).slice(0, 3)).toEqual(['Age-Uke', 'Gohon Kumite', 'Gyaku-Zuki']);
    expect(textOf(rowOf(page, 'Mae-Geri'))).toBe(
      'Mae-Geri Fusstritt nach vorne, gerader Fusstritt',
    );
  });

  it('says what the glossary is for', async () => {
    const [, page] = await show('Anna Keller');

    expect(textOf(page.querySelector('.lead'))).toContain('«Fusstritt» findet auch «Mae-Geri»');
  });

  it('is read-only for a member', async () => {
    const [, page] = await show('Anna Keller');

    expect(page.querySelector('form')).toBeNull();
    expect(page.querySelectorAll('button')).toHaveLength(0);
  });

  describe('for the Technical Commission', () => {
    it('adds a term, lists it, empties the form, and the search knows it at once', async () => {
      const [fixture, page] = await show('Jonas Meier');
      const world = TestBed.inject(DemoWorld);
      expect(world.findNotes('Halbkreis')).toEqual([]);

      await fillIn(fixture, page, ' Heian Nidan ', 'zweite Kata,  Halbkreis , ');

      expect(textOf(rowOf(page, 'Heian Nidan'))).toMatch(/^Heian Nidan zweite Kata, Halbkreis/);
      expect(textOf(page.querySelector('.count'))).toBe('11 Begriffe');
      expect(page.querySelector<HTMLInputElement>('#begriff')!.value).toBe('');
      expect(page.querySelector<HTMLInputElement>('#andere')!.value).toBe('');
      expect(world.findNotes('Halbkreis')[0].passage).toContain('Heian Nidan');
    });

    it('has labelled fields and explains the other words', async () => {
      const [, page] = await show('Jonas Meier');

      expect(textOf(page.querySelector('label[for=begriff]'))).toBe('Begriff');
      expect(textOf(page.querySelector('label[for=andere]'))).toBe('Andere Wörter dafür');
      expect(textOf(page.querySelector('#andere-hinweis'))).toContain('durch Komma getrennt');
    });

    it('asks for what is missing, and stores nothing', async () => {
      const [fixture, page] = await show('Jonas Meier');

      await fillIn(fixture, page, 'Zanshin', ' , ');

      expect(textOf(page.querySelector('form .failure'))).toBe(
        'Ein Eintrag braucht einen Begriff und mindestens ein anderes Wort dafür.',
      );
      expect(terms(page)).toHaveLength(10);
    });

    it('says so when the term is in the glossary already, in any spelling', async () => {
      const [fixture, page] = await show('Jonas Meier');

      await fillIn(fixture, page, 'mae geri', 'Tritt');

      expect(textOf(page.querySelector('form .failure'))).toBe(
        'Diesen Begriff gibt es im Glossar schon.',
      );
      expect(page.querySelector<HTMLInputElement>('#begriff')!.value).toBe('mae geri');
    });

    it('changes an entry through the same form', async () => {
      const [fixture, page] = await show('Jonas Meier');

      await press(fixture, buttonNamed(rowOf(page, 'Kata'), 'Ändern'));

      expect(textOf(page.querySelector('.editor h2'))).toBe('Begriff ändern');
      expect(document.activeElement).toBe(page.querySelector('#begriff'));
      expect(page.querySelector<HTMLInputElement>('#begriff')!.value).toBe('Kata');
      expect(page.querySelector<HTMLInputElement>('#andere')!.value).toBe('Form');

      await fillIn(fixture, page, 'Kata', 'Form, Ablauf');

      expect(textOf(rowOf(page, 'Kata'))).toMatch(/^Kata Form, Ablauf/);
      expect(textOf(page.querySelector('.editor h2'))).toBe('Begriff hinzufügen');
      expect(terms(page)).toHaveLength(10);
    });

    it('lets go of a change that is not wanted after all', async () => {
      const [fixture, page] = await show('Jonas Meier');
      await press(fixture, buttonNamed(rowOf(page, 'Kata'), 'Ändern'));

      await press(fixture, buttonNamed(page.querySelector('form')!, 'Abbrechen'));

      expect(textOf(page.querySelector('.editor h2'))).toBe('Begriff hinzufügen');
      expect(page.querySelector<HTMLInputElement>('#begriff')!.value).toBe('');
      expect(textOf(rowOf(page, 'Kata'))).toMatch(/^Kata Form/);
    });

    it('leads from the top of a long list to the form', async () => {
      const [fixture, page] = await show('Jonas Meier');
      await press(fixture, buttonNamed(rowOf(page, 'Kata'), 'Ändern'));

      await press(fixture, buttonNamed(page, 'Begriff hinzufügen'));

      expect(document.activeElement).toBe(page.querySelector('#begriff'));
      expect(textOf(page.querySelector('.editor h2'))).toBe('Begriff hinzufügen');
      expect(page.querySelector<HTMLInputElement>('#begriff')!.value).toBe('');
    });

    it('removes an entry only after asking', async () => {
      const [fixture, page] = await show('Jonas Meier');

      await press(fixture, buttonNamed(rowOf(page, 'Kata'), 'Entfernen'));
      expect(terms(page)).toContain('Kata');
      await press(fixture, buttonNamed(rowOf(page, 'Kata'), 'Abbrechen'));
      expect(buttonNamed(rowOf(page, 'Kata'), 'Ja, entfernen')).toBeUndefined();

      await press(fixture, buttonNamed(rowOf(page, 'Kata'), 'Entfernen'));
      await press(fixture, buttonNamed(rowOf(page, 'Kata'), 'Ja, entfernen'));

      expect(terms(page)).not.toContain('Kata');
      expect(textOf(page.querySelector('.count'))).toBe('9 Begriffe');
    });

    it('names the term on the buttons of each entry for those who do not see the row', async () => {
      const [, page] = await show('Jonas Meier');

      const labels = [...rowOf(page, 'Kata').querySelectorAll('button')].map((button) =>
        button.getAttribute('aria-label'),
      );

      expect(labels).toEqual(['Kata ändern', 'Kata entfernen']);
    });
  });
});
