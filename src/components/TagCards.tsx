import { Link } from 'react-router';
import { useListedStories } from '../app/useVisibleStories';
import { useIndex } from '../data/IndexProvider';
import type { TagKind } from '../data/types';
import { groupByRegion } from '../domain/regions';

const stories = (n: number) => `${n} ${n === 1 ? 'story' : 'stories'}`;

function Card({
  kind,
  id,
  label,
  count,
}: {
  kind: TagKind;
  id: string;
  label: string;
  count: number;
}) {
  return (
    <li>
      <Link to={`/tags/${kind}/${id}`} className="collection-card">
        <span className="collection-title">{label}</span>
        <span className="count">{stories(count)}</span>
      </Link>
    </li>
  );
}

/**
 * One card per tag with its listed-story count; tags with no listed stories are left out.
 * Cultures are grouped under their regions, each heading linking to the region's page; kinds of
 * story keep the order they are defined in.
 */
export function TagCards({ kind }: { kind: TagKind }) {
  const { tags, tagsOf } = useIndex();
  const listed = useListedStories();
  const counts = new Map<string, number>();
  for (const s of listed)
    for (const t of tagsOf(s.id)[kind]) counts.set(t, (counts.get(t) ?? 0) + 1);

  if (kind === 'cultures')
    return (
      <div className="region-groups">
        {groupByRegion(tags.regions, tags.cultures, counts).map(({ region, cultures }) => (
          <section key={region.id} aria-labelledby={`region-${region.id}`}>
            <h3 id={`region-${region.id}`} className="region-heading">
              <Link to={`/tags/regions/${region.id}`}>{region.label}</Link>
            </h3>
            <ul className="collections tag-cards" aria-label={region.label}>
              {cultures.map(({ def, count }) => (
                <Card key={def.id} kind={kind} id={def.id} label={def.label} count={count} />
              ))}
            </ul>
          </section>
        ))}
      </div>
    );

  // Kinds of story read best in their own order (creation first); themes go by size.
  const defs = tags[kind].filter((d) => counts.get(d.id));
  if (kind === 'themes') defs.sort((a, b) => counts.get(b.id)! - counts.get(a.id)!);
  return (
    <ul className="collections tag-cards">
      {defs.map((d) => (
        <Card key={d.id} kind={kind} id={d.id} label={d.label} count={counts.get(d.id)!} />
      ))}
    </ul>
  );
}
