import { Attendance } from '../api/generated';
import {
  addGuest,
  commandsFor,
  draftOf,
  removeGuest,
  toggleLeader,
  toggleMember,
} from './attendance-draft';

function recorded(change: Partial<Attendance> = {}): Attendance {
  return {
    ledBy: [{ id: 'marco', displayName: 'Marco Frei' }],
    members: [{ id: 'anna', displayName: 'Anna Keller' }],
    guests: [{ id: 'g1', name: 'Noah' }],
    recorded: true,
    recordedBy: null,
    recordedAt: null,
    ...change,
  };
}

describe('an attendance draft', () => {
  it('starts as what is recorded', () => {
    expect(draftOf(recorded())).toEqual({
      leaders: ['marco'],
      members: ['anna'],
      guests: [{ id: 'g1', name: 'Noah' }],
    });
  });

  it('ticks and unticks a member', () => {
    const ticked = toggleMember(draftOf(recorded()), 'david');
    expect(ticked.members).toEqual(['anna', 'david']);
    expect(toggleMember(ticked, 'anna').members).toEqual(['david']);
  });

  it('does not tick a leader as participant: leading is not counted as a visit', () => {
    expect(toggleMember(draftOf(recorded()), 'marco').members).toEqual(['anna']);
  });

  it('takes a participant off the list when they turn out to have led', () => {
    const draft = toggleLeader(draftOf(recorded()), 'anna');

    expect(draft.leaders).toEqual(['marco', 'anna']);
    expect(draft.members).toEqual([]);
    expect(toggleLeader(draft, 'anna').leaders).toEqual(['marco']);
  });

  it('adds a guest by trimmed name, and none without a name', () => {
    const draft = addGuest(draftOf(recorded()), 'g2', '  Zoe ');

    expect(draft.guests).toEqual([
      { id: 'g1', name: 'Noah' },
      { id: 'g2', name: 'Zoe' },
    ]);
    expect(addGuest(draft, 'g3', '   ')).toBe(draft);
    expect(removeGuest(draft, 'g1').guests).toEqual([{ id: 'g2', name: 'Zoe' }]);
  });
});

describe('commandsFor', () => {
  it('is empty when nothing changed', () => {
    expect(commandsFor(recorded(), draftOf(recorded()))).toEqual([]);
  });

  it('names every change, leaders first', () => {
    const draft = {
      leaders: ['tim'],
      members: ['david'],
      guests: [{ id: 'g2', name: 'Zoe' }],
    };

    expect(commandsFor(recorded(), draft)).toEqual([
      { kind: 'remove-leader', personId: 'marco' },
      { kind: 'add-leader', personId: 'tim' },
      { kind: 'remove-member', personId: 'anna' },
      { kind: 'add-member', personId: 'david' },
      { kind: 'remove-guest', entryId: 'g1' },
      { kind: 'add-guest', entryId: 'g2', guestName: 'Zoe' },
    ]);
  });

  it('records a first list as additions only', () => {
    const nothing = recorded({ ledBy: [], members: [], guests: [], recorded: false });
    const draft = { leaders: ['marco'], members: ['anna', 'david'], guests: [] };

    expect(commandsFor(nothing, draft).map((command) => command.kind)).toEqual([
      'add-leader',
      'add-member',
      'add-member',
    ]);
  });
});
