import { Link, Navigate, useParams } from 'react-router';
import { useListedStories } from '../app/useVisibleStories';
import { LengthFilteredList } from '../components/LengthFilteredList';
import { useIndex } from '../data/IndexProvider';
import type { TagKind } from '../data/types';
import { NotFoundPage } from './NotFoundPage';

const KIND_LABEL: Record<TagKind, string> = {
  cultures: 'Cultures',
  themes: 'Themes',
};
/** Kinds of story became themes; their old links still work. */
const LEGACY_KIND: Record<string, string> = { 'heroes-monsters': 'heroes' };
const isKind = (k: string | undefined): k is TagKind => !!k && Object.hasOwn(KIND_LABEL, k);

export function TagPage() {
  const { kind, tagId = '' } = useParams();
  const { tagDef, tagsOf } = useIndex();
  const listed = useListedStories();
  if (kind === 'kinds')
    return <Navigate to={`/tags/themes/${LEGACY_KIND[tagId] ?? tagId}`} replace />;
  const def = isKind(kind) ? tagDef(kind, tagId) : undefined;
  if (!isKind(kind) || !def) return <NotFoundPage />;
  const list = listed
    .filter((s) => tagsOf(s.id)[kind].includes(tagId))
    .sort((a, b) => a.title.localeCompare(b.title));
  return (
    <div className="page">
      <Link to={`/?by=${kind}`} className="back-link">
        ‹ {KIND_LABEL[kind]}
      </Link>
      <h1 className="page-title">{def.label}</h1>
      <LengthFilteredList entries={list} showCollection label={def.label} />
    </div>
  );
}
