import type { CultureDef, TagDef } from '../data/types';

export type RegionGroup = { region: TagDef; cultures: { def: CultureDef; count: number }[] };

const byCount = <T extends { count: number; label: string }>(a: T, b: T) =>
  b.count - a.count || a.label.localeCompare(b.label);

/** Culture cards grouped under their regions, in region order; empty cultures and regions dropped. */
export function groupByRegion(
  regions: TagDef[],
  cultures: CultureDef[],
  counts: Map<string, number>,
): RegionGroup[] {
  return regions
    .map((region) => ({
      region,
      cultures: cultures
        .filter((c) => c.region === region.id && counts.get(c.id))
        .map((def) => ({ def, count: counts.get(def.id)!, label: def.label }))
        .sort(byCount)
        .map(({ def, count }) => ({ def, count })),
    }))
    .filter((g) => g.cultures.length > 0);
}

type Listed = { id: string; title: string; collectionId: string };

/**
 * A region's peoples, the one with most stories first, each listing its myths (stories in a
 * myth collection) before its fairy tales and fables, each part alphabetically.
 */
export function peopleOfRegion<T extends Listed>(
  regionId: string,
  cultures: CultureDef[],
  stories: T[],
  cultureOf: (storyId: string) => string[],
  mythCollections: Set<string>,
): { culture: CultureDef; stories: T[] }[] {
  const order = (s: T) => (mythCollections.has(s.collectionId) ? 0 : 1);
  return cultures
    .filter((c) => c.region === regionId)
    .map((culture) => {
      const list = stories
        .filter((s) => cultureOf(s.id).includes(culture.id))
        .sort((a, b) => order(a) - order(b) || a.title.localeCompare(b.title));
      return { culture, stories: list, count: list.length, label: culture.label };
    })
    .filter((p) => p.count > 0)
    .sort(byCount)
    .map(({ culture, stories }) => ({ culture, stories }));
}
