import { defineCollection, reference } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const dateString = z.string().regex(/^\d{4}-\d{2}-\d{2}$/, 'Use YYYY-MM-DD');

const source = z.object({
  title: z.string(),
  url: z.string().url(),
  publisher: z.string().optional(),
  note: z.string().optional(),
});

const origins = defineCollection({
  loader: glob({ pattern: '**/*.mdx', base: './src/content/origins' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    dek: z.string(),
    publishedAt: dateString,
    updatedAt: dateString.optional(),
    author: z.string().default('Strain Origins editorial'),
    readingTimeMinutes: z.number().int().positive(),
    kicker: z.string().optional(),
    heroImage: z.string().optional(),
    heroAlt: z.string().optional(),
    heroCaption: z.string().optional(),
    /** Entries whose lineage trees are embedded in the article, in order. */
    strains: z.array(z.string()).default([]),
    topics: z.array(z.string()).default([]),
    sources: z.array(source).default([]),
  }),
});

const strains = defineCollection({
  loader: glob({ pattern: '**/*.json', base: './src/content/strains' }),
  schema: z.object({
    name: z.string(),
    aliases: z.array(z.string()).default([]),
    type: z.enum(['indica', 'sativa', 'hybrid', 'indica-dominant', 'sativa-dominant', 'landrace', 'chem']),
    era: z.string(),
    breederName: z.string(),
    breeder: reference('breeders').optional(),
    originArticle: reference('origins').optional(),
    originRegion: z.object({
      label: z.string(),
      country: z.string(),
      region: z.string().optional(),
      lat: z.number().min(-90).max(90),
      lon: z.number().min(-180).max(180),
      note: z.string().optional(),
    }),
    summary: z.string(),
    lineageNote: z.string().optional(),
    lineageStatus: z.enum(['documented', 'reported', 'disputed', 'landrace', 'unknown']).default('reported'),
    parents: z.array(reference('strains')).default([]),
    /** Per-parent provenance: which source claims this parent. */
    parentEvidence: z
      .array(z.object({ parent: z.string(), claim: z.string(), source: z.string().optional() }))
      .default([]),
    terpenes: z
      .array(
        z.object({
          name: z.string(),
          pct: z.number().min(0).max(100),
          aromaNote: z.string().optional(),
          role: z.enum(['dominant', 'supporting', 'trace']).default('supporting'),
        }),
      )
      .default([]),
    terpeneNote: z.string().optional(),
    effects: z.array(z.string()).default([]),
    flavors: z.array(z.string()).default([]),
    thc: z.object({ min: z.number(), max: z.number() }).optional(),
    cbd: z.object({ min: z.number(), max: z.number() }).optional(),
    floweringDays: z.object({ min: z.number().int(), max: z.number().int() }).optional(),
    difficulty: z.enum(['easy', 'moderate', 'advanced']).optional(),
    photos: z
      .array(
        z.object({
          src: z.string(),
          alt: z.string(),
          creditHandle: z.string(),
          creditUrl: z.string().url().optional(),
          creditRole: z.enum(['grower', 'photographer', 'illustration']).default('grower'),
          sourcePlatform: z.string(),
          sourceUrl: z.string().url().optional(),
          license: z.string(),
          permissionOnFile: z.boolean().default(false),
        }),
      )
      .default([]),
    relatedSeeds: z
      .array(
        z.object({
          name: z.string(),
          breederName: z.string(),
          cross: z.string(),
          seedType: z.string(),
          note: z.string(),
          listingUrl: z.string().url(),
          affiliateUrl: z.string().url().optional(),
          inStock: z.boolean().default(false),
        }),
      )
      .default([]),
    faq: z.array(z.object({ question: z.string(), answer: z.string() })).default([]),
    sources: z.array(source).default([]),
  }),
});

const breeders = defineCollection({
  loader: glob({ pattern: '**/*.json', base: './src/content/breeders' }),
  schema: z.object({
    name: z.string(),
    country: z.string().optional(),
    activeSince: z.string().optional(),
    summary: z.string(),
    ethos: z.array(z.string()).default([]),
    url: z.string().url().optional(),
    sources: z.array(source).default([]),
  }),
});

export const collections = { origins, strains, breeders };
