import { useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { TagCards } from '../components/TagCards';
import { StoryList } from '../components/StoryRow';
import { SparkleIcon } from '../components/icons';
import { useIndex } from '../data/IndexProvider';
import { LengthSlider } from '../components/LengthSlider';
import { FULL_RANGE, inRange, isFullRange, type LengthRange } from '../domain/length';
import { isInProgress } from '../domain/progress';
import { matchesQuery } from '../domain/search';
import { useAppState } from '../storage/StoreProvider';
import { useListedStories, useVisibleStories } from '../app/useVisibleStories';

const BROWSE = [
  { id: 'collections', label: 'Collections' },
  { id: 'cultures', label: 'Cultures' },
  { id: 'themes', label: 'Themes' },
] as const;
// Kinds of story were a browse view of their own before they joined the themes.
const LEGACY_BY: Record<string, string> = { kinds: 'themes' };

export function LibraryPage() {
  const { collections, tagLabels } = useIndex();
  const [params, setParams] = useSearchParams();
  const asked = params.get('by') ?? '';
  const by = BROWSE.find((b) => b.id === (LEGACY_BY[asked] ?? asked))?.id ?? 'collections';
  const visible = useVisibleStories();
  const listed = useListedStories();
  const { progress } = useAppState();
  const [query, setQuery] = useState('');
  const [length, setLength] = useState<LengthRange>(FULL_RANGE);

  const results = useMemo(
    () =>
      listed
        .filter((s) => matchesQuery(s, query, tagLabels(s.id)) && inRange(s.readingMinutes, length))
        .sort((a, b) => a.title.localeCompare(b.title)),
    [listed, query, length, tagLabels],
  );
  const inProgress = useMemo(
    () =>
      visible
        .filter((s) => isInProgress(progress[s.id]))
        .sort((a, b) => progress[b.id]!.updatedAt - progress[a.id]!.updatedAt),
    [visible, progress],
  );
  const filtering = query.trim() !== '' || !isFullRange(length);

  return (
    <div className="page">
      <h1 className="page-title">Storybook</h1>

      <Link to="/surprise" className="surprise-cta">
        <SparkleIcon size={26} />
        <span>
          <strong>Surprise me</strong>
          <span className="sub">Pick tonight’s story</span>
        </span>
      </Link>

      {inProgress.length > 0 && !filtering && (
        <section aria-labelledby="continue-h">
          <h2 id="continue-h">Continue reading</h2>
          <StoryList entries={inProgress} showCollection label="Continue reading" />
        </section>
      )}

      <section aria-labelledby="find-h" className="finder">
        <h2 id="find-h">Find a story</h2>
        <input
          type="search"
          className="search"
          placeholder="Title, culture or theme"
          aria-label="Search titles"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <LengthSlider value={length} onChange={setLength} />
      </section>

      {filtering ? (
        <section aria-label="Results">
          <p className="muted" role="status">
            {results.length} {results.length === 1 ? 'story' : 'stories'}
          </p>
          <StoryList entries={results} showCollection label="Results" />
        </section>
      ) : (
        <section aria-labelledby="browse-h">
          <h2 id="browse-h">Browse by</h2>
          <div className="chips segmented" role="radiogroup" aria-label="Browse by">
            {BROWSE.map((b) => (
              <button
                key={b.id}
                type="button"
                role="radio"
                className="chip"
                aria-checked={by === b.id}
                onClick={() =>
                  setParams(b.id === 'collections' ? {} : { by: b.id }, { replace: true })
                }
              >
                {b.label}
              </button>
            ))}
          </div>
          {by === 'collections' ? (
            <ul className="collections">
              {collections.map((c) => {
                const count = listed.filter((s) => s.collectionId === c.id).length;
                if (count === 0) return null;
                return (
                  <li key={c.id}>
                    <Link to={`/c/${c.id}`} className="collection-card" data-collection={c.id}>
                      <span className="collection-title">{c.title}</span>
                      <span className="muted">{c.contributor ?? c.author}</span>
                      <span className="count">
                        {count} {count === 1 ? 'story' : 'stories'}
                      </span>
                    </Link>
                  </li>
                );
              })}
            </ul>
          ) : (
            <TagCards kind={by} />
          )}
        </section>
      )}
      <p className="footer-links">
        <Link to="/about">About &amp; credits</Link>
      </p>
    </div>
  );
}
