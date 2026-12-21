import { TestBed } from '@angular/core/testing';

import { idOf, provideDemo } from '../../testing/demo';
import { CurrentUser } from './current-user';
import { PersonaChoice } from './persona-choice';

/** Lets resources load and effects run. */
async function settled(): Promise<void> {
  TestBed.tick();
  await new Promise((resolve) => setTimeout(resolve));
  TestBed.tick();
}

describe('CurrentUser', () => {
  it('is nobody until a person is chosen', async () => {
    TestBed.configureTestingModule({ providers: provideDemo() });
    const user = TestBed.inject(CurrentUser);
    await settled();

    expect(user.me()).toBeUndefined();
    expect(user.may('calendar.read')).toBe(false);
  });

  it('knows the chosen person and what they may do', async () => {
    TestBed.configureTestingModule({ providers: provideDemo('Marco Frei') });
    const user = TestBed.inject(CurrentUser);
    await settled();

    expect(user.me()?.displayName).toBe('Marco Frei');
    expect(user.may('session.lead')).toBe(true);
    expect(user.may('plan.generate')).toBe(true);
    expect(user.may('attendance.record')).toBe(true);
  });

  it('follows when someone else is chosen', async () => {
    TestBed.configureTestingModule({ providers: provideDemo('Marco Frei') });
    const user = TestBed.inject(CurrentUser);
    await settled();

    TestBed.inject(PersonaChoice).choose(idOf('Anna Keller'));
    await settled();

    expect(user.me()?.displayName).toBe('Anna Keller');
    expect(user.may('session.lead')).toBe(false);
  });

  it('forgets a chosen person the backend does not know', async () => {
    TestBed.configureTestingModule({ providers: provideDemo() });
    localStorage.setItem('sks.persona', 'left-the-club');
    const user = TestBed.inject(CurrentUser);
    await settled();
    await settled();

    expect(user.me()).toBeUndefined();
    expect(TestBed.inject(PersonaChoice).id()).toBeNull();
    expect(localStorage.getItem('sks.persona')).toBeNull();
  });
});
