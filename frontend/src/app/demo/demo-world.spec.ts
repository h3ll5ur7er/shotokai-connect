import demoData from '../../../../demo/demo-data.json';
import { ProblemError } from '../core/problem';
import { DemoData, DemoWorld, otherWordsFor } from './demo-world';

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
      expect(all[3].passage).toMatch(
        /^Der Mae-Geri ist ein gerader Fusstritt nach vorne\. In diesem/,
      );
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

  describe('the glossary', () => {
    const jonas = idOf('Jonas Meier');
    const MAE_GERI = { term: 'Mae-Geri', otherWords: ['Fusstritt nach vorne'] };

    it('lists the seeded terms by name', () => {
      const terms = world.glossary().map((entry) => entry.term);

      expect(terms).toHaveLength(10);
      expect(terms).toEqual([...terms].sort((a, b) => a.localeCompare(b)));
      expect(world.glossary().find((entry) => entry.term === 'Kata')!.otherWords).toEqual(['Form']);
    });

    it('lets a German word find articles and notes that only use the term', () => {
      const titles = world.findArticles('Fusstritt').map((finding) => finding.title);
      const notes = world.findNotes('Fusstritt').map((finding) => finding.passage);

      expect(titles).toContain('Kihon für Erwachsene');
      expect(notes.some((passage) => passage.includes('Yoko-Geri'))).toBe(true);
      expect(notes.every((passage) => passage.includes('Geri'))).toBe(true);
    });

    it('works from the term to its other words too', () => {
      world.addTerm({ term: 'Maai', otherWords: ['Distanz'] }, jonas);

      expect(world.findArticles('Maai').map((finding) => finding.title)).toContain(
        'Kumite: Distanz finden',
      );
    });

    it('still finds nothing for what nobody wrote about', () => {
      expect(world.findArticles('Zebra')).toEqual([]);
      expect(world.findNotes('Formular')).toEqual([]);
    });

    it('lets the Technical Commission add, change and remove a term, tidied', () => {
      const added = world.addTerm(
        { term: ' Zanshin ', otherWords: [' Wachsamkeit ', '', 'zanshin', 'wachsamkeit'] },
        jonas,
      );
      expect(added).toEqual({ id: added.id, term: 'Zanshin', otherWords: ['Wachsamkeit'] });

      const changed = world.changeTerm(
        added.id,
        { term: 'Zanshin', otherWords: ['Wachsamkeit', 'Aufmerksamkeit'] },
        jonas,
      );
      expect(world.glossary().find((entry) => entry.id === added.id)).toEqual(changed);

      world.removeTerm(added.id, jonas);
      expect(world.glossary().map((entry) => entry.term)).not.toContain('Zanshin');
    });

    it('refuses what the backend refuses, with the same codes', () => {
      const kata = world.glossary().find((entry) => entry.term === 'Kata')!;

      expect(() => world.addTerm(MAE_GERI, idOf('Anna Keller'))).toThrow(
        new ProblemError('forbidden'),
      );
      expect(() => world.addTerm({ term: 'mae geri', otherWords: ['Tritt'] }, jonas)).toThrow(
        new ProblemError('term-exists'),
      );
      expect(() => world.changeTerm(kata.id, MAE_GERI, jonas)).toThrow(
        new ProblemError('term-exists'),
      );
      expect(() => world.addTerm({ term: 'Kime', otherWords: [' '] }, jonas)).toThrow(
        new ProblemError('invalid'),
      );
      expect(() => world.addTerm({ term: 'K'.repeat(81), otherWords: ['x'] }, jonas)).toThrow(
        new ProblemError('invalid'),
      );
      expect(() => world.changeTerm('missing', MAE_GERI, jonas)).toThrow(
        new ProblemError('not-found'),
      );
      expect(() => world.removeTerm('missing', jonas)).toThrow(new ProblemError('not-found'));
    });

    describe('which other words a search text stands for', () => {
      const entries = [
        { id: '1', term: 'Mae-Geri', otherWords: ['Fusstritt nach vorne', 'gerader Fusstritt'] },
        { id: '2', term: 'Yoko-Geri', otherWords: ['Fusstritt zur Seite'] },
        { id: '3', term: 'Kata', otherWords: ['Form'] },
      ];

      it.each([
        ['mae geri', ['Fusstritt nach vorne', 'gerader Fusstritt']],
        ['Fusstritt', ['Mae-Geri', 'Yoko-Geri']],
        ['Tritt', ['Mae-Geri', 'Yoko-Geri']],
        ['Fusstritt zur Seite', ['Yoko-Geri']],
        ['Kata für Kinder', ['Form']],
        ['Formular', []],
        ['Katalog', []],
        ['Zebra', []],
        ['', []],
      ])('%s', (text, expected) => {
        expect(otherWordsFor(text, entries)).toEqual(expected);
      });
    });
  });

  describe('attendance', () => {
    const today = () => world.sessions(TODAY, TODAY)[0];
    const firstPast = () => world.sessions('2027-01-01', '2027-01-13')[0];
    const names = (people: { displayName: string }[]) => people.map((p) => p.displayName);

    it('is recorded for every session before today, without counting who led', () => {
      const session = firstPast();
      const attendance = world.attendance(session.id);

      expect(names(attendance.ledBy)).toEqual(['Eva Steiner']);
      expect(names(attendance.members)).toEqual(DATA.sessions.pastAttendance[0]);
      expect(attendance.recorded).toBe(true);
      expect(attendance.recordedBy?.displayName).toBe('Eva Steiner');
      expect(session.present).toBe(6);
    });

    it('shows the planned leaders until a session is recorded', () => {
      const attendance = world.attendance(today().id);

      expect(names(attendance.ledBy)).toEqual(['Marco Frei']);
      expect([attendance.recorded, attendance.members, today().present]).toEqual([false, [], null]);
    });

    it('hands a leader the sheet: everyone by name, and who can lead', () => {
      const sheet = world.sheet(today().id, idOf('Marco Frei'));

      expect(sheet.roster).toHaveLength(DATA.people.length);
      expect(sheet.roster.find((e) => e.displayName === 'Tim Baumann')?.canLead).toBe(true);
      expect(sheet.roster.find((e) => e.displayName === 'Anna Keller')?.canLead).toBe(false);
      expect(() => world.sheet(today().id, idOf('Anna Keller'))).toThrow(
        new ProblemError('forbidden'),
      );
    });

    it('records three members and a guest, and the session is held', () => {
      const session = today();

      const attendance = world.recordAttendance(
        session.id,
        [
          { kind: 'add-member', personId: idOf('Anna Keller') },
          { kind: 'add-member', personId: idOf('David Wyss') },
          { kind: 'add-member', personId: idOf('Mia Suter') },
          { kind: 'add-guest', entryId: 'g1', guestName: ' Noah ' },
        ],
        idOf('Marco Frei'),
      );

      expect(names(attendance.members)).toEqual(['Anna Keller', 'David Wyss', 'Mia Suter']);
      expect(attendance.guests).toEqual([{ id: 'g1', name: 'Noah' }]);
      expect(names(attendance.ledBy)).toEqual(['Marco Frei']);
      expect(world.session(session.id)).toMatchObject({ status: 'held', present: 4 });
    });

    it('changes nothing when the same commands arrive again', () => {
      const commands = [
        { kind: 'add-member' as const, personId: idOf('Anna Keller') },
        { kind: 'add-guest' as const, entryId: 'g1', guestName: 'Noah' },
      ];

      world.recordAttendance(today().id, commands, idOf('Marco Frei'));
      const again = world.recordAttendance(today().id, commands, idOf('Tim Baumann'));

      expect([again.members.length, again.guests.length]).toEqual([1, 1]);
      expect(again.recordedBy?.displayName).toBe('Tim Baumann');
    });

    it('keeps whoever led off the participants', () => {
      const attendance = world.recordAttendance(
        today().id,
        [
          { kind: 'add-member', personId: idOf('Tim Baumann') },
          { kind: 'add-leader', personId: idOf('Tim Baumann') },
          { kind: 'add-member', personId: idOf('Marco Frei') },
        ],
        idOf('Marco Frei'),
      );

      expect(names(attendance.ledBy)).toEqual(['Marco Frei', 'Tim Baumann']);
      expect(attendance.members).toEqual([]);
    });

    it('refuses what the backend refuses, with the same codes', () => {
      const marco = idOf('Marco Frei');
      const upcoming = world.sessions(TODAY, '2027-12-31');
      const record = (id: string, command: object, as = marco) =>
        world.recordAttendance(id, [command as never], as);

      expect(() => record(upcoming[1].id, {})).toThrow(new ProblemError('session-not-started'));
      expect(() => record(upcoming[5].id, {})).toThrow(new ProblemError('session-cancelled'));
      expect(() => record(upcoming[0].id, {}, idOf('Anna Keller'))).toThrow(
        new ProblemError('forbidden'),
      );
      expect(() => record(upcoming[0].id, { kind: 'add-member', personId: 'nobody' })).toThrow(
        new ProblemError('invalid'),
      );
      expect(() =>
        record(upcoming[0].id, { kind: 'add-guest', entryId: 'g', guestName: ' ' }),
      ).toThrow(new ProblemError('invalid'));
      expect(world.attendance(upcoming[0].id).recorded).toBe(false);
    });
  });

  describe('training notes', () => {
    it('come with the seeded sessions: what was done, and what is planned', () => {
      const past = world.sessions('2027-01-01', '2027-01-13');

      expect(past[0].note).toMatch(/^Kihon: Mae-Geri und Gyaku-Zuki/);
      expect(world.sessions(TODAY, TODAY)[0].note).toMatch(/^Schwerpunkt: Mae-Geri/);
    });

    it('lets a leader write and take away a note, and nobody else', () => {
      const session = world.sessions(TODAY, '2027-12-31')[1];

      expect(world.setNote(session.id, '  Kumite am Partner ', idOf('Sara Vogel')).note).toBe(
        'Kumite am Partner',
      );
      expect(world.setNote(session.id, ' ', idOf('Sara Vogel')).note).toBe('');
      expect(() => world.setNote(session.id, 'x', idOf('Anna Keller'))).toThrow(
        new ProblemError('forbidden'),
      );
      expect(() => world.setNote(session.id, 'x'.repeat(2001), idOf('Sara Vogel'))).toThrow(
        new ProblemError('invalid'),
      );
    });

    it('answer when something was last done: latest first, in any spelling', () => {
      const found = world.findNotes('heian shodan');
      const days = found.map((finding) => finding.session.day);

      expect(found.length).toBeGreaterThan(1);
      expect(days).toEqual([...days].sort().reverse());
      expect(found.every((finding) => finding.passage.includes('Heian Shodan'))).toBe(true);
      expect(world.findNotes('HEIAN-SHODAN').map((f) => f.session.id)).toEqual(
        found.map((f) => f.session.id),
      );
    });

    it('list the latest notes when nothing is searched, and nothing for what was never done', () => {
      const latest = world.findNotes('');

      expect(latest[0].session.day >= latest.at(-1)!.session.day).toBe(true);
      expect(latest.length).toBeGreaterThan(2);
      expect(world.findNotes('Zebra')).toEqual([]);
    });
  });
});
