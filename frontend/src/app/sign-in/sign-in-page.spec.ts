import { TestBed } from '@angular/core/testing';
import { Router } from '@angular/router';

import { PersonaChoice } from '../core/persona-choice';
import { buttonNamed, idOf, provideDemo, textOf } from '../../testing/demo';
import { SignInPage } from './sign-in-page';

describe('SignInPage', () => {
  async function show() {
    TestBed.configureTestingModule({ providers: provideDemo() });
    const fixture = TestBed.createComponent(SignInPage);
    await fixture.whenStable();
    return [fixture, fixture.nativeElement as HTMLElement] as const;
  }

  it('says that this is a test setup', async () => {
    const [, page] = await show();

    expect(textOf(page)).toContain('Testbetrieb');
  });

  it('offers every person by name, with their roles in German', async () => {
    const [, page] = await show();

    const offers = [...page.querySelectorAll('li')].map(textOf);
    expect(offers[0]).toBe('Anna Keller Mitglied');
    expect(offers).toContain('Tim Baumann TL-Assistenz · Gremium · Mitglied');
  });

  it('signs in as the chosen person and goes to the start', async () => {
    const [fixture, page] = await show();
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigateByUrl').mockResolvedValue(true);

    buttonNamed(page, 'Marco Frei')!.click();
    await fixture.whenStable();

    expect(TestBed.inject(PersonaChoice).id()).toBe(idOf('Marco Frei'));
    expect(navigate).toHaveBeenCalledWith('/start');
  });
});
