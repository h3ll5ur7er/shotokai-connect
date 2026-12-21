import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  input,
  resource,
  signal,
} from '@angular/core';
import { RouterLink } from '@angular/router';

import { attempt } from '../core/attempt';
import { CurrentUser } from '../core/current-user';
import { fullDay, timeRange } from '../core/dates';
import { TrainingGateway } from '../core/gateways';
import { messageFor } from '../core/problem';
import { StatusBadge } from './status-badge';
import { ledBy } from './upcoming';

/** One training session: when, where, who leads, and what the person can do about it. */
@Component({
  selector: 'app-session-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink, StatusBadge],
  templateUrl: './session-page.html',
  styleUrl: './session-page.css',
})
export class SessionPage {
  private readonly training = inject(TrainingGateway);
  private readonly user = inject(CurrentUser);

  /** From the address: /kalender/:id */
  readonly id = input.required<string>();

  private readonly loaded = resource({
    params: () => this.id(),
    loader: ({ params: id }) => this.training.session(id),
  });

  protected readonly session = computed(() =>
    this.loaded.hasValue() ? this.loaded.value() : undefined,
  );
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );
  protected readonly failure = signal('');
  protected readonly busy = signal(false);

  protected readonly leading = computed(() => {
    const session = this.session();
    return !!session && ledBy(session, this.user.me()?.id);
  });
  /** Staffing is possible while a session is neither held nor cancelled. */
  protected readonly canStaff = computed(() => {
    const status = this.session()?.status;
    return this.user.may('session.lead') && (status === 'open' || status === 'staffed');
  });

  protected readonly fullDay = fullDay;
  protected readonly timeRange = timeRange;

  protected takeOver(): Promise<void> {
    return this.change(() => this.training.takeOver(this.id()));
  }

  protected withdraw(): Promise<void> {
    return this.change(() => this.training.withdraw(this.id()));
  }

  private async change(action: () => Promise<unknown>): Promise<void> {
    this.busy.set(true);
    if (await attempt(this.failure, action)) {
      this.loaded.reload();
    }
    this.busy.set(false);
  }
}
