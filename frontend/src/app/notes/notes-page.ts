import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  resource,
  signal,
} from '@angular/core';
import { RouterLink } from '@angular/router';

import { Session } from '../api/generated';
import { fullDay } from '../core/dates';
import { TrainingGateway } from '../core/gateways';
import { messageFor } from '../core/problem';

/** Training notes, searchable: "when did we last do it?" The latest training comes first. */
@Component({
  selector: 'app-notes-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink],
  templateUrl: './notes-page.html',
  styleUrl: './notes-page.css',
})
export class NotesPage {
  private readonly training = inject(TrainingGateway);

  /** The text that was last searched for; empty lists the latest notes. */
  protected readonly searched = signal('');

  private readonly loaded = resource({
    params: () => this.searched(),
    loader: ({ params: search }) => this.training.findNotes(search),
  });

  protected readonly findings = computed(() => (this.loaded.hasValue() ? this.loaded.value() : []));
  protected readonly loading = this.loaded.isLoading;
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );

  protected readonly fullDay = fullDay;

  protected search(event: Event, text: string): void {
    event.preventDefault();
    this.searched.set(text.trim());
  }

  protected leadersOf(session: Session): string {
    return session.leaders.map((leader) => leader.displayName).join(', ');
  }
}
