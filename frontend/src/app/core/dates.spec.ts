import { addDays, fullDay, isoDay, monthOf, shortDay, timeRange, weekday } from './dates';

describe('dates', () => {
  it('reads the local calendar day of a moment', () => {
    expect(isoDay(new Date(2027, 0, 4, 23, 30))).toBe('2027-01-04');
  });

  it('adds days across months and years', () => {
    expect(addDays('2026-12-30', 3)).toBe('2027-01-02');
    expect(addDays('2027-03-01', -1)).toBe('2027-02-28');
  });

  it('counts weekdays from Monday', () => {
    expect(weekday('2027-01-04')).toBe(0);
    expect(weekday('2027-01-10')).toBe(6);
  });

  it('writes days the Swiss German way', () => {
    expect(shortDay('2027-01-18')).toBe('Mo., 18. Januar');
    expect(fullDay('2027-01-18')).toBe('Montag, 18. Januar 2027');
    expect(monthOf('2027-01-18')).toBe('Januar 2027');
  });

  it('shows a time range without seconds', () => {
    expect(timeRange('19:00:00', '20:30:00')).toBe('19:00–20:30');
  });
});
