import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  resource,
  signal,
} from '@angular/core';
import { RouterLink } from '@angular/router';

import { WikiGateway } from '../core/gateways';
import { messageFor } from '../core/problem';
import { ArticleStatusBadge } from './article-status-badge';

/** The wiki: all articles, or those that hold the search text. */
@Component({
  selector: 'app-wiki-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink, ArticleStatusBadge],
  templateUrl: './wiki-page.html',
  styleUrl: './wiki-page.css',
})
export class WikiPage {
  private readonly wiki = inject(WikiGateway);

  /** The text that was last searched for; empty lists everything. */
  protected readonly searched = signal('');

  private readonly loaded = resource({
    params: () => this.searched(),
    loader: ({ params: search }) => this.wiki.find(search),
  });

  protected readonly findings = computed(() => (this.loaded.hasValue() ? this.loaded.value() : []));
  protected readonly loading = this.loaded.isLoading;
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );

  protected search(event: Event, text: string): void {
    event.preventDefault();
    this.searched.set(text.trim());
  }
}
