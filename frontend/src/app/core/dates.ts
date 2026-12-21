/** Days travel as ISO strings (2027-01-14), times as 19:00:00. These helpers read and show them. */

export type IsoDay = string;

const WEEKDAY_DAY_MONTH = new Intl.DateTimeFormat('de-CH', {
  weekday: 'short',
  day: 'numeric',
  month: 'long',
  timeZone: 'UTC',
});
const FULL = new Intl.DateTimeFormat('de-CH', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
  year: 'numeric',
  timeZone: 'UTC',
});
const MONTH_YEAR = new Intl.DateTimeFormat('de-CH', {
  month: 'long',
  year: 'numeric',
  timeZone: 'UTC',
});

/** The calendar day of a moment in the local time zone. */
export function isoDay(moment: Date): IsoDay {
  const month = String(moment.getMonth() + 1).padStart(2, '0');
  const day = String(moment.getDate()).padStart(2, '0');
  return `${moment.getFullYear()}-${month}-${day}`;
}

function atUtcMidnight(day: IsoDay): Date {
  return new Date(`${day}T00:00:00Z`);
}

export function addDays(day: IsoDay, count: number): IsoDay {
  const moved = atUtcMidnight(day);
  moved.setUTCDate(moved.getUTCDate() + count);
  return moved.toISOString().slice(0, 10);
}

/** Monday is 0, as in the planning rules. */
export function weekday(day: IsoDay): number {
  return (atUtcMidnight(day).getUTCDay() + 6) % 7;
}

/** "Mo., 18. Januar" */
export function shortDay(day: IsoDay): string {
  return WEEKDAY_DAY_MONTH.format(atUtcMidnight(day));
}

/** "Montag, 18. Januar 2027" */
export function fullDay(day: IsoDay): string {
  return FULL.format(atUtcMidnight(day));
}

/** "Januar 2027" */
export function monthOf(day: IsoDay): string {
  return MONTH_YEAR.format(atUtcMidnight(day));
}

/** "19:00:00" becomes "19:00". */
export function shortTime(time: string): string {
  return time.slice(0, 5);
}

/** "19:00–20:30" */
export function timeRange(start: string, end: string): string {
  return `${shortTime(start)}–${shortTime(end)}`;
}
