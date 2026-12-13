// @vitest-environment node
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { statSync } from 'node:fs';
import { OFFLINE_MB } from '../offline/download';
import imageSizes from './imageSizes.json';
import { indexSchema, storySchema, tagsSchema } from './schema';

const root = join(__dirname, '../../public/compendium');
const index = indexSchema.parse(JSON.parse(readFileSync(join(root, 'index.json'), 'utf8')));

const tags = tagsSchema.parse(JSON.parse(readFileSync(join(root, 'tags.json'), 'utf8')));

describe('compendium integrity', () => {
  it('tags exactly the stories in the index (run `python3 tools/tag_stories.py` if not)', () => {
    expect(Object.keys(tags.stories).sort()).toEqual(index.stories.map((s) => s.id).sort());
  });

  it('gives every story at least one known culture and one known theme', () => {
    const cultures = new Set(tags.cultures.map((c) => c.id));
    const themes = new Set(tags.themes.map((t) => t.id));
    for (const [id, t] of Object.entries(tags.stories)) {
      expect(t.cultures.length, id).toBeGreaterThan(0);
      expect(t.themes.length, id).toBeGreaterThan(0);
      for (const c of t.cultures) expect(cultures.has(c), `${id}: ${c}`).toBe(true);
      for (const th of t.themes) expect(themes.has(th), `${id}: ${th}`).toBe(true);
    }
  });

  it('uses every defined tag at least once', () => {
    const used = new Set(Object.values(tags.stories).flatMap((t) => [...t.cultures, ...t.themes]));
    for (const t of [...tags.cultures, ...tags.themes]) expect(used.has(t.id), t.id).toBe(true);
  });

  it('puts every culture in exactly one known region and uses every region', () => {
    const regions = new Set(tags.regions.map((r) => r.id));
    expect(regions.size).toBe(tags.regions.length);
    for (const c of tags.cultures) {
      expect(typeof c.region, c.id).toBe('string');
      expect(regions.has(c.region), `${c.id}: ${c.region}`).toBe(true);
    }
    const used = new Set(tags.cultures.map((c) => c.region));
    for (const r of tags.regions) expect(used.has(r.id), r.id).toBe(true);
  });

  it('lists only known collections as myths', () => {
    const ids = new Set(index.collections.map((c) => c.id));
    expect(tags.mythCollections.length).toBeGreaterThan(0);
    for (const id of tags.mythCollections) expect(ids.has(id), id).toBe(true);
  });

  it('puts every theme in a known group, kinds of story first, and uses every group', () => {
    const groups = tags.themeGroups.map((g) => g.id);
    expect(groups[0]).toBe('kinds');
    for (const t of tags.themes) expect(groups, t.id).toContain(t.group);
    for (const g of groups)
      expect(
        tags.themes.some((t) => t.group === g),
        g,
      ).toBe(true);
  });

  it('gives every listed myth at least one kind of story', () => {
    const myths = new Set(tags.mythCollections);
    const kinds = new Set(tags.themes.filter((t) => t.group === 'kinds').map((t) => t.id));
    for (const entry of index.stories)
      if (myths.has(entry.collectionId) && !entry.simplifiedId)
        expect(
          tags.stories[entry.id]?.themes.some((t) => kinds.has(t)),
          entry.id,
        ).toBe(true);
  });

  it('gives an original the hand-assigned kinds of story of its retelling', () => {
    // HAND_ONLY in tools/tag_stories.py, plus tricksters, which is by hand on the mythology shelf.
    const hand = new Set([
      'creation',
      'why',
      'sky',
      'gifts',
      'heroes',
      'land-of-the-dead',
      'transformations',
      'founders',
      'love',
      'legends',
      'tricksters',
    ]);
    const own = (id: string) => tags.stories[id]?.themes.filter((t) => hand.has(t));
    for (const entry of index.stories)
      if (entry.simplifiedId) expect(own(entry.id), entry.id).toEqual(own(entry.simplifiedId));
  });

  it('files every story sacred to a living tradition under Faith & sacred stories', () => {
    for (const entry of index.stories) {
      const story = JSON.parse(readFileSync(join(root, 'stories', `${entry.id}.json`), 'utf8')) as {
        livingTradition?: string;
      };
      if (story.livingTradition)
        expect(tags.stories[entry.id]?.themes, entry.id).toContain('legends');
    }
  });

  it('never tags a journey to the land of the dead as gentle', () => {
    const dead = Object.entries(tags.stories).filter(([, t]) =>
      t.themes.includes('land-of-the-dead'),
    );
    expect(dead.length).toBeGreaterThan(0);
    for (const [id, t] of dead) expect(t.themes, id).not.toContain('gentle');
  });

  it('ends each retelling with a note that says where to find its original', () => {
    type RawEntry = { id: string; adaptedFrom?: string; excluded: boolean; flags: string[] };
    const raw = JSON.parse(readFileSync(join(root, 'index.json'), 'utf8')) as {
      stories: RawEntry[];
    };
    const byId = new Map(raw.stories.map((s) => [s.id, s]));
    const hiddenBy = (s: RawEntry) =>
      [
        s.flags.includes('mature-themes') && 'Show stories with mature themes',
        s.excluded && 'Show stories excluded for offensive language',
      ].filter((x): x is string => Boolean(x));
    for (const r of raw.stories.filter((s) => s.adaptedFrom)) {
      const orig = byId.get(r.adaptedFrom!);
      expect(orig, `${r.id}: original ${r.adaptedFrom}`).toBeDefined();
      const story = JSON.parse(readFileSync(join(root, 'stories', `${r.id}.json`), 'utf8')) as {
        blocks: { type: string; text?: string }[];
      };
      const note = story.blocks.at(-1);
      expect(note?.type, r.id).toBe('note');
      const ownSettings = new Set(hiddenBy(r));
      const needed = hiddenBy(orig!).filter((label) => !ownSettings.has(label));
      if (needed.length === 0) expect(note?.text, r.id).toContain('listed under Other versions.');
      for (const label of needed) expect(note?.text, r.id).toContain(`“${label}”`);
    }
  });

  it('links originals and retellings both ways, within one workId', () => {
    const byId = new Map(index.stories.map((s) => [s.id, s]));
    for (const o of index.stories.filter((s) => s.simplifiedId)) {
      const r = byId.get(o.simplifiedId!);
      expect(r, `${o.id}: retelling ${o.simplifiedId}`).toBeDefined();
      expect(r!.workId, o.id).toBe(o.workId);
      expect(r!.adaptedFrom, o.id).toBeDefined();
    }
    for (const r of index.stories.filter((s) => s.adaptedFrom)) {
      expect(byId.get(r.adaptedFrom!)?.simplifiedId, r.id).toBe(r.id);
    }
  });

  it('has unique story ids and at least one story per collection', () => {
    expect(new Set(index.stories.map((s) => s.id)).size).toBe(index.stories.length);
    for (const c of index.collections) expect(c.storyCount, c.id).toBeGreaterThan(0);
  });

  it('never shares a workId between two stories of one collection', () => {
    const seen = new Set<string>();
    for (const s of index.stories) {
      if (!s.workId) continue;
      const key = `${s.collectionId}|${s.workId}`;
      expect(seen.has(key), key).toBe(false);
      seen.add(key);
    }
  });

  it('advertises offline download sizes within 25% of the data on disk', () => {
    const mb = (dir: string): number =>
      readdirSync(dir, { withFileTypes: true }).reduce(
        (sum, d) =>
          sum + (d.isDirectory() ? mb(join(dir, d.name)) : statSync(join(dir, d.name)).size / 1e6),
        0,
      );
    for (const [k, advertised] of Object.entries(OFFLINE_MB)) {
      const actual = mb(join(root, k));
      expect(Math.abs(actual - advertised) / actual, `${k}: ${actual.toFixed(1)} MB`).toBeLessThan(
        0.25,
      );
    }
  });

  it('caps the service-worker caches well above the number of stories and pictures (else "all offline" evicts some)', () => {
    const config = readFileSync(join(__dirname, '../../vite.config.ts'), 'utf8');
    const cap = (name: string) => {
      const m = new RegExp(`cacheName: '${name}',\\s*expiration: \\{ maxEntries: (\\d+)`).exec(
        config,
      );
      expect(m, `no maxEntries for the ${name} cache`).not.toBeNull();
      return Number(m?.[1]);
    };
    const pictures = Object.keys(imageSizes).length;
    expect(cap('stories')).toBeGreaterThanOrEqual(index.stories.length * 1.5);
    expect(cap('images')).toBeGreaterThanOrEqual(pictures * 1.5);
  });

  it('never puts a picture in a story sacred to Muslims (the prophets are not depicted)', () => {
    const sacred = index.stories.filter((entry) => {
      const story = JSON.parse(readFileSync(join(root, 'stories', `${entry.id}.json`), 'utf8')) as {
        livingTradition?: string;
      };
      return story.livingTradition?.includes('Muslims');
    });
    expect(sacred.length).toBeGreaterThan(0);
    for (const entry of sacred) {
      expect(entry.hasImages, entry.id).toBe(false);
      const story = storySchema.parse(
        JSON.parse(readFileSync(join(root, 'stories', `${entry.id}.json`), 'utf8')),
      );
      expect(
        story.blocks.filter((b) => b.type === 'image'),
        entry.id,
      ).toEqual([]);
    }
  });

  it('gives a tradition note only to a story sacred to a living tradition, the same on both versions', () => {
    const read = (id: string) =>
      JSON.parse(readFileSync(join(root, 'stories', `${id}.json`), 'utf8')) as {
        livingTradition?: string;
        traditionNote?: { text: string; url: string };
        adaptedFrom?: string;
      };
    const noted = index.stories.filter((entry) => read(entry.id).traditionNote);
    expect(noted.length).toBeGreaterThan(0);
    for (const entry of noted) {
      const story = read(entry.id);
      expect(story.livingTradition, entry.id).toBeTruthy();
      expect(story.traditionNote?.url, entry.id).toMatch(/^https:\/\//);
      if (story.adaptedFrom) {
        expect(read(story.adaptedFrom).traditionNote, entry.id).toEqual(story.traditionNote);
      }
    }
  });

  it('never tags a story sacred to a living tradition with magic or ghosts', () => {
    const sacred = index.stories.filter((entry) => {
      const story = JSON.parse(readFileSync(join(root, 'stories', `${entry.id}.json`), 'utf8')) as {
        livingTradition?: string;
      };
      return Boolean(story.livingTradition);
    });
    expect(sacred.length).toBeGreaterThan(0);
    for (const entry of sacred) {
      const themes = tags.stories[entry.id]?.themes ?? [];
      expect(
        themes.filter((t) => t === 'magic' || t === 'ghosts'),
        entry.id,
      ).toEqual([]);
    }
  });

  it('uses well-formed workIds', () => {
    for (const s of index.stories) if (s.workId) expect(s.workId).toMatch(/^[a-z]+(-[a-z0-9]+)+$/);
  });

  it('has no orphan story files', () => {
    const files = readdirSync(join(root, 'stories')).map((f) => f.replace(/\.json$/, ''));
    expect(files.sort()).toEqual(index.stories.map((s) => s.id).sort());
  });

  it('storyCount matches per collection, and every story belongs to a known collection', () => {
    const ids = new Set(index.collections.map((c) => c.id));
    for (const s of index.stories) expect(ids.has(s.collectionId)).toBe(true);
    for (const c of index.collections) {
      expect(index.stories.filter((s) => s.collectionId === c.id)).toHaveLength(c.storyCount);
    }
  });

  it('has a size for exactly the images on disk (run `npm run image-sizes` if not)', () => {
    const onDisk = readdirSync(join(root, 'images')).flatMap((d) =>
      readdirSync(join(root, 'images', d)).map((f) => `images/${d}/${f}`),
    );
    expect(Object.keys(imageSizes).sort()).toEqual(onDisk.sort());
  });

  it.each(index.stories.map((s) => [s.id, s] as const))(
    '%s matches its story file',
    (id, entry) => {
      const story = storySchema.parse(
        JSON.parse(readFileSync(join(root, 'stories', `${id}.json`), 'utf8')),
      );
      const { hasImages, ...fields } = entry;
      for (const [k, v] of Object.entries(fields)) {
        expect(story[k as keyof typeof story], k).toEqual(v);
      }
      expect(story.workId, 'workId in story file vs index').toEqual(entry.workId);
      const images = story.blocks.filter((b) => b.type === 'image');
      expect(images.length > 0).toBe(hasImages);
      for (const img of images) expect(existsSync(join(root, img.src)), img.src).toBe(true);
    },
  );
});
