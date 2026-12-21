import demoData from '../../../../demo/demo-data.json';
import { ProblemError } from '../core/problem';
import { DemoData, DemoWorld } from './demo-world';

const DATA = demoData as DemoData;
const TODAY = '2027-01-14';

function idOf(name: string): string {
  return DATA.people.find((person) => person.name === name)!.id;
}

describe('DemoWorld', () => {
  let world: DemoWorld;

  beforeEach(() => {
    world = new DemoWorld(DATA, TODAY);
  });

  describe('the calendar, by the same rules as the backend seed', () => {
    it('covers this half-year and the next, on training days only', () => {
      const all = world.sessions('2027-01-01', '2027-12-31');

      expect(all[0].day).toBe('2027-01-04');
      expect(all.at(-1)!.day).toBe('2027-12-20');
      expect(new Set(all.map((s) => new Date(s.day).getUTCDay()))).toEqual(new Set([1, 2, 4]));
    });

    it('leaves out public holidays and training breaks', () => {
      const days = world.sessions('2027-01-01', '2027-12-31').map((s) => s.day);

      expect(days).not.toContain('2027-02-08'); // Sportferien
      expect(days).not.toContain('2027-02-18');
      expect(days).toContain('2027-02-22');
      expect(days.some((day) => day > '2027-07-11' && day < '2027-08-14')).toBe(false);
    });

    it('takes time and place from the slot of the weekday', () => {
      const [monday, , thursday] = world.sessions('2027-01-18', '2027-01-21');

      expect([monday.startTime, monday.endTime, monday.location]).toEqual([
        '19:00:00',
        '20:30:00',
        'Turnhalle A',
      ]);
      expect(thursday.location).toBe('Turnhalle B');
    });

    it('holds every session before today', () => {
      const past = world.sessions('2027-01-01', '2027-01-13');

      expect(past.length).toBeGreaterThan(0);
      expect(new Set(past.map((s) => s.status))).toEqual(new Set(['held']));
      expect(past[0].leaders.map((l) => l.displayName)).toEqual(['Eva Steiner']);
    });

    it('starts today with Marco leading, then mixes staffed, open and one cancelled', () => {
      const upcoming = world.sessions(TODAY, '2027-12-31');

      expect(upcoming[0].day).toBe(TODAY);
      expect(upcoming[0].leaders.map((l) => l.displayName)).toEqual(['Marco Frei']);
      expect(upcoming[1].status).toBe('open');
      expect(upcoming[2].leaders.map((l) => l.displayName)).toEqual(['Eva Steiner', 'Marco Frei']);
      expect(upcoming[5].status).toBe('cancelled');
      expect(upcoming[5].cancellationReason).toBe('Halle gesperrt');
      expect(upcoming.slice(12).every((s) => s.status === 'open')).toBe(true);
    });
  });

  describe('people', () => {
    it('offers everyone by name with roles', () => {
      const personas = world.personas();

      expect(personas[0]).toEqual({
        id: idOf('Anna Keller'),
        displayName: 'Anna Keller',
        roles: ['member'],
      });
      expect(personas.map((p) => p.displayName)).toEqual(
        [...personas.map((p) => p.displayName)].sort(),
      );
    });

    it('knows what a person may do', () => {
      expect(world.me(idOf('Marco Frei')).permissions).toContain('session.lead');
      expect(world.me(idOf('Anna Keller')).permissions).not.toContain('session.lead');
    });

    it('does not know strangers', () => {
      expect(() => world.me('nobody')).toThrow(new ProblemError('unauthenticated'));
    });
  });

  describe('staffing', () => {
    it('lets a leader take over an open session and withdraw again', () => {
      const open = world.sessions(TODAY, '2027-12-31')[1];

      const taken = world.takeOver(open.id, idOf('Sara Vogel'));
      expect(taken.status).toBe('staffed');
      expect(world.session(open.id).leaders.map((l) => l.displayName)).toEqual(['Sara Vogel']);

      expect(world.withdraw(open.id, idOf('Sara Vogel')).status).toBe('open');
    });

    it('changes nothing when taking over twice', () => {
      const open = world.sessions(TODAY, '2027-12-31')[1];

      world.takeOver(open.id, idOf('Sara Vogel'));
      world.takeOver(open.id, idOf('Sara Vogel'));

      expect(world.session(open.id).leaders).toHaveLength(1);
    });

    it('refuses what the backend refuses, with the same codes', () => {
      const [held] = world.sessions('2027-01-01', '2027-01-13');
      const cancelled = world.sessions(TODAY, '2027-12-31')[5];
      const open = world.sessions(TODAY, '2027-12-31')[1];

      expect(() => world.takeOver(held.id, idOf('Sara Vogel'))).toThrow(
        new ProblemError('session-held'),
      );
      expect(() => world.takeOver(cancelled.id, idOf('Sara Vogel'))).toThrow(
        new ProblemError('session-cancelled'),
      );
      expect(() => world.takeOver(open.id, idOf('Anna Keller'))).toThrow(
        new ProblemError('forbidden'),
      );
      expect(() => world.session('missing')).toThrow(new ProblemError('not-found'));
    });

    it('hands out copies, so that nobody changes the world by accident', () => {
      const open = world.sessions(TODAY, '2027-12-31')[1];

      open.leaders.push({ id: 'x', displayName: 'Eindringling' });

      expect(world.session(open.id).leaders).toEqual([]);
    });
  });
});
