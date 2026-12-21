import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

import { SessionStatus } from '../api/generated';
import { STATUS_LABELS } from '../core/labels';

/**
 * The state of a session as a mark and a word. Each state has a shape of its own,
 * so that nobody has to tell them apart by colour.
 */
@Component({
  selector: 'app-status-badge',
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: { '[class]': 'status()' },
  template: `
    <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true">
      @switch (status()) {
        @case ('open') {
          <circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="2" />
        }
        @case ('staffed') {
          <circle cx="8" cy="8" r="7" fill="currentColor" />
        }
        @case ('held') {
          <circle cx="8" cy="8" r="7" fill="currentColor" />
          <path d="M4.6 8.2 7 10.6 11.4 5.6" fill="none" stroke="#fff" stroke-width="1.8" />
        }
        @case ('cancelled') {
          <circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="2" />
          <path d="M5.4 5.4 10.6 10.6M10.6 5.4 5.4 10.6" stroke="currentColor" stroke-width="1.8" />
        }
      }
    </svg>
    <span>{{ label() }}</span>
  `,
  styles: `
    :host {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      font-size: 0.85rem;
      font-weight: 500;
      white-space: nowrap;
    }
    :host(.open) {
      color: var(--sks-open);
    }
    :host(.staffed) {
      color: var(--sks-ink);
    }
    :host(.held) {
      color: var(--sks-held);
    }
    :host(.cancelled) {
      color: var(--sks-cancelled);
    }
  `,
})
export class StatusBadge {
  readonly status = input.required<SessionStatus>();
  protected readonly label = computed(() => STATUS_LABELS[this.status()]);
}
