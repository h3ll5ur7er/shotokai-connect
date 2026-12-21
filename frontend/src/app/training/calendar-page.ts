import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  resource,
  signal,
} from '@angular/core';

import { Session } from '../api/generated';
import { attempt } from '../core/attempt';
import { TODAY } from '../core/clock';
import { CurrentUser } from '../core/current-user';
import { addDays, monthOf } from '../core/dates';
import { TrainingGateway } from '../core/gateways';
import { messageFor } from '../core/problem';
import { SessionList } from './session-list';
import { byMonth, ledBy } from './upcoming';

type Period = 'upcoming' | 'past';
type Filter = 'all' | 'open' | 'mine';

const HALF_A_YEAR = 182;

/** The training calendar as a list: what is coming, what has been, and who leads. */
@Component({
  selector: 'app-calendar-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [SessionList],
  templateUrl: './calendar-page.html',
  styleUrl: './calendar-page.css',
})
export class CalendarPage {
  private readonly training = inject(TrainingGateway);
  protected readonly user = inject(CurrentUser);
  protected readonly today = inject(TODAY)();

  protected readonly periods: { value: Period; label: string }[] = [
    { value: 'upcoming', label: 'Kommende' },
    { value: 'past', label: 'Vergangene' },
  ];
  protected readonly filters: { value: Filter; label: string }[] = [
    { value: 'all', label: 'Alle' },
    { value: 'open', label: 'Offen' },
    { value: 'mine', label: 'Meine' },
  ];

  protected readonly period = signal<Period>('upcoming');
  protected readonly filter = signal<Filter>('all');
  protected readonly failure = signal('');

  private readonly loaded = resource({
    params: () => this.period(),
    loader: ({ params: period }) =>
      period === 'upcoming'
        ? this.training.sessions(this.today, addDays(this.today, HALF_A_YEAR))
        : this.training.sessions(addDays(this.today, -HALF_A_YEAR), addDays(this.today, -1)),
  });

  protected readonly loading = this.loaded.isLoading;
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );

  protected readonly months = computed(() => {
    const sessions = this.loaded.hasValue() ? this.loaded.value() : [];
    const ordered = this.period() === 'past' ? [...sessions].reverse() : sessions;
    return byMonth(
      ordered.filter((session) => this.matches(session)),
      monthOf,
    );
  });

  protected async takeOver(session: Session): Promise<void> {
    if (await attempt(this.failure, () => this.training.takeOver(session.id))) {
      this.loaded.reload();
    }
  }

  private matches(session: Session): boolean {
    switch (this.filter()) {
      case 'open':
        return session.status === 'open';
      case 'mine':
        return ledBy(session, this.user.me()?.id);
      default:
        return true;
    }
  }
}
