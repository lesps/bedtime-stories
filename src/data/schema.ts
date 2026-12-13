import { z } from 'zod';
import type { Block, Index, Story, Tags } from './types';

const flag = z.enum(['mature-themes', 'racial-slur', 'antisemitic-caricature']);

export const collectionSchema = z.object({
  id: z.string().min(1),
  title: z.string().min(1),
  author: z.string().min(1),
  contributor: z.string().nullable(),
  firstPublished: z.number().int().nullable(),
  source: z.string().url(),
  license: z.literal('Public domain in the USA'),
  storyCount: z.number().int().nonnegative(),
  language: z.string().min(2),
  originalLanguage: z.string().regex(/^[a-z]{2,3}$/),
});

const entryFields = {
  id: z.string().regex(/^[a-z0-9-]+--[a-z0-9-]+$/),
  collectionId: z.string().min(1),
  order: z.number().int().positive(),
  title: z.string().min(1),
  wordCount: z.number().int().nonnegative(),
  readingMinutes: z.number().int().min(1),
  excluded: z.boolean(),
  flags: z.array(flag),
  workId: z.string().min(1).optional(),
  simplifiedId: z.string().min(1).optional(),
  adaptedFrom: z.string().min(1).optional(),
};

export const indexEntrySchema = z.object({ ...entryFields, hasImages: z.boolean() });

export const indexSchema: z.ZodType<Index> = z.object({
  schemaVersion: z.literal(1),
  collections: z.array(collectionSchema),
  stories: z.array(indexEntrySchema),
});

const text = z.string();
export const blockSchema: z.ZodType<Block> = z.discriminatedUnion('type', [
  z.object({ type: z.literal('p'), text }),
  z.object({ type: z.literal('verse'), text }),
  z.object({ type: z.literal('moral'), text }),
  z.object({ type: z.literal('heading'), text }),
  z.object({ type: z.literal('note'), text }),
  z.object({ type: z.literal('image'), src: z.string().min(1), alt: z.string() }),
]);

export const storySchema: z.ZodType<Story> = z.object({
  ...entryFields,
  origin: z.string().nullable(),
  moral: z.string().nullable(),
  blocks: z.array(blockSchema).min(1),
  firstPublished: z.number().int().optional(),
  source: z.string().url().optional(),
  originalTitle: z.string().min(1).optional(),
  livingTradition: z.string().min(1).optional(),
  traditionNote: z
    .object({ text: z.string().min(1), url: z.string().url().startsWith('https://') })
    .optional(),
});

const tagDef = z.object({ id: z.string().regex(/^[a-z-]+$/), label: z.string().min(1) });

export const tagsSchema: z.ZodType<Tags> = z.object({
  schemaVersion: z.literal(1),
  regions: z.array(tagDef).min(1),
  cultures: z.array(tagDef.extend({ region: z.string().min(1) })).min(1),
  themeGroups: z.array(tagDef).min(1),
  themes: z.array(tagDef.extend({ group: z.string().min(1) })).min(1),
  mythCollections: z.array(z.string().min(1)),
  stories: z.record(
    z.object({
      cultures: z.array(z.string()).min(1),
      themes: z.array(z.string()).min(1),
    }),
  ),
});
