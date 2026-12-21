import { ComponentFixture, TestBed } from '@angular/core/testing';

import { DemoWorld } from '../demo/demo-world';
import { provideDemo, textOf } from '../../testing/demo';
import { ArticlePage } from './article-page';

async function show(search: string): Promise<[ComponentFixture<ArticlePage>, HTMLElement]> {
  TestBed.configureTestingModule({ providers: provideDemo('Anna Keller') });
  const fixture = TestBed.createComponent(ArticlePage);
  const found = TestBed.inject(DemoWorld).findArticles(search)[0];
  fixture.componentRef.setInput('id', found?.id ?? 'gibt-es-nicht');
  await fixture.whenStable();
  return [fixture, fixture.nativeElement as HTMLElement];
}

describe('ArticlePage', () => {
  it('shows title, state, author and day of the last change', async () => {
    const [, page] = await show('Standbein');

    expect(textOf(page.querySelector('h1'))).toBe('Mae-Geri: Hüfte und Standbein');
    expect(textOf(page.querySelector('.meta'))).toBe(
      'Geprüft Anna Keller · Donnerstag, 14. Januar 2027',
    );
  });

  it('sets the text in the paragraphs the author wrote', async () => {
    const [, page] = await show('Standbein');

    const paragraphs = [...page.querySelectorAll('p.text')].map(textOf);

    expect(paragraphs).toHaveLength(3);
    expect(paragraphs[1]).toMatch(/^Das Knie des Standbeins bleibt leicht gebeugt/);
  });

  it('lists the tags', async () => {
    const [, page] = await show('Standbein');

    expect([...page.querySelectorAll('.tags li')].map(textOf)).toEqual([
      'Mae-Geri',
      'Kihon',
      'Beinarbeit',
    ]);
  });

  it('marks an article that is not yet approved', async () => {
    const [, page] = await show('Kumite');

    expect(textOf(page.querySelector('app-article-status-badge'))).toBe('Ungeprüft');
  });

  it('says so when the article does not exist', async () => {
    const [, page] = await show('Zebra');

    expect(textOf(page.querySelector('[role=alert]'))).toBe('Das wurde nicht gefunden.');
    expect(page.querySelector('article')).toBeNull();
  });
});
