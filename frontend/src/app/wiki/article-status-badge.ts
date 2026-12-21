import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

import { ArticleStatus } from '../api/generated';
import { ARTICLE_STATUS_LABELS } from '../core/labels';

/** Whether the Technical Commission has looked at an article. Said calmly, never as an alarm. */
@Component({
  selector: 'app-article-status-badge',
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: { '[class.reviewed]': "status() === 'published'" },
  template: `{{ label() }}`,
  styles: `
    :host {
      display: inline-block;
      padding: 0.1rem 0.6rem;
      border-radius: 999px;
      background: var(--sks-open-soft);
      color: var(--sks-open);
      font-size: 0.8rem;
      font-weight: 500;
      white-space: nowrap;
    }
    :host(.reviewed) {
      background: var(--sks-held-soft);
      color: var(--sks-held);
    }
  `,
})
export class ArticleStatusBadge {
  readonly status = input.required<ArticleStatus>();
  protected readonly label = computed(() => ARTICLE_STATUS_LABELS[this.status()]);
}
