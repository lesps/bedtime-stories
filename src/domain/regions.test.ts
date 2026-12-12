import { describe, expect, it } from 'vitest';
import { groupByRegion, peopleOfRegion } from './regions';

const regions = [
  { id: 'r1', label: 'One' },
  { id: 'r2', label: 'Two' },
  { id: 'r3', label: 'Three' },
];
const cultures = [
  { id: 'a', label: 'Alpha', region: 'r1' },
  { id: 'b', label: 'Beta', region: 'r1' },
  { id: 'c', label: 'Gamma', region: 'r2' },
  { id: 'd', label: 'Delta', region: 'r3' },
  { id: 'e', label: 'Epsilon', region: 'r1' },
];

describe('groupByRegion', () => {
  it('keeps region order, sorts cultures by count then label, and drops empty ones', () => {
    const counts = new Map([
      ['a', 1],
      ['b', 4],
      ['c', 2],
      ['e', 1],
    ]);
    expect(
      groupByRegion(regions, cultures, counts).map((g) => [
        g.region.id,
        g.cultures.map((c) => [c.def.id, c.count]),
      ]),
    ).toEqual([
      [
        'r1',
        [
          ['b', 4],
          ['a', 1],
          ['e', 1],
        ],
      ],
      ['r2', [['c', 2]]],
    ]);
  });
});

describe('peopleOfRegion', () => {
  const s = (id: string, title: string, collectionId: string) => ({ id, title, collectionId });
  const stories = [
    s('t1', 'Apple', 'tales'),
    s('m1', 'Zebra', 'myths'),
    s('m2', 'Bear', 'myths'),
    s('x', 'Other', 'myths'),
    s('t2', 'Cat', 'tales'),
  ];
  const cultureOf = (id: string) => (id === 'x' ? ['c'] : id === 't2' ? ['b'] : ['a']);

  it('lists myths before other stories, each alphabetically, people by size', () => {
    expect(
      peopleOfRegion('r1', cultures, stories, cultureOf, new Set(['myths'])).map((p) => [
        p.culture.id,
        p.stories.map((x) => x.title),
      ]),
    ).toEqual([
      ['a', ['Bear', 'Zebra', 'Apple']],
      ['b', ['Cat']],
    ]);
  });
});
