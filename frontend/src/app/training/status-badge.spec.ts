import { TestBed } from '@angular/core/testing';

import { SessionStatus } from '../api/generated';
import { textOf } from '../../testing/demo';
import { StatusBadge } from './status-badge';

describe('StatusBadge', () => {
  it.each<[SessionStatus, string]>([
    ['open', 'Offen'],
    ['staffed', 'Besetzt'],
    ['held', 'Durchgeführt'],
    ['cancelled', 'Abgesagt'],
  ])('names the state %s in German and marks it for styling', async (status, label) => {
    const fixture = TestBed.createComponent(StatusBadge);
    fixture.componentRef.setInput('status', status);
    await fixture.whenStable();

    const badge = fixture.nativeElement as HTMLElement;
    expect(textOf(badge)).toBe(label);
    expect(badge.classList).toContain(status);
  });

  it('draws a different shape for every state, so colour is not needed to tell them apart', async () => {
    const shapes = new Set<string>();
    for (const status of ['open', 'staffed', 'held', 'cancelled'] as const) {
      const fixture = TestBed.createComponent(StatusBadge);
      fixture.componentRef.setInput('status', status);
      await fixture.whenStable();
      shapes.add((fixture.nativeElement as HTMLElement).querySelector('svg')!.innerHTML);
    }

    expect(shapes.size).toBe(4);
  });
});
