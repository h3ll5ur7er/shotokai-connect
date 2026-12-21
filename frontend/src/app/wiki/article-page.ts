import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  input,
  resource,
} from '@angular/core';
import { RouterLink } from '@angular/router';

import { fullDay } from '../core/dates';
import { WikiGateway } from '../core/gateways';
import { messageFor } from '../core/problem';
import { ArticleStatusBadge } from './article-status-badge';

/** One article of the wiki, to read. */
@Component({
  selector: 'app-article-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink, ArticleStatusBadge],
  templateUrl: './article-page.html',
  styleUrl: './article-page.css',
})
export class ArticlePage {
  private readonly wiki = inject(WikiGateway);

  /** From the address: /wiki/:id */
  readonly id = input.required<string>();

  private readonly loaded = resource({
    params: () => this.id(),
    loader: ({ params: id }) => this.wiki.article(id),
  });

  protected readonly article = computed(() =>
    this.loaded.hasValue() ? this.loaded.value() : undefined,
  );
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );
  /** The text is plain; blank lines separate its paragraphs. */
  protected readonly paragraphs = computed(() =>
    (this.article()?.body ?? '').split(/\n\s*\n/).filter((paragraph) => paragraph.trim()),
  );
  protected readonly changed = computed(() =>
    fullDay((this.article()?.updatedAt ?? '').slice(0, 10)),
  );
}
