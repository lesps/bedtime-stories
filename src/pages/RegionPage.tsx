import { useState } from 'react';
import { Link, useParams } from 'react-router';
import { useListedStories } from '../app/useVisibleStories';
import { LengthSlider } from '../components/LengthSlider';
import { StoryList } from '../components/StoryRow';
import { useIndex } from '../data/IndexProvider';
import { FULL_RANGE, inRange, isFullRange, type LengthRange } from '../domain/length';
import { peopleOfRegion } from '../domain/regions';
import { NotFoundPage } from './NotFoundPage';

const stories = (n: number) => (n === 1 ? 'story' : 'stories');

/** A region's stories, under a heading per people, myths before fairy tales and fables. */
export function RegionPage() {
  const { regionId = '' } = useParams();
  const { tags, tagsOf } = useIndex();
  const listed = useListedStories();
  const [length, setLength] = useState<LengthRange>(FULL_RANGE);
  const region = tags.regions.find((r) => r.id === regionId);
  if (!region) return <NotFoundPage />;
  const myths = new Set(tags.mythCollections);
  const cultureOf = (id: string) => tagsOf(id).cultures;
  const all = peopleOfRegion(region.id, tags.cultures, listed, cultureOf, myths);
  const total = all.reduce((n, p) => n + p.stories.length, 0);
  const people = all
    .map((p) => ({ ...p, stories: p.stories.filter((s) => inRange(s.readingMinutes, length)) }))
    .filter((p) => p.stories.length > 0);
  const shown = people.reduce((n, p) => n + p.stories.length, 0);
  return (
    <div className="page">
      <Link to="/?by=cultures" className="back-link">
        ‹ Cultures
      </Link>
      <h1 className="page-title">{region.label}</h1>
      <LengthSlider value={length} onChange={setLength} />
      <p className="muted list-count">
        {isFullRange(length)
          ? `${total} ${stories(total)}`
          : `${shown} of ${total} ${stories(total)}`}
      </p>
      {shown === 0 && total > 0 && <p className="muted">No stories of that length here.</p>}
      {people.map(({ culture, stories: list }) => (
        <section key={culture.id} aria-labelledby={`people-${culture.id}`} className="people">
          <h2 id={`people-${culture.id}`}>
            <Link to={`/tags/cultures/${culture.id}`}>{culture.label}</Link>
          </h2>
          <StoryList entries={list} showCollection label={culture.label} />
        </section>
      ))}
    </div>
  );
}
