import { Session } from '../api/generated';
import { byMonth, ledBy } from './upcoming';

function session(day: string, ...leaders: string[]): Session {
  return {
    id: day,
    day,
    startTime: '19:00:00',
    endTime: '20:30:00',
    location: 'Turnhalle A',
    status: leaders.length ? 'staffed' : 'open',
    leaders: leaders.map((id) => ({ id, displayName: id })),
    cancellationReason: null,
    note: '',
    present: null,
  };
}

describe('ledBy', () => {
  it('says whether a person is among the leaders', () => {
    expect(ledBy(session('2027-01-04', 'marco', 'eva'), 'eva')).toBe(true);
    expect(ledBy(session('2027-01-04', 'marco'), 'eva')).toBe(false);
    expect(ledBy(session('2027-01-04'), undefined)).toBe(false);
  });
});

describe('byMonth', () => {
  it('cuts sessions into months, keeping their order', () => {
    const groups = byMonth(
      [session('2027-01-28'), session('2027-02-01'), session('2027-02-02')],
      (day) => day.slice(0, 7),
    );

    expect(groups.map((g) => [g.month, g.sessions.length])).toEqual([
      ['2027-01', 1],
      ['2027-02', 2],
    ]);
  });

  it('gives nothing for nothing', () => {
    expect(byMonth([], (day) => day)).toEqual([]);
  });
});
