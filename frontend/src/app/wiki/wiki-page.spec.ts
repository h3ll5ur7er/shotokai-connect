import { ComponentFixture, TestBed } from '@angular/core/testing';

import { provideDemo, textOf } from '../../testing/demo';
import { WikiPage } from './wiki-page';

async function show(): Promise<[ComponentFixture<WikiPage>, HTMLElement]> {
  TestBed.configureTestingModule({ providers: provideDemo('Anna Keller') });
  const fixture = TestBed.createComponent(WikiPage);
  await fixture.whenStable();
  return [fixture, fixture.nativeElement as HTMLElement];
}

async function searchFor(fixture: ComponentFixture<WikiPage>, page: HTMLElement, text: string) {
  page.querySelector('input')!.value = text;
  page.querySelector('form')!.dispatchEvent(new Event('submit', { cancelable: true }));
  await fixture.whenStable();
}

const titles = (page: HTMLElement) => [...page.querySelectorAll('li strong')].map(textOf);

describe('WikiPage', () => {
  it('lists every article with its state, how it begins, author and tags', async () => {
    const [, page] = await show();

    expect(textOf(page.querySelector('.count'))).toBe('4 Artikel');
    const last = textOf(page.querySelectorAll('li')[3]);
    expect(last).toMatch(/^Mae-Geri: Hüfte und Standbein Geprüft Der Mae-Geri ist ein gerader/);
    expect(last).toMatch(/Anna Keller · Mae-Geri, Kihon, Beinarbeit$/);
  });

  it('marks what the Technical Commission has not yet approved, in calm words', async () => {
    const [, page] = await show();

    const states = [...page.querySelectorAll('app-article-status-badge')].map(textOf);

    expect(states).toEqual(['In Prüfung', 'Geprüft', 'Ungeprüft', 'Geprüft']);
  });

  it('has a labelled search field', async () => {
    const [, page] = await show();

    expect(textOf(page.querySelector('label[for=suche]'))).toContain('Suche');
    expect(page.querySelector('form')!.getAttribute('role')).toBe('search');
  });

  it('finds the articles on a term in any spelling, and says how many', async () => {
    const [fixture, page] = await show();

    await searchFor(fixture, page, 'mae geri');

    expect(titles(page)).toEqual([
      'Kihon für Erwachsene',
      'Kumite: Distanz finden',
      'Mae-Geri: Hüfte und Standbein',
    ]);
    expect(textOf(page.querySelector('.count'))).toBe('3 Artikel zu «mae geri»');
  });

  it('shows the passage that holds the term', async () => {
    const [fixture, page] = await show();

    await searchFor(fixture, page, 'Mae-Geri');

    expect(textOf(page.querySelector('li .passage'))).toContain('zehnmal Mae Geri pro Seite');
  });

  it('says so when nothing is found, and lists everything again on an empty search', async () => {
    const [fixture, page] = await show();

    await searchFor(fixture, page, 'Zebra');
    expect(textOf(page.querySelector('.count'))).toBe('0 Artikel zu «Zebra»');
    expect(titles(page)).toEqual([]);

    await searchFor(fixture, page, '  ');
    expect(titles(page)).toHaveLength(4);
  });

  it('finds a term by a German word for it, thanks to the glossary', async () => {
    const [fixture, page] = await show();

    await searchFor(fixture, page, 'Fusstritt');

    expect(titles(page)).toContain('Kihon für Erwachsene');
  });

  it('leads to the glossary', async () => {
    const [, page] = await show();

    const link = page.querySelector('a.glossary')!;

    expect(link.getAttribute('href')).toBe('/wiki/glossar');
    expect(textOf(link)).toBe('Glossar der Karate-Begriffe');
  });

  it('links each finding to its article', async () => {
    const [, page] = await show();

    expect(page.querySelector('li a')!.getAttribute('href')).toMatch(/^\/wiki\/demo-article-\d$/);
  });
});
