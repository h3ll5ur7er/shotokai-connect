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
import { attempt } from '../core/attempt';
import { TODAY } from '../core/clock';
import { CurrentUser } from '../core/current-user';
import { addDays, fullDay, timeRange } from '../core/dates';
import { TrainingGateway } from '../core/gateways';
import { messageFor } from '../core/problem';
import { SessionList } from '../training/session-list';
import { ledBy } from '../training/upcoming';

const WEEKS_AHEAD = 8;
const SHOWN = 4;

/** The first screen: what concerns the signed-in person in the coming weeks. */
@Component({
  selector: 'app-start-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink, SessionList],
  templateUrl: './start-page.html',
  styleUrl: './start-page.css',
})
export class StartPage {
  private readonly training = inject(TrainingGateway);
  protected readonly user = inject(CurrentUser);
  protected readonly today = inject(TODAY)();

  private readonly loaded = resource({
    loader: () => this.training.sessions(this.today, addDays(this.today, WEEKS_AHEAD * 7)),
  });

  private readonly sessions = computed(() => (this.loaded.hasValue() ? this.loaded.value() : []));
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );
  protected readonly failure = signal('');

  protected readonly canLead = computed(() => this.user.may('session.lead'));
  protected readonly canRecord = computed(() => this.user.may('attendance.record'));
  private readonly mine = computed(() =>
    this.sessions().filter((s) => s.status !== 'cancelled' && ledBy(s, this.user.me()?.id)),
  );
  /** The next session the person leads, shown large. */
  protected readonly next = computed<Session | undefined>(() => this.mine()[0]);
  protected readonly laterMine = computed(() => this.mine().slice(1, 1 + SHOWN));
  protected readonly open = computed(() =>
    this.sessions()
      .filter((s) => s.status === 'open')
      .slice(0, SHOWN),
  );
  protected readonly coming = computed(() =>
    this.sessions()
      .filter((s) => s.status !== 'cancelled')
      .slice(0, SHOWN),
  );

  protected readonly fullDay = fullDay;
  protected readonly timeRange = timeRange;

  protected async takeOver(session: Session): Promise<void> {
    if (await attempt(this.failure, () => this.training.takeOver(session.id))) {
      this.loaded.reload();
    }
  }
}
