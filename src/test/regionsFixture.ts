import type { Tags } from '../data/types';
import { collection, entry, makeIndex } from './fixtures';
import { bodiesOf, type FixtureData } from './renderApp';

/**
 * Two regions: Greece and Rome (a fable and two myths from Greece, one hidden; a Roman myth) and
 * Britain and Ireland (one Irish myth). Egypt is a region with no stories.
 */
const stories = [
  entry({ id: 'aesop--the-ant', title: 'A Fable of the Ant' }),
  entry({ id: 'myths-greek--perseus', order: 1, title: 'Perseus' }),
  entry({ id: 'myths-greek--arachne', order: 2, title: 'Arachne' }),
  entry({ id: 'myths-greek--dark', order: 3, title: 'A Dark Myth', flags: ['mature-themes'] }),
  entry({ id: 'myths-roman--romulus', title: 'Romulus and Remus' }),
  entry({ id: 'myths-irish--fionn', title: 'Fionn and the Salmon' }),
];

const index = makeIndex(stories, [
  collection({ id: 'aesop', title: 'The Aesop for Children' }),
  collection({ id: 'myths-greek', title: 'Greek Myths, Simply Told' }),
  collection({ id: 'myths-roman', title: 'Roman Myths, Simply Told' }),
  collection({ id: 'myths-irish', title: 'Irish Legends, Simply Told' }),
]);

const cultureOf = (id: string) =>
  id.startsWith('myths-roman') ? 'roman' : id.startsWith('myths-irish') ? 'irish' : 'greek';

const tags: Tags = {
  schemaVersion: 1,
  regions: [
    { id: 'greece-rome', label: 'Greece and Rome' },
    { id: 'britain-ireland', label: 'Britain, Ireland and Brittany' },
    { id: 'egypt-near-east', label: 'Ancient Egypt and the Near East' },
  ],
  cultures: [
    { id: 'roman', label: 'Ancient Roman', region: 'greece-rome' },
    { id: 'greek', label: 'Ancient Greek', region: 'greece-rome' },
    { id: 'irish', label: 'Irish', region: 'britain-ireland' },
    { id: 'egyptian', label: 'Ancient Egyptian', region: 'egypt-near-east' },
  ],
  themeGroups: [
    { id: 'kinds', label: 'Kinds of story' },
    { id: 'about', label: 'What they’re about' },
  ],
  themes: [{ id: 'animals', label: 'Animals', group: 'about' }],
  mythCollections: ['myths-greek', 'myths-roman', 'myths-irish'],
  stories: Object.fromEntries(
    stories.map((s) => [s.id, { cultures: [cultureOf(s.id)], themes: ['animals'] }]),
  ),
};

export const regionsData: FixtureData = { index, tags, bodies: bodiesOf(index) };
