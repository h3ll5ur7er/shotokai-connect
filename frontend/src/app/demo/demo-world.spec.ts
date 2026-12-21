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

  describe('the wiki', () => {
    const titles = (search: string) => world.findArticles(search).map((finding) => finding.title);

    it('lists all articles by title, each with how it begins', () => {
      const all = world.findArticles('');

      expect(all.map((finding) => finding.title)).toEqual([
        'Aufwärmen vor Beintechniken',
        'Kihon für Erwachsene',
        'Kumite: Distanz finden',
        'Mae-Geri: Hüfte und Standbein',
      ]);
      expect(all[3].passage).toBe('Der Mae-Geri ist ein gerader Fusstritt nach vorne.');
      expect(all[3].author.displayName).toBe('Anna Keller');
    });

    it.each(['Mae-Geri', 'mae geri', 'MAEGERI'])(
      'finds the same for the spelling %s',
      (spelling) => {
        expect(titles(spelling)).toEqual([
          'Kihon für Erwachsene',
          'Kumite: Distanz finden',
          'Mae-Geri: Hüfte und Standbein',
        ]);
      },
    );

    it('shows the passage that holds the term', () => {
      const kihon = world.findArticles('Mae-Geri').find((f) => f.title.startsWith('Kihon'))!;

      expect(kihon.passage).toContain('zehnmal Mae Geri pro Seite');
    });

    it('finds an article by a tag that stands nowhere in its text', () => {
      expect(titles('Beinarbeit')).toEqual([
        'Aufwärmen vor Beintechniken',
        'Mae-Geri: Hüfte und Standbein',
      ]);
    });

    it('finds nothing for what nobody wrote about, or for a text too short to compare', () => {
      expect(titles('Zebra')).toEqual([]);
      expect(titles('ab')).toEqual([]);
    });

    it('carries the state of each article', () => {
      const states = Object.fromEntries(world.findArticles('').map((f) => [f.title, f.status]));

      expect(states['Mae-Geri: Hüfte und Standbein']).toBe('published');
      expect(states['Kumite: Distanz finden']).toBe('new');
      expect(states['Aufwärmen vor Beintechniken']).toBe('in-review');
    });

    it('hands out an article whole, and does not know others', () => {
      const [first] = world.findArticles('Kumite');

      expect(world.article(first.id).body).toContain('Distanz ist im Kumite das Erste');
      expect(() => world.article('missing')).toThrow(new ProblemError('not-found'));
    });
  });
});
