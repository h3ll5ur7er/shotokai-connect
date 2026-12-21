import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import { RouterLink } from '@angular/router';

import { Session } from '../api/generated';
import { shortDay, timeRange } from '../core/dates';
import { StatusBadge } from './status-badge';

/** Sessions as a list. Each row leads to the session; open ones can be taken over in place. */
@Component({
  selector: 'app-session-list',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink, StatusBadge],
  templateUrl: './session-list.html',
  styleUrl: './session-list.css',
})
export class SessionList {
  readonly sessions = input.required<Session[]>();
  /** Whether the signed-in person may enter themselves as leader. */
  readonly canLead = input(false);
  /** Marks the sessions of today. */
  readonly today = input<string>();
  readonly takeOver = output<Session>();

  protected readonly shortDay = shortDay;
  protected readonly timeRange = timeRange;

  /** Who leads, or why not; and for a held session how many took part. */
  protected whoOf(session: Session): string {
    if (session.status === 'cancelled') {
      return session.cancellationReason ?? '';
    }
    const leaders = session.leaders.map((leader) => leader.displayName).join(', ');
    const present = session.present === null ? '' : `${session.present} anwesend`;
    return [leaders, present].filter(Boolean).join(' · ') || 'Noch keine Leitung';
  }
}
