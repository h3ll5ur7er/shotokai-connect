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
import { TODAY } from '../core/clock';
import { CurrentUser } from '../core/current-user';
import { fullDay, timeRange } from '../core/dates';
import { AttendanceGateway, TrainingGateway } from '../core/gateways';
import { messageFor } from '../core/problem';
import { StatusBadge } from './status-badge';
import { ledBy } from './upcoming';

/**
 * One training session: when and where, what it is about, who leads, who was there,
 * and what the signed-in person can do about each.
 */
@Component({
  selector: 'app-session-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink, StatusBadge],
  templateUrl: './session-page.html',
  styleUrl: './session-page.css',
})
export class SessionPage {
  private readonly training = inject(TrainingGateway);
  private readonly attendanceGateway = inject(AttendanceGateway);
  private readonly user = inject(CurrentUser);
  private readonly today = inject(TODAY)();

  /** From the address: /kalender/:id */
  readonly id = input.required<string>();

  private readonly loaded = resource({
    params: () => this.id(),
    loader: ({ params: id }) => this.training.session(id),
  });
  private readonly loadedAttendance = resource({
    params: () => this.id(),
    loader: ({ params: id }) => this.attendanceGateway.attendance(id),
  });

  protected readonly session = computed(() =>
    this.loaded.hasValue() ? this.loaded.value() : undefined,
  );
  protected readonly attendance = computed(() =>
    this.loadedAttendance.hasValue() ? this.loadedAttendance.value() : undefined,
  );
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );
  protected readonly failure = signal('');
  protected readonly noteSaved = signal(false);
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
  protected readonly canWriteNote = computed(() => this.user.may('notes.write'));
  /** Attendance is recorded on the day or after, and never for a cancelled session. */
  protected readonly canRecord = computed(() => {
    const session = this.session();
    return (
      !!session &&
      this.user.may('attendance.record') &&
      session.status !== 'cancelled' &&
      session.day <= this.today
    );
  });
  protected readonly recordedOn = computed(() =>
    fullDay((this.attendance()?.recordedAt ?? '').slice(0, 10)),
  );

  protected readonly fullDay = fullDay;
  protected readonly timeRange = timeRange;

  protected takeOver(): Promise<void> {
    return this.change(() => this.training.takeOver(this.id()));
  }

  protected withdraw(): Promise<void> {
    return this.change(() => this.training.withdraw(this.id()));
  }

  protected async saveNote(text: string): Promise<void> {
    this.noteSaved.set(false);
    await this.change(() => this.training.setNote(this.id(), text));
    this.noteSaved.set(!this.failure());
  }

  protected names(people: { displayName: string }[]): string {
    return people.map((person) => person.displayName).join(', ');
  }

  private async change(action: () => Promise<unknown>): Promise<void> {
    this.busy.set(true);
    if (await attempt(this.failure, action)) {
      this.loaded.reload();
    }
    this.busy.set(false);
  }
}
