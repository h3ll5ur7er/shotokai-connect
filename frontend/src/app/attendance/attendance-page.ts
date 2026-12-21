import {
  ChangeDetectionStrategy,
  Component,
  computed,
  effect,
  inject,
  input,
  resource,
  signal,
} from '@angular/core';
import { Router, RouterLink } from '@angular/router';

import { RosterEntry } from '../api/generated';
import { attempt } from '../core/attempt';
import { fullDay, timeRange } from '../core/dates';
import { AttendanceGateway } from '../core/gateways';
import { messageFor } from '../core/problem';
import {
  AttendanceDraft,
  addGuest,
  commandsFor,
  draftOf,
  removeGuest,
  toggleLeader,
  toggleMember,
} from './attendance-draft';
import { forgetDraft, keepDraft, keptDraft } from './draft-storage';

const EMPTY: AttendanceDraft = { leaders: [], members: [], guests: [] };

/** Recording who trained: made for a phone, right after the training. */
@Component({
  selector: 'app-attendance-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink],
  templateUrl: './attendance-page.html',
  styleUrl: './attendance-page.css',
})
export class AttendancePage {
  private readonly attendance = inject(AttendanceGateway);
  private readonly router = inject(Router);

  /** From the address: /kalender/:id/anwesenheit */
  readonly id = input.required<string>();

  private readonly loaded = resource({
    params: () => this.id(),
    loader: ({ params: id }) => this.attendance.sheet(id),
  });

  protected readonly sheet = computed(() =>
    this.loaded.hasValue() ? this.loaded.value() : undefined,
  );
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );
  protected readonly failure = signal('');
  protected readonly busy = signal(false);

  /** What is ticked right now. Starts as what is recorded, or as what this device kept. */
  protected readonly draft = signal<AttendanceDraft>(EMPTY);
  protected readonly restored = signal(false);
  protected readonly filter = signal('');

  protected readonly canLead = computed(() =>
    (this.sheet()?.roster ?? []).filter((entry) => entry.canLead),
  );
  protected readonly shown = computed(() => {
    const wanted = this.filter().trim().toLocaleLowerCase('de-CH');
    return (this.sheet()?.roster ?? []).filter((entry) =>
      entry.displayName.toLocaleLowerCase('de-CH').includes(wanted),
    );
  });
  protected readonly summary = computed(() => {
    const { members, guests } = this.draft();
    const many = (count: number, one: string, more: string) =>
      `${count} ${count === 1 ? one : more}`;
    return `${many(members.length, 'Mitglied', 'Mitglieder')} · ${many(guests.length, 'Gast', 'Gäste')}`;
  });

  protected readonly fullDay = fullDay;
  protected readonly timeRange = timeRange;

  constructor() {
    effect(() => {
      const sheet = this.sheet();
      if (sheet) {
        const kept = keptDraft(sheet.session.id);
        this.restored.set(kept !== undefined);
        this.draft.set(kept ?? draftOf(sheet.attendance));
      }
    });
  }

  protected leads(entry: RosterEntry): boolean {
    return this.draft().leaders.includes(entry.id);
  }

  protected present(entry: RosterEntry): boolean {
    return this.draft().members.includes(entry.id);
  }

  protected toggleLeader(entry: RosterEntry): void {
    this.change(toggleLeader(this.draft(), entry.id));
  }

  protected toggleMember(entry: RosterEntry): void {
    this.change(toggleMember(this.draft(), entry.id));
  }

  protected addGuest(event: Event, field: HTMLInputElement): void {
    event.preventDefault();
    this.change(addGuest(this.draft(), crypto.randomUUID(), field.value));
    field.value = '';
  }

  protected removeGuest(guestId: string): void {
    this.change(removeGuest(this.draft(), guestId));
  }

  protected async save(): Promise<void> {
    const sheet = this.sheet();
    if (!sheet) {
      return;
    }
    this.busy.set(true);
    const commands = commandsFor(sheet.attendance, this.draft());
    if (await attempt(this.failure, () => this.attendance.record(sheet.session.id, commands))) {
      forgetDraft(sheet.session.id);
      await this.router.navigate(['/kalender', sheet.session.id]);
    }
    this.busy.set(false);
  }

  private change(draft: AttendanceDraft): void {
    this.draft.set(draft);
    keepDraft(this.id(), draft);
  }
}
